"""Hand cases for the lead's fix-round rulings applied in implementation B (FixCoderB2, Stage E.36, lead
session 5): R-S5-A3 (a trade set's results, and the refills that depend on it, enter a window once the set's
closing record has arrived), R-S5-A1 (a bad batch anywhere from the state before the set's first T to its
test point), R-S5-A2 (a not-computable set opens a span for refill tests of both sides at any price; pin),
R-S5-A4 (C.3, C.4 and F10.7 invalid at a closed wall minute), R-S5-B1 (F10.7 at the tie; pin) and R-S5-B2
(QI1s invalid unless M_ZL is defined at every state that enters either minimum). Every expected value is
computed by hand in the comments; each test of a changed rule fails on code bce18c22a887 (the old value is
stated next to the new one); the pins (A2, B1) pass on both."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookB36 as bk  # noqa: E402
import dayB36 as day  # noqa: E402
import featB36 as feat  # noqa: E402
from synthB36 import ct, day_inputs, rec  # noqa: E402

S, MS = 1_000_000_000, 1_000_000
ALL_OPEN = lambda ts: np.ones(len(ts), bool)  # noqa: E731
D = date(2021, 8, 4)  # a Wednesday; day session [08:30, 13:20) CT
D_EARLY = date(2021, 11, 26)  # day after Thanksgiving: day session [08:30, 12:05) CT
M_1000, M_1001, M_1030, M_1031, M_1313 = 85, 86, 115, 116, 278  # mark index m: 08:35 + m min


def _cut(r: np.ndarray, t: int) -> np.ndarray:
    return r[r["ts_recv"].astype(np.int64) <= t]


def _sw15(raw: dict, sbar: float = 2.0) -> tuple[np.ndarray, np.ndarray]:
    t = feat.Table(feat.N_ROWS)
    feat.family_f10(t, raw, {"sbar15": sbar, "rbar15": sbar})
    return t.val["F10_10"], t.ok["F10_10"]


def _rf15(raw: dict, rbar: float = 2.0) -> tuple[np.ndarray, np.ndarray]:
    t = feat.Table(feat.N_ROWS)
    feat.family_f10(t, raw, {"sbar15": rbar, "rbar15": rbar})
    return t.val["F10_11"], t.ok["F10_11"]


# ------------------------------------------------------------------ R-S5-A3 ----
def _two_batch_set_rows() -> list[dict]:
    """[quote removed: 16 words]"""
    return [
        dict(ts=ct(D, "09:59:00"), te=1, bid=100, ask=101, bq=5, aq=3),
        # batch 1: buys 3 at 101, its end shows ask 102 (> 101)
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5,
             aq=3, last=False),
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5,
             aq=4),
        # ---- mark 10:00:00 ----
        # batch 2, same ts_event: buys 1 at 102; the set's last T; its end (the test point) shows ask 102
        dict(ts=ct(D, "10:00:00", 200 * MS), te=2, act="T", side="B", px=102, sz=1, bid=100, ask=102, bq=5,
             aq=4, last=False),
        dict(ts=ct(D, "10:00:00", 200 * MS), te=2, act="C", side="A", px=102, sz=1, bid=100, ask=102, bq=5,
             aq=3),
        # the closing record (ts_event 3): an add below the bid touch, not a refill test that matters
        dict(ts=ct(D, "10:00:00", 300 * MS), te=3, act="A", side="B", px=99, sz=1, bid=100, ask=102, bq=5,
             aq=3),
    ]


def test_a3_truncation_two_batch_set_across_a_mark_gives_the_same_sw15() -> None:
    r = rec(_two_batch_set_rows())
    t = ct(D, "10:00:00")
    full = day.compute_day(day_inputs(D, r))
    cut = day.compute_day(day_inputs(D, _cut(r, t)))
    v_full, ok_full = _sw15(full)
    v_cut, ok_cut = _sw15(cut)
    # Full stream: one set (records 1-4), test point = record 4 (10:00:00.200, ask 102 > 101: buy sweep),
    # closing record = record 5 (10:00:00.300) -> c_S = 10:00:00.300: not in (09:45, 10:00]; SW15(10:00) =
    # 0/2 = 0, valid; at 10:01 the window holds it: (1 - 0)/2 = 0.5.
    # Truncated stream (ts_recv <= 10:00:00): records 0-2; the set's run reaches the end of the stream, so it
    # has no closing record (R-S5-A3 (v)): not counted -> SW15(10:00) = 0, valid. Same as the full stream.
    # Old code (bce18c22a887): the truncated stream's set ends at record 2 (09:59:59.900, ask 102 > 101) and
    # is counted at 10:00 -> SW15 0.5 against the full stream's 0 (G1 broken).
    assert ok_full[M_1000] and ok_cut[M_1000]
    assert v_full[M_1000] == 0.0 and v_cut[M_1000] == 0.0
    assert int(full["swb15"][M_1000]) == int(cut["swb15"][M_1000]) == 0
    assert int(full["swb15"][M_1001]) == 1 and v_full[M_1001] == 0.5
    assert cut["f10_counts"]["sw_sets_no_closing"] == 1 and full["f10_counts"]["sw_sets_no_closing"] == 0


def test_a3_truncation_refill_inside_an_open_set_gives_the_same_rf15() -> None:
    rows = [
        dict(ts=ct(D, "09:59:00"), te=1, bid=100, ask=101, bq=5, aq=3),
        # set at ts_event 2, batch 1: buys 3 at 101; its end shows ask 102 (a sweep only if the set ended here)
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5,
             aq=3, last=False),
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5,
             aq=4),
        # an add at 101 on the ask, same ts_event (inside the set's run), 50 ms later: 101 is the touch again
        dict(ts=ct(D, "09:59:59", 950 * MS), te=2, act="A", side="A", px=101, sz=2, bid=100, ask=101, bq=5,
             aq=2),
        # ---- mark 10:00:00 ----
        # batch 3 of the set: sells 5 at 100; the set's last T; its end (the test point) shows bid 100
        dict(ts=ct(D, "10:00:00", 200 * MS), te=2, act="T", side="A", px=100, sz=5, bid=100, ask=101, bq=5,
             aq=2, last=False),
        dict(ts=ct(D, "10:00:00", 200 * MS), te=2, act="C", side="B", px=100, sz=5, bid=100, ask=101, bq=1,
             aq=2),
        dict(ts=ct(D, "10:00:00", 300 * MS), te=3, act="A", side="B", px=98, sz=1, bid=100, ask=101, bq=1,
             aq=2),  # closing record
    ]
    r = rec(rows)
    t = ct(D, "10:00:00")
    full = day.compute_day(day_inputs(D, r))
    cut = day.compute_day(day_inputs(D, _cut(r, t)))
    v_full, ok_full = _rf15(full)
    v_cut, ok_cut = _rf15(cut)
    # Full stream: one set (records 1-5), test point record 5 (10:00:00.200): ask 101 = 101 and bid 100 = 100
    # -> no sweep; the add (record 3) precedes the test point, so no set's refill window holds it -> no refill.
    # Truncated stream (<= 10:00:00): the set's run (records 1-3) reaches the end of the stream: its test
    # point is record 2 (ask 102 > 101) but it has no closing record -> not counted; the add (record 3) lies
    # 50 ms after that test point, so its refill test depends on the open set and is never counted
    # (READING FixCoderB2-1). RF15(10:00) = 0 on both, valid.
    # Old code: the truncated set is a buy sweep of 101 at record 2 and the add is a refill counted at
    # 09:59:59.950 -> rfa15 = 1, RF15 = (0 - 1)/2 = -0.5 against the full stream's 0.
    assert ok_full[M_1000] and ok_cut[M_1000]
    assert v_full[M_1000] == 0.0 and v_cut[M_1000] == 0.0
    assert int(cut["rfa15"][M_1000]) == 0 and int(full["rfa15"][M_1000]) == 0


def test_a3_set_counted_at_the_later_of_its_test_point_and_its_closing_record() -> None:
    r = rec([
        dict(ts=ct(D, "09:59:00"), te=1, bid=100, ask=101, bq=5, aq=3),
        dict(ts=ct(D, "09:59:59", 950 * MS), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5,
             aq=3, last=False),
        dict(ts=ct(D, "09:59:59", 950 * MS), te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5,
             aq=4),  # test point of set 1: buy sweep of 101
        dict(ts=ct(D, "10:00:00", 50 * MS), te=3, act="A", side="B", px=99, sz=1, bid=100, ask=102, bq=5,
             aq=4),  # closing record of set 1
        # set 2 (ts_event 4): sells 5 at 100; the closing record (ts_event 5) comes before the test point
        dict(ts=ct(D, "10:29:59"), te=4, act="T", side="A", px=100, sz=5, bid=100, ask=102, bq=5, aq=4,
             last=False),
        dict(ts=ct(D, "10:29:59"), te=5, act="C", side="B", px=100, sz=3, bid=99, ask=102, bq=2, aq=4,
             last=False),
        dict(ts=ct(D, "10:30:00", 500 * MS), te=5, act="C", side="B", px=99, sz=1, bid=99, ask=102, bq=1,
             aq=4),  # test point of set 2 (first F_LAST at or after its T): bid 99 < 100 -> sell sweep
        dict(ts=ct(D, "10:40:00"), te=6, act="A", side="B", px=97, sz=1, bid=99, ask=102, bq=1, aq=4),
    ])
    raw = day.compute_day(day_inputs(D, r))
    # set 1: c_S = max(09:59:59.950, 10:00:00.050) = 10:00:00.050 -> not in (09:45, 10:00], in (09:46, 10:01]
    # (old code: counted at 09:59:59.950 -> swb15(10:00) = 1)
    assert int(raw["swb15"][M_1000]) == 0 and int(raw["swb15"][M_1001]) == 1
    # set 2: c_S = max(10:30:00.500, 10:29:59) = the test point's time (as on the old code): 10:31, not 10:30
    assert int(raw["sws15"][M_1030]) == 0 and int(raw["sws15"][M_1031]) == 1
    cnt = raw["f10_counts"]
    # set 1 moves from the mark 10:00 to 10:01; set 2 stays at 10:31
    assert cnt["sw_sets_tested"] == 2 and cnt["sw_sets_late_mark"] == 1 and cnt["sw_sets_no_closing"] == 0


def test_a3_set_with_no_closing_record_in_its_interval_is_not_counted_and_invalidates_no_window() -> None:
    # (a) a computable buy sweep at 13:12:30 whose next record lies in closed time (13:20:00, the session end)
    r = rec([
        dict(ts=ct(D, "13:10:00"), te=1, bid=100, ask=101, bq=5, aq=3),
        dict(ts=ct(D, "13:12:30"), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5, aq=3,
             last=False),
        dict(ts=ct(D, "13:12:30"), te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),
        dict(ts=ct(D, "13:20:00"), te=3, act="A", side="B", px=99, sz=1, bid=100, ask=102, bq=5, aq=4),
    ])
    raw = day.compute_day(day_inputs(D, r))
    # not counted (old code: counted at 13:12:30 -> swb15(13:13) = 1)
    assert int(raw["swb15"][M_1313]) == 0 and raw["sw_ok"][M_1313]
    assert raw["f10_counts"]["sw_sets_no_closing"] == 1 and raw["f10_counts"]["sw_sets_tested"] == 0
    # (b) a not-computable set (bad state before it) whose run reaches the end of the date's stream
    r = rec([
        dict(ts=ct(D, "13:10:00"), te=1, bid=100, ask=101, bq=5, aq=3, bad=True),
        dict(ts=ct(D, "13:12:40"), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),
    ])
    raw = day.compute_day(day_inputs(D, r))
    # invalidates no window (old code: sw_nc15(13:13) = 1, SW15 and RF15 invalid)
    assert int(raw["sw_nc15"][M_1313]) == 0 and raw["sw_ok"][M_1313] and raw["rf_ok"][M_1313]
    assert raw["f10_counts"]["sw_sets_no_closing"] == 1


def test_a3_refill_counted_once_every_set_within_100ms_before_it_is_complete() -> None:
    r = rec([
        dict(ts=ct(D, "09:59:00"), te=1, bid=100, ask=101, bq=5, aq=3),
        # set 1 (ts_event 2): buy sweep of 101, test point 09:59:59.900
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5,
             aq=3, last=False),
        dict(ts=ct(D, "09:59:59", 900 * MS), te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5,
             aq=4),
        # refill of 101 on the ask, 50 ms later, inside set 1's run (same ts_event); its own batch end is itself
        dict(ts=ct(D, "09:59:59", 950 * MS), te=2, act="A", side="A", px=101, sz=2, bid=100, ask=101, bq=5,
             aq=2),
        dict(ts=ct(D, "10:00:00", 100 * MS), te=3, act="A", side="B", px=99, sz=1, bid=100, ask=101, bq=5,
             aq=2),  # closing record of set 1
        # set 2 (ts_event 4): buy sweep of 101, test point 10:29:59.800
        dict(ts=ct(D, "10:29:59", 800 * MS), te=4, act="T", side="B", px=101, sz=2, bid=100, ask=101, bq=5,
             aq=2, last=False),
        dict(ts=ct(D, "10:29:59", 800 * MS), te=4, act="C", side="A", px=101, sz=2, bid=100, ask=102, bq=5,
             aq=4),
        # set 3 (ts_event 5): sells 1 at 100, bid stays 100 -> no sweep; closes set 2 (c = 10:29:59.850)
        dict(ts=ct(D, "10:29:59", 850 * MS), te=5, act="T", side="A", px=100, sz=1, bid=100, ask=102, bq=4,
             aq=4),
        # refill of set 2's 101 on the ask, 80 ms after set 2's test point, inside set 3's run
        dict(ts=ct(D, "10:29:59", 880 * MS), te=5, act="A", side="A", px=101, sz=1, bid=100, ask=101, bq=4,
             aq=1),
        dict(ts=ct(D, "10:30:00", 200 * MS), te=6, act="A", side="B", px=98, sz=1, bid=100, ask=101, bq=4,
             aq=1),  # closing record of set 3 (c = 10:30:00.200)
    ])
    raw = day.compute_day(day_inputs(D, r))
    # refill 1: max(own batch end 09:59:59.950, c_S1 = 10:00:00.100) = 10:00:00.100 -> mark 10:01
    # (old code: 09:59:59.950 -> rfa15(10:00) = 1); set 1 itself also moves to 10:01 (old: swb15(10:00) = 1)
    assert int(raw["rfa15"][M_1000]) == 0 and int(raw["rfa15"][M_1001]) == 1
    assert int(raw["swb15"][M_1000]) == 0 and int(raw["swb15"][M_1001]) == 1
    # refill 2: sets whose test points lie in the 100 ms before it: set 2 (c 10:29:59.850) and set 3 (test
    # point 10:29:59.850, c 10:30:00.200) -> max(10:29:59.880, 10:29:59.850, 10:30:00.200) = 10:30:00.200:
    # not in (10:15, 10:30], in (10:16, 10:31] (old code: 10:29:59.880 -> rfa15(10:30) = 1)
    assert int(raw["rfa15"][M_1030]) == 0 and int(raw["rfa15"][M_1031]) == 1
    assert int(raw["swb15"][M_1030]) == 1  # set 2 at 10:29:59.850 (old: 10:29:59.800), same mark
    assert raw["f10_counts"]["rf_refills_late_mark"] == 2


def test_a3_not_computable_refill_test_counted_at_the_sets_closing_record() -> None:
    st = bk.build_stream(rec([
        dict(ts=1 * S, te=1, bid=100, ask=101, bq=5, aq=3, bad=True),
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),  # nc set
        # same ts_event: good states, makes 101 the ask touch again, no computable sweep -> not computable
        dict(ts=2 * S + 50 * MS, te=2, act="A", side="A", px=101, sz=2, bid=100, ask=101, bq=5, aq=2),
        dict(ts=2 * S + 300 * MS, te=3, act="A", side="B", px=99, sz=1, bid=100, ask=101, bq=5, aq=2),
    ]))
    sw = bk.sweeps(st)
    t, _, cnt, nc_t = bk.refills(st, sw, with_nc=True)
    # c_S = max(2 s, 2.300 s) (closing record 3); the test's count time = max(2.050 s, 2.300 s) = 2.300 s
    # (old code: its own batch end, 2.050 s)
    assert len(t) == 0 and nc_t.tolist() == [2 * S + 300 * MS] and cnt["refill_tests_not_computable"] == 1


# ------------------------------------------------------------------ R-S5-A1 ----
def _three_batch_set(bad_middle: bool) -> list[dict]:
    return [
        dict(ts=1 * S, te=1, bid=100, ask=101, bq=5, aq=3),
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=1, bid=100, ask=101, bq=5, aq=2),
        dict(ts=2 * S + 10 * MS, te=2, act="T", side="B", px=101, sz=1, bid=100, ask=101, bq=5, aq=1,
             bad=bad_middle),
        dict(ts=2 * S + 20 * MS, te=2, act="T", side="B", px=101, sz=1, bid=100, ask=102, bq=5, aq=4),
        dict(ts=3 * S, te=3, act="A", side="B", px=99, sz=1, bid=100, ask=102, bq=5, aq=4),
    ]


def test_a1_bad_batch_between_the_before_state_and_the_test_point_makes_the_set_not_computable() -> None:
    # one set over three batches (records 1, 2, 3; test point record 3: ask 102 > 101); the batch of the
    # record before the first T (record 0) and the test point's batch are good, the middle batch is bad
    sw = bk.sweeps(bk.build_stream(rec(_three_batch_set(bad_middle=True))))
    # new: not computable (old code: only the two end batches were checked -> nc False, buy True)
    assert sw.nc.tolist() == [True] and sw.buy.tolist() == [False] and sw.counts["sets_not_computable"] == 1
    sw = bk.sweeps(bk.build_stream(rec(_three_batch_set(bad_middle=False))))
    assert sw.nc.tolist() == [False] and sw.buy.tolist() == [True]


# ------------------------------------------------------------------ R-S5-A2 (pin) ----
def test_a2_a_not_computable_set_opens_a_span_for_refill_tests_of_both_sides_at_any_price() -> None:
    rows = [
        dict(ts=1 * S, te=1, bid=None, ask=101, aq=3),                       # bid side empty before the set
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=3, bid=None, ask=102, aq=4),  # nc set (either side)
        # ask-side test at 101: good states, makes 101 the touch, no computable sweep -> not computable
        dict(ts=2 * S + 30 * MS, te=3, act="A", side="A", px=101, sz=2, bid=None, ask=101, aq=2),
        # bid-side test at another price (98): makes 98 the touch (bid undefined before) -> not computable
        dict(ts=2 * S + 60 * MS, te=4, act="A", side="B", px=98, sz=1, bid=98, ask=101, bq=1, aq=2),
        # 200 ms after the test point: outside the span
        dict(ts=2 * S + 200 * MS, te=5, act="A", side="B", px=97, sz=1, bid=98, ask=101, bq=1, aq=2),
    ]
    st = bk.build_stream(rec(rows))
    sw = bk.sweeps(st)
    t, _, cnt, nc_t = bk.refills(st, sw, with_nc=True)
    # the set's closing record is record 2 (c = 2.030 s); count times max(own batch end, 2.030 s)
    assert sw.nc.tolist() == [True]
    assert len(t) == 0 and nc_t.tolist() == [2 * S + 30 * MS, 2 * S + 60 * MS]
    assert cnt["refill_tests_not_computable"] == 2
    # a set not evaluated because the record before its first T lies in another interval is not a
    # not-computable set (R-S3-E89): no span
    sw = bk.sweeps(st, rec_interval=np.array([-1, 0, 0, 0, 0]))
    t, _, cnt, nc_t = bk.refills(st, sw, with_nc=True)
    assert len(sw.nc) == 0 and len(nc_t) == 0 and len(t) == 0


# ------------------------------------------------------------------ R-S5-A4 ----
def test_a4_c3_c4_and_f10_7_invalid_at_a_closed_wall_minute() -> None:
    # 2021-11-26 closes at 12:05; the book's last update is at 11:59 (bid 100 x 4, ask 101 x 2), none after
    r = rec([dict(ts=ct(D_EARLY, "11:59:00"), te=1, bid=100, ask=101, bq=4, aq=2)])
    raw = day.compute_day(day_inputs(D_EARLY, r))
    t = feat.Table(feat.N_ROWS)
    feat.family_c(t, D_EARLY, raw, {}, None)
    feat.family_f10(t, raw, {})
    m_1204, m_1205, m_1206, m_1210, m_1257 = 209, 210, 211, 215, 262
    # open minutes 12:04 and the close instant 12:05 (READING FixCoderB2-2): C.3 = 1 tick, C.4 = log(7),
    # F10.7: no change in the second -> qb~ 4, qa~ 2 -> 1/3
    for m in (m_1204, m_1205):
        assert t.ok["C_3"][m] and t.val["C_3"][m] == 1.0
        assert t.ok["C_4"][m] and abs(t.val["C_4"][m] - np.log(7.0)) < 1e-15
        assert t.ok["F10_7"][m] and abs(t.val["F10_7"][m] - 1 / 3) < 1e-15
    # closed wall minutes 12:06 .. 12:57: invalid whatever the as-of state (old code: the 11:59 state, valid,
    # with the same values as at 12:04)
    for m in (m_1206, m_1210, m_1257):
        assert not t.ok["C_3"][m] and not t.ok["C_4"][m] and not t.ok["F10_7"][m]
        assert not raw["qi1s_ok"][m]
    assert int((~raw["m_open"][:feat.N_ROWS]).sum()) == 52  # 12:06 .. 12:57


# ------------------------------------------------------------------ R-S5-B1 (pin) ----
def test_b1_ask_change_exactly_at_q_minus_1s_starts_the_ask_set_at_its_own_state() -> None:
    q = 100 * S
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=4, aq=5),
        dict(ts=q - 1 * S, bid=100, ask=102, bq=4, aq=1),   # old ask price at ts_recv = q - 1 s, size 1
        dict(ts=q - 1 * S, bid=100, ask=101, bq=4, aq=6),   # ask falls at exactly q - 1 s (not "recent")
        dict(ts=q - 500 * MS, bid=100, ask=101, bq=4, aq=3),
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN, front=1)
    # ask: t_c = max(q - 1 s, q - 1 s) is the change's time -> the set starts at the fall's own state:
    # qa~ = min(6, 3) = 3 (with the old-price state: min(1, 6, 3) = 1). bid: no change since q - 3 s ->
    # min over every state from the first at q - 1 s = 4. (4 - 3)/7.
    assert ok[0] and abs(v[0] - 1 / 7) < 1e-15


# ------------------------------------------------------------------ R-S5-B2 ----
def test_b2_qi1s_invalid_when_a_state_of_either_minimum_has_no_mid() -> None:
    q = 100 * S
    # (1) the bid's set (t_c = q - 1 s) holds a locked state; the instant is valid
    s1 = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 2 * S, bid=100, ask=100, bq=4, aq=2),        # locked (as of q - 1 s)
        dict(ts=q - 500 * MS, bid=100, ask=101, bq=4, aq=6),     # ask rises: qa~ = 6
    ]))
    # (2) the ask's set (t_c = q - 1 s) holds a crossed state made by the bid's rise; the bid then falls
    s2 = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 800 * MS, bid=103, ask=102, bq=2, aq=7),     # crossed
        dict(ts=q - 400 * MS, bid=101, ask=102, bq=2, aq=5),     # bid falls: qb~ = min from here = 2
    ]))
    # (3) the zero side (bid rose in the second: qb~ = 0) holds a locked state (READING FixCoderB2-3)
    s3 = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 600 * MS, bid=102, ask=102, bq=1, aq=3),     # locked by the bid's rise
        dict(ts=q - 300 * MS, bid=102, ask=103, bq=1, aq=4),     # ask rises: qa~ = 4
    ]))
    # (4) control: every state of both sets has a mid
    s4 = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 500 * MS, bid=100, ask=101, bq=4, aq=6),     # ask falls in the second: qa~ = 0
    ]))
    # (5) control: the bid returns from undefined (an increase: qb~ = 0) in the same state as an ask rise,
    # so both sets start at that state and the one-sided state before it is in neither
    s5 = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 800 * MS, bid=None, ask=102, aq=3),          # bid side empty (no mid)
        dict(ts=q - 500 * MS, bid=99, ask=103, bq=4, aq=6),      # bid back (0), ask rises: qa~ = 6
    ]))
    res = [bk.qi1s(bk.AsOfStates.every_update(s), np.array([q]), ALL_OPEN, front=1)
           for s in (s1, s2, s3, s4, s5)]
    # (1) old: min(4, 4) = 4 and 6 -> (4 - 6)/10 = -0.2, valid; (2) old: qb~ 2, qa~ min(3, 7, 5) = 3 ->
    # -0.2, valid; (3) old: (0 - 4)/4 = -1, valid. New: all three invalid.
    assert [bool(ok[0]) for _, ok in res[:3]] == [False, False, False]
    # (4) bid: min(5, 4) = 4 over as-of(q - 1 s) and q - 0.5 s; ask 0 -> (4 - 0)/4 = 1, valid on both codes
    assert res[3][1][0] and res[3][0][0] == 1.0
    # (5) (0 - 6)/6 = -1, valid on both codes
    assert res[4][1][0] and res[4][0][0] == -1.0
