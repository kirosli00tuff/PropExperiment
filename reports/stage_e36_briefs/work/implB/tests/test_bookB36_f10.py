"""Hand cases for the F10 record machinery of implementation B (bookB36): OFI terms (F10.1-F10.3), QI1s
(F10.7, LT12 rise-then-fall), F10.9 removals (LT12 both placements of a post-fill reduction), F10.10 sweeps,
F10.11 refills. Every expected value is computed by hand in the comments."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookB36 as bk  # noqa: E402
from synthB36 import rec  # noqa: E402

S = 1_000_000_000
MS = 1_000_000
ALL_OPEN = lambda ts: np.ones(len(ts), bool)  # noqa: E731


# ------------------------------------------------------------------ OFI ----
def test_ofi_terms_by_hand() -> None:
    r = rec([
        dict(ts=1 * S, bid=100, ask=101, bq=5, aq=6),
        dict(ts=2 * S, bid=100, ask=101, bq=7, aq=6),   # e = 7 - 5 - 6 + 6 = 2
        dict(ts=3 * S, bid=101, ask=102, bq=3, aq=4),   # e = 3 - 0 - 0 + 6 = 9
        dict(ts=4 * S, bid=None, ask=102, aq=4),        # one-sided: pair contributes 0
        dict(ts=5 * S, bid=100, ask=101, bq=2, aq=1),   # predecessor one-sided: 0
        dict(ts=6 * S, bid=101, ask=101, bq=2, aq=5),   # locked allowed: e = 2 - 0 - 5 + 1 = -2
        dict(ts=7 * S, bid=101, ask=102, bq=2, aq=5, bad=True),  # bad state: 0
    ])
    e, ok = bk.ofi_terms(bk.build_stream(r))
    assert e.tolist() == [0, 2, 9, 0, 0, -2, 0]
    assert ok.tolist() == [False, True, True, False, False, True, False]


# ------------------------------------------------------------------ QI1s (F10.7, LT12) ----
def _qi_stream() -> bk.AsOfStates:
    t = 100 * S
    return bk.AsOfStates.of(bk.build_stream(rec([
        dict(ts=t - 2000 * MS, bid=100, ask=102, bq=10, aq=5),
        dict(ts=t - 500 * MS, bid=101, ask=102, bq=3, aq=5),    # bid rises
        dict(ts=t - 200 * MS, bid=100, ask=102, bq=8, aq=5),    # ... and falls back (old orders at 100)
        dict(ts=t - 100 * MS, bid=100, ask=102, bq=6, aq=4),
        dict(ts=t + 1000 * MS, bid=None, ask=102, aq=4),        # bid side empties
        dict(ts=t + 1500 * MS, bid=99, ask=102, bq=4, aq=4),    # from undefined: counts as an increase
    ])))


def test_qi1s_rise_then_fall_second_takes_the_min_since_the_fall() -> None:
    s = _qi_stream()
    t = 100 * S
    q = np.array([t, t - 300 * MS, t + 1600 * MS], np.int64)
    val, ok = bk.qi1s(s, q, ALL_OPEN)
    # q = t: bid's last change (the fall at t - 0.2 s) is a decrease -> qb~ = min(8, 6) = 6 (not 0);
    # ask unchanged since t - 2 s -> qa~ = min over as-of(t - 1 s)..t = min(5, 5, 5, 4) = 4 -> 2/10
    assert ok[0] and abs(val[0] - 0.2) < 1e-15
    # q = t - 0.3 s: last bid change is the rise at t - 0.5 s -> qb~ = 0; qa~ = min(5, 5) = 5 -> -1
    assert ok[1] and val[1] == -1.0
    # q = t + 1.6 s: the bid came back from undefined at t + 1.5 s (an increase) -> 0; qa~ = 4 -> -1 before
    # R-S5-B2; now invalid: the ask is unchanged, so its set starts at as-of(t + 0.6 s) and holds the
    # one-sided state at t + 1.0 s (no mid). The from-undefined rule with a valid value: test_rulings_s5.
    assert not ok[2] and val[2] == 0.0


def test_qi1s_invalid_when_both_seasoned_sizes_are_zero_or_state_bad() -> None:
    t = 10 * S
    s = bk.AsOfStates.of(bk.build_stream(rec([
        dict(ts=t - 3 * S, bid=100, ask=103, bq=1, aq=1),
        dict(ts=t - 400 * MS, bid=101, ask=102, bq=2, aq=2),    # bid up and ask down: both seasoned 0
        dict(ts=t + 1 * S, bid=101, ask=102, bq=2, aq=2, bad=True),
        dict(ts=t + 3 * S, bid=101, ask=102, bq=2, aq=2),
    ])))
    val, ok = bk.qi1s(s, np.array([t, t + 1500 * MS, t + 5 * S], np.int64), ALL_OPEN)
    assert not ok[0]  # qb~ + qa~ = 0
    assert not ok[1]  # the state as of q is bad (READING R-S3-E08; R-S8-1 overruled the FeatureCoder2-8 bad term)
    assert ok[2] and val[2] == 0.0  # no change in (q - 1 s, q]: min 2 vs min 2


# ------------------------------------------------------------------ F10.9 (LT12) ----
def _removals(rows: list[dict]) -> tuple[list[int], list[int]]:
    cb, ca, _ = bk.batch_removals(bk.build_stream(rec(rows)))
    return cb.tolist(), ca.tolist()


def test_post_fill_reduction_on_the_t_record_or_a_later_c_record_gives_the_same_removal() -> None:
    before = dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5)
    # (a) the T record carries the post-fill reduction (10 -> 6), then a cancel of 2 (6 -> 4)
    on_t = [before,
            dict(ts=2 * S, act="T", side="A", px=100, sz=4, bid=100, ask=101, bq=6, aq=5, last=False),
            dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=4, aq=5)]
    # (b) the T record leaves the book unchanged; a later C record of the batch reduces it (10 -> 6)
    on_c = [before,
            dict(ts=2 * S, act="T", side="A", px=100, sz=4, bid=100, ask=101, bq=10, aq=5, last=False),
            dict(ts=2 * S, act="C", side="B", px=100, sz=4, bid=100, ask=101, bq=6, aq=5, last=False),
            dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=4, aq=5)]
    # D_b(100) = 4 + 2 = 6 in both; T_b(100) = 4 (side A) -> Cb = max(0, 6 - 4) = 2 for batch 1
    assert _removals(on_t) == ([0, 2], [0, 0])
    assert _removals(on_c) == ([0, 2], [0, 0])


def test_removal_rules_price_fall_side_n_and_side_b() -> None:
    # touch price fell from 100: the whole previous size (3) is the decrease; filled by side A -> 0
    assert _removals([dict(ts=1 * S, bid=100, ask=101, bq=3, aq=5),
                      dict(ts=2 * S, act="T", side="A", px=100, sz=3, bid=99, ask=101, bq=7, aq=5)])[0] == [0, 0]
    # side N at the bid is a fill too (FixVerify F8): 10 -> 8 with a side-N trade of 2 -> 0
    assert _removals([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                      dict(ts=2 * S, act="T", side="N", px=100, sz=2, bid=100, ask=101, bq=8, aq=5)])[0] == [0, 0]
    # side B prints are attributed to the ask only: the bid decrease of 2 is a removal
    assert _removals([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                      dict(ts=2 * S, act="T", side="B", px=100, sz=2, bid=100, ask=101, bq=8, aq=5)])[0] == [0, 2]
    # ask rose from 101: previous ask size 5 removed, minus side-B fills of 1 at 101 -> Ca = 4
    assert _removals([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                      dict(ts=2 * S, act="T", side="B", px=101, sz=1, bid=100, ask=102, bq=10, aq=9)])[1] == [0, 4]
    # no carry across batches: a fill in batch 1 does not absorb a cancel in batch 2
    assert _removals([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                      dict(ts=2 * S, act="T", side="A", px=100, sz=3, bid=100, ask=101, bq=10, aq=5),
                      dict(ts=3 * S, act="C", side="B", px=100, sz=3, bid=100, ask=101, bq=7, aq=5)])[0] == [0, 0, 3]


def test_removal_pairs_with_one_sided_bad_or_skipped_states_contribute_zero() -> None:
    rows = [dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
            dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=None, bq=8),       # one-sided
            dict(ts=3 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=6, aq=5, bad=True),
            dict(ts=4 * S, act="C", side="B", px=100, sz=1, bid=100, ask=101, bq=5, aq=5),  # after a bad state
            dict(ts=5 * S, act="C", side="B", px=100, sz=1, bid=100, ask=101, bq=4, aq=5)]
    cb, _, cnt = bk.batch_removals(bk.build_stream(rec(rows)))
    assert cb.tolist() == [0, 0, 0, 0, 1]
    # pairs (0,1) and (1,2) touch the one-sided state (counted there first); (2,3) starts from the bad state
    assert cnt["pairs_zero_one_sided"] == 2 and cnt["pairs_zero_bad"] == 1
    st = bk.build_stream(rec(rows[:1] + rows[4:]))
    cb2, _, cnt2 = bk.batch_removals(st, rec_interval=np.array([0, 1]))  # pause between the records
    assert cb2.tolist() == [0, 0] and cnt2["pairs_zero_skip"] == 1


# ------------------------------------------------------------------ F10.10 / F10.11 ----
def _sweep_rows() -> list[dict]:
    return [
        dict(ts=1 * S, te=1, bid=100, ask=101, bq=5, aq=3),
        # trade set at ts_event 2: buys 3 at 101; the batch end shows ask 102 > 101 -> buy sweep of 101
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=3, bid=100, ask=101, bq=5, aq=3, last=False),
        dict(ts=2 * S, te=2, act="C", side="A", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),
        # 50 ms later an add at 101 on the ask makes 101 the touch again: a refill on the ask
        dict(ts=2 * S + 50 * MS, te=3, act="A", side="A", px=101, sz=2, bid=100, ask=101, bq=5, aq=2),
        # sell set at ts_event 4 empties the bid side entirely -> sell sweep of 100
        dict(ts=3 * S, te=4, act="T", side="A", px=100, sz=5, bid=None, ask=101, aq=2),
        # 150 ms later an add at 100 on the bid: outside the 100 ms refill window
        dict(ts=3 * S + 150 * MS, te=5, act="A", side="B", px=100, sz=1, bid=100, ask=101, bq=1, aq=2),
        # a trade that leaves the touch in place is not a sweep
        dict(ts=4 * S, te=6, act="T", side="B", px=101, sz=1, bid=100, ask=101, bq=1, aq=1),
        # the closing record of the last set (READING R-S5-A3: a set with none is not counted)
        dict(ts=5 * S, te=7, bid=100, ask=101, bq=1, aq=1),
    ]


def test_sweeps_and_refills_by_hand() -> None:
    st = bk.build_stream(rec(_sweep_rows()))
    sw = bk.sweeps(st)
    assert sw.counts["sets"] == 3
    assert sw.buy.tolist() == [True, False, False] and sw.sell.tolist() == [False, True, False]
    assert sw.ask_p[0] == 101 * 10_000_000 and sw.bid_p[1] == 100 * 10_000_000
    t, side, cnt = bk.refills(st, sw)
    assert t.tolist() == [2 * S + 50 * MS] and side.tolist() == [1]
    assert cnt["refills_ask"] == 1 and cnt["refills_bid"] == 0


def test_sweep_sets_are_maximal_runs_of_one_ts_event() -> None:
    rows = _sweep_rows()[:3] + [
        dict(ts=5 * S, te=9, bid=100, ask=102, bq=5, aq=4),
        # ts_event 2 recurs after another ts_event: a new set (E33:F10, maximal runs); no touch change
        dict(ts=6 * S, te=2, act="T", side="B", px=102, sz=1, bid=100, ask=102, bq=5, aq=3),
        dict(ts=7 * S, te=10, bid=100, ask=102, bq=5, aq=3)]  # its closing record (READING R-S5-A3)
    sw = bk.sweeps(bk.build_stream(rec(rows)))
    assert sw.counts["sets"] == 2 and sw.buy.tolist() == [True, False]


def test_opening_set_compared_with_a_pre_open_state_is_not_evaluated() -> None:
    st = bk.build_stream(rec(_sweep_rows()[:3]))
    sw = bk.sweeps(st, rec_interval=np.array([-1, 0, 0]))  # the before-record lies in closed time
    assert len(sw.buy) == 0 and sw.counts["sets_not_evaluated_skip"] == 1
