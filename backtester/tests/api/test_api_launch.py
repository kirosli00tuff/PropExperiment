"""The launchers. `pfb app` refuses without the built web app and names the build
command; `python -P -m pfb.api` reads its token from stdin (a bad line exits 2), prints the hello line, serves
127.0.0.1 with the bearer check, and stops on SIGTERM. It points at a temporary ledger."""

from __future__ import annotations

import io
import json
import os
import signal
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from api_env import TOKEN, ApiEnv  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner

from pfb.api import __main__ as api_main
from pfb.api import server
from pfb.cli.app_cmd import app_url
from pfb.cli.main import app as cli
from pfb.dash.data import ENV_LEDGER, ENV_PE, ENV_REPO, ENV_RUNS

HEX_TOKEN = "0" * 60 + "beef"  # a test placeholder token (example)
START_TIMEOUT_S = 60
STOP_TIMEOUT_S = 30


def test_pfb_app_refuses_without_the_built_web_app(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Arrange
    monkeypatch.setattr(server, "DIST_DIR", tmp_path / "no-dist")
    # Act
    done = CliRunner().invoke(cli, ["app", "--no-browser"])
    # Assert
    assert done.exit_code == 2
    assert "cd app/web && npm ci && npm run build" in done.output


def test_the_app_url_carries_the_token_in_the_fragment() -> None:
    # Act / Assert
    assert app_url(8000, TOKEN) == f"http://127.0.0.1:8000/#token={TOKEN}"


def test_the_module_refuses_a_bad_token_line(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    monkeypatch.setattr(sys, "stdin", io.StringIO("not hex\n"))
    # Act / Assert
    assert api_main.main([]) == api_main.EXIT_BAD_TOKEN


def _get(port: int, token: str | None) -> int:
    request = urllib.request.Request(f"http://127.0.0.1:{port}/api/v1/health")
    if token is not None:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=10) as response:  # noqa: S310 - the loopback test server
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code


def test_the_module_serves_on_loopback_and_stops_on_sigterm(api_env: ApiEnv) -> None:
    # Arrange
    env = {
        **os.environ,
        ENV_REPO: str(api_env.config.repo_root),
        ENV_LEDGER: str(api_env.config.ledger_path),
        ENV_RUNS: str(api_env.config.runs_dir),
        ENV_PE: str(api_env.env.pe),
    }
    proc = subprocess.Popen(
        [sys.executable, "-P", "-m", "pfb.api"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
        start_new_session=True,
    )
    try:
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(HEX_TOKEN + "\n")
        proc.stdin.close()
        hello = json.loads(proc.stdout.readline())
        # Act
        with_token = _get(hello["port"], HEX_TOKEN)
        without = _get(hello["port"], None)
        proc.send_signal(signal.SIGTERM)
        code = proc.wait(timeout=STOP_TIMEOUT_S)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    # Assert
    assert hello["schema"] == "pfb.api.hello/1" and hello["pid"] == proc.pid and hello["port"] > 0
    assert with_token == 200
    assert without == 401
    assert code == 0
    assert HEX_TOKEN not in (proc.stderr.read() if proc.stderr else "")
