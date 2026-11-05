"""Tests of feat36 for the lead's fix-round rulings R-S5-A3, R-S5-A1, R-S5-B1 and R-S5-B2 (E.36
lead session 5; FixCoderA2). Hand-built synthetic cases; each expected value is worked out in the
comments. Every test of a changed rule fails on the code before these rulings (code_sha12
7017fed5ef61, backup work/FixCoderA2_scratch/feat36_7017fed5ef61.py); the docstring of each says
what that code gave. The R-S5-B1 test passes on both (the rule did not change). One property test
(no hand answers) checks P4 G1 under truncation at many minute marks. Synthetic data only
(RULES36 rule 4).

Session 7 (FixCoderA2, restart): R-S7-2 overrules READING FixCoderA2-2 (a); its tests say what the
code before it (code_sha12 b82b3cae3383, backup work/FixCoderA2_scratch/feat36_b82b3cae3383.py)
gave. R-S7-4 changes no code: its test passes on both.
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
    MS,
    SA,
    SB,
    UNDEF,
    R,
    T,
    W,
    cnt_win,
    fv,
    recs,
    refs,
)

F = tf.F
P = tf.P  # ZL bid 60.00 c/lb
# refs(): sbar_15 = 4 and rbar_15 = 2: one buy sweep gives SW15 0.25, one ask refill RF15 -0.5


def _stream(rows: list[dict], ax: F.Axis | None = None):
    ax = ax or F.axis(DAY)
    p1, stats = F.stream_day(recs(rows), tf.no_bars(), ax)
    vals, oks = F.features_day(p1, tf.info(), refs())
    return vals, oks, p1, stats, ax


def _i(hh: int, mm: int) -> int:
    """Decision row of the wall minute hh:mm (t = 08:35 + i min)."""
    return hh * 60 + mm - (8 * 60 + 35)


# ------------------------------------------------------------------ R-S5-A3 ----
def _worked_two_batch_rows() -> list[dict]:
    """FixCoderA's worked case (FeatureCoder_readings.md FixCoderA-3; test_feat36_rs3's
    test_two_batch_set_counted_at_the_final_batch_end...): batch 1 of the set ends at
    09:00:59.951, the set's next T arrives at 09:01:00.040, batch 2 ends at .041 with ask_1
    P + 3T > the pre-trade ask P + T, and the A record at .120 (another ts_event) closes the set."""
    e1 = W(9, 0, 59, 950 * MS)
    return [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # batch 1 ends 09:00:59.951
            R(W(9, 1, 0, 40 * MS), P, 5, P + 2 * T, 3, act=ACT_T, side=SB, px=P + 2 * T, sz=3,
              last=False, ev=e1),
            R(W(9, 1, 0, 41 * MS), P, 5, P + 3 * T, 1, act=ACT_C, ev=e1),  # batch 2 ends .041
            R(W(9, 1, 0, 120 * MS), P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1)]


def test_truncation_worked_two_batch_case_same_sw15_at_0901_r_s5_a3():
    """7017fed5ef61: the truncated stream tested the set at batch 1's end 09:00:59.951 (ask_1
    P + 2T > P + T, a buy sweep) and counted it there, so SW15 at 09:01 was 0.25 truncated and 0.0
    on the full stream (the G1 failure FixCoderA-3 found)."""
    rows = _worked_two_batch_rows()
    vf, of, _, sf, ax = _stream(rows)
    cut = W(9, 1)
    vt, ot, _, st, _ = _stream([r for r in rows if r["ts_recv"] <= cut])
    i = _i(9, 1)  # row 26
    # full stream: one test at batch 2's end .041; c_S = max(.041, the closing record .120)
    # = 09:01:00.120 > 09:01, so the window (08:46, 09:01] holds no sweep: (0 - 0)/4 = 0.0
    assert fv(vf, of, i, "F10_10") == 0.0
    # truncated at ts_recv <= 09:01: the set's last T is batch 1's, its test point 09:00:59.951,
    # and no record of another ts_event follows in the stream: no closing record (v), not
    # counted, invalidates nothing -> (0 - 0)/4 = 0.0, the same value
    assert fv(vt, ot, i, "F10_10") == 0.0
    assert st["sets_tested"] == 1 and st["sets_unclosed"] == 1 and st["sweeps_buy"] == 0
    assert sf["sets_unclosed"] == 0 and sf["sweeps_buy"] == 1
    # G1 over every feature: rows 0..26 (t <= 09:01) agree exactly
    assert np.array_equal(vf[:i + 1], vt[:i + 1]) and np.array_equal(of[:i + 1], ot[:i + 1])
    # the sweep enters at the next mark: (1 - 0)/4 on the full stream at 09:02
    assert fv(vf, of, i + 1, "F10_10") == pytest.approx(0.25)


def _single_batch(bad: bool) -> list[dict]:
    """A one-batch set: T at 09:00:59.990, its batch end at .991 (ask_1 P + T -> P + 2T: a buy
    sweep; with bad=True a bad batch end: not computable), closed at 09:01:00.020."""
    e1 = W(9, 0, 59, 990 * MS)
    return [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1, bad=bad),
            R(W(9, 1, 0, 20 * MS), P, 5, P + 2 * T, 3, act=ACT_M)]  # another ts_event


def test_sweep_and_not_computable_flag_counted_at_the_closing_record_r_s5_a3_ii():
    """7017fed5ef61 counted both at the test point 09:00:59.991: SW15 at 09:01 was 0.25 (sweep)
    and invalid (bad), and at 09:16 the bad case was valid (0.0)."""
    vals, oks, p1, stats, ax = _stream(_single_batch(bad=False))
    # c_S = max(.991, 09:01:00.020) = 09:01:00.020: first in the window ending 09:02
    assert cnt_win(p1, ax, "swb", W(9, 1), 15) == 0 and cnt_win(p1, ax, "swb", W(9, 2), 15) == 1
    assert fv(vals, oks, _i(9, 1), "F10_10") == 0.0  # (0 - 0)/4
    assert fv(vals, oks, _i(9, 2), "F10_10") == pytest.approx(0.25)  # (1 - 0)/4
    assert fv(vals, oks, _i(9, 16), "F10_10") == pytest.approx(0.25)  # (09:01, 09:16] holds .020
    assert fv(vals, oks, _i(9, 17), "F10_10") == 0.0  # (09:02, 09:17] is clear
    assert stats["sets_known_late"] == 1 and stats["sets_known_late_mark"] == 1
    vals, oks, p1, stats, ax = _stream(_single_batch(bad=True))
    assert stats["sw_bad"] == 1 and stats["sweeps_buy"] == 0
    # the not-computable flag also enters at 09:01:00.020
    assert fv(vals, oks, _i(9, 1), "F10_10") == 0.0  # the window (08:46, 09:01] is clear
    assert fv(vals, oks, _i(9, 2), "F10_10") is None
    assert fv(vals, oks, _i(9, 16), "F10_10") is None  # (09:01, 09:16] holds 09:01:00.020
    assert fv(vals, oks, _i(9, 17), "F10_10") == 0.0


def _refill_in_the_sets_run(bad_a: bool) -> list[dict]:
    """A buy sweep tested at 09:00:59.951 (ask_1 P + T -> P + 2T), then an A record at .980 that
    shares the set's ts_event (so it does not close the set) and makes P + T the ask touch again
    (a refill; with bad_a=True its batch is bad: a not-computable refill test, R-S3-E88 (i)); the
    record at 09:01:00.200 (another ts_event) closes the set."""
    e1 = W(9, 0, 59, 950 * MS)
    return [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # test point .951: a buy sweep
            R(e1 + 30 * MS, P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1, ev=e1,
              bad=bad_a),  # .980: 29 ms after the test point, inside its refill window
            R(W(9, 1, 0, 200 * MS), P, 5, P + T, 1, act=ACT_M)]  # closes the set


def test_refill_counted_at_the_c_s_of_the_set_it_depends_on_r_s5_a3_iii():
    """7017fed5ef61 counted the sweep at .951 and the refill (or its not-computable test) at
    .980: at 09:01 SW15 0.25 and RF15 -0.5 (good) or invalid (bad)."""
    vals, oks, p1, stats, ax = _stream(_refill_in_the_sets_run(bad_a=False))
    # the sweep: c_S = max(.951, the closing record 09:01:00.200) = 09:01:00.200; the refill:
    # max(its batch end .980, c_S 09:01:00.200) = 09:01:00.200; both after the mark 09:01
    assert stats["sweeps_buy"] == 1 and stats["refills"] == 1
    assert fv(vals, oks, _i(9, 1), "F10_10") == 0.0 and fv(vals, oks, _i(9, 1), "F10_11") == 0.0
    assert fv(vals, oks, _i(9, 2), "F10_10") == pytest.approx(0.25)  # (1 - 0)/4
    assert fv(vals, oks, _i(9, 2), "F10_11") == pytest.approx(-0.5)  # (bid 0 - ask 1)/2
    assert cnt_win(p1, ax, "rfa", W(9, 1), 15) == 0 and cnt_win(p1, ax, "rfa", W(9, 2), 15) == 1
    assert stats["rf_count_late"] == 1 and stats["rf_count_late_mark"] == 1
    vals, oks, p1, stats, ax = _stream(_refill_in_the_sets_run(bad_a=True))
    assert stats["rf_bad"] == 1 and stats["refills"] == 0 and stats["rf_bad_state"] == 1
    # the not-computable refill test also enters at 09:01:00.200: RF15 at 09:01 has a clear
    # window (0 - 0)/2 = 0.0; from 09:02 to 09:16 its window holds the test -> invalid
    assert fv(vals, oks, _i(9, 1), "F10_11") == 0.0
    assert fv(vals, oks, _i(9, 2), "F10_11") is None and fv(vals, oks, _i(9, 16), "F10_11") is None
    assert fv(vals, oks, _i(9, 17), "F10_11") == 0.0


def _at_the_interval_end(bad: bool, refill: bool) -> list[dict]:
    """A buy sweep tested at 07:44:59.901 (ask_1 P + T -> P + 2T; bad=True: a bad batch end, not
    computable); with refill=True an A record at .950 of the set's ts_event makes P + T the ask
    touch again. The next record (another ts_event) is at 08:30:00.500, in the next open
    interval: the set has no closing record in its own interval (07:45 ends it)."""
    e1 = W(7, 44, 59, 900 * MS)
    rows = [R(W(7, 44, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=2, last=False, ev=e1),
            R(e1 + MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1, bad=bad)]
    if refill:
        rows.append(R(e1 + 50 * MS, P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1, ev=e1))
    return rows + [R(W(8, 30, 0, 500 * MS), P, 5, P + 2 * T, 3, act=ACT_M)]


def test_set_without_a_closing_record_in_its_interval_is_not_counted_r_s5_a3_v():
    """7017fed5ef61 counted the set at 07:44:59.901: at 08:35 (window (07:35, 07:45] + (08:30,
    08:35] on the open-time axis) SW15 was 0.25, invalid in the bad case, and RF15 -0.5 with the
    refill."""
    vals, oks, _, stats, _ = _stream(_at_the_interval_end(bad=False, refill=False))
    assert fv(vals, oks, 0, "F10_10") == 0.0  # not counted: (0 - 0)/4
    assert stats["sets_tested"] == 1 and stats["sets_unclosed"] == 1 and stats["sweeps_buy"] == 0
    vals, oks, _, stats, _ = _stream(_at_the_interval_end(bad=True, refill=False))
    assert fv(vals, oks, 0, "F10_10") == 0.0  # it invalidates no window
    assert stats["sets_unclosed"] == 1 and stats["sw_bad"] == 0
    # READING FixCoderA2-1: a refill test that depends on such a set is not counted either (its
    # count time max(.950, c_S) never comes inside the interval)
    vals, oks, _, stats, _ = _stream(_at_the_interval_end(bad=False, refill=True))
    assert fv(vals, oks, 0, "F10_10") == 0.0 and fv(vals, oks, 0, "F10_11") == 0.0
    assert stats["sets_unclosed"] == 1 and stats["rf_unclosed"] == 1 and stats["refills"] == 0


# ------------------------------------------------------------------ R-S5-A1 ----
def test_bad_batch_between_two_t_batches_of_a_set_makes_it_not_computable_r_s5_a1():
    """7017fed5ef61 read only the batches that hold a T of the set (FixCoderA-1's any_bad) and
    the state before the first T, so the bad middle batch was missed: a buy sweep, SW15 = 0.25
    at 09:05."""
    e1 = W(9, 1)
    rows = [R(W(9, 0, 10), P, 5, P + T, 2),  # the state before the first T: good
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=1, last=False, ev=e1),
            R(e1 + MS, P, 5, P + T, 1, act=ACT_C, ev=e1),  # batch 1 ends: good
            R(e1 + 2 * MS, P, 5, P + T, 1, act=ACT_M, ev=e1, bad=True),  # batch 2: no T, bad
            R(e1 + 3 * MS, P, 5, P + T, 1, act=ACT_T, side=SB, px=P + T, sz=1, last=False,
              ev=e1),
            R(e1 + 4 * MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # batch 3: the test point
            R(W(9, 1, 30), P, 5, P + 2 * T, 3, act=ACT_M)]  # closes the set
    vals, oks, _, stats, _ = _stream(rows)
    # batch 2 lies between the state before the first T and the test point -> not computable
    assert stats["sets_tested"] == 1 and stats["sw_bad"] == 1 and stats["sweeps_buy"] == 0
    assert fv(vals, oks, _i(9, 5), "F10_10") is None
    assert fv(vals, oks, _i(9, 5), "F10_11") is None  # R-S3-E87: the union
    assert fv(vals, oks, _i(9, 17), "F10_10") == 0.0  # (09:02, 09:17] is clear


# ------------------------------------------------------------------ R-S5-B1 ----
def test_qi_tie_last_change_at_exactly_one_second_before_r_s5_b1():
    """Unchanged rule: passes on 7017fed5ef61 too (A already started the set at the change's own
    state). q = 09:05:00; four updates share ts_recv q - 1 s: old prices first, then the bid's
    rise, then the ask's fall."""
    q = W(9, 5)
    ts0 = q - F.SEASON_NS
    rows = [R(W(8, 59), P, 9, P + 3 * T, 8),
            R(ts0, P, 1, P + 3 * T, 1),  # old prices (bid P, ask P + 3T), sizes 1
            R(ts0, P + T, 6, P + 3 * T, 1),  # bid_1 rises: the bid's change, its own state
            R(ts0, P + T, 4, P + 2 * T, 5),  # ask_1 falls: the ask's change
            R(ts0, P + T, 7, P + 2 * T, 7),
            R(q - 500 * MS, P + T, 5, P + 2 * T, 6)]
    vals, oks, p1, _, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: both changes lie at q - 1 s, not in (q - 1 s, q] -> no 0; t_c = q - 1 s, the change's
    # time; the bid's set starts at its change: 6, 4, 7, 5 -> qb~ = 4; the ask's at its change:
    # 5, 7, 6 -> qa~ = 5; QI1s = (4 - 5)/(4 + 5) = -1/9 (with the old-price states at q - 1 s in
    # both sets: min 1 and 1 -> 0)
    assert p1["qi"][g] == pytest.approx(-1 / 9)
    assert fv(vals, oks, _i(9, 5), "F10_7") == pytest.approx(-1 / 9)
    # at q - 1 s both changes lie in (q - 2 s, q - 1 s]: a rise (bid) and a fall (ask) -> 0 and 0
    # -> invalid (denominator 0)
    assert math.isnan(p1["qi"][g - 1])
    # at q + 1 s: t_c = q, the state as of q (5, 6) -> (5 - 6)/(5 + 6)
    assert p1["qi"][g + 1] == pytest.approx(-1 / 11)


# ------------------------------------------------------------------ R-S5-B2 ----
def test_qi_invalid_when_a_state_in_a_minimum_has_no_mid_r_s5_b2():
    """7017fed5ef61 checked M_ZL at the instant only: QI1s at 09:05 was (3 - 2)/(3 + 2) = 0.2 and
    QIbar5 0.2/298."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 5, P + T, 5),
            R(q - 2 * F.SEASON_NS, P, 3, P, 4),  # 09:04:58: locked (ask fell to P): no M_ZL
            R(q - 500 * MS, P, 6, P + T, 2)]  # 09:04:59.5: the ask rises back to P + T
    vals, oks, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: M_ZL defined at the instant (P < P + T); the bid did not change, t_c = q - 1 s, the
    # state as of t_c is the locked one (3) -> it enters the bid's minimum -> invalid; the ask's
    # set starts at its rise (2)
    assert math.isnan(p1["qi"][g])
    assert fv(vals, oks, _i(9, 5), "F10_7") is None
    assert stats["qi_b2_invalid"] == 1 and stats["qi_b2_wide_extra"] == 0
    # q + 1 s: the state as of t_c = q is the last one (6, 2) -> (6 - 2)/(6 + 2)
    assert p1["qi"][g + 1] == pytest.approx(0.5)
    # QIbar5 at 09:05: marks 09:00:01..09:04:57 hold (5 - 5)/10 = 0 (297); 09:04:58 and 09:04:59
    # have the locked state at the instant; 09:05:00 is invalid by R-S5-B2 -> mean 0.0
    assert fv(vals, oks, _i(9, 5), "F10_8") == 0.0


def test_side_qi_zero_by_the_change_rule_checks_its_own_states_r_s7_2():
    """b82b3cae3383: set_ok stayed True in the 0 case (READING FixCoderA2-2 (a)) and min_ok did not
    exist. 7017fed5ef61: SideQI.update took no M_ZL flag (TypeError)."""
    q = F.SideQI(bid=True)
    q.reset()
    q.update(W(9, 0), P, 5, True)
    q.update(W(9, 0, 2), P + T, 4, False)  # a rise into a state without M_ZL (e.g. locked)
    q.update(W(9, 0, 2, 300 * MS), P + T, 3, True)
    # 09:00:02.5: the rise lies in the last second -> 0. The side's set is the rise's own state
    # (flagged) and the next one: not ok. No minimum is taken, so the overruled reading saw it ok
    assert q.value(W(9, 0, 2, 500 * MS)) == 0 and not q.set_ok and q.min_ok
    # 09:00:03.1: t_c = 09:00:02.1; the state as of t_c is the flagged one (4), then 3 -> 3, and
    # a flagged state enters the minimum: not ok on either reading
    assert q.value(W(9, 0, 3, 100 * MS)) == 3 and not q.set_ok and not q.min_ok
    # 09:00:03.5: the state as of t_c = 09:00:02.5 holds 3 (flag clear): ok on both
    assert q.value(W(9, 0, 3, 500 * MS)) == 3 and q.set_ok and q.min_ok
    # the state before the change stays out: a flagged state, then a rise into a clean one
    r = F.SideQI(bid=True)
    r.reset()
    r.update(W(9, 0), P, 5, False)
    r.update(W(9, 0, 2), P + T, 4, True)
    assert r.value(W(9, 0, 2, 500 * MS)) == 0 and r.set_ok and r.min_ok


# ------------------------------------------------------------------ R-S7-2 ----
def test_qi_invalid_when_a_zero_sides_state_has_no_mid_bid_r_s7_2():
    """The ruling's discriminating case. b82b3cae3383 gave QI1s = -1 at 09:05 and counted nothing
    in qi_b2_invalid."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 5, P + 2 * T, 7),
            R(q - 500 * MS, P + T, 3, P + 2 * T, 7),  # bid_1 rises at t - 0.5 s
            R(q - 300 * MS, P + T, 3, P + T, 4),  # ask_1 falls to lock at t - 0.3 s: no M_ZL
            R(q - 100 * MS, P + T, 3, P + 2 * T, 6)]  # ask_1 rises back at t - 0.1 s
    vals, oks, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: M_ZL defined at the instant. Bid: the rise lies in (q - 1 s, q] -> qb~ = 0; the bid's
    # set is its rise's own state, the locked state and the last one -> the locked state makes
    # QI1s invalid. Ask: its last change is the rise at q - 0.1 s (no 0), its set is {6}, clean;
    # the overruled reading computed (0 - 6)/(0 + 6) = -1
    assert math.isnan(p1["qi"][g])
    assert fv(vals, oks, _i(9, 5), "F10_7") is None
    assert stats["qi_b2_invalid"] == 1 and stats["qi_b2_wide_extra"] == 1  # this instant only
    # q + 1 s: t_c = q for both sides, the state as of q is the last one (3, 6) -> -3/9
    assert p1["qi"][g + 1] == pytest.approx(-1 / 3)
    # q - 1 s: before all of it, the first state (5, 7) -> -2/12
    assert p1["qi"][g - 1] == pytest.approx(-1 / 6)
    # QIbar5 at 09:05: marks 09:00:01..09:04:59 hold -2/12 (299); 09:05:00 is invalid -> -1/6
    assert fv(vals, oks, _i(9, 5), "F10_8") == pytest.approx(-1 / 6)


def test_qi_invalid_when_a_zero_sides_state_has_no_mid_ask_r_s7_2():
    """The mirror: qa~ is 0 after a decrease, and the bid rises to lock and falls back. b82b3cae3383
    gave QI1s = +1 at 09:05."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 7, P + 2 * T, 5),
            R(q - 500 * MS, P, 7, P + T, 3),  # ask_1 falls at t - 0.5 s
            R(q - 300 * MS, P + T, 4, P + T, 3),  # bid_1 rises to lock at t - 0.3 s: no M_ZL
            R(q - 100 * MS, P, 6, P + T, 3)]  # bid_1 falls back at t - 0.1 s
    vals, oks, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: qa~ = 0 and the ask's set holds the locked state -> invalid; the overruled reading
    # computed qb~ = 6 (the bid's set is {6}): (6 - 0)/(6 + 0) = +1
    assert math.isnan(p1["qi"][g])
    assert fv(vals, oks, _i(9, 5), "F10_7") is None
    assert stats["qi_b2_invalid"] == 1 and stats["qi_b2_wide_extra"] == 1


def test_qi_stays_valid_when_the_zero_sides_states_are_all_defined_r_s7_2():
    """The same path without the lock: passes on b82b3cae3383 too (the ruling only turns values
    invalid where a state has no M_ZL)."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 5, P + 3 * T, 7),
            R(q - 500 * MS, P + T, 3, P + 3 * T, 7),  # bid_1 rises at t - 0.5 s
            R(q - 300 * MS, P + T, 3, P + 2 * T, 4),  # ask_1 falls, not to lock: M_ZL defined
            R(q - 100 * MS, P + T, 3, P + 3 * T, 6)]  # ask_1 rises back
    vals, oks, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: qb~ = 0 (the rise); every bid state since it has P + T < ask_1. qa~ = 6 -> -6/6 = -1
    assert p1["qi"][g] == pytest.approx(-1.0)
    assert fv(vals, oks, _i(9, 5), "F10_7") == pytest.approx(-1.0)
    assert stats["qi_b2_invalid"] == 0 and stats["qi_b2_wide_extra"] == 0


def test_qi_state_before_the_change_stays_out_of_the_set_r_s7_2():
    """A change from an undefined bid_1 counts as an increase and keeps its effect: the undefined
    state before the change has no M_ZL and is not in the set. Passes on b82b3cae3383 too (it
    guards the ruling's other half)."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 5, P + 2 * T, 7),
            R(q - 700 * MS, UNDEF, 0, P + 2 * T, 7),  # the bid is undefined: no M_ZL
            R(q - 500 * MS, P, 3, P + 2 * T, 7),  # back: from undefined, an increase
            R(q - 400 * MS, P, 3, P + 3 * T, 6)]  # the ask rises: its set starts after all that
    vals, oks, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: qb~ = 0, the bid's set is the states from q - 0.5 s, both with M_ZL; the ask's last
    # change is its rise (no 0), its set is {6} -> qa~ = 6 -> -6/6 = -1, valid
    assert p1["qi"][g] == pytest.approx(-1.0)
    assert stats["qi_b2_invalid"] == 0 and stats["qi_b2_wide_extra"] == 0


def test_qi_wide_extra_leaves_out_an_instant_already_invalid_by_its_denominator_r_s7_2():
    """Both sides 0 by the change rule: the denominator is 0, so QI1s was invalid before the ruling
    and is not newly invalidated. b82b3cae3383 counted qi_b2_invalid 0, qi_b2_wide_extra 1."""
    q = W(9, 5)
    rows = [R(W(8, 59), P, 5, P + 2 * T, 7),
            R(q - 500 * MS, P + T, 3, P + 2 * T, 7),  # bid_1 rises
            R(q - 300 * MS, P + T, 3, P + T, 4),  # ask_1 falls to lock: no M_ZL
            R(q - 250 * MS, P - T, 2, P + T, 4),  # bid_1 falls two ticks: M_ZL defined
            R(q - 100 * MS, P, 2, P + T, 4)]  # bid_1 rises: the bid's change rule gives 0
    _, _, p1, stats, _ = _stream(rows)
    g = int(p1["grid_sec"][_i(9, 5)])
    # at q: qb~ = 0 (rise at q - 0.1 s; set {q - 0.1 s}, clean); qa~ = 0 (fall at q - 0.3 s; its set
    # holds the locked state): invalid by the ruling, and 0/0 either way
    assert math.isnan(p1["qi"][g])
    assert stats["qi_b2_invalid"] == 1 and stats["qi_b2_wide_extra"] == 0


# ------------------------------------------------------------------ R-S7-4 ----
def test_early_close_interval_end_is_open_and_the_next_minute_closed_r_s7_4():
    """No code change: passes on b82b3cae3383 too. A day session ending at 12:05 (the 4 early-close
    dates): 12:05:00 is the interval's end, so it counts as open; 12:06..12:57 are closed."""
    prev = DAY.fromordinal(DAY.toordinal() - 1)
    ax = F.build_axis(DAY, [(F.wall_ns(prev, 19, 0), W(7, 45)), (W(8, 30), W(12, 5))])
    rows = [R(W(8, 59), P, 5, P + T, 3)]
    vals, oks, p1, _, _ = _stream(rows, ax)
    pos = [int(x) for x in ax.map_pos[:F.N_GRID]]
    assert F.wall_is_open(p1, _i(12, 5), pos[_i(12, 5)])
    assert not F.wall_is_open(p1, _i(12, 6), pos[_i(12, 6)])
    closed = [i for i in range(F.N_GRID) if not F.wall_is_open(p1, i, pos[i])]
    # the decision minutes end at 12:57: 12:06..12:57 = 52 minutes, per date; 4 x 52 = 208
    assert closed == list(range(_i(12, 6), _i(12, 57) + 1)) and len(closed) == 52
    # at the open end the book is read: spread 1 tick, QI1s (5 - 3)/(5 + 3)
    assert fv(vals, oks, _i(12, 5), "C_3") == pytest.approx(1.0)
    assert fv(vals, oks, _i(12, 5), "F10_7") == pytest.approx(0.25)
    # at the first closed minute these are invalid (R-S5-A4)
    for name in ("C_3", "C_4", "F10_7"):
        assert fv(vals, oks, _i(12, 6), name) is None


# ------------------------------------------------------------------ G1 property ----
def _straddle_day(seed: int) -> list[dict]:
    """A synthetic day session whose trade sets often span a minute mark: batch 1 ends 1-89 ms
    before mark M, the set's next T comes 1-89 ms after it (same ts_event), an A record of the
    set's ts_event may refill the emptied level, and a record of another ts_event follows after
    100-2999 ms or only at the next minute."""
    rng = np.random.default_rng(seed)
    b, a, qb, qa = P, P + T, 5, 5
    rows = [R(W(8, 30, 0, 100 * MS), b, qb, a, qa)]
    for mm in range(8 * 60 + 36, 10 * 60):
        m = W(mm // 60, mm % 60)
        rows.append(R(m - 20_000 * MS, b, qb, a, max(1, qa + int(rng.integers(-1, 2))),
                      act=ACT_M))
        qa = rows[-1]["ask_sz_00"]
        if rng.random() < 0.15:
            continue
        ev = m - 200 * MS
        buy = rng.random() < 0.5
        b0, a0 = b, a
        x, y = int(rng.integers(1, 90)), int(rng.integers(1, 90))
        rows.append(R(m - (x + 1) * MS, b, qb, a, qa, act=ACT_T, side=SB if buy else SA,
                      px=a if buy else b, sz=1, last=False, ev=ev))
        if rng.random() < 0.6:  # batch 1 empties the touch
            if buy:
                a, qa = a + T, int(rng.integers(1, 6))
            else:
                b, qb = b - T, int(rng.integers(1, 6))
        rows.append(R(m - x * MS, b, qb, a, qa, act=ACT_C, ev=ev))
        ts = m - x * MS
        if rng.random() < 0.7:  # a second batch of the set after the mark
            ts = m + y * MS
            rows.append(R(ts, b, qb, a, qa, act=ACT_T, side=SB if buy else SA,
                          px=a if buy else b, sz=1, last=False, ev=ev))
            if rng.random() < 0.5:
                if buy:
                    a, qa = a + T, int(rng.integers(1, 6))
                else:
                    b, qb = b - T, int(rng.integers(1, 6))
            ts += MS
            rows.append(R(ts, b, qb, a, qa, act=ACT_C, ev=ev))
        if rng.random() < 0.5 and (a != a0 or b != b0):  # an A record of the set's ts_event
            ts += int(rng.integers(1, 60)) * MS
            if buy:
                a, qa = a0, 1
            else:
                b, qb = b0, 1
            rows.append(R(ts, b, qb, a, qa, act=ACT_A, side=SA if buy else SB,
                          px=a if buy else b, sz=1, ev=ev))
        if rng.random() < 0.7:  # the closing record soon; else only the next minute's filler
            ts += int(rng.integers(100, 3000)) * MS
            rows.append(R(ts, b, qb, a, qa, act=ACT_M))
    return rows


@pytest.mark.parametrize("seed", [3, 17])
def test_g1_truncation_at_every_minute_with_sets_across_marks_r_s5_a3(seed: int):
    """Property test (no hand answers). 7017fed5ef61 fails it: a set whose batch 1 ends before a
    mark and whose next T comes after it was counted at batch 1 in the truncated stream only."""
    rows = _straddle_day(seed)
    vf, of, _, stats, _ = _stream(rows)
    assert stats["sets_multi_batch"] > 20 and stats["sets_multi_straddle_mark"] > 20
    assert stats["sweeps_buy"] + stats["sweeps_sell"] > 20 and stats["refills"] > 5
    for mm in range(9 * 60, 10 * 60, 2):
        cut = W(mm // 60, mm % 60)
        vt, ot, _, _, _ = _stream([r for r in rows if r["ts_recv"] <= cut])
        i = _i(mm // 60, mm % 60)
        assert np.array_equal(vf[:i + 1], vt[:i + 1]), f"values differ at or before {mm}"
        assert np.array_equal(of[:i + 1], ot[:i + 1]), f"validity differs at or before {mm}"
