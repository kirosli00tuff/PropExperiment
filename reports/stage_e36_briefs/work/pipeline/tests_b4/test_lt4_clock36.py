"""B4 LT4 clock (E.32 P4.1 LT4 via protocol v1.1 P4.1: "label starts, label ends and feature cut-offs are built from
ts_recv only, with records that have ts_recv < ts_event kept in ts_recv order"), run through BOTH label
implementations (pipeline/lab36.py, implB/labB36*.py) and data36's loader helpers on hand-built ZL MBP-1 tapes.
Expected values are worked by hand from P3.2-P3.4 (f = 0.880 ticks, L = 1 s). Synthetic data only.
The feature cut-off half of LT4 waits for the frozen feature code (LT1 tests it on real data)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hb36  # noqa: E402
from hb36 import MIN, NS, RUNNERS, Tape, at, row  # noqa: E402

F = 0.880
L = NS
IMPLS = ("A", "B")


def net(diff_ticks: int) -> float:
    return float(diff_ticks) - F


def close(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-12


def fh_tape() -> np.ndarray:
    t = Tape()
    t.rec(at(8, 0), 1000, 1001)
    # E2: ts_recv 08:35:00.9 <= t + L, ts_event 08:35:02 (ts_recv < ts_event): visible at 08:35:01 by ts_recv
    t.rec(at(8, 35, 0.9), 1000, 1002, te=at(8, 35, 2.0))
    # E1: ts_recv 1 ns after t + L, ts_event 08:35:00.5 (before t + L): NOT visible at 08:35:01
    t.rec(at(8, 35, 1.0) + 1, 1000, 1003, te=at(8, 35, 0.5))
    # E3: ts_recv exactly 08:50:01 = t + h + L for i = 0, h = 15 (ts_event later): visible (ts_recv <= u)
    t.rec(at(8, 50, 1.0), 1006, 1007, te=at(8, 50, 1.5))
    # E4: 1 ns later, ts_event earlier than 08:50:01: not visible at 08:50:01
    t.rec(at(8, 50, 1.0) + 1, 1010, 1011, te=at(8, 50, 0.2))
    return t.build()


@pytest.mark.parametrize("impl", IMPLS)
def test_fh_prices_and_ends_by_ts_recv(impl: str) -> None:
    out = RUNNERS[impl](fh_tape(), "F15")
    r0 = row(out, 0)  # t = 08:35: ask(t+L) 1002 (E2), bid(t+L) 1000; bid/ask(t+h+L) 1006/1007 (E3, not E4)
    assert bool(r0["row_ok"]) and bool(r0["entry_ok"]) and int(r0["y"]) == 1
    assert close(r0["n_long"], net(1006 - 1002)) and close(r0["n_short"], net(1000 - 1007))
    assert int(r0["t_ns"]) == at(8, 35) and int(r0["span_end_ns"]) == at(8, 50, 1.0)
    assert int(r0["long_entry_ns"]) == at(8, 35, 1.0) and int(r0["long_exit_ns"]) == at(8, 50, 1.0)
    assert int(r0["short_entry_ns"]) == at(8, 35, 1.0) and int(r0["short_exit_ns"]) == at(8, 50, 1.0)
    assert r0["long_net"] == r0["n_long"] and r0["short_net"] == r0["n_short"]
    assert int(r0["long_flags"]) == 0 and int(r0["short_flags"]) == 0
    assert close(r0["mid_move"], 1006.5 - 1001.0)  # M(08:50:01) - M(08:35:01)
    r1 = row(out, 1)  # t = 08:36: as of 08:36:01 1000 / 1003 (E1); as of 08:51:01 1010 / 1011 (E4)
    assert close(r1["n_long"], net(1010 - 1003)) and close(r1["n_short"], net(1000 - 1011))
    r15 = row(out, 15)  # t = 08:50: as of 08:50:01 E3 exactly; as of 09:05:01 E4
    assert close(r15["n_long"], net(1010 - 1007)) and close(r15["n_short"], net(1006 - 1011))


@pytest.mark.parametrize("impl", IMPLS)
def test_fh_tape_in_ts_event_order_gives_the_same_table(impl: str) -> None:
    """[quote removed: 16 words]"""
    a = RUNNERS[impl](fh_tape(), "F15")
    shuffled = fh_tape()[np.argsort(fh_tape()["ts_event"], kind="stable")]
    assert not np.array_equal(shuffled["ts_recv"], np.sort(shuffled["ts_recv"]))
    b = RUNNERS[impl](shuffled, "F15")
    for c in a.columns:
        va, vb = a[c].to_numpy(), b[c].to_numpy()
        if va.dtype.kind == "f":
            assert np.array_equal(va, vb, equal_nan=True), c
        else:
            assert np.array_equal(va, vb), c


def tb_tape(edge: str = "up") -> np.ndarray:
    t = Tape()
    t.rec(at(8, 0), 1000, 1001)  # m0 = M(08:35:01) = 1000.5
    if edge == "up":
        t.rec(at(8, 36), 1002, 1003)  # mid 1002.5 < m0 + b = 1003.1
        t.rec(at(8, 37), 1002, 1004)  # mid 1003.0 < 1003.1
        # mid 1003.5 >= 1003.1 at ts_recv 08:38:00.25 (ts_event later): tau = 08:38:00.25
        t.rec(at(8, 38, 0.25), 1003, 1004, te=at(8, 38, 0.9))
        t.rec(at(8, 38, 1.0), 1004, 1005)  # the state as of tau + L = 08:38:01.25
        t.rec(at(8, 38, 1.25) + 1, 990, 991)  # 1 ns after tau + L: not used
    elif edge == "late":
        # ts_event inside (t + L, t + L + h] but ts_recv 1 ns after t + L + h = 08:50:01: no barrier for i = 0
        t.rec(at(8, 50, 1.0) + 1, 1010, 1011, te=at(8, 49))
    elif edge == "exact":
        # ts_recv exactly t + L + h = 08:50:01: inside the closed window, the up barrier for i = 0
        t.rec(at(8, 50, 1.0), 1010, 1011, te=at(8, 50, 3.0))
    return t.build()


SIGMA = 2.6 / math.sqrt(15)  # b = sigma sqrt(15) = 2.6 ticks (no tie at half-tick mids)


@pytest.mark.parametrize("impl", IMPLS)
def test_tb_barrier_time_and_exit_by_ts_recv(impl: str) -> None:
    r = row(RUNNERS[impl](tb_tape("up"), "T15", sigma=SIGMA), 0)
    assert bool(r["row_ok"]) and int(r["y"]) == 1
    assert close(r["n_long"], net(1004 - 1001)) and close(r["n_short"], net(1000 - 1005))
    assert int(r["span_end_ns"]) == at(8, 38, 1.25)
    assert int(r["long_exit_ns"]) == at(8, 38, 1.25) and int(r["short_exit_ns"]) == at(8, 38, 1.25)
    assert int(r["long_entry_ns"]) == at(8, 35, 1.0)


@pytest.mark.parametrize("impl", IMPLS)
def test_tb_update_received_after_the_vertical_is_not_a_barrier(impl: str) -> None:
    r = row(RUNNERS[impl](tb_tape("late"), "T15", sigma=SIGMA), 0)
    # no barrier inside (08:35:01, 08:50:01] by ts_recv: tau = 08:50:01, exit as of 08:50:02 sees the late update
    assert bool(r["row_ok"]) and int(r["y"]) == 0
    assert int(r["span_end_ns"]) == at(8, 50, 2.0)
    assert close(r["n_long"], net(1010 - 1001)) and close(r["n_short"], net(1000 - 1011))


@pytest.mark.parametrize("impl", IMPLS)
def test_tb_update_received_exactly_at_the_vertical_is_a_barrier(impl: str) -> None:
    r = row(RUNNERS[impl](tb_tape("exact"), "T15", sigma=SIGMA), 0)
    assert bool(r["row_ok"]) and int(r["y"]) == 1
    assert int(r["span_end_ns"]) == at(8, 50, 2.0)
    assert close(r["n_long"], net(1010 - 1001)) and close(r["n_short"], net(1000 - 1011))


DST_DAYS = [date(2023, 1, 10), date(2023, 3, 10), date(2023, 3, 13), date(2023, 3, 15), date(2023, 11, 3),
            date(2023, 11, 6)]


@pytest.mark.parametrize("impl", IMPLS)
@pytest.mark.parametrize("day", DST_DAYS)
def test_label_starts_are_ct_minute_marks(impl: str, day: date) -> None:
    """t_ns = 08:35:00 CT + i min on D in UTC ns, 278 - h minutes (CST, CDT, the Fridays before and the Mondays
    after both 2023 changes); TB ends checked with a flat book."""
    tape = Tape(day=day).rec(at(8, 0, day=day), 1000, 1001).build()
    for lab, h in (("F15", 15), ("F60", 60), ("T30", 30)):
        out = RUNNERS[impl](tape, lab, day=day, sigma=3.0)
        assert out["i"].tolist() == list(range(0, 278 - h)), (lab, day)
        assert out["t_ns"].astype(np.int64).tolist() == [at(8, 35, day=day) + k * MIN for k in range(278 - h)]
        if lab.startswith("F"):
            ok = out["row_ok"].to_numpy(bool)
            assert ok.all()
            assert np.array_equal(out["span_end_ns"].to_numpy(np.int64), out["t_ns"].to_numpy(np.int64) + L + h * MIN)


@pytest.mark.parametrize("day", DST_DAYS)
def test_cal36_grid_is_built_in_ct(day: date) -> None:
    import cal36

    for h in (15, 30, 60):
        g = np.asarray(cal36.grid_ns(day, h), dtype=np.int64)
        assert g.tolist() == [at(8, 35, day=day) + k * MIN for k in range(278 - h)]


def test_lab36_replay_sorts_by_ts_recv_stably() -> None:
    import lab36

    arr = fh_tape()
    shuffled = arr[np.argsort(arr["ts_event"], kind="stable")]
    h1 = lab36.replay_mbp1(arr, hb36.IID, hb36.TICK)
    h2 = lab36.replay_mbp1(shuffled, hb36.IID, hb36.TICK)
    assert np.array_equal(h1.t, h2.t) and np.array_equal(h1.bid, h2.bid) and np.array_equal(h1.ask, h2.ask)
    assert h2.stats["ts_recv_decreases"] > 0 and np.all(np.diff(h2.t) >= 0)


def test_labB36_book_sorts_by_ts_recv_stably() -> None:
    import labB36_book as bb

    arr = fh_tape()
    shuffled = arr[np.argsort(arr["ts_event"], kind="stable")]
    u1, _ = bb.book_updates(arr, hb36.TICK)
    u2, c2 = bb.book_updates(shuffled, hb36.TICK)
    assert np.array_equal(u1.t, u2.t) and np.array_equal(u1.bid, u2.bid) and np.array_equal(u1.ask, u2.ask)
    assert c2["ts_recv_decreases_sorted"] > 0


def test_data36_in_order_and_truncate_use_ts_recv() -> None:
    import data36

    arr = fh_tape()
    shuffled = arr[np.argsort(arr["ts_event"], kind="stable")]
    fixed = data36._in_order(shuffled, "ts_recv", "ZL", hb36.D0)
    assert np.array_equal(fixed["ts_recv"], np.sort(arr["ts_recv"]))
    neg = np.flatnonzero(fixed["ts_recv"] < fixed["ts_event"])
    assert len(neg) >= 2  # E2 and E3 keep their ts_recv places
    cut = at(8, 35, 1.0)
    tr = data36.truncate(fixed, cut)
    assert int(tr["ts_recv"].max()) <= cut and len(tr) == int((arr["ts_recv"] <= cut).sum())
    assert bool(np.any(tr["ts_event"] > cut))  # E2 (ts_recv < ts_event, ts_event after the cut) kept
    assert not bool(np.any(tr["ts_recv"] == cut + 1))  # E1 (ts_event before the cut, ts_recv after) not kept


@pytest.mark.parametrize("impl", IMPLS)
def test_negative_latency_records_are_not_dropped(impl: str) -> None:
    """P1.2 drop rule 2 reads ts_event only for ts_event before 2020-11-30T22Z or ts_recv - ts_event > 86,400 s; a
    record with ts_recv < ts_event is kept by both drop functions; one 86,400 s + 1 ns late is dropped."""
    import data36
    import labB36_book as bb

    t = Tape()
    t.rec(at(8, 0), 1000, 1001, te=at(8, 0) + 5 * NS)  # ts_recv < ts_event
    t.rec(at(8, 1), 1000, 1002, te=at(8, 1) - 86_400 * NS)  # exactly 86,400 s: kept
    t.rec(at(8, 2), 1000, 1003, te=at(8, 2) - 86_400 * NS - 1)  # above 86,400 s: dropped
    arr = t.build()
    kept = data36.drop_records(arr, hb36.D0, front=hb36.IID)[0] if impl == "A" else bb.drop_records(arr, hb36.IID)[0]
    assert kept["ts_recv"].tolist() == [at(8, 0), at(8, 1)]


def test_lt4_tapes_agree_between_implementations() -> None:
    """[quote removed: 19 words]"""
    cases = [(fh_tape(), "F15", None), (fh_tape(), "F30", None), (tb_tape("up"), "T15", SIGMA),
             (tb_tape("late"), "T15", SIGMA), (tb_tape("exact"), "T15", SIGMA), (tb_tape("up"), "T30", SIGMA)]
    for arr, lab, sig in cases:
        a, b = RUNNERS["A"](arr, lab, sigma=sig), RUNNERS["B"](arr, lab, sigma=sig)
        assert list(a.columns) == list(b.columns)
        for c in a.columns:
            va, vb = a[c].to_numpy(), b[c].to_numpy()
            if va.dtype.kind == "f":
                assert np.array_equal(va, vb, equal_nan=True), (lab, c)
            else:
                assert np.array_equal(va.astype(np.int64), vb.astype(np.int64)), (lab, c)
