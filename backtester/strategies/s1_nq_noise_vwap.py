"""S1: noise band with a VWAP stop and same-day re-entry (Zarattini, Aziz, Barbon 2024, the "Curr.Band + VWAP,
100%" variant).

open_px = open of the date's first bar with sm >= sm(08:30) (the morning bar; sm = (ct_minute - 1020) mod
1440, so 17:00 CT is 0). prev_close = close of the previous trade date's decision bar at 15:00 (none:
nothing happens). Marks t = 09:00, 09:30, ..., 14:30 (decision bars: first bar with sm(t) - 1 <= sm < sm(t)
+ 30, at or after the open bar). move_t = |close(mark t) - open_px| / open_px; m_t = the mean of move_t over
the previous band_days trade dates that have mark t (fewer: nothing happens at that mark, no entry and no
exit). UB_t = max(open_px, prev_close) (1 + m_t), LB_t = min(open_px, prev_close) (1 - m_t), compared as
exact integers (no float). VWAP_t = S / (3 V) with S = sum (high + low + close) x volume and V = sum volume
over the open bar through the mark's decision bar (cash session only, from the 08:30 bar), compared as 3 x
close x V against S in Python ints; V = 0: the VWAP part of a test is ignored (the stop level is the band
alone, the A2 test needs only the band).

The marks of a date are walked in order, tracking side (0 flat, +1 long, -1 short) and whether the date has
exited. Flat and not yet exited that date: a close above UB_t is a long entry flag on the mark's decision
bar, below LB_t a short one. Flat after an exit that date (A2): a long entry only if close > UB_t and close
> VWAP_t, a short entry only if close < LB_t and close < VWAP_t. Long: exit if close <= UB_t or close <=
VWAP_t (that is, close <= max(UB_t, VWAP_t)); short: exit if close >= LB_t or close >= VWAP_t. The exit flag
sits on that mark's decision bar alone (marks only: nothing between marks). If the same close also meets the
A2 test for the opposite side, an entry flag for it goes on the next bar of the date (index j + 1 within the
date, only when it lies before the force-exit decision bar) and the side flips (the engine has no reversal:
the exit fills at the open of bar j + 1 and the entry one bar later); otherwise the strategy is flat until a
later mark meets the A2 test. Exit flags are True on every bar from the force-exit decision bar (first bar
with sm >= sm(force_exit_ct) - 1, the bar labelled 14:59 for force_exit_ct 900) to the date's end; no mark
whose decision bar is at or after it acts. A mark whose decision bar is the same bar as an earlier mark's
(missing bars) acts once. No stop and no target (stop_ticks and target_ticks 0 on every bar). A flag on bar
i is acted on at the open of bar i + 1. The strategy tracks the position its own flags ask for. Bars 0..i
only.
"""

from __future__ import annotations

import numpy as np

SPEC = {
    "hypothesis_id": "s1_nq_noise_vwap",
    "root": "NQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {
        "open_ct": {"default": 510, "grid": [510]},
        "prev_close_ct": {"default": 900, "grid": [900]},
        "first_mark_ct": {"default": 540, "grid": [540]},
        "last_mark_ct": {"default": 870, "grid": [870]},
        "mark_step": {"default": 30, "grid": [30]},
        "force_exit_ct": {"default": 900, "grid": [900]},
        "band_days": {"default": 14, "grid": [14]},
    },
}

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


def _vwap_sums(day: dict[str, np.ndarray], open_bar: int) -> tuple[list[int], list[int]]:
    """Running sums from the open bar: S_i = sum (high + low + close) x volume and V_i = sum volume through
    bar i (both 0 before the open bar); VWAP_i = S_i / (3 V_i). int64 sums, compared as Python integers."""
    n = len(day["close"])
    if open_bar < 0:
        return [0] * n, [0] * n
    typical = (day["high"][open_bar:] + day["low"][open_bar:] + day["close"][open_bar:]).astype(np.int64)
    volume = day["volume"][open_bar:].astype(np.int64)
    head = np.zeros(open_bar, dtype=np.int64)
    s_run = np.concatenate((head, np.cumsum(typical * volume))).tolist()
    v_run = np.concatenate((head, np.cumsum(volume))).tolist()
    return s_run, v_run


def _vwap_beyond(side: int, close: int, s_sum: int, v_sum: int) -> bool:
    """True when the close is strictly beyond the VWAP on this side (long: above, short: below); V = 0: True
    (the VWAP part is ignored)."""
    if v_sum <= 0:
        return True
    return 3 * close * v_sum > s_sum if side > 0 else 3 * close * v_sum < s_sum


def _vwap_stop(side: int, close: int, s_sum: int, v_sum: int) -> bool:
    """True when the close is at or past the VWAP against this side (long: close <= VWAP; short: close >=
    VWAP); V = 0: False (the stop level is the band alone)."""
    if v_sum <= 0:
        return False
    return 3 * close * v_sum <= s_sum if side > 0 else 3 * close * v_sum >= s_sum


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


def _may_enter(out: int, close: int, s_sum: int, v_sum: int, exited: bool) -> bool:
    """Entry test while flat: outside the band; after an exit that date also beyond the VWAP on that side."""
    if out == 0:
        return False
    return not exited or _vwap_beyond(out, close, s_sum, v_sum)


def _day_flags(
    day_len: int,
    marks: list[tuple[int, int]],
    hist: list[list[tuple[int, int]]],
    sums: tuple[list[int], list[int]],
    anchors: tuple[int, int],
    force: int,
    params: dict[str, int],
) -> tuple[list[tuple[int, int]], list[int]]:
    """(entry (bar, side) pairs, exit bars) of one date from its marks; bars 0..i decide bar i."""
    s_run, v_run = sums
    open_px, prev_close = anchors
    entries: list[tuple[int, int]] = []
    exits: list[int] = []
    side, exited, last = 0, False, -1
    for t, (j, c) in enumerate(marks):
        if j < 0 or j <= last or (force >= 0 and j >= force):
            continue
        band = _band_numbers(hist[t], params["band_days"])
        if band is None:
            continue
        last = j
        out = _outside(c, open_px, prev_close, band)
        if side == 0:
            if _may_enter(out, c, s_run[j], v_run[j], exited):
                entries.append((j, out))
                side = out
            continue
        if out == side and not _vwap_stop(side, c, s_run[j], v_run[j]):
            continue
        exits.append(j)
        exited = True
        opposite = -side
        side = 0
        room = j + 1 < day_len and (force < 0 or j + 1 < force)
        if room and out == opposite and _may_enter(out, c, s_run[j], v_run[j], True):
            entries.append((j + 1, opposite))
            side, last = opposite, j + 1
    return entries, exits


def generate(bars: dict[str, np.ndarray], params: dict[str, int]) -> dict[str, np.ndarray]:
    """The five signal arrays; every value on bar i uses bars 0..i only."""
    n = len(bars["ts_event"])
    out = _empty_signals(n)
    if n == 0:
        return out
    sm = (bars["ct_minute"].astype(np.int64) - SESSION_START_CT) % DAY_MINUTES
    n_marks = len(range(params["first_mark_ct"], params["last_mark_ct"] + 1, params["mark_step"]))
    hist: list[list[tuple[int, int]]] = [[] for _ in range(n_marks)]
    prev_close = -1  # close of the previous date's decision bar at prev_close_ct; -1: none
    starts, ends = _day_bounds(bars["trade_day"])
    for s, e in zip(starts, ends, strict=True):
        day = {k: bars[k][s:e] for k in ("high", "low", "close", "volume")}
        day_sm, day_close = sm[s:e], day["close"]
        hits = np.flatnonzero(day_sm >= _clock_sm(params["open_ct"]))
        ob = int(hits[0]) if len(hits) > 0 else -1
        open_px = int(bars["open"][s + ob]) if ob >= 0 else -1
        marks = _day_marks(day_sm, day_close, ob, params)
        force = _first_from(day_sm, params["force_exit_ct"])
        if force >= 0:
            out["exit"][s + force : e] = True
        if open_px > 0 and prev_close > 0:
            sums = _vwap_sums(day, ob)
            entries, exits = _day_flags(e - s, marks, hist, sums, (open_px, prev_close), force, params)
            for i, side in entries:
                out["entry_long" if side > 0 else "entry_short"][s + i] = True
            for i in exits:
                out["exit"][s + i] = True
        if open_px > 0:
            for t, (j, c) in enumerate(marks):
                if j >= 0:
                    hist[t].append((abs(c - open_px), open_px))
        pc_bar = _decision_bar(day_sm, params["prev_close_ct"])
        prev_close = int(day_close[pc_bar]) if pc_bar >= 0 else -1
    return out
