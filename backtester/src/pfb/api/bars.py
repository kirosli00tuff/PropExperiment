"""GET /runs/{run_id}/bars: the run's price bars with its fills.

A synthetic run's bars are regenerated from its begin record's root and seed with the engine's own generator
(pfb.engine.synthetic.synthetic_frame over the synthetic default window): no store is opened. A real-data run
(trial, engine_check) is first checked against the window table (its root and first..last must lie inside one
open window, else 403 WindowClosed or WindowUnknown, before any store is touched), then read ONLY through the
DataGateway, which refuses closed rows itself. The bars are aggregated server-side to at most max_bars buckets
(open first, high max, low min, close last, by UTC bucket start); prices stay int64 ticks.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

import polars as pl
from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from pfb.api.common import check_window, known_run, ok, state_of
from pfb.api.errors import bad_request, conflict, forbidden
from pfb.dash.data import load_frame

router = APIRouter()
DEFAULT_MAX_BARS, MAX_BARS_CAP = 1500, 5000
SOURCE_BAR_MINUTES = 1  # every store and the synthetic generator are one-minute bars
NS_PER_SECOND = 1_000_000_000
NS_PER_MINUTE = 60 * NS_PER_SECOND
MINUTE_LADDER = (1, 2, 3, 5, 10, 15, 30, 60, 120, 240, 480, 720, 1440)
DAY_MINUTES = 1440
SYNTHETIC = "synthetic"
ONE_DAY = timedelta(days=1)

GatewayFn = Callable[[str, date, date], pl.DataFrame]


def gateway_bars(root: str, first: date, last: date) -> pl.DataFrame:
    """The engine's own gateway construction (pfb.engine.run._load_bars), bars of root over first..last."""
    from pfb.data.catalog import load_catalog
    from pfb.data.gateway import DataGateway
    from pfb.data.paths import load_paths
    from pfb.data.windows import load_windows
    from pfb.instruments.table import load_instruments

    instruments = load_instruments()
    gateway = DataGateway(
        load_paths(), load_windows(), load_catalog(), instruments.tick_fixed_of, instruments.price_factor_of
    )
    return gateway.bars(root, first, last)


def _ns(moment: datetime | None) -> int | None:
    if moment is None:
        return None
    aware = moment if moment.tzinfo is not None else moment.replace(tzinfo=UTC)
    return int(aware.timestamp()) * NS_PER_SECOND + aware.microsecond * 1000


def _trade_date(begin: Mapping[str, Any], key: str) -> date | None:
    value = begin.get(key)
    return date.fromisoformat(str(value)) if value else None


def bar_minutes_for(ts_ns: pl.Series, max_bars: int) -> int:
    """The smallest ladder step (then whole days) whose UTC buckets number at most max_bars."""
    if ts_ns.len() <= max_bars:
        return SOURCE_BAR_MINUTES
    for minutes in MINUTE_LADDER:
        if (ts_ns // (minutes * NS_PER_MINUTE)).n_unique() <= max_bars:
            return minutes
    days = (ts_ns // (DAY_MINUTES * NS_PER_MINUTE)).n_unique()
    return DAY_MINUTES * math.ceil(days / max_bars)


def aggregate(frame: pl.DataFrame, max_bars: int) -> tuple[int, pl.DataFrame]:
    """(bar_minutes, frame of t (unix s), o, h, l, c): buckets of bar_minutes by UTC start, in time order."""
    ordered = frame.select("ts_event", "open", "high", "low", "close").sort("ts_event")
    minutes = bar_minutes_for(ordered["ts_event"], max_bars)
    step = minutes * NS_PER_MINUTE
    bars = (
        ordered.with_columns(((pl.col("ts_event") // step) * step).alias("bucket"))
        .group_by("bucket", maintain_order=True)
        .agg(
            pl.col("open").first().alias("o"),
            pl.col("high").max().alias("h"),
            pl.col("low").min().alias("l"),
            pl.col("close").last().alias("c"),
        )
        .select((pl.col("bucket") // NS_PER_SECOND).alias("t"), "o", "h", "l", "c")
    )
    return minutes, bars


def _side(value: Any) -> str:
    if isinstance(value, str):
        return "long" if value.lower().startswith(("l", "b", "+")) else "short"
    return "long" if float(value) > 0 else "short"


def _ts_ns(value: Any) -> int:
    if isinstance(value, datetime):
        return _ns(value) or 0
    return int(value)


def fills(trades: pl.DataFrame | None, lo_ns: int | None, hi_ns: int | None) -> list[dict[str, Any]]:
    """Entry and exit fills of the run's trades inside lo..hi (ns), in time order."""
    if trades is None:
        return []
    out: list[dict[str, Any]] = []
    for index, row in enumerate(trades.iter_rows(named=True)):
        side = _side(row["side"])
        for kind, ts_key, price_key in (
            ("entry", "entry_ts", "entry_price"),
            ("exit", "exit_ts", "exit_price"),
        ):
            ts = _ts_ns(row[ts_key])
            if (lo_ns is not None and ts < lo_ns) or (hi_ns is not None and ts > hi_ns):
                continue
            out.append(
                {
                    "t": ts // NS_PER_SECOND,
                    "kind": kind,
                    "side": side,
                    "price_ticks": int(row[price_key]),
                    "trade_index": index,
                    "net_cents": int(row["net_cents"]) if kind == "exit" else None,
                }
            )
    return sorted(out, key=lambda f: (f["t"], f["kind"] != "exit"))


def _source_frame(
    state: Any, begin: Mapping[str, Any], span: tuple[date, date], read: tuple[date, date], gateway: GatewayFn
) -> pl.DataFrame:
    """A synthetic run's whole frame (a random walk from its first bar, so never cut before it is
    built); a real run's bars of the read dates, after its whole span passed the window check."""
    root = str(begin.get("root"))
    if begin.get("kind") == SYNTHETIC:
        from pfb.engine.synthetic import synthetic_frame

        return synthetic_frame(root, span[0], span[1], seed=int(begin.get("seed") or 0))
    check_window(state, root, *span)
    from pfb.data.errors import ClosedWindowRefused, GatewayRefusal

    try:
        return gateway(root, *read)
    except ClosedWindowRefused as exc:
        reason = f"the data gateway refused a closed window ({exc.window_id})"
        raise forbidden("WindowClosed", reason) from exc
    except GatewayRefusal as exc:
        # a 403 with the refusal's class only; its text may name a store path, which never crosses
        # the API.
        reason = f"the data gateway refused the read ({type(exc).__name__})"
        raise forbidden("GatewayRefused", reason) from exc


def _span(begin: Mapping[str, Any]) -> tuple[date, date]:
    if begin.get("kind") == SYNTHETIC:
        from pfb.engine.synthetic import DEFAULT_SYNTHETIC_FIRST, DEFAULT_SYNTHETIC_LAST

        return (
            _trade_date(begin, "first") or DEFAULT_SYNTHETIC_FIRST,
            _trade_date(begin, "last") or DEFAULT_SYNTHETIC_LAST,
        )
    first, last = _trade_date(begin, "first"), _trade_date(begin, "last")
    if first is None or last is None:
        raise conflict("NoWindow", "the run's begin record names no first and last trade date")
    return first, last


def _read_span(span: tuple[date, date], lo: datetime | None, hi: datetime | None) -> tuple[date, date]:
    """The trade dates to read: the run's span narrowed to start..end (one day of slack each side)."""
    first, last = span
    if lo is not None:
        first = max(first, (lo.astimezone(UTC) if lo.tzinfo else lo).date() - ONE_DAY)
    if hi is not None:
        last = min(last, (hi.astimezone(UTC) if hi.tzinfo else hi).date() + ONE_DAY)
    if first > last:
        raise bad_request(f"start..end lies outside the run's trade dates {span[0]}..{span[1]}")
    return first, last


@router.get("/runs/{run_id}/bars")
def run_bars(
    request: Request,
    run_id: str,
    start: datetime | None = None,
    end: datetime | None = None,
    max_bars: int = Query(DEFAULT_MAX_BARS, ge=1, le=MAX_BARS_CAP),
) -> JSONResponse:
    from pfb.instruments.table import load_instruments

    state = state_of(request)
    run = known_run(state, run_id)
    if start is not None and end is not None and start > end:
        raise bad_request("start is after end")
    span = _span(run.begin)
    root = str(run.begin.get("root"))
    gateway: GatewayFn = request.app.state.gateway_fn
    frame = _source_frame(state, run.begin, span, _read_span(span, start, end), gateway)
    lo_ns, hi_ns = _ns(start), _ns(end)
    if lo_ns is not None:
        frame = frame.filter(pl.col("ts_event") >= lo_ns)
    if hi_ns is not None:
        frame = frame.filter(pl.col("ts_event") <= hi_ns)
    minutes, bars = aggregate(frame, max_bars)
    return ok(
        {
            "root": root,
            "tick_size": str(load_instruments().get(root).tick_size),
            "source_bar_minutes": SOURCE_BAR_MINUTES,
            "bar_minutes": minutes,
            "first": span[0],
            "last": span[1],
            "bars": bars.to_dicts(),
            "fills": fills(load_frame(run.directory, "trades"), lo_ns, hi_ns),
        }
    )
