"""Hand cases for lead ruling R-S8-1 applied in implementation B (FixCoderB3, Stage E.36, lead session 8).

R-S8-1 (i): QI1s's validity on bad states is the instant and every state of either side's set, from the
change's own state (or the state as of q - 1 s when there was no change) through the state as of q. A bad state
before the change, outside both sets, does not invalidate. FeatureCoder2-8's closed-time, other-id and
no-state-as-of-q-1s terms stay (R-B3-F2).
R-S8-1 (ii): a bad update's bid_1 and ask_1 are undefined in change detection: the first good state after it is
a change from undefined, an increase for bid_1 and a decrease for ask_1, so both sides are 0 and the mark is
invalid by qb~ + qa~ = 0 where no later change intervenes.

Every expected value is computed by hand in the comments, before any run. Shapes follow work/B4_synth.md r3.4 b.
Which group fails on code eee7b1119e28 (hand expectation, checked by the run logged in FixCoderB3_progress.md):
(a), (b), (c-later) fail; (c), (c-pins), (d), (e) pass, because the old bad term also made (c) invalid."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookB36 as bk  # noqa: E402
from synthB36 import rec  # noqa: E402

S, MS = 1_000_000_000, 1_000_000
Q = 100 * S
ALL_OPEN = lambda ts: np.ones(len(ts), bool)  # noqa: E731


def _qi(rows: list[dict], mask=ALL_OPEN, front: int | None = 1) -> tuple[float, bool]:  # noqa: ANN001
    s = bk.AsOfStates.every_update(bk.build_stream(rec(rows)))
    v, ok = bk.qi1s(s, np.array([Q]), mask, front=front)
    return float(v[0]), bool(ok[0])


# ------------------------------------------------------------------ (a) ----
def test_a_bad_update_as_of_q_minus_1s_outside_both_sets_gives_minus_1() -> None:
    v, ok = _qi([
        dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=30),
        dict(ts=Q - 1300 * MS, bid=100, ask=102, bq=5, aq=30, bad=True),  # the state as of q - 1 s
        dict(ts=Q - 800 * MS, bid=100, ask=102, bq=5, aq=30),   # first good state: the state before the change
        dict(ts=Q - 300 * MS, bid=101, ask=103, bq=2, aq=38),   # bid up: qb~ = 0; ask up: its set starts here
        dict(ts=Q - 200 * MS, bid=101, ask=103, bq=2, aq=38),
        dict(ts=Q - 100 * MS, bid=101, ask=103, bq=2, aq=45),
    ])
    # qb~ = 0, qa~ = min(38, 38, 45) = 38 -> (0 - 38)/38 = -1, valid. Old code: invalid (bad term of clean).
    assert ok and v == -1.0


# ------------------------------------------------------------------ (b) ----
def test_b_bad_batch_inside_the_second_outside_both_sets_gives_plus_1() -> None:
    v, ok = _qi([
        dict(ts=Q - 3 * S, bid=100, ask=102, bq=7, aq=4),
        dict(ts=Q - 700 * MS, last=False, bad=True, bid=100, ask=102, bq=7, aq=4),  # a bad batch of two records
        dict(ts=Q - 700 * MS, bid=100, ask=102, bq=7, aq=4),
        dict(ts=Q - 600 * MS, bid=100, ask=102, bq=7, aq=4),    # first good state: the state before the change
        dict(ts=Q - 438 * MS, bid=99, ask=101, bq=13, aq=6),    # ask down: qa~ = 0; bid down: its set starts here
        dict(ts=Q - 200 * MS, bid=99, ask=101, bq=10, aq=6),
    ])
    # qb~ = min(13, 10) = 10, qa~ = 0 -> (10 - 0)/10 = +1, valid. Old code: invalid (bad term of clean).
    assert ok and v == 1.0


# ------------------------------------------------------------------ (c) ----
def test_c_bad_update_then_first_good_state_and_no_later_change_is_invalid_with_both_sides_zero() -> None:
    before = dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3)
    after = dict(ts=Q - 300 * MS, bid=100, ask=102, bq=5, aq=3)
    streams = [
        # (1) the bad update's raw prices equal the good state's: no raw change at all
        [before, dict(ts=Q - 600 * MS, bid=100, ask=102, bq=5, aq=3, bad=True), after],
        # (2) raw prices higher: read raw, the bid falls (min 5) and the ask falls (0) -> +1 (the +1 of r3.4 b)
        [before, dict(ts=Q - 600 * MS, bid=101, ask=103, bq=5, aq=3, bad=True), after],
        # (3) raw prices lower, and the bad update is the state as of q - 1 s: read raw, the bid rises (0) and the
        # ask rises (min 3) -> -1
        [before, dict(ts=Q - 1300 * MS, bid=99, ask=101, bq=5, aq=3, bad=True), after],
    ]
    for rows in streams:
        v, ok = _qi(rows)
        # undefined -> 100 is an increase of bid_1 (qb~ = 0), undefined -> 102 a decrease of ask_1 (qa~ = 0):
        # qb~ + qa~ = 0 -> invalid. Old code: invalid too, through the bad term of clean.
        assert not ok and v == 0.0


def test_c_later_change_on_one_side_keeps_the_other_side_at_zero_and_the_mark_valid() -> None:
    head = [dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),
            dict(ts=Q - 600 * MS, bid=100, ask=102, bq=5, aq=3, bad=True),
            dict(ts=Q - 500 * MS, bid=100, ask=102, bq=5, aq=3)]    # first good state: both sides 0 so far
    # bid falls later: qb~ = 8; ask still 0 from undefined -> (8 - 0)/8 = +1. Old code: invalid.
    v, ok = _qi([*head, dict(ts=Q - 200 * MS, bid=99, ask=102, bq=8, aq=3)])
    assert ok and v == 1.0
    # ask rises later: qa~ = 9; bid still 0 from undefined -> (0 - 9)/9 = -1. Old code: invalid.
    v, ok = _qi([*head, dict(ts=Q - 200 * MS, bid=100, ask=103, bq=5, aq=9)])
    assert ok and v == -1.0


def test_c_pin_first_good_state_at_or_before_q_minus_1s_is_not_a_recent_change() -> None:
    # bad and first good state both before the state as of q - 1 s's second: no change in (q - 1 s, q]:
    # qb~ = 5, qa~ = 3 -> 2/8. Valid on both codes.
    v, ok = _qi([dict(ts=Q - 5 * S, bid=100, ask=102, bq=5, aq=3),
                 dict(ts=Q - 4 * S, bid=100, ask=102, bq=5, aq=3, bad=True),
                 dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3)])
    assert ok and v == 0.25
    # first good state at exactly q - 1 s: outside (q - 1 s, q], so no zero; its own state starts the sets:
    # 2/8 again. Valid on both codes.
    v, ok = _qi([dict(ts=Q - 5 * S, bid=100, ask=102, bq=5, aq=3),
                 dict(ts=Q - 2 * S, bid=100, ask=102, bq=5, aq=3, bad=True),
                 dict(ts=Q - 1 * S, bid=100, ask=102, bq=5, aq=3)])
    assert ok and v == 0.25


def test_c_bad_update_as_the_first_state_of_the_stream_also_reads_as_undefined() -> None:
    # state 0 is bad; the first good state in the second is a change from undefined on both sides: 0 + 0, invalid
    v, ok = _qi([dict(ts=Q - 2 * S, bid=100, ask=102, bq=5, aq=3, bad=True),
                 dict(ts=Q - 500 * MS, bid=100, ask=102, bq=5, aq=3)])
    assert not ok and v == 0.0


# ------------------------------------------------------------------ (d), pin of R-S5-B2 ----
def test_d_pin_a_bad_state_inside_a_set_is_invalid() -> None:
    streams = [
        # (1) the bad state is the state as of q, so it is in both sets; no price change anywhere
        [dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),
         dict(ts=Q - 500 * MS, bid=100, ask=102, bq=5, aq=3, bad=True)],
        # (2) the bid rose in the second and the state as of q, inside the bid's set, is bad
        [dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),
         dict(ts=Q - 800 * MS, bid=101, ask=102, bq=4, aq=3),
         dict(ts=Q - 400 * MS, bid=101, ask=102, bq=4, aq=3, bad=True)],
        # (3) bad from the state as of q - 1 s through the state as of q
        [dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),
         dict(ts=Q - 1500 * MS, bid=100, ask=102, bq=5, aq=3, bad=True),
         dict(ts=Q - 200 * MS, bid=100, ask=102, bq=5, aq=3, bad=True)],
    ]
    for rows in streams:
        v, ok = _qi(rows)
        assert not ok and v == 0.0  # M_ZL is not defined at a state of the sets. Invalid on both codes.


# ------------------------------------------------------------------ (e), pins of R-B3-F2 ----
_IN_SECOND = [dict(ts=Q - 5 * S, bid=100, ask=102, bq=5, aq=3),
              dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),   # the state as of q - 1 s
              dict(ts=Q - 500 * MS, bid=100, ask=102, bq=4, aq=3),
              dict(ts=Q - 200 * MS, bid=100, ask=102, bq=4, aq=2)]
_OUTSIDE_SETS = [dict(ts=Q - 3 * S, bid=100, ask=102, bq=5, aq=3),  # the state as of q - 1 s
                 dict(ts=Q - 300 * MS, bid=101, ask=103, bq=2, aq=9)]  # both change: the first state is in no set


def _closed_at(t: int):  # noqa: ANN202
    return lambda ts: ts != t


def _with_id(rows: list[dict], k: int, iid: int) -> list[dict]:
    return [{**r, "iid": iid} if j == k else r for j, r in enumerate(rows)]


def test_e_pin_closed_time_term() -> None:
    # control: qb~ = min(5, 4, 4) = 4, qa~ = min(3, 3, 2) = 2 -> 2/6
    v, ok = _qi(_IN_SECOND)
    assert ok and abs(v - 1 / 3) < 1e-15
    # a closed state before the state as of q - 1 s changes nothing
    v, ok = _qi(_IN_SECOND, mask=_closed_at(Q - 5 * S))
    assert ok and abs(v - 1 / 3) < 1e-15
    # closed inside the second, closed at the state as of q - 1 s: invalid
    assert not _qi(_IN_SECOND, mask=_closed_at(Q - 500 * MS))[1]
    assert not _qi(_IN_SECOND, mask=_closed_at(Q - 3 * S))[1]
    # the term still reaches a state before the change, outside both sets, unlike the overruled bad term.
    # Control: qb~ = 0 (bid up), qa~ = 9 (ask up) -> -1
    v, ok = _qi(_OUTSIDE_SETS)
    assert ok and v == -1.0
    assert not _qi(_OUTSIDE_SETS, mask=_closed_at(Q - 3 * S))[1]


def test_e_pin_other_id_term() -> None:
    # another id before the state as of q - 1 s changes nothing: 2/6
    v, ok = _qi(_with_id(_IN_SECOND, 0, 2))
    assert ok and abs(v - 1 / 3) < 1e-15
    # another id inside the second, or at the state as of q - 1 s: invalid
    assert not _qi(_with_id(_IN_SECOND, 2, 2))[1]
    assert not _qi(_with_id(_IN_SECOND, 1, 2))[1]
    # the term still reaches a state before the change, outside both sets; without ``front`` no id test: -1
    assert not _qi(_with_id(_OUTSIDE_SETS, 0, 2))[1]
    v, ok = _qi(_with_id(_OUTSIDE_SETS, 0, 2), front=None)
    assert ok and v == -1.0


def test_e_pin_no_state_as_of_q_minus_1s_term() -> None:
    rows = [dict(ts=Q - 500 * MS, bid=100, ask=102, bq=5, aq=3),
            dict(ts=Q - 200 * MS, bid=99, ask=102, bq=4, aq=3)]
    assert not _qi(rows)[1]
    # control with an earlier state: bid fell -> qb~ = 4; ask unchanged -> qa~ = 3 -> 1/7
    v, ok = _qi([dict(ts=Q - 2 * S, bid=100, ask=102, bq=5, aq=3), *rows])
    assert ok and abs(v - 1 / 7) < 1e-15
