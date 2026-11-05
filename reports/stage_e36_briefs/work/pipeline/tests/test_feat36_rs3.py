"""Tests of feat36 for the lead rulings R-S3-E11, R-S3-E16, R-S3-E17 and R-S3-E88 (E.36 lead
session 3; FixCoderA). Hand-built synthetic cases; each expected value is worked out in the
comments. Every test here fails on the code before these rulings (code_sha12 5be8b08cb94a,
backup work/FixCoderA_scratch/feat36_5be8b08cb94a.py); the docstring of each says what the old
code gave. Synthetic data only (RULES36 rule 4).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import test_feat36 as tf  # noqa: E402  (the shared helpers; its tests are not re-collected)
from test_feat36 import (  # noqa: E402
    ACT_A,
    ACT_C,
    ACT_M,
    ACT_T,
    DAY,
    FRONT,
    MS,
    PREV,
    PZ,
    SA,
    SB,
    ZM0,
    ZM_ID,
    ZS0,
    ZS_ID,
    R,
    T,
    W,
    bars,
    cnt_win,
    fv,
    recs,
    refs,
    stream_feats,
)

F = tf.F
P = tf.P  # ZL bid 60.00 c/lb


def _stream(rows: list[dict], ax: F.Axis | None = None):
    ax = ax or F.axis(DAY)
    p1, stats = F.stream_day(recs(rows), tf.no_bars(), ax)
    vals, oks = F.features_day(p1, tf.info(), refs())
    return vals, oks, p1, stats, ax


# ------------------------------------------------------------------ R-S3-E11 ----
def test_set_test_points_one_per_set_at_the_f_last_at_or_after_its_last_t():
    # records:        0 A(L)  1 T  2 C(L)  3 T  4 A(L)  5 C(L)  6 T(L)  7 T  (no F_LAST after 7)
    ev = np.array([1, 2, 2, 2, 2, 3, 4, 5])
    act = np.array([ACT_A, ACT_T, ACT_C, ACT_T, ACT_A, ACT_C, ACT_T, ACT_T])
    fl = np.array([1, 0, 1, 0, 1, 1, 1, 0]) * F.F_LAST
    pts = F.set_test_points(ev, act, fl)
    # set {1, 3} (ts_event 2) spans two batches: its last T is 3, the F_LAST at or after it is 4;
    # the first record of another ts_event after it is 5. Set {6}: tested at 6, closed by 7.
    # Set {7}: no F_LAST at or after it (-1), no closing record (len = 8).
    assert pts == {1: (4, 5), 6: (6, 7), 7: (-1, 8)}
    assert F.set_test_points(ev, np.full(8, ACT_A), fl) == {}


def test_two_batch_set_tested_once_at_its_completing_batch_end_r_s3_e11():
    """Old code (FeatureCoder-6 (i)): tested at each batch end, so batch 1's raised ask counted a
    buy sweep (SW15 = 0.25) and opened a refill window that record 5 filled (RF15 = -0.5)."""
    e1 = W(9, 1)
    rows = [R(W(9, 0, 10), P, 5, P + T, 2),  # 0: the pre-record (good update)
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),  # 1
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # 2: batch 1 ends, ask_1 rose
            R(e1 + 2 * MS, P, 5, P + 2 * T, 3, act=ACT_T, side=SB, px=P + 2 * T, sz=1,
              last=False, ev=e1),  # 3: a T of the same ts_event in the next batch
            R(e1 + 3 * MS, P, 5, P + T, 4, act=ACT_A, side=SA, px=P + T, sz=4, ev=e1),  # 4: end
            R(W(9, 1, 30), P, 5, P + T, 4, act=ACT_M)]  # 5: another ts_event closes the set
    vals, oks, p1, stats, ax = _stream(rows)
    # the single test is at record 4: ask_1 = P + T, not above the pre-trade ask P + T, and the
    # bid is unchanged -> no sweep, no refill window; record 4 is no refill
    assert cnt_win(p1, ax, "swb", W(9, 5), 15) == 0 and cnt_win(p1, ax, "rfa", W(9, 5), 15) == 0
    assert fv(vals, oks, 30, "F10_10") == 0.0  # (0 - 0)/sbar_15 4
    assert fv(vals, oks, 30, "F10_11") == 0.0  # (0 - 0)/rbar_15 2
    assert stats["sweeps_buy"] == 0 and stats["refill_windows"] == 0 and stats["refills"] == 0
    assert stats["sets"] == 1 and stats["sets_multi_batch"] == 1 and stats["sets_tested"] == 1
    assert stats["sets_multi_straddle_mark"] == 0  # 09:01:00.001 .. .002: no mark between


def test_two_batch_set_counted_at_the_final_batch_end_and_its_window_opens_there_r_s3_e11():
    """Old code: the sweep counted at batch 1's end 09:00:59.951 (in SW15 at 09:01) and its refill
    window closed at 09:01:00.051, before the A record at .120 (no refill at 09:02)."""
    e1 = W(9, 0, 59, 950 * MS)
    rows = [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # batch 1 ends 09:00:59.951
            R(W(9, 1, 0, 40 * MS), P, 5, P + 2 * T, 3, act=ACT_T, side=SB, px=P + 2 * T, sz=3,
              last=False, ev=e1),
            R(W(9, 1, 0, 41 * MS), P, 5, P + 3 * T, 1, act=ACT_C, ev=e1),  # batch 2 ends .041
            # 79 ms after batch 2's end, 169 ms after batch 1's: ask P + T is the touch again
            R(W(9, 1, 0, 120 * MS), P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1)]
    vals, oks, p1, stats, ax = _stream(rows)
    # one test, at 09:01:00.041: ask_1 P + 3T > P + T -> one buy sweep; refill window on the
    # ask at P + T to 09:01:00.141 holds the A record -> one ask refill at 09:01:00.120
    assert stats["sweeps_buy"] == 1 and stats["sweeps_sell"] == 0 and stats["refills"] == 1
    assert cnt_win(p1, ax, "swb", W(9, 1), 15) == 0  # not yet counted at the mark 09:01
    assert cnt_win(p1, ax, "swb", W(9, 2), 15) == 1
    assert fv(vals, oks, 26, "F10_10") == 0.0  # 09:01: (0 - 0)/4
    assert fv(vals, oks, 27, "F10_10") == pytest.approx(0.25)  # 09:02: (1 - 0)/4
    assert fv(vals, oks, 27, "F10_11") == pytest.approx(-0.5)  # (bid 0 - ask 1)/rbar_15 2
    # the closing record (the A record, another ts_event) arrives 79 ms after the test point;
    # no minute mark lies in [09:01:00.041, 09:01:00.120) (reports only, READING FixCoderA-3)
    assert stats["sets_known_late"] == 1 and stats["sets_known_late_mark"] == 0
    # batch 1 ended 09:00:59.951 and the set's next T came at 09:01:00.040: the mark 09:01 lies
    # between, where a stream truncated at 09:01 tests the set at batch 1 (READING FixCoderA-3)
    assert stats["sets_multi_straddle_mark"] == 1


def test_known_late_mark_stat_counts_a_minute_mark_before_the_closing_record():
    e1 = W(9, 1, 59, 990 * MS)
    rows = [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # test point 09:01:59.991
            R(W(9, 2, 0, 5 * MS), P, 5, P + 2 * T, 3, act=ACT_M)]  # closes the set after 09:02
    _, _, p1, stats, ax = _stream(rows)
    assert stats["sets_known_late"] == 1 and stats["sets_known_late_mark"] == 1
    # READING R-S5-A3 (FixCoderA2; R-S3-E11 counted it at the batch end, in the 09:02 window):
    # counted at c_S = the closing record's ts_recv 09:02:00.005, so first in the 09:03 window
    assert cnt_win(p1, ax, "swb", W(9, 2), 15) == 0
    assert cnt_win(p1, ax, "swb", W(9, 3), 15) == 1


# ------------------------------------------------------------------ R-S3-E88 ----
def _sweep_then(extra: list[dict]) -> list[dict]:
    """A computable buy sweep at 09:01:00.001 (ask P + T emptied; refill window on the ask at
    P + T to 09:01:00.101), then ``extra``."""
    e1 = W(9, 1)
    return [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1)] + extra


def test_refill_after_a_bad_predecessor_state_is_not_computable_r_s3_e88_i():
    """[quote removed: 16 words]"""
    rows = _sweep_then([
        R(W(9, 1, 0, 20 * MS), P, 5, P + 2 * T, 3, act=ACT_M, bad=True),  # a bad update
        # 49 ms after the sweep: its predecessor state is that bad update -> case (i)
        R(W(9, 1, 0, 50 * MS), P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1)])
    vals, oks, p1, stats, ax = _stream(rows)
    assert stats["refills"] == 0 and stats["rf_bad"] == 1 and stats["rf_bad_state"] == 1
    assert fv(vals, oks, 30, "F10_11") is None  # 09:05: its window holds a not-computable test
    assert fv(vals, oks, 30, "F10_10") == pytest.approx(0.25)  # the sweep itself is computable
    assert fv(vals, oks, 41, "F10_11") is None  # 09:16: (09:01, 09:16] still holds 09:01:00.050
    assert fv(vals, oks, 42, "F10_11") == 0.0  # 09:17: window (09:02, 09:17] is clear


def test_a_record_in_a_bad_batch_inside_a_refill_window_is_not_computable_r_s3_e88_i():
    """Old code: the bad batch's state does not show P + T at the touch, so no candidate and
    RF15 = (0 - 0)/2 = 0.0 at 09:05."""
    rows = _sweep_then([
        R(W(9, 1, 0, 50 * MS), P, 5, P + 2 * T, 3, act=ACT_A, side=SA, px=P + T, sz=1, bad=True)])
    vals, oks, _, stats, _ = _stream(rows)
    assert stats["rf_bad"] == 1 and stats["refills"] == 0
    assert fv(vals, oks, 30, "F10_11") is None


def test_refill_after_a_not_computable_set_is_not_computable_r_s3_e88_ii():
    """Old code: no computable sweep, so no refill test; the not-computable set's sw_bad lies at
    08:59:59.951, outside RF15's window (09:00, 09:15] -> RF15 = 0.0 at 09:15."""
    e1 = W(8, 59, 59, 950 * MS)
    rows = [R(W(8, 59, 50), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1, bad=True),  # bad batch end: the
            # set's test is not computable
            # READING R-S5-A3 (FixCoderA2): the record of another ts_event that closes the set,
            # so its sw_bad is counted at c_S = 08:59:59.960, still before 09:00
            R(e1 + 10 * MS, P, 5, P + 2 * T, 3, act=ACT_M),
            R(W(9, 0, 0, 10 * MS), P, 5, P + 2 * T, 3, act=ACT_M),  # a good update
            # 79 ms after the set: good states, makes P + T the ask touch again, no computable
            # sweep matches -> case (ii), not computable, counted at 09:00:00.030
            R(W(9, 0, 0, 30 * MS), P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1),
            # 200 ms after the set: outside its 100 ms -> no test at all
            R(W(9, 0, 0, 152 * MS), P, 5, P, 1, act=ACT_A, side=SA, px=P, sz=1)]
    vals, oks, p1, stats, ax = _stream(rows)
    assert cnt_win(p1, ax, "sw_bad", W(9, 15), 15) == 0  # the set lies before the window
    assert fv(vals, oks, 40, "F10_11") is None  # 09:15: the window holds the refill test
    assert fv(vals, oks, 40, "F10_10") == 0.0  # SW15's own window is clear: (0 - 0)/4
    assert fv(vals, oks, 39, "F10_11") is None  # 09:14: the window holds the set itself
    assert fv(vals, oks, 41, "F10_11") == 0.0  # 09:16: clear of both
    assert stats["sw_bad"] == 1 and stats["rf_bad"] == 1 and stats["refills"] == 0
    assert stats["nc_set_windows"] == 1 and stats["rf_nc_set"] == 1


# ------------------------------------------------------------------ R-S3-E16 ----
def _bars_all_minutes(ax: F.Axis, zl_id=None, zs_id=None, extra_zm: list | None = None):
    st = (ax.marks - F.MIN_NS).tolist()
    zl_id = zl_id or (lambda s_: FRONT)
    zs_id = zs_id or (lambda s_: ZS_ID)
    return {"ZL": bars([(s_, PZ, 1, zl_id(s_)) for s_ in st]),
            "ZS": bars([(s_, ZS0, 1, zs_id(s_)) for s_ in st]),
            "ZM": bars([(s_, ZM0, 1, ZM_ID) for s_ in st] + (extra_zm or []))}


def test_l1_7_invalid_when_a_roots_bars_carry_two_ids_in_its_window_r_s3_e16():
    """Old code (FeatureCoder-11: bars of any id count): 1/3 at 11:14, 10:14 and 10:31..10:45."""
    ax = F.axis(DAY)
    rows = [R(W(19, 0, 30, day=PREV), PZ, 5, PZ + T, 5)]
    # ZS bars switch id at 11:00 (stamps >= 11:00 carry ZS_ID + 1); every other bar one id
    b = _bars_all_minutes(ax, zs_id=lambda s_: ZS_ID if s_ < W(11, 0) else ZS_ID + 1)
    v, o, _ = stream_feats(rows, bars_=b, ax=ax)
    # one bar of volume 1 per root and minute: V_X(15) = 15 each -> vrelL15 = 15/45 = 1/3
    assert fv(v, o, 158, "L1_7") is None  # 11:13: bars stamped 10:58..11:12, two ZS ids
    assert fv(v, o, 159, "L1_7") is None  # 11:14: 10:59..11:13, still two
    assert fv(v, o, 160, "L1_7") == pytest.approx(1 / 3)  # 11:15: 11:00..11:14, one id
    assert fv(v, o, 145, "L1_7") == pytest.approx(1 / 3)  # 11:00: 10:45..10:59, one id
    # ZL bars switch id at 10:00 (the rule covers every root the feature uses)
    b = _bars_all_minutes(ax, zl_id=lambda s_: FRONT if s_ < W(10, 0) else FRONT + 1)
    v, o, _ = stream_feats(rows, bars_=b, ax=ax)
    assert fv(v, o, 99, "L1_7") is None  # 10:14: ZL bars stamped 09:59 and 10:00..10:13
    assert fv(v, o, 100, "L1_7") == pytest.approx(1 / 3)  # 10:15: 10:00..10:14
    # a ZM minute with bars of two ids (stamped 10:30): every window holding that slot
    b = _bars_all_minutes(ax, extra_zm=[(W(10, 30), ZM0, 1, ZM_ID + 1)])
    v, o, _ = stream_feats(rows, bars_=b, ax=ax)
    assert all(fv(v, o, i, "L1_7") is None for i in range(116, 131))  # 10:31..10:45
    assert fv(v, o, 115, "L1_7") == pytest.approx(1 / 3)  # 10:30: bars 10:15..10:29
    assert fv(v, o, 131, "L1_7") == pytest.approx(1 / 3)  # 10:46: bars 10:31..10:45


# ------------------------------------------------------------------ R-S3-E17 ----
def _halt_rows() -> list[dict]:
    """The book bid P (5) / ask P + 2T (3) from 19:00:30 on D-1, renewed in the day session at
    08:30:00.5 (an open-time state for F10.7's one-second range, READING R-B3-F2)."""
    return [R(W(19, 0, 30, day=PREV), P, 5, P + 2 * T, 3),
            R(W(8, 30, 0, 500 * MS), P, 5, P + 2 * T, 3, act=ACT_M)]


def test_instants_after_an_early_halt_are_invalid_r_s3_e17():
    """Old code (FeatureCoder-12: read at t's axis mark): at 12:06 and later the halt mark's state
    was copied: C.3 = 2.0, C.4 = log 9, F10.7 = 0.25."""
    ax = F.build_axis(DAY, [(W(19, 0, day=PREV), W(7, 45)), (W(8, 30), W(12, 5))])
    vals, oks, _, _, _ = _stream(_halt_rows(), ax)
    # open minutes: spread 2 ticks -> C.3 = min(2, 5) = 2; C.4 = log(1 + 5 + 3) = log 9;
    # F10.7: no change of either touch in the last second, qb~ = 5, qa~ = 3 -> (5 - 3)/8 = 0.25
    for i in (200, 210):  # 11:55 and 12:05 (the halt mark itself is open time)
        assert fv(vals, oks, i, "C_3") == pytest.approx(2.0)
        assert fv(vals, oks, i, "C_4") == pytest.approx(math.log(9))
        assert fv(vals, oks, i, "F10_7") == pytest.approx(0.25)
    for i in (211, 240, 262):  # 12:06, 12:35, 12:57: closed wall minutes
        assert fv(vals, oks, i, "C_3") is None and fv(vals, oks, i, "C_4") is None
        assert fv(vals, oks, i, "F10_7") is None
        # windows still map to the halt mark (ruling R-B3-FD1): F10.8 over 12:00:01..12:05:00
        assert fv(vals, oks, i, "F10_8") == pytest.approx(0.25)
        assert fv(vals, oks, i, "C_1") == pytest.approx(i / 278)  # C.1 keeps the wall index


def test_instants_before_a_late_open_are_invalid_r_s3_e17():
    """Old code: 08:35..09:30 copied the 07:45 mark's state (C.3 = 2.0)."""
    ax = F.build_axis(DAY, [(W(19, 0, day=PREV), W(7, 45)), (W(9, 30), W(13, 20))])
    rows = [R(W(19, 0, 30, day=PREV), P, 5, P + 2 * T, 3),
            R(W(9, 30, 0, 500 * MS), P, 5, P + 2 * T, 3, act=ACT_M)]
    vals, oks, _, _, _ = _stream(rows, ax)
    assert fv(vals, oks, 0, "C_3") is None and fv(vals, oks, 0, "F10_7") is None  # 08:35
    assert fv(vals, oks, 55, "C_4") is None  # 09:30 is the session's lo: not open time
    assert fv(vals, oks, 56, "C_3") == pytest.approx(2.0)  # 09:31
    assert fv(vals, oks, 56, "F10_7") == pytest.approx(0.25)
