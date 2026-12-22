"""An independent slow reference of the K03 noise band, compared bar for bar with the two strategy files.

The reference below is written from the rule's text alone (../research/s1_k03_results.md), with two readings:
the band's open is the first bar at or after 08:30 CT of the day session, and an exit decision bar has no
30-minute upper bound. Every clock is typed here by hand, never read from a file's SPEC, so a wrong parameter
in a file shows as a mismatch. The reference is loop based, integer and Fraction only. Bars are built in this
file (no market data, no ledger).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import polars as pl
import pytest
from engine_cases import market_inputs

from pfb.data.gateway import ct_minute_expr
from pfb.engine.run import simulate
from pfb.engine.strategy import Strategy, bars_from_arrays, load_strategy, normalize_signals, resolve_params
from pfb.engine.synthetic import synthetic_bars

STRATEGIES = Path(__file__).resolve().parents[2] / "strategies"
CT = ZoneInfo("America/Chicago")
NS_MIN = 60_000_000_000
EPOCH = date(1970, 1, 1)
STOP_MULT_X10, VOL_DAYS, MIN_STOP, BAND_DAYS = 30, 20, 4, 14
MARKS = tuple(range(540, 841, 30))  # 09:00 .. 14:00 CT
B_OPEN, B_PREV_CLOSE, B_FORCE_EXIT = 510, 900, 898
Arrays = dict[str, np.ndarray]
ROOTS = {"k03_mnq_noise": "MNQ", "k03_nq_noise": "NQ"}
STEMS = list(ROOTS)


# ------------------------------------------------------------------------------- the reference ----
@dataclass(frozen=True)
class Cols:
    ts: list[int]
    open: list[int]
    close: list[int]
    sm: list[int]
    utc: list[int]
    days: list[tuple[int, int]]


def cols_of(bars: Mapping[str, np.ndarray]) -> Cols:
    day = bars["trade_day"].tolist()
    starts = [i for i in range(len(day)) if i == 0 or day[i] != day[i - 1]]
    ends = starts[1:] + [len(day)]
    ts = bars["ts_event"].tolist()
    return Cols(ts, bars["open"].tolist(), bars["close"].tolist(),
                [(int(m) - 1020) % 1440 for m in bars["ct_minute"].tolist()],
                [(t // NS_MIN) % 1440 for t in ts], list(zip(starts, ends, strict=True)))  # fmt: skip


def sm_of(ct: int) -> int:
    return (ct - 1020) % 1440


def first(c: Cols, s: int, e: int, test: Callable[[int], bool]) -> int:
    for i in range(s, e):
        if test(i):
            return i
    return -1


def decision(c: Cols, s: int, e: int, clock: int) -> int:
    """The first bar with sm(T) - 1 <= sm < sm(T) + 30, or -1."""
    lo = sm_of(clock) - 1
    return first(c, s, e, lambda i: lo <= c.sm[i] < lo + 31)


def exit_decision(c: Cols, s: int, e: int, clock: int) -> int:
    """The first bar with sm >= sm(T) - 1 (no upper bound), or -1."""
    lo = sm_of(clock) - 1
    return first(c, s, e, lambda i: c.sm[i] >= lo)


def stop_of(hist: list[int]) -> int:
    window = hist[-VOL_DAYS:]
    num, den = STOP_MULT_X10 * sum(window), 10 * VOL_DAYS
    return max(MIN_STOP, -(-num // den))


def empty(n: int) -> Arrays:
    flags = {k: np.zeros(n, dtype=bool) for k in ("entry_long", "entry_short", "exit")}
    return {**flags, "stop_ticks": np.zeros(n, dtype=np.int64), "target_ticks": np.zeros(n, dtype=np.int64)}


Band = tuple[Fraction, Fraction]


def band_of(hist: list[tuple[int, int]], open_px: int, prev_close: int) -> Band | None:
    if len(hist) < BAND_DAYS:
        return None
    m = sum((Fraction(d, o) for d, o in hist[-BAND_DAYS:]), Fraction(0)) / BAND_DAYS
    return max(open_px, prev_close) * (1 + m), min(open_px, prev_close) * (1 - m)


def b_trade(c: Cols, out: Arrays, e: int, marks: dict[int, int], bands: dict[int, Band], xi: int) -> None:
    entry_t, side = -1, 0
    for t in MARKS:
        if t in bands:
            px, (ub, lb) = c.close[marks[t]], bands[t]
            side = 1 if px > ub else -1 if px < lb else 0
            if side:
                entry_t = t
                break
    if entry_t < 0:
        return
    out["entry_long" if side > 0 else "entry_short"][marks[entry_t]] = True
    exit_from = xi
    for t in MARKS:
        if t > entry_t and t in bands:
            px, (ub, lb) = c.close[marks[t]], bands[t]
            if (side > 0 and px <= ub) or (side < 0 and px >= lb):
                exit_from = marks[t] if xi < 0 else min(xi, marks[t])
                break
    if exit_from >= 0:
        out["exit"][exit_from:e] = True


def reference(bars: Mapping[str, np.ndarray]) -> Arrays:
    c = cols_of(bars)
    out = empty(len(c.ts))
    mark_hist: dict[int, list[tuple[int, int]]] = {t: [] for t in MARKS}
    v_hist: list[int] = []
    for k, (s, e) in enumerate(c.days):
        oi = first(c, s, e, lambda i: c.sm[i] >= sm_of(B_OPEN))
        xi = exit_decision(c, s, e, B_FORCE_EXIT)
        marks = {t: decision(c, s, e, t) for t in MARKS}
        pci = decision(c, *c.days[k - 1], B_PREV_CLOSE) if k else -1
        if len(v_hist) >= VOL_DAYS:
            out["stop_ticks"][s:e] = stop_of(v_hist)
            if oi >= 0 and pci >= 0:
                o, pc = c.open[oi], c.close[pci]
                bands = {t: b for t in MARKS if marks[t] >= 0 and (b := band_of(mark_hist[t], o, pc))}
                b_trade(c, out, e, marks, bands, xi)
        if oi < 0:
            continue
        for t in MARKS:
            if marks[t] >= 0:
                mark_hist[t].append((abs(c.close[marks[t]] - c.open[oi]), c.open[oi]))
        if xi >= 0:
            v_hist.append(abs(c.close[xi] - c.open[oi]))
    return out


# ---------------------------------------------------------------------------- synthetic bars ----
HOLE_CLOCKS = (1020, 1134, 1194, 60, 435, 440, 510, *MARKS, 870, 898, 900)


@dataclass(frozen=True)
class Shape:
    first: date
    n_dates: int
    missing: float  # share of minutes dropped at random
    seed: int


def ct_ns(d: date, hh: int, mm: int) -> int:
    return int(datetime(d.year, d.month, d.day, hh, mm, tzinfo=CT).timestamp()) * 1_000_000_000


def session_of(d: date, rng: np.random.Generator) -> tuple[int, int]:
    start = ct_ns(d - timedelta(days=1), 17, 0)  # the evening before; Sunday for a Monday
    if rng.random() < 0.06:  # a date without the evening session
        start = ct_ns(d, 7, 0) if rng.random() < 0.5 else ct_ns(d, 8, 30)
    end = ct_ns(d, 16, 0)
    if rng.random() < 0.07:  # a half day
        end = ct_ns(d, 12, 0) if rng.random() < 0.5 else ct_ns(d, 12, 15)
    return start, end


def day_minutes(d: date, rng: np.random.Generator, missing: float) -> np.ndarray:
    start, end = session_of(d, rng)
    ts = np.arange(start, end, NS_MIN, dtype=np.int64)
    ctm = ct_minutes(ts)
    keep = rng.random(len(ts)) >= missing
    for _ in range(int(rng.integers(0, 4))):  # holes over decision minutes, 20 to 75 minutes long
        lo = (int(rng.choice(HOLE_CLOCKS)) - int(rng.integers(1, 5))) % 1440
        span = int(rng.integers(20, 76))
        keep &= ~(((ctm - lo) % 1440) < span)
    return ts[keep]


def trade_dates(shape: Shape, rng: np.random.Generator) -> list[date]:
    out: list[date] = []
    d = shape.first
    while len(out) < shape.n_dates:
        if d.weekday() < 5 and rng.random() >= 0.04:  # about one date in 25 is a holiday
            out.append(d)
        d += timedelta(days=1)
    return out


def prices(n: int, days: np.ndarray, rng: np.random.Generator) -> Arrays:
    drift = rng.choice(np.array([-2, -1, 0, 0, 0, 1, 2]), size=int(days.max() - days.min()) + 1)
    trend = drift[days - days.min()] * (rng.random(n) < 0.35)
    close = 20_000 + np.cumsum(rng.integers(-4, 5, n) + trend).astype(np.int64)
    open_ = np.concatenate(([20_000], close[:-1] + rng.integers(-1, 2, max(n - 1, 0)))).astype(np.int64)
    high = np.maximum(open_, close) + rng.integers(0, 3, n)
    low = np.minimum(open_, close) - rng.integers(0, 3, n)
    return {"open": open_, "high": high, "low": low, "close": close}


def make_arrays(shape: Shape) -> Arrays:
    rng = np.random.default_rng(shape.seed)
    per_day = [(d, day_minutes(d, rng, shape.missing)) for d in trade_dates(shape, rng)]
    per_day = [(d, ts) for d, ts in per_day if len(ts)]
    ts = np.concatenate([t for _, t in per_day])
    days = np.concatenate([np.full(len(t), (d - EPOCH).days, dtype=np.int64) for d, t in per_day])
    ctm = ct_minutes(ts)
    return {"ts_event": ts, **prices(len(ts), days, rng), "volume": np.ones(len(ts), dtype=np.int64),
            "trade_day": days.astype(np.int32), "ct_minute": ctm.astype(np.int16)}  # fmt: skip


def ct_minutes(ts: np.ndarray) -> np.ndarray:
    frame = pl.DataFrame({"ts_event": pl.Series(ts, dtype=pl.Int64)}).with_columns(ct_minute_expr())
    return frame["ct_minute"].to_numpy().astype(np.int64)


SHAPES = [
    Shape(date(2025, 2, 10), 44, 0.003, 11),  # spans the March 2025 CST to CDT change
    Shape(date(2025, 10, 6), 44, 0.01, 12),  # spans the November 2025 CDT to CST change
    Shape(date(2026, 2, 9), 40, 0.05, 13),
    Shape(date(2025, 6, 2), 40, 0.0, 14),
    Shape(date(2025, 2, 17), 42, 0.6, 15),  # sparse: most decision windows hit or miss by a few bars
    Shape(date(2025, 10, 20), 42, 0.85, 16),  # very sparse
    Shape(date(2024, 10, 14), 40, 0.2, 17),
    Shape(date(2025, 1, 6), 45, 0.002, 18),
]


# ------------------------------------------------------------------------------------ helpers ----
_LOADED: dict[str, Strategy] = {}


def strategy(stem: str) -> Strategy:
    if stem not in _LOADED:
        _LOADED[stem] = load_strategy(STRATEGIES / f"{stem}.py")
    return _LOADED[stem]


def signals_of(stem: str, arrays: Arrays) -> Arrays:
    strat = strategy(stem)
    bars = bars_from_arrays(arrays)
    sig = normalize_signals(strat.generate(bars, resolve_params(strat.spec, None)), len(arrays["ts_event"]))
    return {k: sig.get(k) for k in ("entry_long", "entry_short", "exit", "stop_ticks", "target_ticks")}


def on_entry_dates(flags: np.ndarray, want: Arrays, arrays: Arrays) -> np.ndarray:
    day = arrays["trade_day"]
    return flags & np.isin(day, day[want["entry_long"] | want["entry_short"]])


def first_mismatch(got: Arrays, want: Arrays, arrays: Arrays) -> str:
    """The first difference. The exit flags are compared on dates with an entry only: the files write the
    14:58 flag on every date, the reference leaves flat dates empty, and a flag while flat asks the kernel for
    nothing."""
    got = {**got, "exit": on_entry_dates(got["exit"], want, arrays)}
    want = {**want, "exit": on_entry_dates(want["exit"], want, arrays)}
    for key in want:
        bad = np.flatnonzero(got[key] != want[key])
        if len(bad):
            i = int(bad[0])
            return (f"{key} differs at {len(bad)} bars; first i={i} day={int(arrays['trade_day'][i])} "
                    f"ct={int(arrays['ct_minute'][i])} got={got[key][i]} want={want[key][i]}")  # fmt: skip
    return ""


_ARRAYS: dict[int, Arrays] = {}


def arrays_of(k: int) -> Arrays:
    if k not in _ARRAYS:
        _ARRAYS[k] = make_arrays(SHAPES[k])
    return _ARRAYS[k]


# -------------------------------------------------------------------------------------- tests ----
@pytest.mark.parametrize("stem", STEMS)
def test_spec_matches_the_rule(stem: str) -> None:
    spec = strategy(stem).spec
    assert (spec.hypothesis_id, spec.root, spec.bar_minutes, spec.session, spec.contracts) == (
        stem, ROOTS[stem], 1, "globex", 1)  # fmt: skip
    assert all(list(p.grid) == [p.default] for p in spec.params.values())
    assert resolve_params(spec, None) == {
        "open_ct": 510, "prev_close_ct": 900, "first_mark_ct": 540, "last_mark_ct": 840, "mark_step": 30,
        "force_exit_ct": 898, "band_days": 14, "stop_mult_x10": 30, "vol_days": 20, "min_stop_ticks": 4,
    }  # fmt: skip


def test_ct_minute_of_the_built_bars_is_america_chicago() -> None:
    arrays = arrays_of(0)
    ts = arrays["ts_event"]
    want = [datetime.fromtimestamp(int(t) / 1e9, tz=CT) for t in ts[::997]]
    assert arrays["ct_minute"][::997].tolist() == [w.hour * 60 + w.minute for w in want]
    offsets = {int(w.utcoffset().total_seconds()) // 3600 for w in want}  # type: ignore[union-attr]
    assert offsets == {-6, -5}


@pytest.mark.parametrize("k", range(len(SHAPES)))
@pytest.mark.parametrize("stem", STEMS)
def test_file_equals_the_reference_bar_for_bar(stem: str, k: int) -> None:
    arrays = arrays_of(k)
    want = reference(bars_from_arrays(arrays))
    got = signals_of(stem, arrays)
    assert first_mismatch(got, want, arrays) == ""


def test_reference_saw_entries_on_the_built_bars() -> None:
    """Not vacuous: the rule enters on the dense sets, on both sides."""
    entries = [reference(bars_from_arrays(arrays_of(k))) for k in (0, 1, 3, 7)]
    longs = sum(int(e["entry_long"].sum()) for e in entries)
    shorts = sum(int(e["entry_short"].sum()) for e in entries)
    assert longs > 0 and shorts > 0 and longs + shorts >= 20


@pytest.mark.parametrize("stem", STEMS)
@pytest.mark.parametrize("seed", [3, 4])
def test_file_equals_the_reference_on_the_root_calendar(stem: str, seed: int) -> None:
    """Bars on the root's own calendar (holidays, half days) over Thanksgiving to New Year."""
    bars = synthetic_bars(ROOTS[stem], seed=seed, first=date(2025, 10, 15), last=date(2026, 1, 9))
    arrays = {k: np.asarray(v) for k, v in bars.items()}
    assert first_mismatch(signals_of(stem, arrays), reference(bars), arrays) == ""


# ------------------------------------------- the 14:58 exit decision bar has no upper bound ----
Clock = tuple[int, int, int]  # (CT hour, CT minute, close); open = close


def weekdays(first_day: date, n: int) -> list[date]:
    out, d = [], first_day
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def hand_arrays(days: list[list[Clock]], dates: list[date]) -> Arrays:
    ts = [ct_ns(d, hh, mm) for d, rows in zip(dates, days, strict=True) for hh, mm, _ in rows]
    px = np.array([c for rows in days for _, _, c in rows], dtype=np.int64)
    tday = [(d - EPOCH).days for d, rows in zip(dates, days, strict=True) for _ in rows]
    t = np.array(ts, dtype=np.int64)
    return {"ts_event": t, "open": px, "high": px, "low": px, "close": px,
            "volume": np.ones(len(t), dtype=np.int64), "trade_day": np.array(tday, dtype=np.int32),
            "ct_minute": ct_minutes(t).astype(np.int16)}  # fmt: skip


MARK_BARS = [((m - 1) // 60, (m - 1) % 60) for m in MARKS]  # the bar before each mark closes at the mark


def quiet_day(late: list[Clock] | None = None) -> list[Clock]:
    """Open 10000 at 08:30, every mark 10010 (move 10), 14:57 at 10010 (V move 10), 14:59 at 10000."""
    late = [(14, 57, 10010), (14, 59, 10000)] if late is None else late
    return [(8, 30, 10000), *[(h, m, 10010) for h, m in MARK_BARS], *late]


def breakout_day(late: list[Clock]) -> list[Clock]:
    """Open 10000, every mark at 10050 (above UB = 10010): long at the 09:00 mark, never back inside."""
    return [(8, 30, 10000), *[(h, m, 10050) for h, m in MARK_BARS], *late]


HOLE_LATE = [(15, 40, 10050), (15, 45, 10050)]  # nothing from 14:50 to 15:39: no bar in [14:57, 15:27)


def test_force_exit_flag_starts_at_the_first_bar_after_a_long_hole() -> None:
    dates = weekdays(date(2025, 3, 3), 21)
    arrays = hand_arrays([quiet_day() for _ in range(20)] + [breakout_day(HOLE_LATE)], dates)
    want = reference(bars_from_arrays(arrays))
    entry = int(np.flatnonzero(want["entry_long"])[0])
    n = len(arrays["ts_event"])
    assert (entry, int(want["stop_ticks"][-1])) == (n - len(HOLE_LATE) - len(MARKS), 30)
    assert np.flatnonzero(want["exit"][entry:]).tolist() == [n - 2 - entry, n - 1 - entry]
    for stem in STEMS:
        got = signals_of(stem, arrays)
        assert got["entry_long"][entry] and got["exit"][n - 2] and got["exit"][n - 1], stem


def test_a_date_whose_1458_bar_follows_a_long_hole_counts_in_the_stop() -> None:
    dates = weekdays(date(2025, 3, 3), 21)
    hole_v = [(15, 40, 10010), (15, 45, 10000)]
    days = [quiet_day(hole_v if i == 5 else None) for i in range(20)] + [breakout_day(HOLE_LATE)]
    arrays = hand_arrays(days, dates)
    for stem in STEMS:
        got = signals_of(stem, arrays)
        assert int(got["entry_long"].sum()) == 1 and int(got["stop_ticks"][-1]) == 30, stem


# --------------------------------------------------------------- end to end through the engine ----
def frame_of_arrays(a: Arrays) -> pl.DataFrame:
    n = len(a["ts_event"])
    return pl.DataFrame({
        "ts_event": pl.Series(a["ts_event"], dtype=pl.Int64),
        **{k: pl.Series(a[k], dtype=pl.Int64) for k in ("open", "high", "low", "close", "volume")},
        "trade_date": pl.Series(a["trade_day"], dtype=pl.Int32).cast(pl.Date),
        "ct_minute": pl.Series(a["ct_minute"], dtype=pl.Int16),
        "in_scheduled_closure": pl.repeat(False, n, eager=True),
        "instrument_id": pl.repeat(1, n, eager=True, dtype=pl.Int64),
        "era": pl.repeat("research", n, eager=True, dtype=pl.String),
    })  # fmt: skip


def expected_trades(want: Arrays, c: Cols) -> list[tuple[int, int, int, int, str]]:
    """(decision bar, fill bar, side, exit bar, reason) of each trade the reference's flags ask for."""
    out = []
    for s, e in c.days:
        entries = np.flatnonzero(want["entry_long"][s:e] | want["entry_short"][s:e]) + s
        assert len(entries) <= 1
        if len(entries) == 0 or int(entries[0]) == e - 1:
            continue
        d = int(entries[0])
        side = 1 if want["entry_long"][d] else -1
        later = [j for j in range(d + 1, e - 1) if want["exit"][j]]
        exit_bar, reason = (later[0] + 1, "SIGNAL") if later else (e - 1, "SESSION_END")
        out.append((d, d + 1, side, exit_bar, reason))
    return out


def breached(a: Arrays, side: int, stop_px: int, lo: int, hi: int) -> bool:
    """Some bar in [lo, hi] traded at or through the stop."""
    adverse = a["low"][lo : hi + 1] if side > 0 else a["high"][lo : hi + 1]
    return bool(np.any(side * (adverse - stop_px) <= 0))


def check_trade(a: Arrays, row: dict[str, object], exp: tuple[int, int, int, int, str], stop: int) -> None:
    d, fill, side, x, reason = exp
    entry_px = int(a["open"][fill])
    assert (row["entry_bar"], row["side"], row["entry_price"]) == (fill, side, entry_px)
    stop_px = entry_px - side * stop
    exit_bar = int(row["exit_bar"])  # type: ignore[arg-type]
    assert a["trade_day"][fill] == a["trade_day"][exit_bar]
    if row["exit_reason"] == "STOP":
        assert exit_bar <= x and breached(a, side, stop_px, exit_bar, exit_bar)
        assert not breached(a, side, stop_px, fill, exit_bar - 1)
        worse = min if side > 0 else max
        assert row["exit_price"] == worse(stop_px, int(a["open"][exit_bar]))
        return
    assert (row["exit_reason"], exit_bar) == (reason, x)
    last = x - 1 if reason == "SIGNAL" else x
    assert not breached(a, side, stop_px, fill, last)


@pytest.mark.parametrize("k", [1, 4])
@pytest.mark.parametrize("stem", STEMS)
def test_engine_trades_follow_the_reference(stem: str, k: int) -> None:
    a = arrays_of(k)
    frame = frame_of_arrays(a)
    strat = strategy(stem)
    sim = simulate(strat, frame, resolve_params(strat.spec, None), market_inputs(frame), seed=0,
                   price_limit_rule=False)  # fmt: skip
    want = reference(bars_from_arrays(a))
    exp = expected_trades(want, cols_of(bars_from_arrays(a)))
    trades = sim.trades.sort("entry_bar").to_dicts()
    assert sim.warnings == ()
    assert len(exp) >= 3 and len(trades) == len(exp)
    for row, e in zip(trades, exp, strict=True):
        check_trade(a, row, e, int(want["stop_ticks"][e[0]]))
    assert len({r["trade_date"] for r in trades}) == len(trades)
