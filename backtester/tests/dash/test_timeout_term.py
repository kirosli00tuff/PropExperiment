"""At the timeout the child's process group gets SIGTERM first (git removes its index.lock
on it), then, after TERM_GRACE_S, SIGKILL. Fake children only (a python -c that traps or ignores SIGTERM)."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

from pfb.dash import actions
from pfb.dash.actions import STATE_TIMEOUT, run_capped

TIMEOUT_S = 1.0
GRACE_S = 2.0
SLEEP_S = 60


def _run(code: str, tmp_path: Path) -> tuple[actions.CliResult, float]:
    started = time.monotonic()
    done = run_capped([sys.executable, "-c", code], env=os.environ, cwd=tmp_path, timeout_s=TIMEOUT_S,
                      mem_bytes=actions.DEFAULT_MEM_BYTES)  # fmt: skip
    return done, time.monotonic() - started


def test_the_group_gets_sigterm_and_may_clean_up(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: a child that, on SIGTERM, removes its lock file (as git does with index.lock) and exits 0
    monkeypatch.setattr(actions, "TERM_GRACE_S", GRACE_S)
    lock = tmp_path / "index.lock"
    code = (
        "import os, signal, sys, time\n"
        f"open({str(lock)!r}, 'w').close()\n"
        f"def bye(*_): os.unlink({str(lock)!r}); sys.exit(0)\n"
        "signal.signal(signal.SIGTERM, bye)\n"
        f"time.sleep({SLEEP_S})\n"
    )
    # Act
    done, elapsed = _run(code, tmp_path)
    # Assert
    assert done.state == STATE_TIMEOUT and "timeout" in done.stderr
    assert not lock.exists()  # the child's handler ran: it got SIGTERM, not SIGKILL
    assert done.returncode == 0 and elapsed < TIMEOUT_S + GRACE_S


def test_a_child_that_ignores_sigterm_is_killed_after_the_grace(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(actions, "TERM_GRACE_S", GRACE_S)
    code = f"import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\ntime.sleep({SLEEP_S})\n"
    done, elapsed = _run(code, tmp_path)
    assert done.state == STATE_TIMEOUT
    assert done.returncode == -9  # SIGKILL
    assert TIMEOUT_S + GRACE_S <= elapsed < SLEEP_S / 2
