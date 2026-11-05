"""Hand cases for the lead's B3 rulings applied in implementation B: R-B3-F1 (every F_LAST update is an F10.7
state), R-B3-F3 (OFI and CR5 windows holding a one-sided or bad pair are invalid), R-B3-F4 (F10.10 tests at a
bad state or an undefined pre-trade touch are not computable; F10.11 follows; the windows are invalid)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookB36 as bk  # noqa: E402
import dayB36 as day  # noqa: E402
from synthB36 import ct, day_inputs, rec  # noqa: E402

S, MS = 1_000_000_000, 1_000_000
ALL_OPEN = lambda ts: np.ones(len(ts), bool)  # noqa: E731
D = date(2021, 8, 4)


# ------------------------------------------------------------------ R-B3-F1 ----
def test_f1_updates_sharing_a_ts_recv_all_enter_the_minimum() -> None:
    q = 100 * S
    st = bk.build_stream(rec([
        dict(ts=q - 2 * S, bid=100, ask=102, bq=9, aq=4),
        dict(ts=q - 300 * MS, bid=100, ask=102, bq=2, aq=4),   # u1 and u2 share one ts_recv
        dict(ts=q - 300 * MS, bid=100, ask=102, bq=7, aq=4),
    ]))
    v_all, ok_all = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # no bid change in (q - 1 s, q]: min over the state as of q - 1 s (9) and every state in [q - 1 s, q]
    # (2 and 7) = 2; qa~ = 4 -> (2 - 4)/6. The as-of reading (overruled) would give min(9, 7) = 7 -> 3/11.
    assert ok_all[0] and abs(v_all[0] - (2 - 4) / 6) < 1e-15
    v_asof, _ = bk.qi1s(bk.AsOfStates.of(st), np.array([q]), ALL_OPEN)
    assert abs(v_asof[0] - 3 / 11) < 1e-15


def test_f1_change_inside_one_ts_recv_sets_t_c() -> None:
    q = 100 * S
    tau = q - 400 * MS
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=tau, bid=101, ask=102, bq=1, aq=3),   # rise ...
        dict(ts=tau, bid=100, ask=102, bq=6, aq=3),   # ... and fall at the same ts_recv
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # the most recent change is the fall (a decrease) at tau: t_c = tau. UPDATED for READING R-S3-E06
    # (FixCoderB): the set starts at the fall's own state, so the rise's state at the same ts_recv is out ->
    # qb~ = 6 (R-B3-F1 alone gave min(1, 6) = 1 -> -0.5); ask unchanged -> qa~ = 3 -> (6 - 3)/9
    assert ok[0] and abs(v[0] - 3 / 9) < 1e-15


def test_f1_a_bad_update_followed_at_the_same_ts_recv_makes_qi1s_invalid() -> None:
    q = 100 * S
    st = bk.build_stream(rec([
        dict(ts=q - 2 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 500 * MS, bid=100, ask=102, bq=5, aq=3, bad=True),  # its own batch: a bad state
        dict(ts=q - 500 * MS, bid=100, ask=102, bq=5, aq=3),
    ]))
    _, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    assert not ok[0]  # the good state after the bad update is a change from undefined: 0 + 0 (READING R-S8-1 (ii))


def test_f1_qibar5_counts_the_earlier_same_ts_update() -> None:
    r = rec([dict(ts=ct(D, "09:00:00"), bid=100, ask=101, bq=3, aq=1),
             dict(ts=ct(D, "09:59:30"), bid=100, ask=101, bq=1, aq=1),    # u1: qb 1
             dict(ts=ct(D, "09:59:30"), bid=100, ask=101, bq=3, aq=1)])   # u2: back to 3, same ts_recv
    raw = day.compute_day(day_inputs(D, r))
    # marks 09:59:30 and 09:59:31 have u1 in [q - 1 s, q]: qb~ = 1 -> QI1s 0; the other 298 marks 0.5
    assert raw["qibar_n"][85] == 300 and abs(raw["qibar5"][85] - 149 / 300) < 1e-15


# ------------------------------------------------------------------ R-B3-F3 ----
def _one_sided_day() -> dict:
    q = dict(ask=101, bq=2, aq=2)
    r = rec([dict(ts=ct(D, "09:50:00"), bid=100, **q),
             dict(ts=ct(D, "09:57:00"), act="C", side="B", px=100, sz=2, bid=None, ask=101, aq=2),
             dict(ts=ct(D, "09:58:00"), act="A", side="B", px=100, sz=2, bid=100, **q),
             dict(ts=ct(D, "10:01:00"), act="C", side="A", px=101, sz=1, bid=100, ask=101, bq=2, aq=1)])
    return day.compute_day(day_inputs(D, r))


def test_f3_ofi_window_holding_a_one_sided_pair_is_invalid() -> None:
    raw = _one_sided_day()
    m = 85  # 10:00: (09:55, 10:00] holds the pairs into and out of the one-sided state
    assert raw["ofi_zero5"][m] == 2 and not raw["ofi_ok5"][m]
    # (09:58, 10:03]: 10:01's term only: bid 2 - 2 = 0; ask -qa_n + qa_{n-1} = -1 + 2 -> e = +1
    assert raw["ofi_ok5"][m + 3] and raw["ofi5"][m + 3] == 1
    assert not raw["ofi_ok15"][m + 3]  # (09:48, 10:03] still holds them


def test_f3_cr5_window_holding_a_one_sided_pair_is_invalid() -> None:
    raw = _one_sided_day()
    m = 85
    assert raw["cr_nc5"][m] == 2 and not raw["cr_ok"][m]
    # (09:58, 10:03]: only 10:01's batch (ask 2 -> 1, a removal of 1); Ca = 1, Cb = 0
    assert raw["cr_ok"][m + 3] and raw["ca5"][m + 3] == 1 and raw["cb5"][m + 3] == 0


def test_f3_bad_batch_pair_flags_its_batch() -> None:
    rows = [dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
            dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=8, aq=5, bad=True),
            dict(ts=3 * S, act="C", side="B", px=100, sz=1, bid=100, ask=101, bq=7, aq=5),
            dict(ts=4 * S, act="C", side="B", px=100, sz=1, bid=100, ask=101, bq=6, aq=5)]
    cb, _, _, nc = bk.batch_removals(bk.build_stream(rec(rows)), with_nc=True)
    # batch 1 is bad; batch 2 starts from the bad update's state; batch 3 is computable (Cb = 1)
    assert nc.tolist() == [False, True, True, False] and cb.tolist()[3] == 1


# ------------------------------------------------------------------ R-B3-F4 ----
def test_f4_sweep_tests_at_a_bad_state_or_an_undefined_pre_trade_touch() -> None:
    rows = [
        dict(ts=1 * S, te=1, bid=100, ask=101, bq=5, aq=3, bad=True),                 # bad before-state
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),
        dict(ts=3 * S, te=3, bid=100, ask=102, bq=5, aq=4),
        dict(ts=4 * S, te=4, act="T", side="B", px=102, sz=4, bid=100, ask=103, bq=5, aq=1, bad=True),
        dict(ts=5 * S, te=5, bid=None, ask=103, aq=1),                                # bid undefined
        dict(ts=6 * S, te=6, act="T", side="B", px=103, sz=1, bid=None, ask=104, aq=2),
        dict(ts=7 * S, te=7, bid=100, ask=104, bq=1, aq=2),
        dict(ts=8 * S, te=8, act="T", side="B", px=104, sz=2, bid=100, ask=105, bq=1, aq=2),  # computable
        dict(ts=9 * S, te=9, bid=100, ask=105, bq=1, aq=2),  # closing record of the last set (R-S5-A3)
    ]
    sw = bk.sweeps(bk.build_stream(rec(rows)))
    assert sw.nc.tolist() == [True, True, True, False]
    assert sw.buy.tolist() == [False, False, False, True] and not sw.sell.any()
    assert sw.counts["sets_not_computable"] == 3


def test_f4_refill_after_a_not_computable_set_is_not_computable() -> None:
    rows = [
        dict(ts=1 * S, te=1, bid=100, ask=101, bq=5, aq=3, bad=True),
        dict(ts=2 * S, te=2, act="T", side="B", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),  # nc set
        dict(ts=2 * S + 50 * MS, te=3, act="A", side="A", px=101, sz=2, bid=100, ask=101, bq=5, aq=2),
        dict(ts=3 * S, te=4, act="A", side="A", px=100, sz=1, bid=99, ask=100, bq=1, aq=1),   # > 100 ms
    ]
    st = bk.build_stream(rec(rows))
    sw = bk.sweeps(st)
    t, side, cnt, nc_t = bk.refills(st, sw, with_nc=True)
    assert len(t) == 0 and nc_t.tolist() == [2 * S + 50 * MS] and cnt["refill_tests_not_computable"] == 1


def test_f4_sw15_and_rf15_windows_holding_a_not_computable_test_are_invalid() -> None:
    r = rec([dict(ts=ct(D, "09:50:00"), te=1, bid=100, ask=101, bq=5, aq=3, bad=True),
             dict(ts=ct(D, "09:51:00"), te=2, act="T", side="B", px=101, sz=3, bid=100, ask=102, bq=5, aq=4),
             dict(ts=ct(D, "09:51:00", 50 * MS), te=3, act="A", side="A", px=101, sz=2, bid=100, ask=101,
                  bq=5, aq=2)])
    raw = day.compute_day(day_inputs(D, r))
    m = 85  # (09:45, 10:00] holds the set and the refill test
    assert raw["sw_nc15"][m] == 1 and not raw["sw_ok"][m] and not raw["rf_ok"][m]
    assert raw["sw_ok"][m + 7] and raw["rf_ok"][m + 7]  # (09:52, 10:07] holds neither
