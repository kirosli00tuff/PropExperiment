"""The shape of a confirm_read's calendar digest (pfb.confirm.calendar_digest).

Registration stores W's digest as computed by pfb.runner.confirm from the calendars in force; the record
holds it as an input. Ledger replay checks its shape only (the calendars are not opened while the ledger
replays: a calendar edit cannot stop the ledger); the verdict script and the verdict recheck recompute it
and refuse a different sha256 (CalendarDigestMismatch).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pfb.confirm.calendar_digest import CALENDAR_KEYS, DIGEST_ENCODING, GROUP_KEYS
from pfb.registry.errors import ConfirmationInvalid
from pfb.registry.inputs import SHA_RE


def _count(value: object, minimum: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def _group_ok(facts: object) -> bool:
    if not isinstance(facts, dict) or set(facts) != GROUP_KEYS:  # pyright: ignore[reportUnknownArgumentType]
        return False
    roots: object = facts["roots"]
    listed: list[object] = list(roots) if isinstance(roots, list) else []  # pyright: ignore[reportUnknownArgumentType]
    return (
        bool(listed)
        and all(isinstance(r, str) and r for r in listed)
        and listed == sorted(set(listed))  # pyright: ignore[reportUnknownArgumentType, reportArgumentType]
        and _count(facts["trade_dates"], 1)
        and _count(facts["rule_derived"], 0)
    )


def check_calendar(calendar: object, where: str) -> Mapping[str, Any]:
    """ConfirmationInvalid unless calendar is {"encoding": DIGEST_ENCODING, "sha256": 64 hex, "groups":
    {group: {"roots": sorted distinct roots, "trade_dates": int >= 1, "rule_derived": int >= 0}}}, at least
    one group and no root in two groups."""
    ok = isinstance(calendar, dict) and set(calendar) == CALENDAR_KEYS  # pyright: ignore[reportUnknownArgumentType]
    if not ok:
        raise ConfirmationInvalid(f"{where}: a read records W's calendar digest {sorted(CALENDAR_KEYS)}")
    assert isinstance(calendar, dict)
    groups: object = calendar["groups"]
    if (
        calendar["encoding"] != DIGEST_ENCODING
        or not isinstance(calendar["sha256"], str)
        or not SHA_RE.fullmatch(calendar["sha256"])
        or not isinstance(groups, dict)
        or not groups
        or not all(isinstance(g, str) and _group_ok(f) for g, f in groups.items())  # pyright: ignore[reportUnknownVariableType]
    ):
        raise ConfirmationInvalid(
            f"{where}: confirmation.calendar is {DIGEST_ENCODING} with a sha256 and, per group, its sorted "
            "roots, trade_dates >= 1 and rule_derived >= 0"
        )
    roots = [r for f in groups.values() for r in f["roots"]]  # pyright: ignore[reportUnknownVariableType]
    if len(roots) != len(set(roots)):  # pyright: ignore[reportUnknownArgumentType]
        raise ConfirmationInvalid(f"{where}: a root is listed by two groups of confirmation.calendar")
    return calendar  # pyright: ignore[reportUnknownVariableType]


__all__ = ["check_calendar"]
