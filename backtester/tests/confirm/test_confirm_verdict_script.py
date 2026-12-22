"""scripts/confirm_verdict.py end to end (synthetic state, the registry's seams) and pfb.confirm.recheck."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from confirm_verdict_env import (
    CODE_SHA,
    LAM_DEN,
    SCRIPT_SHA,
    TRADE_DATES,
    confirmation,
    fake_calendar,
    ok_run,
    state_with,
    weekdays,
)

import pfb.registry.api as registry_api
from pfb.confirm import verdict_io
from pfb.confirm.recheck import recheck_verdicts
from pfb.confirm.verdict_io import verdict_body
from pfb.registry import confirmreg
from pfb.registry.api import RegistryConfig
from pfb.registry.chain import LedgerLine
from pfb.registry.confirmkeys import STAT_KEYS, VERDICT_BODY_KEYS, VERDICT_MEMBER_KEYS
from pfb.registry.errors import LedgerNotTracked

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "confirm_verdict.py"
_spec = importlib.util.spec_from_file_location("confirm_verdict_under_test", SCRIPT)
assert _spec is not None and _spec.loader is not None
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

PASS_NET = LAM_DEN * 39


@pytest.fixture(autouse=True)
def _pins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verdict_io, "current_pins", lambda _repo: (SCRIPT_SHA, CODE_SHA))
    monkeypatch.setattr(verdict_io, "calendar_trade_dates", weekdays)


class Harness:
    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: Any) -> None:
        self.runs = tmp_path / "runs"
        self.config = RegistryConfig(
            registry_path=tmp_path / "ledger.jsonl", pe_root=tmp_path, repo_root=tmp_path
        )
        self.appended: list[dict[str, Any]] = []
        monkeypatch.setattr(registry_api, "read_state", lambda _config: state)
        monkeypatch.setattr(confirmreg, "append_confirm_verdict", self._append)
        monkeypatch.setattr(script, "checkpoint", self._checkpoint)
        monkeypatch.setattr(script, "compute_verdict", self._compute)

    def _compute(self, config, j, *, runs_dir, close_open):  # type: ignore[no-untyped-def]
        return verdict_io.compute_verdict(
            config, j, runs_dir=runs_dir, close_open=close_open, trade_dates_of=weekdays,
            calendar_of=fake_calendar,
        )  # fmt: skip

    def _append(self, _config: RegistryConfig, body: dict[str, Any]) -> LedgerLine:
        self.appended.append(dict(body))
        return LedgerLine(index=7, raw=b"{}", sha256="f" * 64, record=dict(body))

    @staticmethod
    def _checkpoint(_config: RegistryConfig) -> None:
        raise LedgerNotTracked("tmp ledger outside a git work tree")

    def run(self, *argv: str, capsys: pytest.CaptureFixture[str]) -> tuple[int, dict[str, Any]]:
        code = script.main(["--runs-dir", str(self.runs), *argv], config=self.config)
        return code, json.loads(capsys.readouterr().out)


def _state(tmp_path: Path, form: str = "e", **kw: Any) -> Any:
    if form == "e":
        run = ok_run(0, [(TRADE_DATES[3], PASS_NET)])
    else:
        run = ok_run(0, [(d, 1000 + (i % 7) * 50) for i, d in enumerate(TRADE_DATES)], trade_count=150)
    return state_with(confirmation(form, **kw), [run], tmp_path / "runs")


# ------------------------------------------------------------------------------------------------ script
@pytest.mark.parametrize("form", ["e", "t"])
def test_script_appends_one_verdict_with_the_expected_key_sets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], form: str
) -> None:
    # Arrange
    h = Harness(tmp_path, monkeypatch, _state(tmp_path, form))
    # Act
    code, out = h.run("--read", "1", capsys=capsys)
    # Assert
    assert code == 0 and out["status"] == "ok" and out["line_sha256"] == "f" * 64
    assert out["checkpoint"]["commit"] is None and "LedgerNotTracked" in out["checkpoint"]["skipped"]
    (body,) = h.appended
    assert set(body) == VERDICT_BODY_KEYS
    assert all(set(m) == VERDICT_MEMBER_KEYS and set(m["stat"]) == STAT_KEYS[form] for m in body["members"])
    assert body["passed_members"] == [0] and body["form"] == form
    assert out["verdict"] == json.loads(json.dumps(body))


def test_script_dry_run_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    h = Harness(tmp_path, monkeypatch, _state(tmp_path))
    code, out = h.run("--read", "1", "--dry-run", capsys=capsys)
    assert code == 0 and out["status"] == "dry_run" and h.appended == []


def test_script_refusal_is_exit_2_with_the_code_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    h = Harness(tmp_path, monkeypatch, _state(tmp_path, verdict_script_sha256="0" * 64))
    code, out = h.run("--read", "1", capsys=capsys)
    assert code == 2 and out == {
        "status": "refused",
        "error": {"code": "ScriptHashMismatch", "reason": out["error"]["reason"]},
    }
    assert h.appended == []
    code, out = h.run("--read", "9", capsys=capsys)
    assert code == 2 and out["error"]["code"] == "ReadUnknown"


def test_script_has_no_door_to_choose_the_form_or_rerun(capsys: pytest.CaptureFixture[str]) -> None:
    # R9: the form is the record's; there is no --form, --member or --force flag
    for flag in ("--form", "--member", "--force"):
        with pytest.raises(SystemExit) as info:
            script.main(["--read", "1", flag, "t"])
        assert info.value.code == 2
    capsys.readouterr()


def test_second_verdict_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run = ok_run(0, [(TRADE_DATES[3], PASS_NET)])
    state = state_with(confirmation("e"), [run], tmp_path / "runs", verdict={"j": 1})
    h = Harness(tmp_path, monkeypatch, state)
    code, out = h.run("--read", "1", capsys=capsys)
    assert code == 2 and out["error"]["code"] == "VerdictExists"


# ------------------------------------------------------------------------------------------------ real pins
def test_verdict_script_pin_is_the_sha256_of_this_script() -> None:
    assert confirmreg.verdict_script_sha256(REPO) == hashlib.sha256(SCRIPT.read_bytes()).hexdigest()


def test_confirm_code_pin_covers_the_verdict_modules(tmp_path: Path) -> None:
    code_root = tmp_path / "pfb"
    shutil.copytree(REPO / "src" / "pfb" / "confirm", code_root / "confirm")
    before = confirmreg.confirm_code_sha256(code_root)
    path = code_root / "confirm" / "verdict.py"
    path.write_bytes(path.read_bytes() + b"\n")
    assert confirmreg.confirm_code_sha256(code_root) != before


# ------------------------------------------------------------------------------------------------ recheck
def _recorded(tmp_path: Path) -> tuple[Any, dict[str, Any]]:
    runs = tmp_path / "runs"
    run = ok_run(0, [(TRADE_DATES[3], PASS_NET)])
    first = state_with(confirmation("e"), [run], runs)
    body = verdict_body(
        first,
        1,
        runs_dir=runs,
        repo_root=tmp_path,
        close_open=False,
        trade_dates_of=weekdays,
        calendar_of=fake_calendar,
    )
    return state_with(confirmation("e"), [run], runs, verdict=json.loads(json.dumps(body))), body


def test_recheck_recomputes_a_matching_verdict(tmp_path: Path) -> None:
    state, _ = _recorded(tmp_path)
    report = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    assert report.checked == (1,) and report.ok and report.to_json()["mismatched"] == {}


def test_recheck_flags_a_changed_field_and_a_tampered_folder(tmp_path: Path) -> None:
    state, _ = _recorded(tmp_path)
    state.confirm_verdicts[1]["members"][0]["net_cents"] += 1
    report = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    assert report.mismatched == {1: ("members[0].net_cents",)} and not report.ok
    state.confirm_verdicts[1]["members"][0]["net_cents"] -= 1
    (tmp_path / "runs" / "run-00" / "trades.parquet").write_bytes(b"not parquet")
    report = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    assert report.mismatched == {1: ("ArtifactMismatch",)}


def test_recheck_leaves_moved_pins_and_absent_folders_unchecked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state, _ = _recorded(tmp_path)
    monkeypatch.setattr(verdict_io, "current_pins", lambda _repo: (SCRIPT_SHA, "0" * 64))
    report = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    assert report.unchecked == {1: "CodeHashMismatch"} and report.ok
    shutil.rmtree(tmp_path / "runs" / "run-00")
    report = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    assert list(report.unchecked) == [1] and "absent" in report.unchecked[1]
