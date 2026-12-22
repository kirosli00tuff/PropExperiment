"""The pooled daily net of a book (TRIALS.md section 8 clause 3).

pooled_series(inputs, capped=...): each member's daily nets (int cents) summed over the UNION of the members'
trade dates by analysis.book_gate.pool_daily (a member adds 0 on a date it has no row). Capped (the tested
series): a member's net on a date is the sum of its ACCEPTED trades dated there (pfb.book.cap, member
order = priority). Uncapped (information): its daily net. Both need every member's trades to close on the
trade date they opened on and its daily net on each date to equal its trades' sum there; else TradeSpansDates
(a day's mark-to-market would then not be its trades' net, and a skipped trade could not be removed from one
date).

book_member_series is the seam between the verdict and the book code (confirm.verdict_io.BookSeriesFn): the
capped pooled series of a book that is the one member of a confirmation read, on EVERY trade date of W (the
union of the member roots' calendars, 0 where no row), every daily row inside W and on a trade date; realized
trades = accepted trades. The cap is the one the read REGISTERED (record confirmation.members[0].cap_units),
each member's size its registered units (confirmation.members[0].units): neither the plan file nor
config/instruments.toml is opened on this path. The series carries each book member's accepted trades and
their per-trade sd (book_realized: clause 8's realized inputs).
A refusal inside it is a VerdictRefused with the verdict's own code (VERDICT_CODE_OF). It needs the begin
records (which name each run's member) and the trade-date function, which book_series_for binds from the
replayed ledger state; called without them it refuses (BookSeriesUnavailable).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pfb.analysis.book_gate import pool_daily
from pfb.book import errors as book_errors
from pfb.book.cap import cap_trades
from pfb.book.errors import (
    DATE_NOT_TRADE_DATE,
    DATE_OUTSIDE_WINDOW,
    MEMBER_NOT_RUN,
    MEMBER_RERUN,
    TRADE_SPANS_DATES,
    BookRefused,
)
from pfb.book.inputs import (
    REPO_FIRMS_DIR,
    BookInputs,
    MemberInputs,
    checked_artifacts,
    read_member,
    registered_cap_units,
    registered_units,
    with_registered_cap,
)
from pfb.book.power import Realized, realized_of
from pfb.confirm import verdict_errors as verdict_codes
from pfb.confirm.verdict import MemberSeries
from pfb.confirm.verdict_errors import BOOK_SERIES_UNAVAILABLE, VerdictRefused

if TYPE_CHECKING:
    from pfb.registry.confirmview import RunRef
    from pfb.registry.records import LedgerState

TradeDatesFn = Callable[[str, date, date], tuple[date, ...]]
SeriesFn = Callable[[Sequence["RunRef"], Mapping[str, Any], Path, tuple[date, date]], MemberSeries]
VERDICT_CODE_OF = {
    book_errors.TRADE_SPANS_DATES: verdict_codes.SERIES_INVALID,
    book_errors.SERIES_INVALID: verdict_codes.SERIES_INVALID,
    book_errors.ARTIFACT_UNCHECKED: verdict_codes.ARTIFACT_UNCHECKED,
    book_errors.ARTIFACT_MISMATCH: verdict_codes.ARTIFACT_MISMATCH,
    book_errors.DATE_OUTSIDE_WINDOW: verdict_codes.DATE_OUTSIDE_WINDOW,
    book_errors.DATE_NOT_TRADE_DATE: verdict_codes.DATE_NOT_TRADE_DATE,
    book_errors.MEMBER_NOT_RUN: verdict_codes.MEMBER_NOT_RUN,
    book_errors.MEMBER_RERUN: verdict_codes.MEMBER_RERUN,
}  # any other book code (no plan, an unsized root) -> BookSeriesUnavailable


@dataclass(frozen=True)
class PooledSeries:
    """The pooled book on its dates (int cents): trades = trades in the series (accepted ones when capped)."""

    dates: tuple[date, ...]
    net_cents: tuple[int, ...]
    trades: int
    skipped_by_member: tuple[int, ...]

    @property
    def total_cents(self) -> int:
        return sum(self.net_cents)

    @property
    def skipped_trades(self) -> int:
        return sum(self.skipped_by_member)


def _yyyymmdd(d: date) -> int:
    return d.year * 10000 + d.month * 100 + d.day


def require_consistent(member: MemberInputs) -> None:
    """TradeSpansDates unless every trade closes on its entry's trade date and each date's daily net equals
    the sum of the member's trades dated there."""
    spanning = sum(1 for t in member.trades if t.entry_date != t.trade_date)
    if spanning:
        raise BookRefused(
            TRADE_SPANS_DATES,
            f"run {member.run_id}: {spanning} trade(s) enter and exit on different trade dates",
        )
    by_trades: dict[date, int] = {}
    for t in member.trades:
        by_trades[t.trade_date] = by_trades.get(t.trade_date, 0) + t.net_cents
    daily = dict(member.daily_nets)
    differing = sum(1 for d in set(daily) | set(by_trades) if daily.get(d, 0) != by_trades.get(d, 0))
    if differing:
        raise BookRefused(
            TRADE_SPANS_DATES,
            f"run {member.run_id}: on {differing} date(s) the daily net differs from its trades' sum",
        )


def _check_dates(
    members: Sequence[MemberInputs], dates: tuple[date, ...] | None, window: tuple[date, date] | None
) -> None:
    first, last = window if window is not None else (date.min, date.max)
    known = None if dates is None else set(dates)
    for m in members:
        outside = sum(1 for d, _ in m.daily_nets if not first <= d <= last)
        if outside:
            raise BookRefused(DATE_OUTSIDE_WINDOW, f"run {m.run_id}: {outside} daily row(s) dated outside W")
        if known is not None:
            strange = sum(1 for d, _ in m.daily_nets if d not in known)
            if strange:
                raise BookRefused(
                    DATE_NOT_TRADE_DATE, f"run {m.run_id}: {strange} daily row(s) on no trade date"
                )


def _member_rows(member: MemberInputs, kept: Sequence[bool] | None) -> list[tuple[int, int]]:
    """(yyyymmdd, cents) on each of the member's daily dates: its daily net, or its kept trades' sum."""
    if kept is None:
        return [(_yyyymmdd(d), net) for d, net in member.daily_nets]
    by_date: dict[date, int] = {}
    for trade, keep in zip(member.trades, kept, strict=True):
        if keep:
            by_date[trade.trade_date] = by_date.get(trade.trade_date, 0) + trade.net_cents
    return [(_yyyymmdd(d), by_date.get(d, 0)) for d, _ in member.daily_nets]


def pooled_series(
    inputs: BookInputs,
    *,
    capped: bool,
    dates: tuple[date, ...] | None = None,
    window: tuple[date, date] | None = None,
) -> PooledSeries:
    """The pooled series (module docstring); on `dates` when given (0 where no member has a row)."""
    members = inputs.members
    for m in members:
        require_consistent(m)
    _check_dates(members, dates, window)
    if capped:
        accepted = cap_trades([m.member_trades() for m in members], inputs.cap_units).accepted
    else:
        accepted = tuple(tuple(True for _ in m.trades) for m in members)
    pooled = pool_daily(
        [_member_rows(m, kept if capped else None) for m, kept in zip(members, accepted, strict=True)]
    )
    by_int = dict(zip(pooled.dates, pooled.net_cents, strict=True))
    if dates is None:
        named = {_yyyymmdd(d): d for m in members for d, _ in m.daily_nets}
        dates = tuple(named[i] for i in pooled.dates)
    return PooledSeries(
        dates=dates,
        net_cents=tuple(by_int.get(_yyyymmdd(d), 0) for d in dates),
        trades=sum(sum(kept) for kept in accepted),
        skipped_by_member=tuple(sum(1 for k in kept if not k) for kept in accepted),
    )


def capped_realized(inputs: BookInputs) -> tuple[Realized, ...]:
    """Each member's ACCEPTED trades under the cap (count, population sd of their net cents): the realized
    inputs of clause 8 on the tested (capped) series."""
    accepted = cap_trades([m.member_trades() for m in inputs.members], inputs.cap_units).accepted
    return tuple(
        realized_of([t.net_cents for t, keep in zip(m.trades, kept, strict=True) if keep])
        for m, kept in zip(inputs.members, accepted, strict=True)
    )


# --------------------------------------------------------------------------------- the seam between the
# verdict and the book code ----
def _member_order(
    run_refs: Sequence[RunRef], record: Mapping[str, Any], begins: Mapping[str, Mapping[str, Any]]
) -> list[tuple[int, RunRef]]:
    from pfb.registry.bookfile import member_index
    from pfb.registry.errors import RegistryError

    found: dict[int, RunRef] = {}
    for ref in run_refs:
        begin = begins.get(ref.run_id)
        if begin is None:
            raise BookRefused(MEMBER_NOT_RUN, f"run {ref.run_id} has no begin record")
        try:
            index = member_index(begin, record, f"run {ref.run_id}")
        except RegistryError as exc:
            raise BookRefused(MEMBER_NOT_RUN, str(exc)) from exc
        if index in found:
            raise BookRefused(MEMBER_RERUN, f"book member {index + 1} holds two runs")
        found[index] = ref
    missing = [i + 1 for i in range(len(record["book"]["members"])) if i not in found]
    if missing:
        raise BookRefused(MEMBER_NOT_RUN, f"book members {missing} have no run")
    return sorted(found.items())


def _seam_series(
    run_refs: Sequence[RunRef],
    record: Mapping[str, Any],
    runs_dir: Path,
    window: tuple[date, date],
    begins: Mapping[str, Mapping[str, Any]],
    trade_dates_of: TradeDatesFn,
) -> MemberSeries:
    cap_units, units = registered_cap_units(record), registered_units(record)
    if cap_units is None or units is None:
        raise BookRefused(book_errors.PLAN_UNAVAILABLE, "the read's record is no confirmation read")
    members, artifacts = [], {}
    for index, ref in _member_order(run_refs, record, begins):
        artifacts[ref.run_id] = checked_artifacts(runs_dir / ref.run_id, ref.run_id, ref.artifact_sha256)
        members.append(read_member(runs_dir / ref.run_id, ref.run_id, ref.root, index, units=units[index]))
    first, last = window
    inputs = with_registered_cap(
        record["hypothesis_id"], record, 0, members, cap_units=cap_units, artifact_sha256=artifacts
    )
    calendar = sorted({d for root in record["roots"] for d in trade_dates_of(root, first, last)})
    series = pooled_series(inputs, capped=True, dates=tuple(calendar), window=window)
    return MemberSeries(
        dates_nets=tuple(zip(series.dates, series.net_cents, strict=True)),
        realized_trades=series.trades,
        net_cents=series.total_cents,
        book_realized=tuple((r.trades, r.trade_sd_cents) for r in capped_realized(inputs)),
    )


def book_member_series(
    run_refs: Sequence[RunRef],
    read_record: Mapping[str, Any],
    runs_dir: Path,
    window: tuple[date, date],
    *,
    begins: Mapping[str, Mapping[str, Any]] | None = None,
    trade_dates_of: TradeDatesFn | None = None,
    firms_dir: Path = REPO_FIRMS_DIR,
) -> MemberSeries:
    """The capped pooled series of a book member of a confirmation read (module docstring). firms_dir is
    kept for the signature and not read: the cap is the registered one."""
    from pfb.registry.bookfile import is_book_record

    del firms_dir

    if begins is None or trade_dates_of is None:
        raise VerdictRefused(
            BOOK_SERIES_UNAVAILABLE, "a book member's series needs the begin records and the trade dates of W"
        )
    if not is_book_record(read_record):
        raise VerdictRefused(BOOK_SERIES_UNAVAILABLE, "the read's record carries no book: no book series")
    try:
        return _seam_series(run_refs, read_record, runs_dir, window, begins, trade_dates_of)
    except BookRefused as exc:
        raise VerdictRefused(VERDICT_CODE_OF.get(exc.code, BOOK_SERIES_UNAVAILABLE), exc.reason) from exc


def book_series_for(state: LedgerState, trade_dates_of: TradeDatesFn) -> SeriesFn:
    """The BookSeriesFn of a replayed ledger state: book_member_series with its begin records bound."""

    def series(
        run_refs: Sequence[RunRef], read_record: Mapping[str, Any], runs_dir: Path, window: tuple[date, date]
    ) -> MemberSeries:
        return book_member_series(
            run_refs, read_record, runs_dir, window, begins=state.begun, trade_dates_of=trade_dates_of
        )

    return series
