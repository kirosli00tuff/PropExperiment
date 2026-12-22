"""S1, the noise band with a VWAP stop (strategies/s1_nq_noise_vwap.py), by hand counts.

Synthetic bars only, built in this file (no market data, no gateway, no ledger, no trial). Dates 0..13 are
flat at 10000, so every band is [10000, 10000] (m_t = 0) unless a test says otherwise; date 14 is the test
date. Bars: one per session minute sm = 0..1379 (17:00 CT is 0), open = the previous minute's close, high =
close + 1, low = close - 1, volume 1, so typical price = close and VWAP = the mean close from the open bar
(sm 930, 08:30). Mark t (clock 540 + 30 i) has its decision bar at sm 959 + 30 i (i = 0 is 09:00, i = 11 is
14:30); the force-exit decision bar is sm 1319 (14:59). Offsets inside a date equal sm when no bar is
dropped.
"""

from __future__ import annotations

import runpy
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
NS = runpy.run_path(str(REPO / "strategies" / "s1_nq_noise_vwap.py"))
SPEC = NS["SPEC"]
PARAMS = {k: v["default"] for k, v in SPEC["params"].items()}
generate = NS["generate"]

NS_PER_MIN = 60_000_000_000
CST = 360  # UTC minus CT in winter, minutes
DAY_BASE = 20_000
HIST_DAYS = 14
TEST_DAY = HIST_DAYS
BASE = 10_000
OPEN_SM = 930  # 08:30 CT
FORCE = 1319  # 14:59 CT, the force-exit decision bar
MARKS = [959 + 30 * i for i in range(12)]  # decision bars of 09:00, 09:30, ..., 14:30
Bars = dict[str, np.ndarray]


def build_bars(
    n_days: int,
    close_fn: Callable[[int, int], int],
    *,
    volume_fn: Callable[[int, int], int] | None = None,
    drop: Callable[[int, int], bool] | None = None,
) -> Bars:
    names = ("ts_event", "close", "open", "volume", "trade_day", "ct_minute")
    cols: dict[str, list[int]] = {k: [] for k in names}
    sm0_utc = (1020 + CST) % 1440
    for day in range(n_days):
        prev: int | None = None
        for sm in range(1380):
            close = close_fn(day, sm)
            if drop is None or not drop(day, sm):
                cols["ts_event"].append(((DAY_BASE + day) * 1440 + sm0_utc + sm) * NS_PER_MIN)
                cols["close"].append(close)
                cols["open"].append(close if prev is None else prev)
                cols["volume"].append(1 if volume_fn is None else volume_fn(day, sm))
                cols["trade_day"].append(DAY_BASE + day)
                cols["ct_minute"].append((sm + 1020) % 1440)
            prev = close
    close_a = np.array(cols["close"], dtype=np.int64)
    return {
        "ts_event": np.array(cols["ts_event"], dtype=np.int64),
        "open": np.array(cols["open"], dtype=np.int64),
        "high": close_a + 1,
        "low": close_a - 1,
        "close": close_a,
        "volume": np.array(cols["volume"], dtype=np.int64),
        "trade_day": np.array(cols["trade_day"], dtype=np.int32),
        "ct_minute": np.array(cols["ct_minute"], dtype=np.int16),
    }


def by_mark(levels: dict[int, int], mirror: bool = False) -> Callable[[int, int], int]:
    """Date 14 holds levels[i] from mark i's decision bar up to the next mark's (10000 before mark 0 and
    wherever no level is set before it); the other dates stay at 10000. mirror: price 20000 - level."""

    def close(day: int, sm: int) -> int:
        if day != TEST_DAY:
            return BASE
        current = BASE
        for i in sorted(levels):
            if MARKS[i] <= sm:
                current = levels[i]
        return 2 * BASE - current if mirror else current

    return close


def run(bars: Bars, **override: int) -> Bars:
    return generate(bars, {**PARAMS, **override})


def day_flags(bars: Bars, sig: Bars, key: str) -> list[int]:
    """Offsets inside the test date of the True bars of one signal."""
    idx = np.flatnonzero(bars["trade_day"] == DAY_BASE + TEST_DAY)
    return np.flatnonzero(sig[key][idx[0] : idx[-1] + 1]).tolist()


def exits_of(bars: Bars, sig: Bars) -> list[int]:
    return day_flags(bars, sig, "exit")


def only_exit_marks(bars: Bars, sig: Bars) -> list[int]:
    """The exit-flag offsets before the force-exit decision bar."""
    return [i for i in exits_of(bars, sig) if i < FORCE]


SIDES = [("entry_long", "entry_short", False), ("entry_short", "entry_long", True)]


# ---------------------------------------------------------------------------- spec ----
def test_spec_is_the_registered_s1_configuration() -> None:
    assert SPEC["hypothesis_id"] == "s1_nq_noise_vwap"
    assert (SPEC["root"], SPEC["bar_minutes"], SPEC["session"], SPEC["contracts"]) == ("NQ", 1, "globex", 1)
    assert PARAMS == {
        "open_ct": 510, "prev_close_ct": 900, "first_mark_ct": 540, "last_mark_ct": 870,
        "mark_step": 30, "force_exit_ct": 900, "band_days": 14,
    }  # fmt: skip
    assert all(v["grid"] == [v["default"]] for v in SPEC["params"].values())


# ---------------------------------------------------------------------------- band ----
def test_band_numbers_are_the_exact_mean_move_over_the_last_band_days() -> None:
    # Arrange: 14 dates, move 10 on an open of 10000 every date -> m = 10 / 10000 = 1 / 1000
    history = [(10, 10_000)] * 14
    # Act
    den, num = NS["_band_numbers"](history, 14)
    # Assert: num / den == 1 / 1000 exactly
    assert num * 1000 == den
    # an older date drops out of the window: 15 dates, the first with a move of 1000
    den2, num2 = NS["_band_numbers"]([(1000, 10_000), *history], 14)
    assert num2 * 1000 == den2
    # fewer than band_days dates: no band
    assert NS["_band_numbers"](history[:13], 14) is None


def test_outside_is_a_strict_exact_integer_test_against_both_anchors() -> None:
    band = NS["_band_numbers"]([(10, 10_000)] * 14, 14)  # m = 0.001
    # open 10000, prev_close 10100: UB = 10100 x 1.001 = 10110.1, LB = 10000 x 0.999 = 9990
    out = lambda c: NS["_outside"](c, 10_000, 10_100, band)  # noqa: E731
    assert [out(10_110), out(10_111), out(9_990), out(9_989), out(10_050)] == [0, 1, 0, -1, 0]
    # a close exactly on UB (m = 0.001, open = prev_close = 10000, UB = 10010) is inside
    assert NS["_outside"](10_010, 10_000, 10_000, band) == 0
    assert NS["_outside"](10_011, 10_000, 10_000, band) == 1


def test_band_from_history_moves_the_entry_threshold_end_to_end() -> None:
    # dates 0..13 close 10010 at mark 0's segment (move 10, m_0 = 0.001): UB_0 = 10010
    def close(day: int, sm: int) -> int:
        if day < TEST_DAY:
            return 10_010 if MARKS[0] <= sm < MARKS[1] else BASE
        return level[0] if MARKS[0] <= sm < MARKS[1] else BASE

    level = [10_010]
    inside = run(bars_a := build_bars(HIST_DAYS + 1, close))
    assert day_flags(bars_a, inside, "entry_long") == []
    level[0] = 10_011
    bars_b = build_bars(HIST_DAYS + 1, close)
    assert day_flags(bars_b, run(bars_b), "entry_long") == [MARKS[0]]


def test_fewer_than_fourteen_earlier_dates_means_nothing_happens() -> None:
    # only 13 earlier dates (dates 0..12): the outside close on date 13 is not traded
    bars = build_bars(HIST_DAYS, lambda d, sm: 10_010 if d == HIST_DAYS - 1 and sm >= MARKS[0] else BASE)
    sig = run(bars)
    assert not sig["entry_long"].any() and not sig["entry_short"].any()


def test_a_date_without_a_mark_bar_leaves_that_mark_without_a_band() -> None:
    # date 3 lacks every bar of mark 0's window (sm 959..989): mark 0 has 13 dates, so no entry at mark 0 on
    # date 14 although the close is outside the band; mark 1 (14 dates) then enters
    drop = lambda d, sm: d == 3 and 959 <= sm <= 989  # noqa: E731
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 1: 10_010}), drop=drop)
    sig = run(bars)
    assert day_flags(bars, sig, "entry_long") == [MARKS[1]]


# ---------------------------------------------------------------------------- vwap ----
def test_vwap_sums_start_at_the_open_bar_and_ignore_overnight_bars() -> None:
    # bars 0 and 1 are before the open bar (open_bar = 2); (high, low, close, volume) per bar
    day = {
        "high": np.array([2000, 2000, 13, 14], dtype=np.int64),
        "low": np.array([1000, 1000, 11, 12], dtype=np.int64),
        "close": np.array([1500, 1500, 12, 13], dtype=np.int64),
        "volume": np.array([999, 999, 10, 20], dtype=np.int64),
    }
    s_run, v_run = NS["_vwap_sums"](day, 2)
    # open bar: (13 + 11 + 12) x 10 = 360; next: 360 + (14 + 12 + 13) x 20 = 1140; volumes 10, 30
    assert s_run == [0, 0, 360, 1140] and v_run == [0, 0, 10, 30]
    # VWAP at bar 3 = 1140 / 90 = 12.67: close 13 is above it, 12 below, an exact tie is neither
    assert NS["_vwap_beyond"](1, 13, 1140, 30) and not NS["_vwap_beyond"](1, 12, 1140, 30)
    assert NS["_vwap_beyond"](-1, 12, 1140, 30) and not NS["_vwap_beyond"](-1, 13, 1140, 30)
    assert NS["_vwap_stop"](1, 12, 1140, 30) and not NS["_vwap_stop"](1, 13, 1140, 30)
    assert NS["_vwap_stop"](-1, 13, 1140, 30) and not NS["_vwap_stop"](-1, 12, 1140, 30)
    assert NS["_vwap_stop"](1, 12, 12 * 3 * 30, 30)  # close == VWAP is a long stop (<=) and a short stop (>=)
    assert NS["_vwap_stop"](-1, 12, 12 * 3 * 30, 30)
    assert not NS["_vwap_beyond"](1, 12, 12 * 3 * 30, 30)  # ... and not beyond it
    assert not NS["_vwap_beyond"](-1, 12, 12 * 3 * 30, 30)


def test_zero_volume_ignores_the_vwap_part() -> None:
    assert NS["_vwap_beyond"](1, 10_000, 0, 0) and NS["_vwap_beyond"](-1, 10_000, 0, 0)
    assert not NS["_vwap_stop"](1, 10_000, 0, 0) and not NS["_vwap_stop"](-1, 10_000, 0, 0)


def test_overnight_volume_does_not_reach_the_vwap_end_to_end() -> None:
    # bars before 08:30 (sm 0..928) at 11000 with volume 10**6, then 10000 until mark 0 and 10010 after. If
    # they counted, the VWAP (~11000) would sit above the close and force an exit at mark 1; from 08:30 on
    # the VWAP is ~10000 and the long holds.
    def close(day: int, sm: int) -> int:
        if day != TEST_DAY:
            return BASE
        if sm < OPEN_SM - 1:
            return 11_000
        return 10_010 if sm >= MARKS[0] else BASE

    volume = lambda d, sm: 10**6 if d == TEST_DAY and sm < OPEN_SM else 1  # noqa: E731
    bars = build_bars(HIST_DAYS + 1, close, volume_fn=volume)
    sig = run(bars)
    assert day_flags(bars, sig, "entry_long") == [MARKS[0]]
    assert only_exit_marks(bars, sig) == []


# ---------------------------------------------------------------------------- entries ----
@pytest.mark.parametrize(("key", "other", "mirror"), SIDES)
def test_first_entry_at_the_first_mark_outside_the_band(key: str, other: str, mirror: bool) -> None:
    # price 10010 (mirror: 9990) from mark 2 on; marks 0 and 1 sit on the band edge (inside)
    bars = build_bars(HIST_DAYS + 1, by_mark({2: 10_010}, mirror))
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[2]]
    assert day_flags(bars, sig, other) == []
    assert only_exit_marks(bars, sig) == []  # holds on to the force exit (price stays beyond band and VWAP)


@pytest.mark.parametrize("mirror", [False, True])
def test_first_entry_uses_the_band_alone_not_the_vwap(mirror: bool) -> None:
    # every close since 08:30 is 9800 (mirror 10200): close == VWAP at mark 0, yet outside the band enters
    def close(day: int, sm: int) -> int:
        level = 9_800 if sm >= OPEN_SM else BASE
        return (2 * BASE - level if mirror else level) if day == TEST_DAY else BASE

    bars = build_bars(HIST_DAYS + 1, close)
    sig = run(bars)
    key = "entry_long" if mirror else "entry_short"
    assert day_flags(bars, sig, key) == [MARKS[0]]


# ---------------------------------------------------------------------------- exits ----
@pytest.mark.parametrize(("key", "other", "mirror"), SIDES)
def test_exit_by_the_band_on_the_mark_bar_alone(key: str, other: str, mirror: bool) -> None:
    # long from mark 0, back at 10000 (= UB) at mark 1: exit flag on bar 989 alone; inside, so no reversal
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 1: 10_000}, mirror))
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[0]]
    assert only_exit_marks(bars, sig) == [MARKS[1]]
    assert day_flags(bars, sig, other) == []


@pytest.mark.parametrize(("key", "other", "mirror"), SIDES)
def test_exit_by_the_vwap_when_the_close_is_still_beyond_the_band(key: str, other: str, mirror: bool) -> None:
    # Arrange: 10100 from mark 0 to mark 3, then 10001 at mark 4 (sm 1079). Closes: 29 x 10000 (sm 930..958),
    # 120 x 10100 (959..1078), 10001 at 1079; VWAP = (290000 + 1212000 + 10001) / 150 = 10080.0 (> 10001)
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_100, 4: 10_001}, mirror))
    # Act
    sig = run(bars)
    # Assert: close 10001 > UB 10000 (band stop alone would hold) but <= VWAP: exit on mark 4's bar alone
    assert day_flags(bars, sig, key) == [MARKS[0]]
    assert only_exit_marks(bars, sig) == [MARKS[4]]
    assert day_flags(bars, sig, other) == []


@pytest.mark.parametrize(("key", "mirror"), [("entry_long", False), ("entry_short", True)])
def test_no_exit_between_marks(key: str, mirror: bool) -> None:
    # price dips into the band and below the VWAP between marks 0 and 1, back above at mark 1: no exit
    base = by_mark({0: 10_010, 1: 10_010}, mirror)
    dip_level = 2 * BASE - 9_990 if mirror else 9_990

    def dip(day: int, sm: int) -> int:
        return dip_level if day == TEST_DAY and 970 <= sm < 985 else base(day, sm)

    bars = build_bars(HIST_DAYS + 1, dip)
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[0]]
    assert only_exit_marks(bars, sig) == []


# ---------------------------------------------------------------------------- re-entry (A2) ----
@pytest.mark.parametrize(("key", "mirror"), [("entry_long", False), ("entry_short", True)])
def test_reentry_refused_outside_the_band_but_not_beyond_the_vwap(key: str, mirror: bool) -> None:
    # exit by the VWAP at mark 4 (see above); mark 5 holds 10001: outside the band, VWAP ~10070 above it
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_100, 4: 10_001}, mirror))
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[0]]  # no second entry at mark 5 or later
    assert only_exit_marks(bars, sig) == [MARKS[4]]


@pytest.mark.parametrize(("key", "mirror"), [("entry_long", False), ("entry_short", True)])
def test_reentry_allowed_beyond_both_the_band_and_the_vwap(key: str, mirror: bool) -> None:
    # as above, then 10300 at mark 5 (sm 1109): closes 29 x 10000, 120 x 10100, 30 x 10001, 10300 at 1109;
    # VWAP = (290000 + 1212000 + 300030 + 10300) / 180 = 10068.5; 10300 > UB and > VWAP: enter again
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_100, 4: 10_001, 5: 10_300}, mirror))
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[0], MARKS[5]]
    assert only_exit_marks(bars, sig) == [MARKS[4]]


def test_a_flat_after_a_band_exit_may_reenter_only_beyond_the_vwap() -> None:
    # exit by the band at mark 1 (10000); mark 2 closes 10010: VWAP = (290000 + 300300 + 300000 + 10010) / 90
    # = 10003.4 < 10010 and 10010 > UB: beyond both, so it enters again
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 1: 10_000, 2: 10_010}))
    sig = run(bars)
    assert day_flags(bars, sig, "entry_long") == [MARKS[0], MARKS[2]]


# ---------------------------------------------------------------------------- reversal ----
@pytest.mark.parametrize(("key", "other", "mirror"), SIDES)
def test_same_mark_reversal_exit_then_entry_on_the_next_bar(key: str, other: str, mirror: bool) -> None:
    # long from mark 0 (10010); mark 1 closes 9990 (< LB 10000). VWAP = (29 x 10000 + 30 x 10010 + 9990) / 60
    # = 10004.8 > 9990: A2 met for the short. Exit flag on bar 989 alone, short entry flag on bar 990.
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 1: 9_990}, mirror))
    sig = run(bars)
    assert day_flags(bars, sig, key) == [MARKS[0]]
    assert day_flags(bars, sig, other) == [MARKS[1] + 1]
    assert only_exit_marks(bars, sig) == [MARKS[1]]


def test_after_a_reversal_the_new_side_follows_the_same_exit_rule() -> None:
    # the short stays through mark 2 (9990 < VWAP 9999.9) and exits at mark 3 when the close returns to 10000
    # (>= LB); the reversal date does not count as a second reversal entry
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 1: 9_990, 3: 10_000}))
    sig = run(bars)
    assert day_flags(bars, sig, "entry_long") == [MARKS[0]]
    assert day_flags(bars, sig, "entry_short") == [MARKS[1] + 1]
    assert only_exit_marks(bars, sig) == [MARKS[1], MARKS[3]]


def test_no_reversal_entry_when_the_next_bar_is_the_force_exit_bar() -> None:
    # long from mark 0; the 14:30 mark closes 9990 (outside below) but bars sm 1290..1318 are missing, so the
    # bar after the mark bar is the force-exit decision bar: exit, no entry
    drop = lambda d, sm: d == TEST_DAY and 1290 <= sm < FORCE  # noqa: E731
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 11: 9_990}), drop=drop)
    sig = run(bars)
    assert day_flags(bars, sig, "entry_short") == []
    # the dropped bars shift later offsets by 29: the force bar (sm 1319) is offset 1290, 61 bars to the end
    assert exits_of(bars, sig) == [1289, *range(1290, 1351)]


# ---------------------------------------------------------------------------- the clock ----
def test_the_1430_mark_acts() -> None:
    bars = build_bars(HIST_DAYS + 1, by_mark({11: 10_010}))
    sig = run(bars)
    assert MARKS[11] == 1289 and day_flags(bars, sig, "entry_long") == [1289]
    # and exits at 14:30 too
    bars2 = build_bars(HIST_DAYS + 1, by_mark({0: 10_010, 11: 10_000}))
    sig2 = run(bars2)
    assert only_exit_marks(bars2, sig2) == [1289]


def test_no_entry_at_or_after_the_1459_bar() -> None:
    # outside the band from sm 1289 and every 14:30 bar missing: the mark's first bar in its window is the
    # force bar (sm 1319): no entry there, and none on any later bar
    drop = lambda d, sm: d == TEST_DAY and 1289 <= sm < FORCE  # noqa: E731
    bars = build_bars(HIST_DAYS + 1, by_mark({11: 10_010}), drop=drop)
    sig = run(bars)
    assert not sig["entry_long"].any() and not sig["entry_short"].any()


def test_exit_flags_run_from_the_1459_bar_to_the_date_end() -> None:
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_010}))
    sig = run(bars)
    ex = exits_of(bars, sig)
    assert ex == list(range(FORCE, 1380))  # every bar 14:59 .. 15:59
    other = np.flatnonzero(bars["trade_day"] == DAY_BASE + 3)  # every date has the flags
    assert sig["exit"][other[0] + FORCE : other[-1] + 1].all()
    assert not sig["exit"][other[0] : other[0] + FORCE].any()


def test_marks_are_only_from_0900_to_1430() -> None:
    # outside the band from 08:45 on but before mark 0 (sm 959): the first entry waits for the 09:00 mark
    def close(day: int, sm: int) -> int:
        return 10_010 if day == TEST_DAY and sm >= 945 else BASE

    bars = build_bars(HIST_DAYS + 1, close)
    assert day_flags(bars, run(bars), "entry_long") == [MARKS[0]]


# ---------------------------------------------------------------------------- stops, causality ----
def test_stop_and_target_ticks_are_zero_on_every_bar() -> None:
    bars = build_bars(HIST_DAYS + 1, by_mark({0: 10_100, 4: 10_001, 5: 10_300}))
    sig = run(bars)
    assert not sig["stop_ticks"].any() and not sig["target_ticks"].any()
    assert sig["stop_ticks"].dtype == np.int64 and sig["target_ticks"].dtype == np.int64


@pytest.mark.parametrize("mirror", [False, True])
def test_signals_on_a_prefix_equal_the_prefix_of_the_full_signals(mirror: bool) -> None:
    levels = {0: 10_100, 4: 10_001, 5: 10_300, 7: 9_950, 11: 10_010}
    bars = build_bars(HIST_DAYS + 2, by_mark(levels, mirror))
    full = run(bars)
    start = int(np.flatnonzero(bars["trade_day"] == DAY_BASE + TEST_DAY)[0])
    n = len(bars["close"])
    offsets = (0, 1, 929, 959, 960, 989, 990, 1079, 1080, 1109, 1200, 1289, 1290, 1318, 1319, 1320)
    cuts = [start + k for k in offsets]
    for cut in [*cuts, n - 1, n]:
        part = {k: v[:cut] for k, v in bars.items()}
        got = run(part)
        for key in full:
            assert np.array_equal(got[key], full[key][:cut]), (key, cut)
    assert full["entry_long"].any() or full["entry_short"].any()
