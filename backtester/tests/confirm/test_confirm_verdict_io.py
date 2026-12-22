"""pfb.confirm.verdict_io: the verdict body from a synthetic ledger state and synthetic run folders."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest
from confirm_verdict_env import (
    BEGIN_SHA,
    CODE_SHA,
    FIRST,
    HYP_ID,
    LAM_DEN,
    LAST,
    READ_SHA,
    SCRIPT_SHA,
    TRADE_DATES,
    Run,
    confirmation,
    fake_calendar,
    ok_run,
    state_with,
    weekdays,
)
from wcal_support import truncated_calendars  # pyright: ignore[reportMissingImports]

from pfb.confirm import verdict_io
from pfb.confirm.calendar_digest import calendar_in
from pfb.confirm.trade_dates import trade_dates_in
from pfb.confirm.verdict_errors import (
    ARTIFACT_MISMATCH,
    ARTIFACT_UNCHECKED,
    BOOK_SERIES_UNAVAILABLE,
    CALENDAR_NOT_COVERING,
    CODE_HASH_MISMATCH,
    DAILY_TRADES_MISMATCH,
    DATE_NOT_TRADE_DATE,
    DATE_OUTSIDE_WINDOW,
    MEMBER_NOT_RUN,
    MEMBER_RERUN,
    MEMBER_RUN_OPEN,
    READ_NOT_BEGUN,
    READ_UNKNOWN,
    SCRIPT_HASH_MISMATCH,
    SERIES_INVALID,
    VERDICT_EXISTS,
    VerdictRefused,
)
from pfb.confirm.verdict_io import MemberSeries, verdict_body

PASS_NET = LAM_DEN * 39


@pytest.fixture(autouse=True)
def _pins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(verdict_io, "current_pins", lambda _repo: (SCRIPT_SHA, CODE_SHA))


def body(state, runs_dir: Path, *, close_open: bool = False, **kw) -> dict:  # type: ignore[no-untyped-def]
    return verdict_body(
        state, 1, runs_dir=runs_dir, repo_root=runs_dir, close_open=close_open, trade_dates_of=weekdays,
        calendar_of=kw.pop("calendar_of", fake_calendar), **kw,
    )  # fmt: skip


def refused(code: str, state, runs_dir: Path, **kw) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(VerdictRefused) as info:
        body(state, runs_dir, **kw)
    assert info.value.code == code


def nets_on(*pairs: tuple[int, int]) -> list[tuple[date, int]]:
    return [(TRADE_DATES[i], net) for i, net in pairs]


# ---------------------------------------------------------------------------------------------- known answers
def test_pass_on_the_boundary_date_over_a_sparse_daily_file(tmp_path: Path) -> None:
    # Arrange: the run traded on three dates only; every other trade date of W reads 0
    run = ok_run(0, nets_on((1, 100), (3, PASS_NET - 100 + 100), (10, -50)))
    state = state_with(confirmation("e"), [run], tmp_path)
    # Act
    out = body(state, tmp_path)
    # Assert
    (m,) = out["members"]
    assert out["passed_members"] == [0]
    assert (m["status"], m["outcome"], m["reason"]) == ("ok", "PASS", "pass")
    assert m["end_date"] == TRADE_DATES[3].isoformat()
    assert m["trade_dates_in_w"] == len(TRADE_DATES) and m["dates_read"] == 4
    assert m["realized_trades"] == 3 and m["net_cents"] == 100 + PASS_NET - 50
    assert m["run_ids"] == ["run-00"] and m["result_sha256s"] == [f"{100:064x}"]
    assert set(m["artifact_sha256"]["run-00"]) == {"daily.parquet", "trades.parquet"}
    recorded = state.results["run-00"]["artifact_sha256"]
    assert m["artifact_sha256"]["run-00"]["daily.parquet"] == recorded["runs/run-00/daily.parquet"]
    assert out["read_sha256"] == READ_SHA and out["begin_sha256"] == BEGIN_SHA
    assert (out["verdict_script_sha256"], out["confirm_code_sha256"]) == (SCRIPT_SHA, CODE_SHA)
    assert (out["j"], out["hypothesis_id"], out["form"], out["close_open"]) == (1, HYP_ID, "e", False)


def test_net_is_eq_close_differences_so_a_short_k_reads_to_the_window_end(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, PASS_NET - 1)))
    out = body(state_with(confirmation("e"), [run], tmp_path), tmp_path)
    (m,) = out["members"]
    assert (m["outcome"], m["reason"], m["end_date"]) == ("FAIL", "window_end", LAST.isoformat())
    assert out["passed_members"] == []


def test_ruin(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((2, -LAM_DEN), (3, PASS_NET)))
    (m,) = body(state_with(confirmation("e"), [run], tmp_path), tmp_path)["members"]
    assert (m["outcome"], m["reason"], m["dates_read"]) == ("FAIL", "ruin", 3)


def test_r4t_pass_and_floor_fail(tmp_path: Path) -> None:
    nets = [(d, 1000 + (i % 7) * 50) for i, d in enumerate(TRADE_DATES)]
    passing = ok_run(0, nets, trade_count=150)
    out = body(state_with(confirmation("t"), [passing], tmp_path / "a"), tmp_path / "a")
    assert out["members"][0]["outcome"] == "PASS" and out["members"][0]["realized_trades"] == 150
    short = ok_run(0, nets, trade_count=135)
    out = body(state_with(confirmation("t"), [short], tmp_path / "b"), tmp_path / "b")
    assert (out["members"][0]["outcome"], out["members"][0]["reason"]) == ("FAIL", "trades_below_floor")


def test_in_sample_read_never_passes(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, PASS_NET)))
    out = body(state_with(confirmation("e", in_sample=True), [run], tmp_path), tmp_path)
    assert out["passed_members"] == [] and out["members"][0]["reason"] == "in_sample_replication"


def test_two_members_in_member_order_with_a_failed_run(tmp_path: Path) -> None:
    good = ok_run(1, nets_on((3, PASS_NET)))
    bad = Run(index=0, status="failed", daily=[], trades=[])
    out = body(state_with(confirmation("e", k=2), [good, bad], tmp_path), tmp_path)
    m0, m1 = out["members"]
    assert (m0["index"], m0["status"], m0["outcome"], m0["reason"]) == (0, "run_failed", "FAIL", "run_failed")
    assert m0["artifact_sha256"] == {} and m0["series_sha256"] is None
    assert m0["stat"] == {"max_k": None, "final_k": None, "lam": f"1/{LAM_DEN}", "threshold": 80}
    assert m0["result_sha256s"] == [f"{101:064x}"]
    assert (m1["index"], m1["status"]) == (1, "ok")
    assert m1["outcome"] == "FAIL"  # K 40 < the k = 2 threshold 80


def test_open_run_is_refused_unless_close_open(tmp_path: Path) -> None:
    state = state_with(confirmation("e"), [Run(index=0, status="begun")], tmp_path)
    refused(MEMBER_RUN_OPEN, state, tmp_path)
    out = body(state, tmp_path, close_open=True)
    m = out["members"][0]
    assert (m["status"], m["outcome"], m["reason"], m["result_sha256s"]) == (
        "run_open",
        "FAIL",
        "run_open",
        [None],
    )
    assert out["close_open"] is True


# ------------------------------------------------------------------------------------------------ refusals
def test_unknown_read_unbegun_read_and_existing_verdict_are_refused(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, PASS_NET)))
    state = state_with(confirmation("e"), [run], tmp_path)
    with pytest.raises(VerdictRefused) as info:
        verdict_body(
            state, 2, runs_dir=tmp_path, repo_root=tmp_path, close_open=False, calendar_of=fake_calendar
        )
    assert info.value.code == READ_UNKNOWN
    refused(READ_NOT_BEGUN, state_with(confirmation("e"), [run], tmp_path, begun=False), tmp_path)
    refused(VERDICT_EXISTS, state_with(confirmation("e"), [run], tmp_path, verdict={"j": 1}), tmp_path)


@pytest.mark.parametrize(
    ("over", "code"),
    [
        ({"verdict_script_sha256": "0" * 64}, SCRIPT_HASH_MISMATCH),
        ({"confirm_code_sha256": "0" * 64}, CODE_HASH_MISMATCH),
    ],
)
def test_pin_mismatch_is_refused_before_anything_is_read(tmp_path: Path, over: dict, code: str) -> None:
    # the member never ran: a pin refusal must come first
    refused(code, state_with(confirmation("e", **over), [], tmp_path), tmp_path)


def test_member_never_run_and_rerun_are_refused(tmp_path: Path) -> None:
    refused(MEMBER_NOT_RUN, state_with(confirmation("e"), [], tmp_path), tmp_path)
    twice = [ok_run(0, nets_on((3, 5))), ok_run(0, nets_on((3, 5)))]
    refused(MEMBER_RERUN, state_with(confirmation("e"), twice, tmp_path), tmp_path)


def test_close_open_closes_a_never_begun_member_fail_never_begun(tmp_path: Path) -> None:
    # a stuck read (one member never begun) can reach its verdict with --close-open
    open_run = Run(index=0, status="begun")
    state = state_with(confirmation("e", k=2), [open_run], tmp_path)
    refused(MEMBER_RUN_OPEN, state, tmp_path)  # without the flag: refused as before
    out = body(state, tmp_path, close_open=True)
    m0, m1 = out["members"]
    assert (m0["status"], m0["outcome"], m0["reason"]) == ("run_open", "FAIL", "run_open")
    assert (m1["index"], m1["status"], m1["outcome"], m1["reason"]) == (
        1,
        "never_begun",
        "FAIL",
        "never_begun",
    )
    assert (m1["run_ids"], m1["result_sha256s"], m1["artifact_sha256"]) == ([], [], {})
    assert m1["stat"] == {"max_k": None, "final_k": None, "lam": f"1/{LAM_DEN}", "threshold": 80}
    assert out["passed_members"] == [] and out["close_open"] is True


def test_close_open_closes_a_book_with_a_never_begun_member(tmp_path: Path) -> None:
    conf = confirmation("e", members=[{"kind": "book", "roots": ["ES", "NQ"], "members": 2}])
    state = state_with(conf, [ok_run(0, nets_on((3, 5)))], tmp_path)
    m = body(state, tmp_path, close_open=True)["members"][0]
    assert (m["status"], m["outcome"], m["reason"], m["artifact_sha256"]) == (
        "never_begun", "FAIL", "never_begun", {})  # fmt: skip


def test_result_without_hashes_is_unchecked(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, 5)))
    run.record_shas = False
    refused(ARTIFACT_UNCHECKED, state_with(confirmation("e"), [run], tmp_path), tmp_path)


def test_tampered_folder_is_refused(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, 5)))
    state = state_with(confirmation("e"), [run], tmp_path)
    pl.DataFrame({"trade_date": [TRADE_DATES[3]], "eq_close": [PASS_NET]}).write_parquet(
        tmp_path / run.run_id / "daily.parquet"
    )
    refused(ARTIFACT_MISMATCH, state, tmp_path)


def test_daily_not_summing_to_trades_is_refused(tmp_path: Path) -> None:
    run = Run(index=0, daily=[(TRADE_DATES[3], 500)], trades=[(TRADE_DATES[3], 499)])
    refused(DAILY_TRADES_MISMATCH, state_with(confirmation("e"), [run], tmp_path), tmp_path)


def test_daily_row_outside_w_and_on_a_non_trade_date_are_refused(tmp_path: Path) -> None:
    before = date(FIRST.year, FIRST.month, FIRST.day - 1)
    outside = Run(index=0, daily=[(before, 5)], trades=[(before, 5)])
    refused(DATE_OUTSIDE_WINDOW, state_with(confirmation("e"), [outside], tmp_path / "a"), tmp_path / "a")
    saturday = date(2027, 4, 17)
    weekend = Run(index=0, daily=[(saturday, 5)], trades=[(saturday, 5)])
    refused(DATE_NOT_TRADE_DATE, state_with(confirmation("e"), [weekend], tmp_path / "b"), tmp_path / "b")


def test_frame_without_its_columns_is_refused(tmp_path: Path) -> None:
    run = ok_run(0, nets_on((3, 5)))
    state = state_with(confirmation("e"), [run], tmp_path)
    folder = tmp_path / run.run_id
    pl.DataFrame({"trade_date": [TRADE_DATES[3]]}).write_parquet(folder / "daily.parquet")
    # re-pin the tampered bytes so the folder matches its record and the column check is reached
    from pfb.registry.artifacts import file_sha256

    state.results[run.run_id]["artifact_sha256"][f"runs/{run.run_id}/daily.parquet"] = file_sha256(
        folder / "daily.parquet"
    )
    from pfb.registry.confirmview import read_runs

    assert read_runs(state, 1).members[0].runs[0].artifact_sha256 is not None
    refused(SERIES_INVALID, state, tmp_path)


def test_calendar_not_covering_is_refused(tmp_path: Path) -> None:
    # a tmp copy of the calendars cut to end before W (the real ones now cover W)
    calendars = truncated_calendars(tmp_path / "calendars", FIRST - timedelta(days=30))
    run = ok_run(0, nets_on((3, 5)))
    state = state_with(confirmation("e"), [run], tmp_path)
    with pytest.raises(VerdictRefused) as info:
        verdict_body(
            state, 1, runs_dir=tmp_path, repo_root=tmp_path, close_open=False,
            trade_dates_of=trade_dates_in(calendars), calendar_of=calendar_in(calendars),
        )  # fmt: skip
    assert info.value.code == CALENDAR_NOT_COVERING


def test_book_member_needs_the_book_series(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # a PASS statistic of a book asks clause 8 (pfb.book's, tested in tests/book); held here
    monkeypatch.setattr(verdict_io, "book_clause8_reason", lambda record, series: None)
    conf = confirmation("e", members=[{"kind": "book", "roots": ["ES"], "members": 1}])
    run = ok_run(0, nets_on((3, PASS_NET)))
    state = state_with(conf, [run], tmp_path)
    # a book's member trials are matched by hypothesis id (read_runs): give the begin its book shape
    refused(BOOK_SERIES_UNAVAILABLE, state, tmp_path)
    seen: list[tuple] = []

    def book_series(refs, record, runs_dir, window):  # type: ignore[no-untyped-def]
        seen.append((tuple(r.run_id for r in refs), record["hypothesis_id"], window))
        return MemberSeries(((TRADE_DATES[0], PASS_NET),), realized_trades=1, net_cents=PASS_NET)

    out = body(state, tmp_path, book_series=book_series)
    assert out["passed_members"] == [0]
    assert seen == [(("run-00",), HYP_ID, (FIRST, LAST))]


def test_book_with_fewer_runs_than_members_is_not_run(tmp_path: Path) -> None:
    conf = confirmation("e", members=[{"kind": "book", "roots": ["ES", "NQ"], "members": 2}])
    state = state_with(conf, [ok_run(0, nets_on((3, 5)))], tmp_path)
    refused(MEMBER_NOT_RUN, state, tmp_path)
