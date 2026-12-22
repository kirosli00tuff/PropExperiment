"""`pfb app [--port N] [--no-browser]`: the native app's API and web page in the browser.

Serves the built web app (app/web/dist, committed) and the local API from one process on
127.0.0.1, prints http://127.0.0.1:<port>/#token=<hex> (the fragment never reaches the server or its
log; the page moves it to sessionStorage and strips the URL) and opens it in the browser. Without the built
web app it refuses with the one command that builds it; nothing is built at run time. Ctrl-C stops the
server; a running job is cancelled first (a begun trial still counts).

The token never enters another process's argv: the browser is opened on a mode-0600
HTML file under ~/.cache/pfb/app/ (directory 0700) whose script moves to the token URL with
location.replace; the file is deleted once the browser had time to load it (LAUNCH_PAGE_LIFETIME_S), or at
exit, whichever comes first. The argv of the browser holds only that file's path.
"""

from __future__ import annotations

import contextlib
import json
import os
import secrets
import threading
import webbrowser
from collections.abc import Callable
from pathlib import Path

import typer

app_app = typer.Typer()

TOKEN_BYTES = 32
PORT_OPTION = typer.Option(0, "--port", help="Port on 127.0.0.1 (0: the OS picks a free one).")
NO_BROWSER_OPTION = typer.Option(False, "--no-browser", help="Print the address only; open no browser.")
EXIT_NO_DIST = 2
LAUNCH_DIR = Path.home() / ".cache" / "pfb" / "app"
LAUNCH_PAGE_LIFETIME_S = 60.0
LAUNCH_FILE_MODE, LAUNCH_DIR_MODE = 0o600, 0o700
LAUNCH_HTML = (
    '<!doctype html><html><head><meta charset="utf-8"><meta name="referrer" content="no-referrer">'
    "<title>pfb app</title><script>location.replace({url});</script></head><body></body></html>\n"
)


def app_url(port: int, token: str) -> str:
    return f"http://127.0.0.1:{port}/#token={token}"


def launch_page(url: str, directory: Path = LAUNCH_DIR) -> Path:
    """A new mode-0600 HTML file in directory (made 0700) that moves the browser to url (location.replace,
    so the file is not left in the history)."""
    directory.mkdir(parents=True, exist_ok=True)
    os.chmod(directory, LAUNCH_DIR_MODE)
    path = directory / f"open-{secrets.token_hex(8)}.html"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, LAUNCH_FILE_MODE)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(LAUNCH_HTML.format(url=json.dumps(url)))
    return path


def remove_page(path: Path) -> None:
    with contextlib.suppress(FileNotFoundError):
        path.unlink()


def open_in_browser(
    url: str,
    *,
    directory: Path = LAUNCH_DIR,
    opener: Callable[[str], object] = webbrowser.open,
    lifetime_s: float = LAUNCH_PAGE_LIFETIME_S,
) -> Path:
    """Open url through a launch page (the browser's argv carries the file path, never the token); the page
    is removed after lifetime_s. Returns the page's path (the caller removes it at exit too)."""
    page = launch_page(url, directory)
    timer = threading.Timer(lifetime_s, remove_page, args=(page,))
    timer.daemon = True
    timer.start()
    opener(page.as_uri())
    return page


@app_app.command("app")
def app_command(port: int = PORT_OPTION, no_browser: bool = NO_BROWSER_OPTION) -> None:
    """Start the local app (API and web page) on 127.0.0.1 and open it in the browser."""
    from pfb.api.serve import serve
    from pfb.api.server import BUILD_COMMAND, DIST_DIR, dist_ready
    from pfb.dash.data import DashConfig

    if not dist_ready(DIST_DIR):
        typer.echo(
            f"pfb app: the web app is not built ({DIST_DIR}/index.html); run `{BUILD_COMMAND}`", err=True
        )
        raise typer.Exit(code=EXIT_NO_DIST)
    token = secrets.token_hex(TOKEN_BYTES)
    pages: list[Path] = []

    def ready(bound: int) -> None:
        url = app_url(bound, token)
        typer.echo(f"pfb app: {url}  (Ctrl-C stops the server)")
        if not no_browser:
            pages.append(open_in_browser(url))

    try:
        serve(DashConfig.from_env(os.environ), token, port=port, dist_dir=DIST_DIR, on_ready=ready)
    finally:
        for page in pages:
            remove_page(page)
