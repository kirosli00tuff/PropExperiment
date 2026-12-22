"""Job side: a cancel signals only the job's own pfb child, never another
session-leader child of the server such as the browser; SIGHUP cancels the job before the server exits; the trial job's guard stops before a child when N moved or a file changed; a job stopped
between steps keeps its finished step rows. Children are `sleep`s; no pfb CLI child, no trial, no real
ledger."""

from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from api_env import TOKEN, ApiEnv, make_client  # pyright: ignore[reportMissingImports]

from pfb.api import jobs
from pfb.api.context import Preview
from pfb.api.routes_run import _guarded_step, _rows_before_stop  # pyright: ignore[reportPrivateUsage]
from pfb.dash import actions

SLEEP_S = 120
WAIT_S = 30.0
PYTHON_SLEEP = [sys.executable, "-c", f"import time; time.sleep({SLEEP_S})"]

HUP_SERVER = """
import json, sys
from pathlib import Path
from pfb.api import serve as serve_mod
from pfb.api.jobs import JobOutcome
from pfb.dash import actions
from pfb.dash.data import DashConfig

world, token = Path(sys.argv[1]), sys.argv[2]
actions.cli_argv = lambda _args: [sys.executable, "-c", "import time; time.sleep(600)"]
captured = {}
real_create = serve_mod.create_app


def create(*args, **kwargs):
    captured["app"] = real_create(*args, **kwargs)
    return captured["app"]


serve_mod.create_app = create
config = DashConfig(
    repo_root=world, ledger_path=world / "ledger.jsonl", runs_dir=world / "runs", pe_root=None
)


def work(job):
    job.progress("sleeping child")
    done = actions.run_cli(["x"], config=config, lock_path=world / "run.lock", timeout_s=900)
    return JobOutcome("done" if done.returncode == 0 else "failed", None)


def ready(port):
    job = captured["app"].state.api.slot.start("check", work)
    print(json.dumps({"port": port, "job_id": job.job_id}), flush=True)


serve_mod.serve(config, token, port=0, on_ready=ready)
print("SERVE_RETURNED", flush=True)
"""


def _sleeping_child(_args: Any) -> list[str]:
    return list(PYTHON_SLEEP)


def _standin() -> subprocess.Popen[bytes]:
    """What webbrowser does for a browser: a child in its own session (a session leader)."""
    return subprocess.Popen(["sleep", str(SLEEP_S)], start_new_session=True)


def _wait_for(predicate: Any, what: str) -> Any:
    deadline = time.monotonic() + WAIT_S
    while time.monotonic() < deadline:
        found = predicate()
        if found:
            return found
        time.sleep(0.05)
    raise AssertionError(f"timed out waiting for {what}")


def _alive(pid: int) -> bool:
    return jobs._alive(pid)  # pyright: ignore[reportPrivateUsage]


def _ended(client: Any, job_id: str) -> dict[str, Any] | None:
    job = client.get(f"/api/v1/jobs/{job_id}").json()
    return job if job["state"] != "running" else None


def _job_children(foreign: set[int]) -> list[int]:
    return [pid for pid in jobs.session_children() if pid not in foreign and jobs.is_pfb_child(pid)]


def test_a_cancel_leaves_every_other_session_leader_child_of_the_server_alive(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: one stand-in before the job and one after it started; the job's child sleeps
    monkeypatch.setattr(actions, "cli_argv", _sleeping_child)
    before = _standin()
    after: subprocess.Popen[bytes] | None = None
    try:
        with make_client(api_env) as client:
            job_id = client.post("/api/v1/check", json={"sha256": api_env.sha256}).json()["job_id"]
            foreign = {before.pid}
            children = _wait_for(lambda: _job_children(foreign), "the job's child")
            after = _standin()
            # Act
            client.post(f"/api/v1/jobs/{job_id}/cancel")
            job = _wait_for(lambda: _ended(client, job_id), "the job to end")
            gone = _wait_for(lambda: not any(_alive(c) for c in children), "the child to stop")
        # Assert
        assert job["state"] == "cancelled"
        assert gone
        assert before.poll() is None and after.poll() is None
    finally:
        for proc in (before, after):
            if proc is not None:
                proc.kill()
                proc.wait()


def test_is_pfb_child_matches_only_the_argv_cli_argv_builds() -> None:
    # Arrange
    browser = _standin()
    try:
        # Act / Assert
        assert jobs.is_pfb_child(browser.pid) is False
        assert actions.cli_argv([])[:3] == [sys.executable, "-P", "-c"]
    finally:
        browser.kill()
        browser.wait()


def test_sighup_cancels_the_job_before_the_server_exits(tmp_path: Path) -> None:
    # Arrange: a genuine serve() in a child process with one job whose child sleeps
    script = tmp_path / "hup_server.py"
    script.write_text(HUP_SERVER)
    world = tmp_path / "world"
    world.mkdir()
    env = {**os.environ, actions.LOCK_ENV: str(world / "run.lock")}
    proc = subprocess.Popen(
        [sys.executable, str(script), str(world), TOKEN],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
        start_new_session=True,
    )
    try:
        assert proc.stdout is not None
        hello = json.loads(proc.stdout.readline())
        children = _wait_for(lambda: jobs.session_children(proc.pid), "the job's child")
        # Act
        proc.send_signal(signal.SIGHUP)
        code = proc.wait(timeout=WAIT_S + actions.TERM_GRACE_S)
        rest = proc.stdout.read()
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    # Assert
    assert hello["job_id"]
    assert code == 0
    assert "SERVE_RETURNED" in rest
    assert not any(_alive(c) for c in children)


# ------------------------------------------------------------------- the trial job's guard ----
def _files(base: Path) -> Preview:
    """An upload and a hypothesis file under base, and a preview pinned to their bytes."""
    upload, hyp = base / "u.py", base / "h.toml"
    upload.write_text("SPEC = {}\n")
    hyp.write_text('id = "h"\n')
    made = Preview(
        "ab" * 8,
        hashlib.sha256(upload.read_bytes()).hexdigest(),
        "u.py",
        "h",
        "h.toml",
        "MNQ",
        (),
        100,
        "x",
        None,
        hashlib.sha256(hyp.read_bytes()).hexdigest(),
    )
    return made


def _state(base: Path, live: list[int]) -> Any:
    return SimpleNamespace(config=SimpleNamespace(repo_root=base), run_n_fn=lambda: live[0])


def test_the_guard_expects_the_preview_n_plus_the_trials_this_job_began(tmp_path: Path) -> None:
    # Arrange
    made = _files(tmp_path)
    live = [100]
    job = jobs.Job(job_id="j", kind="trial", windows=3)
    on_step = _guarded_step(_state(tmp_path, live), made, job)
    # Act: register and trial 1 at N 100; trial 2 at 101 (trial 1 counted); trial 3 sees 101, wants 102
    on_step(actions.STEP_COMMITTED)
    on_step(actions.STEP_REGISTER)
    on_step(f"{actions.STEP_TRIAL}, window 1")
    live[0] = 101
    on_step(f"{actions.STEP_TRIAL}, window 2")
    with pytest.raises(jobs.JobStopped) as stopped:
        on_step(f"{actions.STEP_TRIAL}, window 3")
    # Assert: the stopped step never started
    assert stopped.value.code == "NChanged"
    assert job.step_names() == [
        actions.STEP_COMMITTED,
        actions.STEP_REGISTER,
        f"{actions.STEP_TRIAL}, window 1",
        f"{actions.STEP_TRIAL}, window 2",
    ]


def test_the_guard_stops_before_a_child_when_a_file_changed_or_n_moved(tmp_path: Path) -> None:
    # Arrange
    made = _files(tmp_path)
    live = [100]
    job = jobs.Job(job_id="j", kind="trial", windows=1)
    on_step = _guarded_step(_state(tmp_path, live), made, job)
    on_step(actions.STEP_COMMITTED)
    # Act / Assert: another trial began before the register step
    live[0] = 101
    with pytest.raises(jobs.JobStopped) as moved:
        on_step(actions.STEP_REGISTER)
    live[0] = 100
    (tmp_path / "h.toml").write_text('id = "h"\nchanged = true\n')
    with pytest.raises(jobs.JobStopped) as changed:
        on_step(f"{actions.STEP_TRIAL}, window 1")
    job.cancel_requested = True
    with pytest.raises(jobs.JobCancelled):
        on_step(f"{actions.STEP_TRIAL}, window 1")
    assert moved.value.code == "NChanged"
    assert changed.value.code == "HypothesisChanged"
    assert job.step_names() == [actions.STEP_COMMITTED]


def test_a_job_stopped_between_steps_keeps_its_finished_rows() -> None:
    # Arrange
    job = jobs.Job(job_id="j", kind="trial", windows=3)
    for name in (actions.STEP_COMMITTED, actions.STEP_REGISTER, "trial, window 1", "trial, window 2"):
        job.on_step(name)
    # Act
    rows = _rows_before_stop(job, ["trial-aaa", "trial-bbb"])
    # Assert
    assert [r["name"] for r in rows] == job.step_names()
    assert all(r["ok"] is True for r in rows)
    assert [r["run_id"] for r in rows] == [None, None, "trial-aaa", "trial-bbb"]
    assert "trial-bbb" in rows[-1]["message"]
