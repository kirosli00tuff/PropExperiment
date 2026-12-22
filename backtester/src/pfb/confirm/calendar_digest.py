"""The calendar digest of a confirmation window W.

A read's verdict counts W's trade dates, sessions and must-be-flat intervals on the calendars in force. The
read's record pins them: registration stores `window_calendar(roots, W).to_json()` in confirmation.calendar;
the verdict script (and the verdict recheck of `pfb registry verify`) recomputes it from the calendars in
force and refuses on a different sha256 (CalendarDigestMismatch, no verdict written).

The digest covers W only, never the files' hash, so a later extension of the calendars for another window
leaves it unchanged. Per calendar group of the member roots (each group's calendar holds the same trade
dates, intervals and flat-by rule for every root it lists): every trade date of W, the open intervals of
those trade dates (pfb.instruments.sessions.open_intervals) and the must-be-flat intervals over them
(must_be_flat_intervals_ns), all integer UTC nanoseconds, in the canonical JSON of DIGEST_ENCODING (sorted
keys, no spaces, UTF-8). Beside the sha256 the record keeps, per group, its member roots, its trade-date
count and its count of rule-derived dates inside W (config/calendars/SOURCES.md: dates not yet read from a
published schedule; re-check them before the read begins). Any calendar error (a root no calendar lists,
W outside the coverage, a pin mismatch) is a WindowCalendarError naming its cause.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from pfb.instruments.calendar import CalendarError, from_day_ordinal
from pfb.instruments.sessions import group_of, must_be_flat_intervals_ns, open_intervals, rule_derived_dates
from pfb.instruments.table import UnknownRoot

DIGEST_ENCODING = "pfb.wcalendar/1"
CALENDAR_KEYS = frozenset({"encoding", "sha256", "groups"})
GROUP_KEYS = frozenset({"roots", "trade_dates", "rule_derived"})


class WindowCalendarError(Exception):
    """The calendars in force cannot give W's digest for a member root (the cause is in the text)."""


@dataclass(frozen=True)
class GroupFacts:
    roots: tuple[str, ...]
    trade_dates: int
    rule_derived: int


@dataclass(frozen=True)
class WindowCalendar:
    """W's digest over the member roots' groups, and per group its roots and counts."""

    sha256: str
    groups: Mapping[str, GroupFacts]

    @property
    def min_trade_dates(self) -> int:
        """The fewest trade dates of W over the groups (the densest reading of n_W)."""
        return min(g.trade_dates for g in self.groups.values())

    def to_json(self) -> dict[str, Any]:
        return {
            "encoding": DIGEST_ENCODING,
            "sha256": self.sha256,
            "groups": {
                name: {"roots": list(g.roots), "trade_dates": g.trade_dates, "rule_derived": g.rule_derived}
                for name, g in sorted(self.groups.items())
            },
        }


WindowCalendarFn = Callable[[Iterable[str], date, date], WindowCalendar]


def _groups(roots: Iterable[str], directory: Path | None) -> dict[str, tuple[str, ...]]:
    named: dict[str, list[str]] = {}
    for root in sorted(set(roots)):
        named.setdefault(group_of(root, directory), []).append(root)
    if not named:
        raise WindowCalendarError("a window calendar needs at least one member root")
    return {group: tuple(listed) for group, listed in sorted(named.items())}


def _group_payload(root: str, first: date, last: date, directory: Path | None) -> dict[str, Any]:
    """One group's canonical content over W, read through one of its roots."""
    starts, ends, days = open_intervals(root, first, last, directory)
    flat_starts, flat_ends = must_be_flat_intervals_ns(root, first, last, directory)
    trade_dates = sorted({int(d) for d in days.tolist()})
    if not trade_dates:
        raise WindowCalendarError(f"{root}: no trade date in {first}..{last}")
    return {
        "trade_dates": [from_day_ordinal(d).isoformat() for d in trade_dates],
        "open": [
            [int(s), int(e), int(d)]
            for s, e, d in zip(starts.tolist(), ends.tolist(), days.tolist(), strict=True)
        ],  # fmt: skip
        "flat": [[int(s), int(e)] for s, e in zip(flat_starts.tolist(), flat_ends.tolist(), strict=True)],
    }


def canonical_digest(payload: Mapping[str, Any]) -> str:
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def window_calendar(
    roots: Iterable[str], first: date, last: date, directory: Path | None = None
) -> WindowCalendar:
    """W's digest from the calendars in `directory` (default config/calendars, pinned); see the module
    docstring. WindowCalendarError when a root has no calendar or the calendar cannot serve W."""
    if first > last:
        raise WindowCalendarError(f"window {first}..{last} is empty")
    try:
        groups = _groups(roots, directory)
        payloads = {g: _group_payload(listed[0], first, last, directory) for g, listed in groups.items()}
        derived = {
            g: len(rule_derived_dates(listed[0], first, last, directory)) for g, listed in groups.items()
        }
    except (CalendarError, UnknownRoot) as exc:
        raise WindowCalendarError(f"{type(exc).__name__}: {exc}") from exc
    digest = canonical_digest(
        {"encoding": DIGEST_ENCODING, "window": [first.isoformat(), last.isoformat()], "groups": payloads}
    )
    facts = {
        g: GroupFacts(roots=groups[g], trade_dates=len(payloads[g]["trade_dates"]), rule_derived=derived[g])
        for g in groups
    }
    return WindowCalendar(sha256=digest, groups=facts)


def calendar_in(directory: Path | None) -> WindowCalendarFn:
    """window_calendar bound to a calendar directory (a test's tmp copy)."""

    def bound(roots: Iterable[str], first: date, last: date) -> WindowCalendar:
        return window_calendar(roots, first, last, directory)

    return bound


__all__ = [
    "CALENDAR_KEYS", "DIGEST_ENCODING", "GROUP_KEYS", "GroupFacts", "WindowCalendar", "WindowCalendarError",
    "WindowCalendarFn", "calendar_in", "canonical_digest", "window_calendar",
]  # fmt: skip
