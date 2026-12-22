"""Every trade date of a confirmation window W for one root.

The R4-e and R4-t series runs over EVERY trade date of W (a date without a trade is 0). The trade dates
come from the root's calendar (pfb.instruments.sessions.calendar_of); a W the calendar does not cover, or a
root no calendar lists, is refused (CalendarNotCovering): the verdict never guesses a trade date.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

from pfb.confirm.verdict_errors import CALENDAR_NOT_COVERING, VerdictRefused
from pfb.instruments.calendar import CalendarError
from pfb.instruments.sessions import calendar_of
from pfb.instruments.table import UnknownRoot

TradeDatesFn = Callable[[str, date, date], tuple[date, ...]]


def calendar_trade_dates(
    root: str, first: date, last: date, directory: Path | None = None
) -> tuple[date, ...]:
    """The calendar's trade dates of root in [first, last], ascending; CalendarNotCovering otherwise.
    directory: the calendar folder (default config/calendars, pinned; a test passes a tmp copy)."""
    if first > last:
        raise VerdictRefused(CALENDAR_NOT_COVERING, f"window {first}..{last} is empty")
    try:
        cal = calendar_of(root, directory)
        cal.check_coverage(first, last)
        days = [first + timedelta(days=n) for n in range((last - first).days + 1)]
        booked = tuple(day for day in days if cal.books(day))
    except (CalendarError, UnknownRoot) as exc:
        raise VerdictRefused(
            CALENDAR_NOT_COVERING, f"no calendar covers {root} over {first}..{last}: {exc}"
        ) from exc
    if not booked:
        raise VerdictRefused(CALENDAR_NOT_COVERING, f"{root} has no trade date in {first}..{last}")
    return booked


def trade_dates_in(directory: Path | None) -> TradeDatesFn:
    """calendar_trade_dates bound to a calendar directory (a test's tmp copy)."""

    def bound(root: str, first: date, last: date) -> tuple[date, ...]:
        return calendar_trade_dates(root, first, last, directory)

    return bound
