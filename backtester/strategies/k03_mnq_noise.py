"""K03 noise band (Zarattini, Aziz, Barbon 2024): marks 09:00 to 14:00 CT, exit back inside the band.

open_px = open of the date's first bar with sm >= sm(08:30) (the morning bar; a bare ct_minute >= 510
would also match the 17:00 to 23:59 bars of the same trade date). prev_close = close of the previous
trade date's decision bar at 15:00 (none: no entry). Marks t = 09:00, 09:30, ..., 14:00 (decision bars:
first bar with sm(t) - 1 <= sm < sm(t) + 30, at or after the open bar). move_t = |close(mark t) /
open_px - 1|; m_t = the mean of move_t over the previous band_days trade dates that have mark t (fewer:
no entry at that mark). UB_t = max(open_px, prev_close) (1 + m_t), LB_t = min(open_px, prev_close) (1 -
m_t), compared as exact integers (no float): the first mark with close > UB_t is a long entry flag,
close < LB_t a short one; no second entry that date. After the entry mark the exit flag is True on every
bar from the decision bar of the first later mark whose close is back at or inside the band on the entry
side (long: close <= UB_t; short: close >= LB_t), and in any case from the exit decision bar at 14:58
(first bar with sm >= sm(force_exit_ct) - 1, no 30-minute bound). A flag on bar i is acted on at the
open of bar i + 1. Stop on every bar: max(min_stop_ticks, ceil(stop_mult x V)), V the mean of
|close(exit decision bar at 14:58) - open_px| in ticks over the previous vol_days trade dates that have
both; fewer: no entry. No target. Bars 0..i only.
"""

from __future__ import annotations

import numpy as np

SPEC = {
    "hypothesis_id": "k03_mnq_noise",
    "root": "MNQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {
        "open_ct": {"default": 510, "grid": [510]},
        "prev_close_ct": {"default": 900, "grid": [900]},
        "first_mark_ct": {"default": 540, "grid": [540]},
        "last_mark_ct": {"default": 840, "grid": [840]},
        "mark_step": {"default": 30, "grid": [30]},
        "force_exit_ct": {"default": 898, "grid": [898]},
        "band_days": {"default": 14, "grid": [14]},
        "stop_mult_x10": {"default": 30, "grid": [30]},
        "vol_days": {"default": 20, "grid": [20]},
        "min_stop_ticks": {"default": 4, "grid": [4]},
    },
}

NS_PER_MIN = 60_000_000_000
SESSION_START_CT = 1020  # 17:00 CT, the first minute of a trade date
DAY_MINUTES = 1440
DECISION_WIDTH = 30


def _day_bounds(trade_day: np.ndarray) -> tuple[list[int], list[int]]:
    """[start, end) bar indices of each trade date (bars are in time order)."""
    n = len(trade_day)
    starts = np.flatnonzero(trade_day[1:] != trade_day[:-1]) + 1
    return np.concatenate((np.zeros(1, dtype=np.int64), starts)).tolist(), np.append(starts, n).tolist()


def _clock_sm(clock: int) -> int:
    """Session minute of a CT clock minute of day: 17:00 CT is 0, 15:59 CT is 1379."""
    return (clock - SESSION_START_CT) % DAY_MINUTES


def _decision_bar(sm: np.ndarray, clock: int) -> int:
    """Index in the day of the decision bar at a clock (first bar, sm(T) - 1 <= sm < sm(T) + 30), or -1."""
    lo = _clock_sm(clock)
    hits = np.flatnonzero((sm >= lo - 1) & (sm < lo + DECISION_WIDTH))
    return int(hits[0]) if len(hits) > 0 else -1


def _first_from(sm: np.ndarray, clock: int) -> int:
    """Index in the day of the first bar with sm >= sm(T) - 1 (the exit decision bar), or -1."""
    hits = np.flatnonzero(sm >= _clock_sm(clock) - 1)
    return int(hits[0]) if len(hits) > 0 else -1


def _stop_value(moves: list[int], params: dict[str, int]) -> int:
    """max(min_stop_ticks, ceil(stop_mult x V)), V the mean of the last vol_days moves; -1 before the warm-up.

    Exact integers: ceil(stop_mult_x10 x sum / (10 x vol_days)); no float decides anything."""
    k = params["vol_days"]
    if len(moves) < k:
        return -1
    total = sum(moves[len(moves) - k :])
    ceil_stop = -((-params["stop_mult_x10"] * total) // (10 * k))
    return max(params["min_stop_ticks"], ceil_stop)


def _empty_signals(n: int) -> dict[str, np.ndarray]:
    return {
        "entry_long": np.zeros(n, dtype=np.bool_),
        "entry_short": np.zeros(n, dtype=np.bool_),
        "exit": np.zeros(n, dtype=np.bool_),
        "stop_ticks": np.zeros(n, dtype=np.int64),
        "target_ticks": np.zeros(n, dtype=np.int64),
    }


def _band_numbers(history: list[tuple[int, int]], band_days: int) -> tuple[int, int] | None:
    """(den, num) with m_t = num / den over the last band_days (|close - open|, open) pairs, or None.

    m_t = (1 / band_days) x sum |c_k - o_k| / o_k, over the common denominator band_days x prod o_k."""
    if len(history) < band_days:
        return None
    window = history[len(history) - band_days :]
    prod = 1
    for _, o in window:
        prod *= o
    num = 0
    for move, o in window:
        num += move * (prod // o)
    return band_days * prod, num


def _outside(close: int, open_px: int, prev_close: int, band: tuple[int, int]) -> int:
    """+1 above the upper band, -1 below the lower band, 0 inside (exact integer comparison)."""
    den, num = band
    if close * den > max(open_px, prev_close) * (den + num):
        return 1
    if close * den < min(open_px, prev_close) * (den - num):
        return -1
    return 0


def _day_marks(
    day_sm: np.ndarray, day_close: np.ndarray, open_bar: int, params: dict[str, int]
) -> list[tuple[int, int]]:
    """(bar index, close) of each mark's decision bar at or after the open bar; (-1, 0) if none."""
    marks: list[tuple[int, int]] = []
    for clock in range(params["first_mark_ct"], params["last_mark_ct"] + 1, params["mark_step"]):
        j = _decision_bar(day_sm, clock)
        ok = open_bar >= 0 and j >= open_bar
        marks.append((j, int(day_close[j])) if ok else (-1, 0))
    return marks


def _exit_start(
    side: int,
    entry_mark: int,
    marks: list[tuple[int, int]],
    hist: list[list[tuple[int, int]]],
    open_px: int,
    prev_close: int,
    params: dict[str, int],
) -> int:
    """Bar index from which the exit flag is True after an entry at mark entry_mark: the first later mark
    back inside the band on the entry side; -1 when none (the caller applies the 14:58 rule)."""
    for t in range(entry_mark + 1, len(marks)):
        j, c = marks[t]
        band = _band_numbers(hist[t], params["band_days"]) if j >= 0 else None
        if band is not None and _outside(c, open_px, prev_close, band) != side:
            return j
    return -1


def _entry(
    marks: list[tuple[int, int]],
    hist: list[list[tuple[int, int]]],
    open_px: int,
    prev_close: int,
    params: dict[str, int],
) -> tuple[int, int]:
    """(mark index, side) of the day's first mark outside its band, or (-1, 0)."""
    for t, (j, c) in enumerate(marks):
        band = _band_numbers(hist[t], params["band_days"]) if j >= 0 else None
        if band is None:
            continue
        side = _outside(c, open_px, prev_close, band)
        if side != 0:
            return t, side
    return -1, 0


def generate(bars: dict[str, np.ndarray], params: dict[str, int]) -> dict[str, np.ndarray]:
    """The five signal arrays; every value on bar i uses bars 0..i only."""
    n = len(bars["ts_event"])
    out = _empty_signals(n)
    if n == 0:
        return out
    sm = (bars["ct_minute"].astype(np.int64) - SESSION_START_CT) % DAY_MINUTES
    close, open_ = bars["close"], bars["open"]
    n_marks = len(range(params["first_mark_ct"], params["last_mark_ct"] + 1, params["mark_step"]))
    hist: list[list[tuple[int, int]]] = [[] for _ in range(n_marks)]
    moves: list[int] = []
    prev_close = -1  # close of the previous date's decision bar at prev_close_ct; -1: none
    starts, ends = _day_bounds(bars["trade_day"])
    for s, e in zip(starts, ends, strict=True):
        day_sm, day_close = sm[s:e], close[s:e]
        hits = np.flatnonzero(day_sm >= _clock_sm(params["open_ct"]))
        ob = int(hits[0]) if len(hits) > 0 else -1
        open_px = int(open_[s + ob]) if ob >= 0 else -1
        marks = _day_marks(day_sm, day_close, ob, params)
        force = _first_from(day_sm, params["force_exit_ct"])
        stop = _stop_value(moves, params)
        if stop >= 0:
            out["stop_ticks"][s:e] = stop
        if force >= 0:
            out["exit"][s + force : e] = True
        if open_px > 0 and prev_close > 0 and stop >= 0:
            t, side = _entry(marks, hist, open_px, prev_close, params)
            if t >= 0:
                out["entry_long" if side > 0 else "entry_short"][s + marks[t][0]] = True
                x = _exit_start(side, t, marks, hist, open_px, prev_close, params)
                if x >= 0:
                    out["exit"][s + x : e] = True
        if force >= 0 and open_px > 0:
            moves.append(abs(int(day_close[force]) - open_px))
        if open_px > 0:
            for t, (j, c) in enumerate(marks):
                if j >= 0:
                    hist[t].append((abs(c - open_px), open_px))
        pc_bar = _decision_bar(day_sm, params["prev_close_ct"])
        prev_close = int(day_close[pc_bar]) if pc_bar >= 0 else -1
    return out
