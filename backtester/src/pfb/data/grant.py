"""Confirmation grants: the one way past the designated never-read window.

A request or a row the designated table (pfb.data.confirmwindows) holds is refused (raised, never filtered)
unless the call carries a ConfirmationGrant that verifies against the ledger's confirmation view, which the
GATEWAY loads itself (pfb.registry.confirmview.load_confirmation_view; never the caller's view):
- the read j exists (read_unknown), has begun (read_not_begun) and has no verdict of record (read_closed);
- the root is one of its members' roots (root_not_member);
- the request's [first, last], and every held row's trade-date label, lie inside its W (outside_window; a row
  held by time but labelled outside W is refused too);
- form t: today (America/Chicago) is after W's last trade date (window_not_elapsed); form e: every requested
  and held trade date is before today (row_not_before_today);
- bars (require_run): run_id and begin_sha256 name an open member trial of j (begun, no result) of the same
  root and window (run_not_open); files_for needs j only (it names files, it reads no row).
A malformed grant is grant_malformed. The grant lifts this refusal; of the closed windows of
config/closed_windows.toml, checked before it, it lifts only the ids of pfb.data.lift.LIFTABLE_CLOSED_WINDOWS
and only inside its W within a designated window; every other closed window stays binding.
No grant: no ledger read.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any, Protocol

import polars as pl

from pfb.data.confirmwindows import ConfirmationWindowTable
from pfb.data.errors import ConfirmationWindowRefused, GrantRefused
from pfb.data.guards import CT

FORM_E, FORM_T = "e", "t"
LABEL_COL, TS_COL = "trade_date", "ts_event"
SHA256_HEX_LEN = 64
_HEX = frozenset("0123456789abcdef")


class ReadViewLike(Protocol):
    """The fields of pfb.registry.confirmview.ConfirmationReadView the grant check reads."""

    @property
    def j(self) -> int: ...
    @property
    def form(self) -> str: ...
    @property
    def first(self) -> date: ...
    @property
    def last(self) -> date: ...
    @property
    def roots(self) -> frozenset[str]: ...
    @property
    def begun(self) -> bool: ...
    @property
    def closed(self) -> bool: ...
    @property
    def open_runs(self) -> Mapping[str, tuple[str, str, date, date]]: ...


class ViewLike(Protocol):
    """pfb.registry.confirmview.ConfirmationView: reads by j."""

    @property
    def reads(self) -> Mapping[int, Any]: ...


ViewSource = ViewLike | Callable[[], ViewLike]
TodaySource = date | Callable[[], date]


@dataclass(frozen=True)
class ConfirmationGrant:
    """A claim to read inside the designated window for confirmation read j; verified, never trusted."""

    j: int
    run_id: str | None = None
    begin_sha256: str | None = None


def today_ct() -> date:
    """Today's America/Chicago calendar date."""
    return datetime.now(CT).date()


def grant_of_permit(permit: object) -> ConfirmationGrant | None:
    """The grant a RunPermit carries: None without confirmation_j; else j, the run id and the begin sha256."""
    j = getattr(permit, "confirmation_j", None)
    if j is None:
        return None
    return ConfirmationGrant(j=j, run_id=getattr(permit, "run_id", None),
                             begin_sha256=getattr(permit, "record_sha256", None))  # fmt: skip


def load_view(registry: Any) -> ViewLike:
    """The ledger's confirmation view (pfb.registry.confirmview, chain and anchor checked) of a
    RegistryConfig."""
    from pfb.registry.confirmview import load_confirmation_view  # the registry imports pfb.data: on use

    return load_confirmation_view(registry)


def repo_view(pe_root: Path | None) -> Callable[[], ViewLike]:
    """A zero-argument source of this repository's ledger view (RegistryConfig.for_repo(pe_root)); nothing
    is read until it is called, so a call without a grant never reads the ledger."""

    def source() -> ViewLike:
        from pfb.registry.api import RegistryConfig  # imports the registry package: on use

        return load_view(RegistryConfig.for_repo(pe_root))

    return source


# --------------------------------------------------------------------------------- helpers ----
def _resolve_view(view: ViewSource) -> ViewLike:
    return view() if callable(view) else view


def _resolve_today(today: TodaySource) -> date:
    value = today() if callable(today) else today
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ConfirmationWindowRefused("", f"today must be a datetime.date, got {type(value).__name__}")
    return value


def _is_sha256(text: object) -> bool:
    return isinstance(text, str) and len(text) == SHA256_HEX_LEN and set(text) <= _HEX


def _well_formed(grant: object) -> bool:
    if not isinstance(grant, ConfirmationGrant):
        return False
    j_ok = isinstance(grant.j, int) and not isinstance(grant.j, bool) and grant.j >= 1
    run_ok = grant.run_id is None or (isinstance(grant.run_id, str) and bool(grant.run_id))
    sha_ok = grant.begin_sha256 is None or _is_sha256(grant.begin_sha256)
    return j_ok and run_ok and sha_ok


def _as_grant(window_id: str, grant: object) -> ConfirmationGrant:
    """grant itself, typed; an explicit refusal (never an assert, which python -O strips)."""
    if not isinstance(grant, ConfirmationGrant):
        raise GrantRefused(window_id, "grant_malformed", f"{grant!r} is not a ConfirmationGrant")
    return grant


def _verified_read(window_id: str, grant: object, root: str, view: ViewSource) -> ReadViewLike:
    """The read the grant names, after the checks that need no dates: form, j, begun, open, member root."""
    if not _well_formed(grant):
        raise GrantRefused(window_id, "grant_malformed", f"{grant!r} is not a well-formed ConfirmationGrant")
    grant = _as_grant(window_id, grant)
    read = _resolve_view(view).reads.get(grant.j)
    if read is None:
        raise GrantRefused(window_id, "read_unknown", f"no confirmation read j={grant.j} in the ledger")
    if read.form not in (FORM_E, FORM_T):
        raise GrantRefused(window_id, "grant_malformed", f"read j={grant.j} has form {read.form!r}")
    if not read.begun:
        raise GrantRefused(window_id, "read_not_begun", f"confirmation read j={grant.j} has not begun")
    if read.closed:
        raise GrantRefused(window_id, "read_closed", f"confirmation read j={grant.j} has a verdict of record")
    if root not in read.roots:
        raise GrantRefused(window_id, "root_not_member", f"{root} is not a member root of read j={grant.j}")
    return read


def _check_span(window_id: str, read: ReadViewLike, root: str, first: date, last: date, today: date) -> None:
    """[first, last] inside W, then the form's clock rule (t: today after W; e: last before today)."""
    if first < read.first or last > read.last:
        span = f"{root} {first}..{last} is not inside W {read.first}..{read.last} of j={read.j}"
        raise GrantRefused(window_id, "outside_window", span)
    if read.form == FORM_T and not today > read.last:
        raise GrantRefused(window_id, "window_not_elapsed",
                           f"form t: today {today} is not after W's last trade date {read.last}")  # fmt: skip
    if read.form == FORM_E and not last < today:
        raise GrantRefused(window_id, "row_not_before_today",
                           f"form e: trade date {last} is not before today {today}")  # fmt: skip


def _check_run(window_id: str, grant: ConfirmationGrant, read: ReadViewLike, root: str, first: date,
               last: date) -> None:  # fmt: skip
    run = read.open_runs.get(grant.run_id) if grant.run_id is not None else None
    if run is None or tuple(run) != (grant.begin_sha256, root, first, last):
        raise GrantRefused(window_id, "run_not_open",
                           f"run {grant.run_id!r} is not an open member trial of j={read.j} with begin "
                           f"{grant.begin_sha256!r}, root {root} and window {first}..{last}")  # fmt: skip


# ---------------------------------------------------------------------------------- checks ----
def check_request(
    table: ConfirmationWindowTable,
    root: str,
    first: date,
    last: date,
    grant: ConfirmationGrant | None,
    view: ViewSource,
    today: TodaySource,
    *,
    require_run: bool = False,
) -> None:
    """Raise unless [first, last] touches no designated window of root, or the grant verifies (see module).
    view and today may be zero-argument callables: they are called only when a window is touched and a
    grant is given."""
    hits = table.request_hits(root, first, last)
    if not hits:
        return
    if grant is None:
        raise ConfirmationWindowRefused(
            hits[0],
            f"{root} {first}..{last} touches the designated never-read window(s) {', '.join(hits)} "
            ": only a registered, begun confirmation read may read it",
        )
    verify_grant(hits[0], grant, root, first, last, view, today, require_run=require_run)


def verify_grant(
    window_id: str,
    grant: object,
    root: str,
    first: date,
    last: date,
    view: ViewSource,
    today: TodaySource,
    *,
    require_run: bool,
) -> ReadViewLike:
    """The read a grant names, once every check of the module holds for root and [first, last] (raises a
    GrantRefused naming the failed check, under window_id)."""
    read = _verified_read(window_id, grant, root, view)
    _check_span(window_id, read, root, first, last, _resolve_today(today))
    if require_run:
        _check_run(window_id, _as_grant(window_id, grant), read, root, first, last)
    return read


def check_rows(
    table: ConfirmationWindowTable,
    root: str,
    frame: pl.DataFrame,
    grant: ConfirmationGrant | None,
    view: ViewSource,
    today: TodaySource,
    *,
    label_col: str = LABEL_COL,
    ts_cols: tuple[str, ...] = (TS_COL,),
) -> None:
    """Raise unless no row of frame lies in a designated window of root (label OR any ts_col), or the grant
    verifies and every held row's label lies inside W (and before today for form e; form t needs today after
    W). label_col is a Date column; ts_cols are Int64 UTC nanoseconds (a null instant holds nothing)."""
    hit = table.first_holding(root, frame, label_col, ts_cols)
    if hit is None:
        return
    window_id, rows = hit
    if grant is None:
        raise ConfirmationWindowRefused(
            window_id, f"{root}: {rows} row(s) inside the designated never-read window {window_id}"
        )
    read = _verified_read(window_id, grant, root, view)
    held = frame.filter(table.row_mask(root, label_col, ts_cols))
    labels = held[label_col]
    low, high = labels.min(), labels.max()
    if labels.null_count() or not isinstance(low, date) or not isinstance(high, date):
        raise GrantRefused(window_id, "outside_window", f"{root}: a held row has no trade-date label")
    _check_span(window_id, read, root, low, high, _resolve_today(today))


__all__ = [
    "ConfirmationGrant", "ReadViewLike", "ViewLike", "check_request", "check_rows", "grant_of_permit",
    "load_view", "repo_view", "today_ct", "verify_grant",
]  # fmt: skip
