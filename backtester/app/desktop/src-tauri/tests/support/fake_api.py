"""A stand-in for `python -P -m pfb.api` in the shell's tests: reads the token line from stdin, serves
GET /api/v1/health on 127.0.0.1 (Host and Bearer token checked as the real server does), prints the hello
line and then behaves per FAKE_API_MODE:

  normal        SIGTERM or SIGHUP -> exit 0
  ignore_term   SIGTERM and SIGHUP are ignored (only SIGKILL stops it)
  crash         exits 3 shortly after the hello (an unasked failure)
  shutdown      exits 0 shortly after the hello (as after the web app's POST /shutdown)
  bad_hello     prints something that is not a hello
  bad_hello_stubborn  prints something that is not a hello and ignores SIGTERM and SIGHUP
  health_broken like normal, but health answers 500 (the shell cannot tell whether a run is going)
  silent        never prints a hello
  count         logs every SIGTERM/SIGHUP with a running count and exits 1 s after the first, so a
                second copy of the signal (if one were sent) would be seen and counted

FAKE_API_BUSY=1 makes health say busy. Synthetic only; no pfb code, no data.
"""

import http.server
import json
import os
import re
import signal
import sys
import threading
import time

MODE = os.environ.get("FAKE_API_MODE", "normal")
BUSY = os.environ.get("FAKE_API_BUSY") == "1"


def log(text):
    print(f"fake api: {text}", file=sys.stderr, flush=True)


def main():
    token = sys.stdin.readline().strip()
    if not re.fullmatch(r"[0-9a-f]{64}", token):
        log("bad token line")
        return 2

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            port = self.server.server_address[1]
            if self.headers.get("Host") != f"127.0.0.1:{port}":
                return self.answer(403, {"error": "BadHost"})
            if self.headers.get("Authorization") != f"Bearer {token}":
                return self.answer(401, {"error": "BadToken"})
            if self.path != "/api/v1/health":
                return self.answer(404, {"error": "NotFound"})
            if MODE == "health_broken":
                return self.answer(500, {"error": "Internal"})
            return self.answer(200, {"status": "ok", "busy": BUSY, "pid": os.getpid()})

        def answer(self, status, body):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]

    def stop(signum, _frame):
        log(f"got signal {signum}")
        sys.exit(0)

    received = []

    def count(signum, _frame):
        received.append(signum)
        log(f"got signal {signum} count {len(received)}")

    if MODE == "count":
        signal.signal(signal.SIGTERM, count)
        signal.signal(signal.SIGHUP, count)
    elif MODE in ("ignore_term", "bad_hello_stubborn"):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
    else:
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGHUP, stop)

    if MODE in ("bad_hello", "bad_hello_stubborn"):
        print("this is not a hello", flush=True)
    elif MODE != "silent":
        print(json.dumps({"schema": "pfb.api.hello/1", "port": port, "pid": os.getpid()}), flush=True)
    log(f"serving in mode {MODE}")
    if MODE == "crash":
        time.sleep(0.5)
        log("crashing on purpose")
        return 3
    if MODE == "shutdown":
        time.sleep(0.5)
        log("shutting down as asked by the web app")
        return 0
    while not received:
        time.sleep(0.05)
    time.sleep(1.0)
    log(f"exiting after {len(received)} signal(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
