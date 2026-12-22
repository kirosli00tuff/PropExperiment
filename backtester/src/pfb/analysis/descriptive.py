"""Descriptive views of one run's trades and days for the app: streaks and months.

Descriptive only: nothing here feeds a selection, a gate or a verdict (docs/TRIALS.md C4). Both functions read
the frames a run already wrote (trades.parquet, columns pfb.metrics.core.TRADE_COLUMNS; daily.parquet,
trade_date and net_cents) and read no bar.

streaks: trades in exit order (exit_ts, ties kept in ledger order); net_cents > 0 is a win, < 0 a loss and
== 0 ends a run of either kind without starting one. by_month: one row per calendar month of the CME trade
date, in month order; net_cents and days from the daily frame (every run day, zero-trade days included),
trades from the trade ledger by its trade_date (the exit's trade date), None when no ledger is given.
"""

from __future__ import annotations

import datetime as dt
from collections import Counter
from typing import Any

import polars as pl

WIN, LOSS, FLAT = 1, -1, 0
YYYYMMDD_MIN = 1_000_00_00  # an integer trade_date at or above this reads as yyyymmdd


class DescriptiveInputError(ValueError):
    """A frame lacks a column these views need, or holds nulls or a date type they cannot read."""


def _require(frame: pl.DataFrame, name: str, columns: tuple[str, ...]) -> None:
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise DescriptiveInputError(f"{name} lacks column(s) {missing}")
    for column in columns:
        if frame[column].null_count():
            raise DescriptiveInputError(f"{name}.{column} holds {frame[column].null_count()} null values")


def _nets(frame: pl.DataFrame, name: str) -> list[int]:
    series = frame["net_cents"]
    if not series.dtype.is_integer():
        raise DescriptiveInputError(f"{name}.net_cents must be integer cents, got {series.dtype}")
    return [int(v) for v in series.to_list()]


# ---------------------------------------------------------------------------------- streaks ----
def _outcome(net: int) -> int:
    return WIN if net > 0 else LOSS if net < 0 else FLAT


def _runs(outcomes: list[int]) -> list[tuple[int, int]]:
    """Maximal runs of equal outcomes as (outcome, length), flats included."""
    runs: list[tuple[int, int]] = []
    for o in outcomes:
        if runs and runs[-1][0] == o:
            runs[-1] = (o, runs[-1][1] + 1)
        else:
            runs.append((o, 1))
    return runs


def _histogram(runs: list[tuple[int, int]], kind: int) -> list[list[int]]:
    counts = Counter(length for o, length in runs if o == kind)
    return [[length, counts[length]] for length in sorted(counts)]


def streaks(trades: pl.DataFrame) -> dict[str, Any]:
    """Win and loss streaks over the trades in exit order.

    Returns {"longest_win", "longest_loss", "current" (+k: the ledger ends on k wins, -k: on k losses, 0: on a
    flat trade or no trade), "win_runs" and "loss_runs" ([[length, count], ...] by length ascending)}.
    """
    _require(trades, "trades", ("net_cents",))
    ordered = trades.sort("exit_ts", maintain_order=True) if "exit_ts" in trades.columns else trades
    runs = _runs([_outcome(n) for n in _nets(ordered, "trades")])
    longest = {kind: max((length for o, length in runs if o == kind), default=0) for kind in (WIN, LOSS)}
    current = runs[-1][0] * runs[-1][1] if runs else 0
    return {
        "longest_win": longest[WIN],
        "longest_loss": longest[LOSS],
        "current": current,
        "win_runs": _histogram(runs, WIN),
        "loss_runs": _histogram(runs, LOSS),
    }


# --------------------------------------------------------------------------------- by month ----
def _month_of(value: object) -> str:
    if isinstance(value, dt.date):  # a datetime too
        return f"{value.year:04d}-{value.month:02d}"
    if isinstance(value, int) and not isinstance(value, bool) and value >= YYYYMMDD_MIN:
        return f"{value // 10000:04d}-{value // 100 % 100:02d}"
    if isinstance(value, str) and len(value) >= 7 and value[4] == "-":
        return value[:7]
    raise DescriptiveInputError(f"trade_date {value!r} is not a date, a yyyymmdd integer or an ISO string")


def _months(frame: pl.DataFrame) -> list[str]:
    return [_month_of(v) for v in frame["trade_date"].to_list()]


def by_month(daily: pl.DataFrame, trades: pl.DataFrame | None) -> list[dict[str, Any]]:
    """One row per month: {"month": "YYYY-MM", "net_cents", "days", "trades" (None without a ledger)}.

    A month with trades but no daily row (never so for a run's own frames) is still listed, with 0 days.
    """
    _require(daily, "daily", ("trade_date", "net_cents"))
    net: dict[str, int] = {}
    days: Counter[str] = Counter()
    for month, cents in zip(_months(daily), _nets(daily, "daily"), strict=True):
        net[month] = net.get(month, 0) + cents
        days[month] += 1
    counted: Counter[str] | None = None
    if trades is not None:
        _require(trades, "trades", ("trade_date",))
        counted = Counter(_months(trades))
    months = sorted(set(net) | (set(counted) if counted is not None else set()))
    return [
        {
            "month": m,
            "net_cents": net.get(m, 0),
            "days": days[m],
            "trades": None if counted is None else counted[m],
        }
        for m in months
    ]
