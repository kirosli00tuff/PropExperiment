"""The job slot, progress and cancel. A check job's cancel stops its child
(own process group, SIGTERM) and ends "cancelled" with N unchanged; a second job while one runs is 423 Busy,
and so is a job while another holder has the machine lock; a real check job reports N before and after; an
engine check outside config/engine_checks.toml is 409 UnknownCheck; /shutdown cancels, then stops."""

from __future__ import annotations

import sys
import threading
import time
from typing import Any

import pytest
from api_env import ApiEnv, make_client  # pyright: ignore[reportMissingImports]

from pfb.api import jobs
from pfb.dash import actions
from pfb.registry.api import read_state

SLEEP_S = 60
WAIT_S = 30.0
CHECK_WAIT_S = 600.0


def _sleeping_child(_args: Any) -> list[str]:
    return [sys.executable, "-c", f"import time; time.sleep({SLEEP_S})"]


def _wait(client: Any, job_id: str, wait_s: float = WAIT_S) -> dict[str, Any]:
    deadline = time.monotonic() + wait_s
    while time.monotonic() < deadline:
        job = client.get(f"/api/v1/jobs/{job_id}").json()
        if job["state"] != "running":
            return job
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} still running")


def _wait_for_child() -> list[int]:
    deadline = time.monotonic() + WAIT_S
    while time.monotonic() < deadline:
        found = jobs.session_children()
        if found:
            return found
        time.sleep(0.05)
    raise AssertionError("no child started")


def test_a_cancelled_check_ends_cancelled_with_n_unchanged(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: the check's children sleep instead of running pfb
    monkeypatch.setattr(actions, "cli_argv", _sleeping_child)
    n_before = read_state(api_env.env.config).n
    with make_client(api_env) as client:
        started = client.post("/api/v1/check", json={"sha256": api_env.sha256})
        job_id = started.json()["job_id"]
        children = _wait_for_child()
        current = client.get("/api/v1/jobs/current").json()
        second = client.post("/api/v1/check", json={"sha256": api_env.sha256})
        # Act
        began = time.monotonic()
        cancel = client.post(f"/api/v1/jobs/{job_id}/cancel")
        job = _wait(client, job_id)
        took = time.monotonic() - began
    # Assert
    assert started.status_code == 200
    assert current["job_id"] == job_id and current["state"] == "running"
    assert second.status_code == 423 and second.json()["error"]["code"] == "Busy"
    assert cancel.status_code == 200 and cancel.json()["cancel_requested"] is True
    assert job["state"] == "cancelled"
    assert took < SLEEP_S / 2
    assert all(c not in jobs.session_children() for c in children)
    assert read_state(api_env.env.config).n == n_before


def test_a_job_is_busy_while_another_holder_has_the_machine_lock(client: Any, api_env: ApiEnv) -> None:
    # Act
    with actions.machine_lock(api_env.lock) as held:
        assert held
        response = client.post("/api/v1/check", json={"sha256": api_env.sha256})
    # Assert
    assert response.status_code == 423 and response.json()["error"]["code"] == "Busy"


def test_a_real_check_job_passes_with_n_unchanged(client: Any, api_env: ApiEnv) -> None:
    # Act
    started = client.post("/api/v1/check", json={"sha256": api_env.sha256})
    job = _wait(client, started.json()["job_id"], CHECK_WAIT_S)
    # Assert
    result = job["result"]
    assert job["state"] == "done", job
    assert result["passed"] is True
    assert result["n_before"] == result["n_after"]
    assert result["synthetic_run_id"].startswith("synthetic-")
    assert [s["name"] for s in job["steps"]] == [actions.CHECK_LINT, actions.CHECK_SYNTHETIC]


def test_unknown_jobs_and_checks_are_refused(client: Any) -> None:
    # Act
    job = client.get("/api/v1/jobs/0000000000000000")
    cancel = client.post("/api/v1/jobs/0000000000000000/cancel")
    check = client.post("/api/v1/engine-check", json={"check_id": "NOT_A_CHECK"})
    upload = client.post("/api/v1/check", json={"sha256": "0" * 64})
    current = client.get("/api/v1/jobs/current")
    # Assert
    assert job.status_code == 404 and job.json()["error"]["code"] == "UnknownJob"
    assert cancel.status_code == 404
    assert check.status_code == 409 and check.json()["error"]["code"] == "UnknownCheck"
    assert upload.status_code == 404 and upload.json()["error"]["code"] == "UnknownUpload"
    assert current.json() == {"job": None}


def test_shutdown_cancels_the_job_and_calls_the_stop_hook(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    monkeypatch.setattr(actions, "cli_argv", _sleeping_child)
    stopped = threading.Event()
    with make_client(api_env, on_shutdown=stopped.set) as client:
        job_id = client.post("/api/v1/check", json={"sha256": api_env.sha256}).json()["job_id"]
        _wait_for_child()
        # Act
        response = client.post("/api/v1/shutdown")
        hooked = stopped.wait(WAIT_S)
        job = client.get(f"/api/v1/jobs/{job_id}").json()
        refused = client.post("/api/v1/check", json={"sha256": api_env.sha256})
    # Assert
    assert response.json() == {"ok": True}
    assert hooked
    assert job["state"] == "cancelled"
    assert refused.status_code == 423


def test_on_step_raises_after_a_cancel_so_no_next_child_starts() -> None:
    # Arrange
    job = jobs.Job(job_id="j", kind="trial", windows=2)
    job.on_step(actions.STEP_COMMITTED)
    job.cancel_requested = True
    # Act / Assert
    with pytest.raises(jobs.JobCancelled):
        job.on_step(f"{actions.STEP_TRIAL}, window 1")
    assert [s["name"] for s in job.to_json()["steps"]] == [actions.STEP_COMMITTED]


def test_progress_reports_window_i_of_k_and_elapsed() -> None:
    # Arrange
    job = jobs.Job(job_id="j", kind="trial", windows=3)
    # Act
    job.progress(f"{actions.STEP_TRIAL}, window 2")
    shown = job.to_json()
    # Assert
    assert shown["window"] == 2 and shown["windows"] == 3
    assert shown["window_index"] == 2 and shown["windows_total"] == 3
    assert shown["step"] == "trial, window 2" and shown["step_elapsed_s"] >= 0
