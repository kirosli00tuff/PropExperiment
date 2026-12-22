"""Preview, commit, confirm. Nothing counts before confirm; a closed window
is refused at preview and at confirm; confirm without the exact text, with a stale N or with the files not
committed is refused with N unchanged. No trial runs: the dry run and run_trials are recorders here, and the
commit is a real git commit in the temporary repository only."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pytest
from api_env import CLOSED_INSIDE, OPEN_INSIDE, ApiEnv, build_env, make_client  # pyright: ignore[reportMissingImports]

from pfb.api.context import Preview
from pfb.dash import actions
from pfb.dash.actions import DryRun, Refusal, StepResult
from pfb.registry.api import read_state

JOB_WAIT_S = 30.0


@pytest.fixture(scope="module")
def run_env(tmp_path_factory: pytest.TempPathFactory) -> ApiEnv:
    """Its own repository: the commit below changes git state."""
    return build_env(tmp_path_factory.mktemp("api_run"))


def _body(api: ApiEnv, first: Any, last: Any) -> dict[str, Any]:
    return {
        "sha256": api.sha256,
        "windows": [{"first": first.isoformat(), "last": last.isoformat()}],
        "plans": [],
        "full_grid": False,
        "statement": "a synthetic statement",
        "target_edge_cents": 5000,
        "event_costs": "off",
        "event_stance": "synthetic test stance",
    }


def _n(api: ApiEnv) -> int:
    return read_state(api.env.config).n


def _wait(client: Any, job_id: str) -> dict[str, Any]:
    deadline = time.monotonic() + JOB_WAIT_S
    while time.monotonic() < deadline:
        job = client.get(f"/api/v1/jobs/{job_id}").json()
        if job["state"] != "running":
            return job
        time.sleep(0.05)
    raise AssertionError(f"job {job_id} still running")


def test_a_preview_on_a_closed_window_is_403_and_saves_nothing(run_env: ApiEnv) -> None:
    # Arrange
    hyp_dir = run_env.config.repo_root / "hypotheses" / "uploads"
    # Act
    with make_client(run_env) as client:
        response = client.post("/api/v1/runs/preview", json=_body(run_env, *CLOSED_INSIDE))
    # Assert
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "WindowClosed"
    assert not hyp_dir.exists() or not any(hyp_dir.iterdir())


def test_a_confirm_on_a_closed_window_is_refused_with_n_unchanged(run_env: ApiEnv) -> None:
    # Arrange: a preview record naming a closed window (as if the table had changed since the preview)
    n = _n(run_env)
    crafted = Preview(
        "ab" * 8,
        run_env.sha256,
        run_env.upload_rel,
        "h_crafted",
        "hypotheses/uploads/h_crafted.toml",
        "MNQ",
        (CLOSED_INSIDE,),
        n,
        f"This run counts as trial N {n} -> {n + 1}",
        None,
    )
    with make_client(run_env) as client:
        client.app.state.api.add_preview(crafted)
        # Act
        response = client.post(
            "/api/v1/runs/confirm",
            json={"preview_id": crafted.preview_id, "n_expected": n, "confirm_text": crafted.confirm_text},
        )
    # Assert
    assert response.status_code == 403 and response.json()["error"]["code"] == "WindowClosed"
    assert _n(run_env) == n


def test_preview_commit_confirm_counts_nothing_until_an_exact_confirm(
    run_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: recorders for the dry run and the trials (no registration, no trial)
    dry_calls: list[Path] = []
    trial_calls: list[dict[str, Any]] = []

    def fake_dry_run(path: Path, **_kw: Any) -> DryRun:
        dry_calls.append(path)
        return DryRun(False, (Refusal("InputNotCommitted", "not committed at HEAD"),), "1 refusal(s)")

    def fake_trials(strategy_rel: str, hyp_rel: str, indexes: list[int], **kw: Any) -> tuple[StepResult, ...]:
        trial_calls.append({"strategy": strategy_rel, "hyp": hyp_rel, "indexes": indexes, **kw})
        kw["on_step"](actions.STEP_COMMITTED)
        kw["on_step"](f"{actions.STEP_TRIAL}, window 1")
        return (
            StepResult(actions.STEP_COMMITTED, True, "ok"),
            StepResult("trial, window 1", True, "done", None),
        )

    monkeypatch.setattr(actions, "dry_run", fake_dry_run)
    monkeypatch.setattr(actions, "run_trials", fake_trials)
    n = _n(run_env)
    with make_client(run_env) as client:
        # Act 1: preview
        preview = client.post("/api/v1/runs/preview", json=_body(run_env, *OPEN_INSIDE))
        assert preview.status_code == 200, preview.text
        made = preview.json()
        # Act 2: confirms that must be refused
        exact = {"preview_id": made["preview_id"], "n_expected": n, "confirm_text": made["confirm_text"]}
        wrong_text = client.post("/api/v1/runs/confirm", json={**exact, "confirm_text": "yes"})
        stale_n = client.post("/api/v1/runs/confirm", json={**exact, "n_expected": n - 1})
        uncommitted = client.post("/api/v1/runs/confirm", json=exact)
        no_confirm = client.post("/api/v1/runs/commit", json={"preview_id": made["preview_id"]})
        # Act 3: commit, then the exact confirm
        committed = client.post(
            "/api/v1/runs/commit", json={"preview_id": made["preview_id"], "confirm": True}
        )
        confirmed = client.post("/api/v1/runs/confirm", json=exact)
        job = _wait(client, confirmed.json()["job_id"]) if confirmed.status_code == 200 else {}
    # Assert: the preview
    assert made["n"] == n and made["trials"] == 1 and made["n_after"] == n + 1
    assert made["confirm_text"] == f"This run counts as trial N {n} -> {n + 1}"
    assert "[[window]]" in made["text"] and OPEN_INSIDE[0].isoformat() in made["text"]
    assert made["dry_run"]["refusals"][0]["expected"] is True
    assert (run_env.config.repo_root / made["rel_path"]).is_file()
    # Assert: refusals, N unchanged, no trial started
    assert wrong_text.status_code == 409 and wrong_text.json()["error"]["code"] == "ConfirmMismatch"
    assert stale_n.status_code == 409 and stale_n.json()["error"]["code"] == "NChanged"
    assert uncommitted.status_code == 409 and uncommitted.json()["error"]["code"] == "NotCommitted"
    assert no_confirm.status_code == 422
    # Assert: the commit and the confirmed job
    assert committed.status_code == 200, committed.text
    assert committed.json()["commit_state"]["ready"] is True
    assert len(dry_calls) == 2
    assert confirmed.status_code == 200, confirmed.text
    assert job["state"] == "done" and job["kind"] == "trial" and job["windows"] == 1
    assert [s["name"] for s in job["steps"]] == [actions.STEP_COMMITTED, "trial, window 1"]
    assert all(s["elapsed_s"] is not None for s in job["steps"])
    assert (
        len(trial_calls) == 1 and trial_calls[0]["indexes"] == [1] and trial_calls[0]["registered"] is False
    )
    assert _n(run_env) == n


def test_preview_refuses_missing_fields_and_an_unknown_upload(run_env: ApiEnv) -> None:
    # Act
    with make_client(run_env) as client:
        missing = client.post("/api/v1/runs/preview", json={**_body(run_env, *OPEN_INSIDE), "statement": " "})
        unknown = client.post(
            "/api/v1/runs/preview", json={**_body(run_env, *OPEN_INSIDE), "sha256": "0" * 64}
        )
        unknown_preview = client.post(
            "/api/v1/runs/confirm", json={"preview_id": "cd" * 8, "n_expected": 0, "confirm_text": "x"}
        )
    # Assert
    assert missing.status_code == 422 and missing.json()["error"]["code"] == "MissingFields"
    assert unknown.status_code == 404 and unknown.json()["error"]["code"] == "UnknownUpload"
    assert unknown_preview.status_code == 404 and unknown_preview.json()["error"]["code"] == "UnknownPreview"
