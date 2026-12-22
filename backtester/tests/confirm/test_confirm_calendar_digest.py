"""W's calendar digest (pfb.confirm.calendar_digest) covers W only, moves with any trade
date, session or must-be-flat change inside W, and the verdict (and its recheck) refuses a read whose
registered digest differs from the calendars in force (CalendarDigestMismatch, nothing written). Tmp copies
of config/calendars only; no bar is read."""

from __future__ import annotations

import importlib.util
import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from confirm_verdict_env import (
    CODE_SHA,
    FIRST,
    LAM_DEN,
    LAST,
    ROOT,
    SCRIPT_SHA,
    TRADE_DATES,
    confirmation,
    ok_run,
    state_with,
    weekdays,
)
from wcal_support import copied_calendars, truncated_calendars, with_extra_closure  # pyright: ignore

import pfb.registry.api as registry_api
from pfb.confirm import verdict_io
from pfb.confirm.calendar_digest import WindowCalendarError, calendar_in, window_calendar
from pfb.confirm.recheck import recheck_verdicts
from pfb.confirm.verdict_errors import CALENDAR_DIGEST_MISMATCH, CALENDAR_NOT_COVERING, VerdictRefused
from pfb.confirm.verdict_io import verdict_body
from pfb.instruments.sessions import rule_derived_dates
from pfb.registry import confirmreg
from pfb.registry.api import RegistryConfig

REPO = Path(__file__).resolve().parents[2]
PASS_NET = LAM_DEN * 39


@pytest.fixture(autouse=True)
def _pins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verdict_io, "current_pins", lambda _repo: (SCRIPT_SHA, CODE_SHA))


def _sha(directory: Path | None, roots: tuple[str, ...] = (ROOT,)) -> str:
    return window_calendar(roots, FIRST, LAST, directory).sha256


# ------------------------------------------------------------------------------------- the digest ----
def test_the_digest_is_over_w_only_so_a_cut_or_extended_calendar_keeps_it(tmp_path: Path) -> None:
    whole = copied_calendars(tmp_path / "whole")
    cut = truncated_calendars(tmp_path / "cut", date(2027, 10, 6))  # still covers W
    assert _sha(whole) == _sha(cut) == _sha(None)  # None: the pinned config/calendars


def test_a_closure_inside_w_moves_the_digest_and_one_outside_does_not(tmp_path: Path) -> None:
    inside = with_extra_closure(copied_calendars(tmp_path / "inside"), "equity", date(2027, 5, 19))
    outside = with_extra_closure(copied_calendars(tmp_path / "outside"), "equity", date(2027, 12, 22))
    assert _sha(inside) != _sha(None)
    assert _sha(outside) == _sha(None)
    assert window_calendar([ROOT], FIRST, LAST, inside).groups["equity"].trade_dates == (
        window_calendar([ROOT], FIRST, LAST).groups["equity"].trade_dates - 1
    )


def test_groups_hold_their_roots_trade_dates_and_rule_derived_count() -> None:
    cal = window_calendar(["MNQ", "ES", "CL"], FIRST, LAST)
    as_json = cal.to_json()
    assert as_json["encoding"] == "pfb.wcalendar/1" and set(as_json["groups"]) == {"equity", "energy"}
    assert as_json["groups"]["equity"]["roots"] == ["ES", "MNQ"]
    assert cal.groups["equity"].rule_derived == len(rule_derived_dates("ES", FIRST, LAST))
    assert 0 < cal.min_trade_dates <= len(weekdays(ROOT, FIRST, LAST))
    assert json.loads(json.dumps(as_json)) == as_json
    assert cal.sha256 != _sha(None)  # another group set is another digest


def test_a_root_without_calendar_or_w_outside_the_coverage_is_refused(tmp_path: Path) -> None:
    with pytest.raises(WindowCalendarError, match="UnknownRoot"):
        window_calendar(["ZZEXAMPLE"], FIRST, LAST)
    with pytest.raises(WindowCalendarError, match="CalendarCoverageError"):
        window_calendar([ROOT], date(2029, 1, 2), date(2029, 3, 30))
    with pytest.raises(WindowCalendarError, match="empty"):
        window_calendar([ROOT], LAST, FIRST)


# -------------------------------------------------------------------------------------- the verdict ----
def _state(tmp_path: Path, sha: str, verdict: dict[str, Any] | None = None) -> Any:
    block = window_calendar([ROOT], FIRST, LAST).to_json()
    conf = confirmation("e", calendar={**block, "sha256": sha})
    return state_with(conf, [ok_run(0, [(TRADE_DATES[3], PASS_NET)])], tmp_path / "runs", verdict=verdict)


def _body(state: Any, tmp_path: Path, calendars: Path | None, **kw: Any) -> dict[str, Any]:
    return verdict_body(state, 1, runs_dir=tmp_path / "runs", repo_root=tmp_path, close_open=False,
                        trade_dates_of=weekdays, calendar_of=calendar_in(calendars), **kw)  # fmt: skip


def test_the_verdict_refuses_a_digest_unlike_the_calendars_in_force(tmp_path: Path) -> None:
    # Arrange: the read registered the digest of the calendars as they are
    state = _state(tmp_path, _sha(None))
    moved = with_extra_closure(copied_calendars(tmp_path / "moved"), "equity", date(2027, 5, 19))
    # Act / Assert
    assert _body(state, tmp_path, copied_calendars(tmp_path / "same"))["passed_members"] == [0]
    with pytest.raises(VerdictRefused) as info:
        _body(state, tmp_path, moved)
    assert info.value.code == CALENDAR_DIGEST_MISMATCH
    cut = truncated_calendars(tmp_path / "cut", date(2027, 5, 7))
    with pytest.raises(VerdictRefused) as info:
        _body(state, tmp_path, cut)
    assert info.value.code == CALENDAR_NOT_COVERING


def test_a_read_without_a_digest_gets_no_verdict(tmp_path: Path) -> None:
    conf = {k: v for k, v in confirmation("e").items() if k != "calendar"}
    state = state_with(conf, [ok_run(0, [(TRADE_DATES[3], PASS_NET)])], tmp_path / "runs")
    with pytest.raises(VerdictRefused) as info:
        _body(state, tmp_path, None)
    assert info.value.code == CALENDAR_DIGEST_MISMATCH


def test_the_recheck_flags_a_verdict_whose_w_calendar_moved(tmp_path: Path) -> None:
    good = _body(_state(tmp_path, _sha(None)), tmp_path, None)
    state = _state(tmp_path, _sha(None), verdict=good)
    moved = with_extra_closure(copied_calendars(tmp_path / "moved"), "equity", date(2027, 5, 19))
    same = recheck_verdicts(state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays)
    flagged = recheck_verdicts(
        state, tmp_path / "runs", tmp_path, trade_dates_of=weekdays, calendar_of=calendar_in(moved)
    )
    assert same.checked == (1,)
    assert flagged.mismatched == {1: (CALENDAR_DIGEST_MISMATCH,)} and not flagged.ok


def test_the_script_writes_nothing_on_a_moved_digest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    spec = importlib.util.spec_from_file_location(
        "confirm_verdict_digest_test", REPO / "scripts/confirm_verdict.py"
    )
    assert spec is not None and spec.loader is not None
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    state = _state(tmp_path, "0" * 64)  # a digest no calendar gives
    appended: list[object] = []
    monkeypatch.setattr(registry_api, "read_state", lambda _config: state)
    monkeypatch.setattr(confirmreg, "append_confirm_verdict", lambda *a: appended.append(a))
    config = RegistryConfig(registry_path=tmp_path / "ledger.jsonl", pe_root=tmp_path, repo_root=tmp_path)
    code = script.main(["--read", "1", "--runs-dir", str(tmp_path / "runs")], config=config)
    out = json.loads(capsys.readouterr().out)
    assert code == 2 and out["error"]["code"] == CALENDAR_DIGEST_MISMATCH and appended == []
