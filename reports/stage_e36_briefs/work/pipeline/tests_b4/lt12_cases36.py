"""LT12 hand-built ZL MBP-1 streams with hand-computed F10.7 (QI1s) and F10.9 (CR5) values (protocol v1.1 P4.1 LT12;
P4 F10 table; MathReview B1 and B2), written by TestCoder from the protocol text alone, plus a direct reference
computation of both features used to re-check the hand arithmetic. Synthetic data only.

Book semantics (0.3): every record carries the top of book after it; a book state is the state after a record with
F_LAST (records are clean, no F_MAYBE_BAD_BOOK, both sides present, except in the R-S8-1 cases). t = 10:00:00 CT on
2023-03-15 (grid minute i = 85).

F10.7 QI1s = (qb~ - qa~)/(qb~ + qa~); qb~ = 0 if the most recent change of bid_1 with ts_recv in (t - 1 s, t] was an
increase, else min of qb_1 over the states with ts_recv in [t_c, t] and the state as of t_c, t_c = max(t - 1 s, last
change of bid_1); qa~ symmetric (0 after a decrease of ask_1); invalid if qb~ + qa~ = 0.
F10.9 CR5 = (Ca_5 - Cb_5)/(Ca_5 + Cb_5): over the batches whose F_LAST record has ts_recv in (t - 5 min, t], per
touch price p, max(0, D_b(p) - T_b(p)); D_b(p) sums, over consecutive pairs of front records from the state before b
to b's F_LAST record, the size decrease at an unchanged touch price p, or the whole previous size when the touch price
left p (bid fell, ask rose); T_b(p) = contracts of b's T records at p with side A or N (bid) / B or N (ask).

Rulings on F10.7's sets and validity the reference and the discriminating cases follow (R-S8-3):
R-S3-E06 and R-S5-B1: with t_c at the last change, the set starts at the change's own state in record order; old-price
states sharing its ts_recv are out, also when the change is at exactly t - 1 s. R-S5-B2 and R-S7-2: QI1s is invalid unless
M_ZL is defined at the instant and at every state of either side's set, a side that is 0 by the change rule included.
R-S8-1: a bad state before the change, outside both sets, does not invalidate; a bad update's bid_1 and ask_1 are undefined
in change detection, so the first good state after it is a change from undefined (bid: increase; ask: decrease).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from hb36 import D0, F_LAST, F_MAYBE_BAD, IID, NS, Tape, UNDEF, at  # noqa: E402

T_DEC = at(10, 0)
MS = 1_000_000


@dataclass(frozen=True)
class Case:
    name: str
    feature: str  # "F10_7" or "F10_9"
    records: np.ndarray
    t: int
    expected: float | None  # None: the feature is invalid at t (G3 makes it 0)
    note: str
    day: date = D0  # trade date of t (CT)
    front: int = IID  # the records' instrument_id (D's ZL front in the adapters)
    rejects: tuple[str, float | None] | None = None  # (rejected reading of ref_qi1s, its value here), hand-computed


def _t(dt_s: float) -> int:
    return T_DEC + int(round(dt_s * NS))


def qi_rise_then_fall() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-0.6), 1001, 1002, bsz=3, asz=8)  # bid rises
    tp.rec(_t(-0.3), 1001, 1002, bsz=3, asz=5)  # ask size only
    tp.rec(_t(-0.2), 1000, 1002, bsz=10, asz=5)  # bid falls back to 1000, old orders resting (10)
    tp.rec(_t(-0.1), 1000, 1002, bsz=7, asz=5)
    # bid: last change in (t - 1 s, t] is the fall at t - 0.2 s (not an increase): t_c = t - 0.2 s, min(10, 7) = 7.
    # ask: no price change in the second: t_c = t - 1 s; states 8 (as of t - 1 s), 8, 5, 5, 5: min 5.
    return Case("qi_rise_then_fall", "F10_7", tp.build(), T_DEC, (7 - 5) / (7 + 5),
                "[quote removed: 16 words]")


def qi_bid_increase() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-0.5), 1001, 1002, bsz=4, asz=8)  # bid rises: qb~ = 0; ask unchanged: min 8
    return Case("qi_bid_increase", "F10_7", tp.build(), T_DEC, (0 - 8) / (0 + 8), "qb~ = 0 after an increase")


def qi_ask_decrease() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-0.4), 1000, 1001, bsz=6, asz=2)  # ask falls: qa~ = 0; bid unchanged: min(10, 6) = 6
    return Case("qi_ask_decrease", "F10_7", tp.build(), T_DEC, (6 - 0) / (6 + 0), "qa~ = 0 after a decrease")


def qi_both_zero() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1003, bsz=10, asz=8)
    tp.rec(_t(-0.5), 1001, 1003, bsz=4, asz=8)  # bid rises
    tp.rec(_t(-0.3), 1001, 1002, bsz=4, asz=3)  # ask falls: qb~ = qa~ = 0, invalid
    return Case("qi_both_zero", "F10_7", tp.build(), T_DEC, None, "invalid when qb~ + qa~ = 0 (ProtocolReview S6)")


def qi_old_change() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-30), 1001, 1002, bsz=9, asz=8)  # bid change 30 s ago: outside the second
    tp.rec(_t(-0.7), 1001, 1002, bsz=2, asz=6)
    tp.rec(_t(-0.05), 1001, 1002, bsz=5, asz=7)
    # bid: no change in (t - 1 s, t]: t_c = t - 1 s; states 9 (as of t - 1 s), 2, 5: min 2. ask: 8, 6, 7: min 6.
    return Case("qi_old_change", "F10_7", tp.build(), T_DEC, (2 - 6) / (2 + 6), "seasoning window t - 1 s")


def _cr_head(tp: Tape) -> None:
    tp.rec(_t(-600), 1000, 1002, bsz=10, asz=8)  # the state before the first batch (outside the 5 min)


def _cr_tail(tp: Tape) -> None:
    tp.rec(_t(-100), 1000, 1002, bsz=4, asz=5, action="C", side="A")  # ask 8 -> 5 at 1002: Ca 3
    tp.rec(_t(-50), 999, 1002, bsz=7, asz=5, action="C", side="B")  # bid left 1000 (size 4): Cb 4


def cr_reduction_on_t() -> Case:
    tp = Tape()
    _cr_head(tp)
    # batch at t - 200 s: T of 4 at 1000 (side A) carrying the post-fill size 6, then a cancel to 4 (F_LAST)
    tp.rec(_t(-200), 1000, 1002, bsz=6, asz=8, action="T", side="A", price=1000, size=4, flags=0)
    tp.rec(_t(-200) + MS, 1000, 1002, bsz=4, asz=8, action="C", side="B", flags=F_LAST)
    _cr_tail(tp)
    # D(1000) = (10 - 6) + (6 - 4) = 6, T = 4: 2; then Ca 3 and Cb 4: Cb 6, Ca 3
    return Case("cr_reduction_on_t", "F10_9", tp.build(), T_DEC, (3 - 6) / (3 + 6),
                "MathReview B2: reduction on the T record")


def cr_reduction_on_later_record() -> Case:
    tp = Tape()
    _cr_head(tp)
    # same batch, the T record shows the pre-fill size (10); an M record carries the post-fill reduction to 6
    tp.rec(_t(-200), 1000, 1002, bsz=10, asz=8, action="T", side="A", price=1000, size=4, flags=0)
    tp.rec(_t(-200) + MS // 2, 1000, 1002, bsz=6, asz=8, action="M", side="B", flags=0)
    tp.rec(_t(-200) + MS, 1000, 1002, bsz=4, asz=8, action="C", side="B", flags=F_LAST)
    _cr_tail(tp)
    # D(1000) = 0 + 4 + 2 = 6, T = 4: 2; the same removal count as on the T record
    return Case("cr_reduction_on_later_record", "F10_9", tp.build(), T_DEC, (3 - 6) / (3 + 6),
                "MathReview B2: reduction on a later C or M record of the batch")


def cr_reduction_in_next_batch() -> Case:
    tp = Tape()
    _cr_head(tp)
    tp.rec(_t(-200), 1000, 1002, bsz=10, asz=8, action="T", side="A", price=1000, size=4, flags=F_LAST)
    tp.rec(_t(-199), 1000, 1002, bsz=4, asz=8, action="C", side="B", flags=F_LAST)
    _cr_tail(tp)
    # no carry across batches: batch 1 max(0, 0 - 4) = 0; batch 2 D = 6, T = 0: 6; Cb = 6 + 4 = 10, Ca = 3
    return Case("cr_reduction_in_next_batch", "F10_9", tp.build(), T_DEC, (3 - 10) / (3 + 10),
                "DC2 third case: the fill counts as a removal (FixVerify F6)")


def cr_side_n_trade() -> Case:
    tp = Tape()
    _cr_head(tp)
    # a side-N trade of 3 at the ask 1002 with the reduction on the record: ask D = 3, T (B or N) = 3: 0
    tp.rec(_t(-200), 1000, 1002, bsz=10, asz=5, action="T", side="N", price=1002, size=3, flags=F_LAST)
    tp.rec(_t(-150), 1000, 1002, bsz=8, asz=5, action="C", side="B", flags=F_LAST)  # Cb 2
    tp.rec(_t(-100), 1000, 1002, bsz=8, asz=4, action="C", side="A", flags=F_LAST)  # Ca 1
    return Case("cr_side_n_trade", "F10_9", tp.build(), T_DEC, (1 - 2) / (1 + 2),
                "side N fills are attributed on both sides (M1 2.3 c, FixVerify F8)")


# ---------------------------------------------------------------- discriminating F10.7 cases (R-S8-3) --
# B3Check's 5 probes (B3_agreement.md r3, hand values as written there), then the R-S8-1 cases (B4_synth.md r3.4 b), then
# the two shared-ts_recv cases with no price change (TF-1).
def e06_bid_shared_ts_fall() -> Case:
    tp = Tape()
    ts = _t(-0.4)
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(ts, 1000, 1002, bsz=2, asz=8)  # old price, shares ts_recv with the change
    tp.rec(ts, 999, 1002, bsz=9, asz=8)  # bid falls: the change's own state
    tp.rec(_t(-0.2), 999, 1002, bsz=6, asz=8)
    # E06: t_c = t - 0.4 s, set {9, 6}: qb~ 6; ask no change: 8. Other reading: qb~ 2, value (2 - 8)/10 = -0.6
    return Case("e06_bid_shared_ts_fall", "F10_7", tp.build(), T_DEC, (6 - 8) / (6 + 8), "R-S3-E06",
                rejects=("shared_ts_in_set", -0.6))


def e06_ask_shared_ts_rise() -> Case:
    tp = Tape()
    ts = _t(-0.4)
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(ts, 1000, 1002, bsz=10, asz=1)  # old price, shares ts_recv with the change
    tp.rec(ts, 1000, 1003, bsz=10, asz=7)  # ask rises: the change's own state
    tp.rec(_t(-0.2), 1000, 1003, bsz=10, asz=5)
    # E06: qa~ min(7, 5) = 5, qb~ 10: 1/3. Other reading: qa~ 1, (10 - 1)/11 = 9/11
    return Case("e06_ask_shared_ts_rise", "F10_7", tp.build(), T_DEC, (10 - 5) / (10 + 5), "R-S3-E06, ask symmetric",
                rejects=("shared_ts_in_set", 9 / 11))


def b1_tie_change_at_t_minus_1s() -> Case:
    tp = Tape()
    ts = _t(-1.0)
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(ts, 1000, 1002, bsz=3, asz=8)  # old price at exactly t - 1 s
    tp.rec(ts, 1001, 1002, bsz=9, asz=8)  # bid rises at exactly t - 1 s: outside (t - 1 s, t], so not 0
    tp.rec(_t(-0.5), 1001, 1002, bsz=6, asz=8)
    # R-S5-B1: set {9, 6}: qb~ 6, qa~ 8. Other reading: qb~ 3, (3 - 8)/11 = -5/11
    return Case("b1_tie_change_at_t_minus_1s", "F10_7", tp.build(), T_DEC, (6 - 8) / (6 + 8), "R-S5-B1",
                rejects=("shared_ts_in_set", -5 / 11))


def b2_locked_state_in_minimum() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-0.6), 1000, 1000, bsz=10, asz=8)  # locked: M_ZL undefined, enters the bid's minimum
    tp.rec(_t(-0.4), 1000, 1002, bsz=10, asz=8)
    # R-S5-B2: invalid. Instant-only reading: ask set from the rise at t - 0.4 s: 8, bid 10: (10 - 8)/18 = 1/9
    return Case("b2_locked_state_in_minimum", "F10_7", tp.build(), T_DEC, None, "R-S5-B2",
                rejects=("instant_only", 1 / 9))


def s7_2_zero_side_locked_state() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(_t(-0.5), 1001, 1002, bsz=4, asz=8)  # bid rises: qb~ = 0 by the change rule
    tp.rec(_t(-0.3), 1001, 1001, bsz=4, asz=8)  # ask falls to lock: in the bid's set
    tp.rec(_t(-0.1), 1001, 1002, bsz=4, asz=8)  # ask rises back
    # R-S7-2: invalid (the ruling's discriminating case). FixCoderA2-2 (a), the 0 side unchecked: qa~ 8, (0 - 8)/8 = -1
    return Case("s7_2_zero_side_locked_state", "F10_7", tp.build(), T_DEC, None, "R-S7-2",
                rejects=("zero_side_unchecked", -1.0))


def s8_1_bad_as_of_t_minus_1s_both_change() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=20, asz=38)
    tp.rec(_t(-1.3), 1000, 1002, bsz=20, asz=38, flags=F_LAST | F_MAYBE_BAD)  # bad: the state as of t - 1 s
    tp.rec(_t(-0.6), 1000, 1002, bsz=20, asz=38)  # first good state: a change from undefined, not the last change
    tp.rec(_t(-0.278), 1001, 1003, bsz=12, asz=38)  # both rise: the state before them is good
    tp.rec(_t(-0.1), 1001, 1003, bsz=12, asz=45)
    # bid: last change an increase: qb~ = 0. ask: last change an increase, not a decrease: set {38, 45}: qa~ = 38.
    # The bad update is before both changes, outside both sets: (0 - 38)/38 = -1 (shape of 02-21 12:31:43.000).
    # FeatureCoder2-8's bad term (a bad state from the state as of t - 1 s to t): invalid
    return Case("s8_1_bad_as_of_t_minus_1s_both_change", "F10_7", tp.build(), T_DEC, -1.0, "R-S8-1 (i)",
                rejects=("bad_term", None))


def s8_1_bad_inside_second_both_change() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=13, asz=20)
    tp.rec(_t(-0.7), 1000, 1002, bsz=13, asz=20, flags=F_LAST | F_MAYBE_BAD)  # bad, inside the second
    tp.rec(_t(-0.6), 1000, 1002, bsz=13, asz=20)  # first good state: a change from undefined, not the last change
    tp.rec(_t(-0.44), 999, 1001, bsz=13, asz=9)  # both fall: the state before them is good
    tp.rec(_t(-0.2), 999, 1001, bsz=10, asz=9)
    # ask: last change a decrease: qa~ = 0. bid: last change a decrease, not an increase: set {13, 10}: qb~ = 10.
    # The bad update is before both changes, outside both sets: (10 - 0)/10 = +1 (shape of 03-10 09:32:18.000).
    # FeatureCoder2-8's bad term: invalid
    return Case("s8_1_bad_inside_second_both_change", "F10_7", tp.build(), T_DEC, 1.0, "R-S8-1 (i)",
                rejects=("bad_term", None))


def s8_1_first_good_after_bad_raw_above() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=20, asz=20)
    tp.rec(_t(-0.7), 1048, 1049, bsz=20, asz=20, flags=F_LAST | F_MAYBE_BAD)  # bad, raw prices above the good touch
    tp.rec(_t(-0.4), 1000, 1002, bsz=20, asz=20)  # first good state, no later change
    # A change from undefined on both sides: bid an increase, qb~ = 0; ask a decrease, qa~ = 0: invalid.
    # Reading the bad update's raw prices: bid fell (set {20}: qb~ 20), ask fell (qa~ 0): +1 (shape of 02-22 10:12:01)
    return Case("s8_1_first_good_after_bad_raw_above", "F10_7", tp.build(), T_DEC, None, "R-S8-1 (ii)",
                rejects=("raw_change", 1.0))


def s8_1_first_good_after_bad_raw_below() -> Case:
    tp = Tape()
    tp.rec(_t(-120), 1000, 1002, bsz=20, asz=20)
    tp.rec(_t(-0.7), 990, 991, bsz=20, asz=20, flags=F_LAST | F_MAYBE_BAD)  # bad, raw prices below the good touch
    tp.rec(_t(-0.4), 1000, 1002, bsz=20, asz=20)  # first good state, no later change
    # A change from undefined on both sides: invalid, as above.
    # Reading the bad update's raw prices: bid rose (qb~ 0), ask rose (set {20}: qa~ 20): -1
    return Case("s8_1_first_good_after_bad_raw_below", "F10_7", tp.build(), T_DEC, None, "R-S8-1 (ii), mirror",
                rejects=("raw_change", -1.0))


def no_change_shared_ts_inside() -> Case:
    tp = Tape()
    ts = _t(-0.5)
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(ts, 1000, 1002, bsz=3, asz=8)  # same price, shares ts_recv with the next update
    tp.rec(ts, 1000, 1002, bsz=9, asz=8)
    # Every F_LAST update a state: qb~ min(10, 3, 9) = 3, qa~ 8: -5/11. AsOfStates.of (last update per ts_recv): qb~ 9: 1/17
    return Case("no_change_shared_ts_inside", "F10_7", tp.build(), T_DEC, (3 - 8) / (3 + 8),
                "R-S3-E06 plus F10.7's minimum per TF-1", rejects=("b_of", 1 / 17))


def no_change_shared_ts_at_t_minus_1s() -> Case:
    tp = Tape()
    ts = _t(-1.0)
    tp.rec(_t(-120), 1000, 1002, bsz=10, asz=8)
    tp.rec(ts, 1000, 1002, bsz=3, asz=8)  # same price at exactly t - 1 s, no change: both updates in the minimum (TF-1 (a))
    tp.rec(ts, 1000, 1002, bsz=9, asz=8)
    # F10.7, states with ts_recv in [t - 1 s, t]: qb~ 3, qa~ 8: -5/11. AsOfStates.of (last update per ts_recv): qb~ 9: 1/17
    return Case("no_change_shared_ts_at_t_minus_1s", "F10_7", tp.build(), T_DEC, (3 - 8) / (3 + 8),
                "R-S3-E06 plus F10.7's minimum per TF-1", rejects=("b_of", 1 / 17))


def discriminating_cases() -> list[Case]:
    return [e06_bid_shared_ts_fall(), e06_ask_shared_ts_rise(), b1_tie_change_at_t_minus_1s(),
            b2_locked_state_in_minimum(), s7_2_zero_side_locked_state(), s8_1_bad_as_of_t_minus_1s_both_change(),
            s8_1_bad_inside_second_both_change(), s8_1_first_good_after_bad_raw_above(),
            s8_1_first_good_after_bad_raw_below(), no_change_shared_ts_inside(), no_change_shared_ts_at_t_minus_1s()]


def all_cases() -> list[Case]:
    return [qi_rise_then_fall(), qi_bid_increase(), qi_ask_decrease(), qi_both_zero(), qi_old_change(),
            cr_reduction_on_t(), cr_reduction_on_later_record(), cr_reduction_in_next_batch(), cr_side_n_trade(),
            *discriminating_cases()]


# ---------------------------------------------------------------- reference computation --
def _states(rec: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    """(ts_recv, bid, qb, ask, qa) of each F_LAST record (ticks; prices are whole ticks here)."""
    out = []
    for r in rec:
        if int(r["flags"]) & F_LAST:
            out.append((int(r["ts_recv"]), int(r["bid_px_00"]) // 10_000_000, int(r["bid_sz_00"]),
                        int(r["ask_px_00"]) // 10_000_000, int(r["ask_sz_00"])))
    return out


@dataclass(frozen=True)
class _State:
    ts: int
    bid: int | None  # raw ticks, None when the side is missing
    ask: int | None
    qb: int
    qa: int
    bad: bool  # a record of the batch carries F_MAYBE_BAD_BOOK

    @property
    def m_defined(self) -> bool:
        return not self.bad and self.bid is not None and self.ask is not None and self.bid < self.ask


def _qi_states(rec: np.ndarray, t: int) -> list[_State]:
    """Every F_LAST update with ts_recv <= t is a state (R-B3-F1), in record order."""
    out, bad = [], False
    for r in rec:
        fl = int(r["flags"])
        bad = bad or bool(fl & F_MAYBE_BAD)
        if not fl & F_LAST:
            continue
        if int(r["ts_recv"]) <= t:
            b, a = int(r["bid_px_00"]), int(r["ask_px_00"])
            out.append(_State(int(r["ts_recv"]), None if b == UNDEF else b // 10_000_000,
                              None if a == UNDEF else a // 10_000_000, int(r["bid_sz_00"]), int(r["ask_sz_00"]), bad))
        bad = False
    return out


REJECTED_READINGS = ("shared_ts_in_set", "instant_only", "zero_side_unchecked", "bad_term", "raw_change", "b_of")


def ref_qi1s(rec: np.ndarray, t: int, rejected: str | None = None) -> float | None:
    """F10.7 under R-S3-E06, R-S5-B1, R-S5-B2, R-S7-2 and R-S8-1. `rejected` switches on one overruled reading, for the
    discrimination test only: shared_ts_in_set (old-price states at t_c stay in the set; before R-S3-E06, R-S5-B1),
    instant_only (M_ZL checked at the instant only; R-S5-B2's reading (a)), zero_side_unchecked (a side at 0 is not checked;
    FixCoderA2-2 (a)), bad_term (no bad state from the state as of t - 1 s to t; FeatureCoder2-8), raw_change (change
    detection reads a bad update's raw prices), b_of (AsOfStates.of instead of every_update: last update per ts_recv)."""
    assert rejected is None or rejected in REJECTED_READINGS
    st = _qi_states(rec, t)
    if rejected == "b_of":
        st = [s for k, s in enumerate(st) if k + 1 == len(st) or st[k + 1].ts != s.ts]
    start = t - NS
    k_asof = max((k for k, s in enumerate(st) if s.ts <= start), default=None)
    if k_asof is None:
        return None  # no state as of t - 1 s: the seasoning (R-B3-F2's terms are untouched by R-S8-1)

    def px(s: _State, name: str) -> int | None:
        return None if s.bad and rejected != "raw_change" else getattr(s, name)

    def side(name: str, size: str, zero_up: bool) -> tuple[int, list[_State]]:
        """(q~, the side's state set), from the last change of the side's price."""
        last = max((k for k in range(1, len(st)) if px(st[k], name) != px(st[k - 1], name)), default=None)
        if last is None or st[last].ts < start:
            # READING TF-1, (a), accepted by the lead (TestFix_readings.md)
            # no change at or after t - 1 s: F10.7's states with ts_recv in [t - 1 s, t] and the state as of t - 1 s; all
            # at one price. R-S3-E06 and R-S5-B1 bound the set only at a change, so states tied at exactly t - 1 s stay in
            first = k_asof if st[k_asof].ts < start else min(k for k, s in enumerate(st) if s.ts == start)
            is_zero = False
        else:
            first = last  # the change's own state (R-S3-E06, R-S5-B1)
            if rejected == "shared_ts_in_set":
                first = min(k for k, s in enumerate(st) if s.ts == st[last].ts)
            before, now = px(st[last - 1], name), px(st[last], name)
            went_up = before is None or (now is not None and now > before)  # from undefined: an increase
            went_down = before is None or (now is not None and now < before)  # from undefined: a decrease
            is_zero = st[last].ts > start and (went_up if zero_up else went_down)
        members = st[first:]
        return (0 if is_zero else min(getattr(s, size) for s in members)), members

    (qb, set_b), (qa, set_a) = side("bid", "qb", True), side("ask", "qa", False)
    checked = {"instant_only": [st[-1]],
               "zero_side_unchecked": [st[-1], *([] if qb == 0 else set_b), *([] if qa == 0 else set_a)]}.get(
                   rejected, [st[-1], *set_b, *set_a])
    if not all(s.m_defined for s in checked):
        return None
    if rejected == "bad_term" and any(s.bad for s in st[k_asof:]):
        return None
    return None if qb + qa == 0 else (qb - qa) / (qb + qa)


def ref_cr5(rec: np.ndarray, t: int) -> float | None:
    rows = [r for r in rec if int(r["ts_recv"]) <= t]
    prev = None  # the record carrying the state before the current batch (last F_LAST record)
    batch: list = []
    cb = ca = 0
    for r in rows:
        batch.append(r)
        if not int(r["flags"]) & F_LAST:
            continue
        if prev is not None and t - 5 * 60 * NS < int(r["ts_recv"]):
            dec_b: dict[int, int] = {}
            dec_a: dict[int, int] = {}
            chain = [prev, *batch]
            for x, y in zip(chain, chain[1:]):
                xb, yb = int(x["bid_px_00"]), int(y["bid_px_00"])
                xa, ya = int(x["ask_px_00"]), int(y["ask_px_00"])
                if yb == xb and int(y["bid_sz_00"]) < int(x["bid_sz_00"]):
                    dec_b[xb] = dec_b.get(xb, 0) + int(x["bid_sz_00"]) - int(y["bid_sz_00"])
                elif yb < xb:
                    dec_b[xb] = dec_b.get(xb, 0) + int(x["bid_sz_00"])
                if ya == xa and int(y["ask_sz_00"]) < int(x["ask_sz_00"]):
                    dec_a[xa] = dec_a.get(xa, 0) + int(x["ask_sz_00"]) - int(y["ask_sz_00"])
                elif ya > xa:
                    dec_a[xa] = dec_a.get(xa, 0) + int(x["ask_sz_00"])
            tb: dict[int, int] = {}
            ta: dict[int, int] = {}
            for x in batch:
                if int(x["action"]) == ord("T"):
                    px, sd = int(x["price"]), chr(int(x["side"]))
                    if sd in "AN":
                        tb[px] = tb.get(px, 0) + int(x["size"])
                    if sd in "BN":
                        ta[px] = ta.get(px, 0) + int(x["size"])
            cb += sum(max(0, v - tb.get(p, 0)) for p, v in dec_b.items())
            ca += sum(max(0, v - ta.get(p, 0)) for p, v in dec_a.items())
        prev, batch = r, []
    return None if ca + cb == 0 else (ca - cb) / (ca + cb)


def ref_adapter(rec: np.ndarray, t: int) -> dict[str, float | None]:
    return {"F10_7": ref_qi1s(rec, t), "F10_9": ref_cr5(rec, t)}
