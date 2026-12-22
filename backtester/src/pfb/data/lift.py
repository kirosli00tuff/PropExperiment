"""The one closed window a verified confirmation grant may lift.

config/closed_windows.toml is checked FIRST on every read. Its open-ended sealed holdout "demo_holdout_tail"
(every root, from trade date 2026-05-18) covers the whole designated never-read window, so without this module
no confirmation read could ever register or read. LIFTABLE_CLOSED_WINDOWS names the only closed-window ids a
grant may lift; every other closed window stays binding under a grant, by label and by UTC span.

A request is lifted only when ALL hold:
- every closed window its trade-date range touches is in LIFTABLE_CLOSED_WINDOWS;
- [first, last] lies inside one designated window of the root (config/confirmation_windows.toml);
- the grant verifies exactly as pfb.data.grant verifies it (verify_grant: read known, begun, no verdict,
  member root, [first, last] inside W, the form's clock rule, and for bars an open member run);
- W itself lies inside one designated window of the root;
- the root is not in UNLIFTABLE_ROOTS (ES, MES: the sealed holdout stays closed for both).
Otherwise the closed window's own refusal is raised unchanged (its grant failure, if any, as the cause).
A lifted request's ROWS pass a lifted window only when the row lies inside W: its trade-date label inside W
and every non-null instant (ts_event; a day input's availability columns) inside a designated window of the
root by UTC time. Any other row of a lifted window stays closed (bars: refused; day inputs: dropped).

Registration of a [confirmation] file (pfb.runner.confirm.check_root) has no grant yet: there the closed
refusal is lifted only when every window it names is liftable, W lies wholly inside a designated window
and the root is not ES or MES.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

import polars as pl

from pfb.data.confirmwindows import ConfirmationWindowTable
from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused
from pfb.data.grant import TodaySource, ViewSource, verify_grant
from pfb.data.windows import INT64_MAX, WindowTable

LIFTABLE_CLOSED_WINDOWS: frozenset[str] = frozenset({"demo_holdout_tail"})
# The sealed holdout stays closed for ES and MES under every grant (registration of a [confirmation] file
# refuses these roots too).
UNLIFTABLE_ROOTS: frozenset[str] = frozenset({"ES", "MES"})


class NotLifted(LookupError):
    """Internal: a condition of the lift does not hold (the closed refusal is raised in its place)."""


def is_liftable(window_ids: Iterable[str]) -> bool:
    """True iff window_ids is non-empty and every id is in LIFTABLE_CLOSED_WINDOWS."""
    ids = frozenset(window_ids)
    return bool(ids) and ids <= LIFTABLE_CLOSED_WINDOWS


@dataclass(frozen=True)
class Lift:
    """A verified lift of window_ids for root over the read's W (first..last) inside the designated table."""

    root: str
    window_ids: frozenset[str]
    first: date
    last: date
    designated: ConfirmationWindowTable

    def exempt(self, label_col: str, ts_cols: tuple[str, ...]) -> pl.Expr:
        """True for a row inside W: its label (a Date column) inside W and every non-null instant of ts_cols
        (Int64 UTC ns) inside a designated window of the root by time. A null label is never exempt."""
        label = pl.col(label_col)
        mask = label.is_between(pl.lit(self.first), pl.lit(self.last)).fill_null(False)
        for ts_col in ts_cols:
            mask = mask & (pl.col(ts_col).is_null() | self._held_by_time(ts_col).fill_null(False))
        return mask

    def _held_by_time(self, ts_col: str) -> pl.Expr:
        held = pl.lit(False)
        for window in self.designated.for_root(self.root):
            start = pl.lit(min(window.utc_start_ns, INT64_MAX), dtype=pl.Int64)
            end = pl.lit(min(window.utc_end_ns, INT64_MAX), dtype=pl.Int64)
            held = held | ((pl.col(ts_col) >= start) & (pl.col(ts_col) < end))
        return held


def registration_lifted(
    refusal: object, designated: ConfirmationWindowTable, root: str, first: date, last: date
) -> bool:
    """Registration of a [confirmation] file: True iff refusal is a closed-window refusal (not a designated
    one) whose every window is liftable and W = [first, last] lies wholly inside a designated window."""
    if not isinstance(refusal, ClosedWindowRefused) or isinstance(refusal, ConfirmationWindowRefused):
        return False
    if root in UNLIFTABLE_ROOTS:
        return False
    return is_liftable(refusal.window_ids) and designated.contains(root, first, last)


def grant_lift(
    windows: WindowTable, designated: ConfirmationWindowTable, root: str, first: date, last: date,
    grant: object, view: ViewSource, today: TodaySource, *, require_run: bool,
) -> Lift:  # fmt: skip
    """The lift of the closed windows [first, last] touches (see module); NotLifted, or the grant's own
    refusal (pfb.data.grant), when a condition fails."""
    if grant is None:
        raise NotLifted("no grant")
    if root in UNLIFTABLE_ROOTS:
        raise NotLifted(f"{root}: ES and MES stay closed; no grant lifts a window for ES or MES")
    touched = windows.request_hits(root, first, last)
    if not is_liftable(touched):
        raise NotLifted(f"{root} {first}..{last} touches closed window(s) {touched} not all liftable")
    if not designated.contains(root, first, last):
        raise NotLifted(f"{root} {first}..{last} is not inside one designated window")
    window_id = designated.request_hits(root, first, last)[0]
    read = verify_grant(window_id, grant, root, first, last, view, today, require_run=require_run)
    if not designated.contains(root, read.first, read.last):
        raise NotLifted(f"W {read.first}..{read.last} of j={read.j} is not inside one designated window")
    return Lift(root=root, window_ids=frozenset(touched), first=read.first, last=read.last,
                designated=designated)  # fmt: skip


def lift_or_refuse(
    refusal: ClosedWindowRefused, windows: WindowTable, designated: ConfirmationWindowTable, root: str,
    first: date, last: date, grant: object, view: ViewSource, today: TodaySource, *, require_run: bool,
) -> Lift:  # fmt: skip
    """The gateway's request step: the lift, else the closed refusal itself (fail closed: any failure of the
    lift, a ledger that cannot be loaded included, raises the closed refusal with that failure as cause)."""
    try:
        return grant_lift(windows, designated, root, first, last, grant, view, today, require_run=require_run)
    except Exception as exc:  # noqa: BLE001  # every failure refuses; the cause is kept
        raise refusal from exc


def day_lift(
    windows: WindowTable, designated: ConfirmationWindowTable, root: str, first: date, last: date,
    grant: object, view: ViewSource, today: TodaySource,
) -> Lift | None:  # fmt: skip
    """The day-input loader's lift (require_run, as bars): None when a condition fails, so the closed windows
    drop the rows as without a grant; a ledger that cannot be loaded raises."""
    try:
        return grant_lift(windows, designated, root, first, last, grant, view, today, require_run=True)
    except (NotLifted, ConfirmationWindowRefused):
        return None


__all__ = [
    "LIFTABLE_CLOSED_WINDOWS", "UNLIFTABLE_ROOTS", "Lift", "NotLifted", "day_lift", "grant_lift",
    "is_liftable", "lift_or_refuse", "registration_lifted",
]  # fmt: skip
