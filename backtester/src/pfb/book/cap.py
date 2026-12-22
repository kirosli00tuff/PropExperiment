"""The plan's eval cap on a pooled book.

Size is counted in integer micro units: a mini (or full-size) contract is 10 units, a micro 1
(units_per_contract = MICROS_PER_MINI // contracts_per_mini). cap_units = 10 * the plan's
eval.max_contracts_minis. Every member trade is swept by (entry_ts, member order, row): member order is the
book's registered priority. A trade is accepted iff the units open at its entry plus its own units stay at or
under cap_units, a trade being open on [entry_ts, exit_ts); otherwise it is skipped WHOLE (never cut to fit).
A skipped trade holds nothing, so it never blocks a later one. Integers only.
"""

from __future__ import annotations

import heapq
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from pfb.prop.pool import MICROS_PER_MINI


@dataclass(frozen=True)
class Trade:
    """One member round trip as the sweep and the series read it (int64 ns timestamps, integer cents)."""

    entry_ts: int
    exit_ts: int
    contracts: int
    entry_date: date  # the trade date of its entry minute
    trade_date: date  # the trade date of its exit minute (the engine's trades.parquet trade_date)
    net_cents: int


@dataclass(frozen=True)
class MemberTrades:
    """One member's trades in row order and its size in micro units per contract; priority = list position."""

    units_per_contract: int
    trades: tuple[Trade, ...]


@dataclass(frozen=True)
class CapResult:
    """accepted[i][r]: member i's trade r was kept; skipped_by_member[i]: member i's skipped trades."""

    cap_units: int
    accepted: tuple[tuple[bool, ...], ...]

    @property
    def skipped_by_member(self) -> tuple[int, ...]:
        return tuple(sum(1 for kept in member if not kept) for member in self.accepted)

    @property
    def skipped_trades(self) -> int:
        return sum(self.skipped_by_member)


def units_per_contract(contracts_per_mini: int) -> int:
    """10 for a mini (1 contract per mini), 1 for a micro (10 per mini); ValueError for anything else."""
    if contracts_per_mini not in (1, MICROS_PER_MINI):
        raise ValueError(f"contracts_per_mini {contracts_per_mini} has no integer micro-unit size")
    return MICROS_PER_MINI // contracts_per_mini


def cap_trades(members: Sequence[MemberTrades], cap_units: int) -> CapResult:
    """The sweep of the module docstring; members in priority order."""
    if isinstance(cap_units, bool) or not isinstance(cap_units, int) or cap_units < 0:
        raise ValueError(f"cap_units {cap_units!r} must be an integer >= 0")
    order = sorted(
        (trade.entry_ts, i, r) for i, member in enumerate(members) for r, trade in enumerate(member.trades)
    )
    kept = [[False] * len(member.trades) for member in members]
    open_heap: list[tuple[int, int]] = []  # (exit_ts, units) of accepted trades still open
    open_units = 0
    for entry_ts, i, r in order:
        while open_heap and open_heap[0][0] <= entry_ts:
            open_units -= heapq.heappop(open_heap)[1]
        trade = members[i].trades[r]
        units = trade.contracts * members[i].units_per_contract
        if open_units + units <= cap_units:
            kept[i][r] = True
            open_units += units
            heapq.heappush(open_heap, (trade.exit_ts, units))
    return CapResult(cap_units=cap_units, accepted=tuple(tuple(k) for k in kept))
