"""In the dashboard: when every earlier trial of the hypothesis began at another code_sha256,
step 4 shows why and asks for a second confirm; only then is the trial child given --allow-code-change.
Nothing here runs a trial: the child is a recorder and the ledger state is a stand-in."""

from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from test_run_flow import (  # pyright: ignore[reportMissingImports]
    Recorder,
    _commit_all,
    _parses_as_cli,
    _trial_ok,
    _upload_and_hypothesis,
)

from pfb.dash import actions, view_run
from pfb.dash.data import DashConfig
from pfb.registry.confirmkeys import CONFIRM_READ

OLD, NEW = "a" * 64, "b" * 64


@pytest.fixture
def repo(tmp_path: Path) -> DashConfig:
    """A temporary git repository with one commit (as test_run_flow's fixture); never this repository."""
    root = tmp_path / "repo"
    root.mkdir()
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"],
                 ["config", "user.name", "t"]):  # fmt: skip
        subprocess.run(["git", "-C", str(root), *args], check=True)
    (root / "README").write_text("x\n")
    subprocess.run(["git", "-C", str(root), "add", "README"], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "init"], check=True)
    return DashConfig(repo_root=root, ledger_path=root / "ledger" / "registry.jsonl", runs_dir=root / "runs")


def test_trial_args_carry_the_override_only_when_asked() -> None:
    plain = actions.trial_args(Path("/r/s.py"), Path("/r/h.toml"), 2)
    forced = actions.trial_args(Path("/r/s.py"), Path("/r/h.toml"), 2, allow_code_change=True)
    assert "--allow-code-change" not in plain
    assert [a for a in forced if a != "--allow-code-change"] == plain
    assert forced[-3:] == ["--window", "2", "--json"]
    _parses_as_cli(forced)


def test_run_trials_passes_the_override_to_each_trial(
    repo: DashConfig, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    state, hyp_rel = _upload_and_hypothesis(repo)
    _commit_all(repo)
    recorder = Recorder([_trial_ok("t1", 5), _trial_ok("t2", 6)])
    monkeypatch.setattr(actions, "_run_unlocked", recorder)
    run = actions.run_trials(state.rel_path, hyp_rel, [1, 2], config=repo, registered=True,
                             allow_code_change=True, lock_path=tmp_path / "l")  # fmt: skip
    assert all(s.ok for s in run)
    assert all("--allow-code-change" in call for call in recorder.calls) and len(recorder.calls) == 2


def _ledger(
    monkeypatch: pytest.MonkeyPatch,
    begun: dict[str, Any],
    code: str,
    hypotheses: dict[str, Any] | None = None,
) -> None:
    hypotheses = hypotheses if hypotheses is not None else {}
    monkeypatch.setattr(
        view_run, "read_state", lambda _cfg: SimpleNamespace(begun=begun, hypotheses=hypotheses)
    )
    monkeypatch.setattr(view_run, "code_sha256", lambda _root: code)


def test_code_change_note_names_the_change_only_when_no_earlier_trial_ran_this_code(
    repo: DashConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    begun = {"trial-1": {"kind": "trial", "hypothesis_id": "h_x", "code_sha256": OLD}}
    _ledger(monkeypatch, begun, NEW)
    note = view_run.code_change_note(repo, "h_x")
    assert note is not None and OLD[:12] in note and NEW[:12] in note
    assert view_run.code_change_note(repo, "h_other") is None  # no earlier trial
    _ledger(monkeypatch, begun, OLD)
    assert view_run.code_change_note(repo, "h_x") is None  # an earlier trial ran this code


def test_code_change_note_offers_allow_code_change_for_an_ordinary_hypothesis(
    repo: DashConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    begun = {"trial-1": {"kind": "trial", "hypothesis_id": "h_x", "code_sha256": OLD}}
    _ledger(monkeypatch, begun, NEW, {"h_x": {"kind": "hypothesis"}})
    note = view_run.code_change_note(repo, "h_x")
    assert note is not None and "allow_code_change" in note


def test_code_change_note_does_not_offer_allow_code_change_for_a_confirmation_read(
    repo: DashConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    """no flag lifts the code pin of a confirmation read. A small fake ledger state stands in (a real
    confirmation read needs a registered read record and its members)."""
    begun = {"trial-1": {"kind": "trial", "hypothesis_id": "h_read", "code_sha256": OLD}}
    _ledger(monkeypatch, begun, NEW, {"h_read": {"kind": CONFIRM_READ}})
    note = view_run.code_change_note(repo, "h_read")
    assert note is not None and OLD[:12] in note and "allow_code_change" not in note
