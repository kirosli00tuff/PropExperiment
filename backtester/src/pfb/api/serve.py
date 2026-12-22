"""Run the API in this process with uvicorn on 127.0.0.1 (shared by `pfb app` and `python -m pfb.api`).

The socket is bound here first (port 0: the OS picks), so the app knows its port for the Host check before it
serves. uvicorn's access log is off (no URL, header or token is logged) and so are its Server and Date
headers, and so are proxy headers (X-Forwarded-* is never trusted). On SIGINT, SIGTERM or SIGHUP (the
terminal closed), and on POST /api/v1/shutdown, the running job is cancelled before the process
exits: uvicorn stops serving, then JobSlot.shutdown stops the child (SIGTERM, TERM_GRACE_S, SIGKILL).
"""

from __future__ import annotations

import contextlib
import signal
import socket
from collections.abc import Callable, Iterable
from pathlib import Path
from types import FrameType
from typing import Any

from pfb.api.security import LOOPBACK
from pfb.api.server import create_app
from pfb.dash.data import DashConfig

LOG_LEVEL = "warning"
GRACEFUL_S = 5
BACKLOG = 64


def bind(port: int) -> socket.socket:
    """A TCP socket bound to 127.0.0.1:port (0: any free port) and listening, so a client told the port
    before uvicorn starts serving waits in the backlog instead of being refused."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind((LOOPBACK, port))
    except OSError:
        sock.close()
        raise
    sock.set_inheritable(False)
    sock.listen(BACKLOG)
    return sock


def _interrupt(signum: int, _frame: FrameType | None) -> None:
    raise KeyboardInterrupt(f"signal {signum}")


def uvicorn_config(app: Any) -> Any:
    """The uvicorn settings: no access log, Server or Date header, lifespan or proxy headers."""
    import uvicorn

    return uvicorn.Config(
        app,
        log_level=LOG_LEVEL,
        access_log=False,
        server_header=False,
        date_header=False,
        lifespan="off",
        timeout_graceful_shutdown=GRACEFUL_S,
        proxy_headers=False,
        forwarded_allow_ips=[],
    )


def serve(
    config: DashConfig,
    token: str,
    *,
    port: int = 0,
    dist_dir: Path | None = None,
    origins: Iterable[str] = (),
    on_ready: Callable[[int], None] | None = None,
) -> int:
    """Serve until a signal or /shutdown; returns the port served. on_ready(port) runs once bound."""
    import uvicorn

    sock = bind(port)
    bound = int(sock.getsockname()[1])
    holder: dict[str, uvicorn.Server] = {}

    def stop() -> None:
        server = holder.get("server")
        if server is not None:
            server.should_exit = True

    app = create_app(config, token, port=bound, dist_dir=dist_dir, origins=origins, on_shutdown=stop)
    server = uvicorn.Server(uvicorn_config(app))
    holder["server"] = server
    # uvicorn restores the handlers it found and re-raises the signal after it stops: SIGTERM then lands
    # here (KeyboardInterrupt) instead of the default action, so the cancel below still runs.
    signal.signal(signal.SIGTERM, _interrupt)

    def hangup(_signum: int, _frame: FrameType | None) -> None:
        # uvicorn does not capture SIGHUP: stop it the way its own SIGTERM handler does, so the
        # finally below cancels the job before the process exits.
        stop()

    signal.signal(signal.SIGHUP, hangup)
    if on_ready is not None:
        on_ready(bound)
    try:
        with contextlib.suppress(KeyboardInterrupt):
            server.run(sockets=[sock])
    finally:
        with contextlib.suppress(KeyboardInterrupt):
            app.state.api.slot.shutdown()
        sock.close()
    return bound
