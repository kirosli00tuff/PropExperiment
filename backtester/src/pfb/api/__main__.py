"""`python -P -m pfb.api [--port N] [--origin O ...] [--static]`: the server for the desktop shell.

The token is one line on stdin (never argv, never a file). Once bound the process
prints one stdout line {"schema": "pfb.api.hello/1", "port", "pid"} and serves until SIGTERM, SIGINT or POST
/api/v1/shutdown. It exits when its parent dies (PR_SET_PDEATHSIG, and a parent-pid watch), so no orphan
server keeps the port. Where it reads and writes: DashConfig from the PFB_DASH_* variables (unset: this
repository's ledger, runs and checkout).
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import json
import os
import re
import signal
import sys
import threading
import time

from pfb.api.serve import serve
from pfb.api.server import DIST_DIR, dist_ready
from pfb.dash.data import DashConfig

HELLO_SCHEMA = "pfb.api.hello/1"
TOKEN_RE = re.compile(r"[0-9a-f]{32,128}")
PR_SET_PDEATHSIG = 1
PARENT_POLL_S = 1.0
EXIT_BAD_TOKEN = 2


def _die_with_parent() -> None:
    parent = os.getppid()
    with contextlib.suppress(OSError, AttributeError):
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(PR_SET_PDEATHSIG, signal.SIGTERM)

    def watch() -> None:
        while os.getppid() == parent:
            time.sleep(PARENT_POLL_S)
        os.kill(os.getpid(), signal.SIGTERM)

    threading.Thread(target=watch, name="pfb-parent-watch", daemon=True).start()


def _args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m pfb.api", description="the pfb local API server (token on stdin)"
    )
    parser.add_argument("--port", type=int, default=0, help="Port on 127.0.0.1 (0: the OS picks).")
    parser.add_argument(
        "--origin", action="append", default=[], help="An extra allowed Origin (the shell's)."
    )
    parser.add_argument("--static", action="store_true", help="Also serve app/web/dist at / when built.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _args(sys.argv[1:] if argv is None else argv)
    token = sys.stdin.readline().strip()
    if not TOKEN_RE.fullmatch(token):
        print("pfb.api: stdin must carry one line of 32 to 128 lower-case hex characters", file=sys.stderr)
        return EXIT_BAD_TOKEN
    _die_with_parent()

    def hello(port: int) -> None:
        print(json.dumps({"schema": HELLO_SCHEMA, "port": port, "pid": os.getpid()}), flush=True)

    dist = DIST_DIR if args.static and dist_ready() else None
    serve(
        DashConfig.from_env(os.environ),
        token,
        port=args.port,
        dist_dir=dist,
        origins=args.origin,
        on_ready=hello,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
