"""Hand cases for the lead's ruling-sheet rulings applied in implementation B (FixCoderB, Stage E.36):
R-S3-E02 (staleness of a ZS or ZM close at F09 window sample points on the wall clock), R-S3-E06 (F10.7's
state set starts at the last change's own state in record order), R-S3-E08 (QI1s invalid unless M_ZL is
defined at the instant; F10.8 skips such a mark). Every expected value is computed by hand in the comments;
each test fails on code 055a6b743dcc (the old value is stated next to the new one)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import barsB36 as bb  # noqa: E402
import bookB36 as bk  # noqa: E402
import calB36 as cal  # noqa: E402
import dayB36 as day  # noqa: E402
from synthB36 import bars, ct, day_inputs, rec  # noqa: E402

S, MS, MIN = 1_000_000_000, 1_000_000, 60_000_000_000
ALL_OPEN = lambda ts: np.ones(len(ts), bool)  # noqa: E731
D = date(2021, 8, 4)  # a Wednesday; previous trade date 2021-08-03
P = date(2021, 8, 3)


# ------------------------------------------------------------------ R-S3-E02 ----
def test_e02_first_mark_after_the_pause_with_a_missing_0830_bar_is_stale_on_the_wall_clock() -> None:
    ax = cal.Axis.for_dates([P, D])
    b = bb.Bars.of(bars([(ct(D, "07:43:00"), 5, 100, 1), (ct(D, "07:44:00"), 5, 101, 1),
                         (ct(D, "08:32:00"), 5, 102, 1)]), ax)  # no bar stamped 08:30 or 08:31
    w = np.array([ct(D, "08:31:00"), ct(D, "07:45:00"), ct(D, "08:32:00"), ct(D, "08:33:00"),
                  ct(D, "08:34:00"), ct(D, "08:35:00")], np.int64)
    p = ax.pos(w)
    assert (ax.wall(p) == w).all()  # 07:45 is the junction's wall instant (E33:F01)
    close, fresh, iid = b.at_pos(p, ax.wall(p))
    # 08:31: the bar is the latest at axis position <= P(08:30) = P(07:45): the 07:44 bar (101).
    #   Wall clock: 07:44 < 08:31 - 2 min = 08:29 -> stale (old axis test: P(07:44) >= P(08:31) - 2 min =
    #   P(07:44) -> fresh, a close 47 wall minutes old; READING R-S3-E02 replaces that test).
    # 07:45 (junction): bar <= P(07:44): 07:44 (101); 07:44 >= 07:43 -> fresh (either clock).
    # 08:32: bar <= P(08:31): 07:44 (101); 07:44 < 08:30 -> stale (either clock).
    # 08:33: bar <= P(08:32): 08:32 (102); fresh. 08:34: 08:32 >= 08:32 -> fresh. 08:35: 08:32 < 08:33 -> stale.
    assert close.tolist() == [101, 101, 101, 102, 102, 102]
    assert fresh.tolist() == [False, True, False, True, True, False]
    assert iid.tolist() == [5] * 6


def test_e02_first_mark_of_the_evening_session_after_the_previous_dates_close_is_stale() -> None:
    ax = cal.Axis.for_dates([P, D])
    p_close = ax.pos(np.array([ct(P, "13:20:00")]))[0]  # P's day session ends 13:20; D's opens 19:00 (on P)
    assert ax.wall(np.array([p_close + MIN]))[0] == ct(P, "19:01:00")
    b = bb.Bars.of(bars([(ct(P, "13:19:00"), 5, 200, 1), (ct(P, "19:01:00"), 5, 201, 1)]), ax)
    p = np.array([p_close + MIN, p_close + 2 * MIN], np.int64)  # wall 19:01 and 19:02 on P
    close, fresh, _ = b.at_pos(p, ax.wall(p))
    # 19:01: bar <= P(19:00) = P(13:20): the 13:19 bar (200); 13:19 < 18:59 -> stale (old: P(13:19) >=
    # P(19:01) - 2 min = P(13:19) -> fresh). 19:02: bar <= P(19:01): 19:01 (201); 19:01 >= 19:00 -> fresh.
    assert close.tolist() == [200, 201] and fresh.tolist() == [False, True]


def test_e02_day_lattice_marks_the_sample_after_the_pause_stale() -> None:
    r = rec([dict(ts=ct(D, "05:00:00"), bid=100, ask=101, bq=1, aq=1)])
    zs = [(ct(D, f"07:{m:02d}:00"), 7, 1300 + m, 1) for m in range(40, 45)]
    zs += [(ct(D, f"08:{m:02d}:00"), 7, 1400 + m, 1) for m in (32, 33, 34)]  # 08:30 and 08:31 missing
    zm = [(ct(D, f"07:{m:02d}:00"), 8, 380 + m, 1) for m in range(40, 45)]
    zm += [(ct(D, f"08:{m:02d}:00"), 8, 480 + m, 1) for m in range(30, 35)]
    raw = day.compute_day(day_inputs(D, r, {"ZS": bars(zs), "ZM": bars(zm)}))
    a = {n: n - int(raw["lat_n"][0]) for n in (-6, -5, -4, -3, -2)}  # n = -4 is 08:31, -5 the junction
    # ZS: n = -4 (08:31) takes the 07:44 bar (1344) and is stale on the wall clock (old: usable);
    # n = -5 (07:45) 07:44 fresh; n = -6 (07:44) the 07:43 bar, fresh; n = -3 (08:32) 07:44 stale on
    # either clock; n = -2 (08:33) the 08:32 bar (1432), fresh.
    assert [int(raw["lat_zs"][a[n]]) for n in (-6, -5, -4, -3, -2)] == [1343, 1344, 1344, 1344, 1432]
    assert [bool(raw["lat_zs_ok"][a[n]]) for n in (-6, -5, -4, -3, -2)] == [True, True, False, False, True]
    # ZM has its 08:30 bar: n = -4 takes it (510), fresh on either clock
    assert int(raw["lat_zm"][a[-4]]) == 510 and bool(raw["lat_zm_ok"][a[-4]])


# ------------------------------------------------------------------ R-S3-E06 ----
def test_e06_old_price_bid_state_sharing_the_change_ts_recv_is_not_in_the_minimum() -> None:
    q = 100 * S
    tau = q - 400 * MS
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=tau, bid=100, ask=102, bq=1, aq=3),   # old price 100, size 1 ...
        dict(ts=tau, bid=99, ask=102, bq=6, aq=3),    # ... then bid_1 falls to 99 at the same ts_recv
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # bid: last change = the fall (a decrease) at tau -> t_c = tau; the set starts at the fall's own state:
    # qb~ = min(6) = 6 (old code: from the first state at tau -> min(1, 6) = 1 -> (1 - 3)/4 = -0.5).
    # ask: no change since q - 3 s -> t_c = q - 1 s; min over as-of(q - 1 s) and later = min(3, 3, 3) = 3.
    assert ok[0] and abs(v[0] - (6 - 3) / 9) < 1e-15


def test_e06_old_price_ask_state_sharing_the_change_ts_recv_is_not_in_the_minimum() -> None:
    q = 100 * S
    tau = q - 400 * MS
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=4, aq=5),
        dict(ts=tau, bid=100, ask=102, bq=4, aq=1),   # old ask price 102, size 1 ...
        dict(ts=tau, bid=100, ask=103, bq=4, aq=7),   # ... then ask_1 rises to 103 (not the zero case)
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # ask: last change = the rise at tau -> t_c = tau, set from the rise's own state: qa~ = 7 (old: 1);
    # bid: no change -> min(4, 4, 4) = 4. New (4 - 7)/11; old (4 - 1)/5 = 0.6.
    assert ok[0] and abs(v[0] - (4 - 7) / 11) < 1e-15


def test_e06_change_exactly_at_q_minus_1s_starts_the_set_at_its_own_state() -> None:
    q = 100 * S
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=4),
        dict(ts=q - 1 * S, bid=100, ask=102, bq=2, aq=4),       # old price at ts_recv = q - 1 s
        dict(ts=q - 1 * S, bid=99, ask=102, bq=8, aq=4),        # the fall, same ts_recv
        dict(ts=q - 500 * MS, bid=99, ask=102, bq=4, aq=4),
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # the fall is at q - 1 s, not in (q - 1 s, q] (not "recent"), and t_c = max(q - 1 s, q - 1 s) is its
    # time: the set starts at the fall's own state -> qb~ = min(8, 4) = 4 (old: min(2, 8, 4) = 2).
    # ask: no change -> min over every state from the first at q - 1 s = 4. New (4 - 4)/8 = 0; old -1/3.
    assert ok[0] and v[0] == 0.0


def test_e06_rise_and_fall_inside_one_ts_recv_start_at_the_fall() -> None:
    q = 100 * S
    tau = q - 400 * MS
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=tau, bid=101, ask=102, bq=1, aq=3),   # rise ...
        dict(ts=tau, bid=100, ask=102, bq=6, aq=3),   # ... and fall at the same ts_recv
    ]))
    v, ok = bk.qi1s(bk.AsOfStates.every_update(st), np.array([q]), ALL_OPEN)
    # last change = the fall at tau; the set starts there: qb~ = 6, qa~ = 3 -> 3/9 (old: min(1, 6) = 1 ->
    # -0.5; test_rulings_b3's case, updated there)
    assert ok[0] and abs(v[0] - 3 / 9) < 1e-15


# ------------------------------------------------------------------ R-S3-E08 ----
def test_e08_qi1s_invalid_at_a_locked_or_crossed_instant() -> None:
    q = 100 * S
    st = bk.build_stream(rec([
        dict(ts=q - 3 * S, bid=100, ask=102, bq=5, aq=3),
        dict(ts=q - 2 * S, bid=101, ask=101, bq=4, aq=2),        # locked
        dict(ts=q + 1 * S, bid=101, ask=102, bq=4, aq=6),        # unlocked: ask rises (not the zero case)
        dict(ts=q + 5 * S, bid=102, ask=101, bq=3, aq=3),        # crossed
    ]))
    s = bk.AsOfStates.every_update(st)
    v, ok = bk.qi1s(s, np.array([q, q + 1500 * MS, q + 7 * S]), ALL_OPEN, front=1)
    # q: locked as of q -> invalid (old: no change in (q - 1 s, q] on either side -> qb~ 4, qa~ 2 -> 1/3)
    assert not ok[0] and v[0] == 0.0
    # q + 1.5 s: mid defined at the instant; bid unchanged since q - 2 s -> min over as-of(q + 0.5 s) (the
    # locked state, 4) and q + 1 s (4) = 4; ask rose at q + 1 s -> t_c = q + 1 s, qa~ = 6 -> (4 - 6)/10
    # under R-S3-E08 alone; READING R-S5-B2 (FixCoderB2): the locked state is in the bid's set -> invalid
    assert not ok[1] and v[1] == 0.0
    # q + 7 s: crossed as of the instant -> invalid (old: qb~ 3, qa~ 3 -> 0.0 valid)
    assert not ok[2]


def test_e08_f10_8_skips_marks_at_a_locked_book() -> None:
    r = rec([dict(ts=ct(D, "09:00:00"), bid=100, ask=101, bq=3, aq=1),
             dict(ts=ct(D, "09:58:00", 500 * MS), bid=100, ask=100, bq=3, aq=1),   # locked (ask falls)
             dict(ts=ct(D, "09:58:10", 500 * MS), bid=100, ask=101, bq=3, aq=1)])  # unlocked (ask rises)
    raw = day.compute_day(day_inputs(D, r))
    m = 85  # t = 10:00: marks 09:55:01 .. 10:00:00
    # marks 09:58:01 .. 09:58:10 (10 marks) see the locked state at the instant -> invalid and skipped;
    # every other mark: bid unchanged since 09:00 (qb~ 3), ask either unchanged or risen within the second
    # (qa~ 1) -> (3 - 1)/4 = 0.5. New: 290 marks, mean 0.5. Old: 300 marks; 09:58:01 had qa~ 0 after the
    # ask fall (QI 1) and 09:58:02..10 had 0.5 -> mean (299 x 0.5 + 1)/300.
    # READING R-S5-B2 (FixCoderB2): the mark 09:58:11 is invalid too (the bid's set starts at as-of
    # 09:58:10, the locked state) -> 289 marks, mean 0.5.
    assert raw["qibar_n"][m] == 289 and raw["qibar5"][m] == 0.5 and raw["qibar_ok"][m]
    assert raw["qi1s_ok"][m] and raw["qi1s"][m] == 0.5  # F10.7 at t = 10:00: unlocked, 0.5
