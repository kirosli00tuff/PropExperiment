"""Recompute every verdict of record (wired into `pfb registry verify`).

A verdict is rechecked when the pins it carries still equal the code on disk and every run folder it read is
present: it is then recomputed from the ledger and the folders and compared field by field with the record.
A verdict whose pins moved, whose folders are absent, or whose recompute is refused for a reason outside the
verdict's own facts (a calendar that no longer covers W, a book without its series function) is unchecked,
never matching. A recompute that differs, or that refuses on the folders (ArtifactMismatch and the series
codes) or on W's calendar digest (CalendarDigestMismatch, a date, session or must-be-flat
interval inside W changed after registration), is a mismatch.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pfb.confirm.calendar_digest import WindowCalendarFn, window_calendar
from pfb.confirm.errors import ConfirmError
from pfb.confirm.trade_dates import TradeDatesFn, calendar_trade_dates
from pfb.confirm.verdict_errors import (
    BOOK_SERIES_UNAVAILABLE,
    CALENDAR_NOT_COVERING,
    CODE_HASH_MISMATCH,
    SCRIPT_HASH_MISMATCH,
    VerdictRefused,
)
from pfb.confirm.verdict_io import BookSeriesFn, verdict_body
from pfb.registry.confirmkeys import VERDICT_BODY_KEYS

if TYPE_CHECKING:
    from pfb.registry.records import LedgerState

UNCHECKED_CODES = frozenset(
    {SCRIPT_HASH_MISMATCH, CODE_HASH_MISMATCH, CALENDAR_NOT_COVERING, BOOK_SERIES_UNAVAILABLE}
)


@dataclass(frozen=True)
class VerdictRecheck:
    checked: tuple[int, ...]  # recomputed and equal, field by field
    unchecked: Mapping[int, str]  # j -> why it could not be recomputed
    mismatched: Mapping[int, tuple[str, ...]]  # j -> the differing fields (or the refusal)

    @property
    def ok(self) -> bool:
        return not self.mismatched

    def to_json(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "checked": list(self.checked),
            "unchecked": {str(j): why for j, why in self.unchecked.items()},
            "mismatched": {str(j): list(v) for j, v in self.mismatched.items()},
        }


def _absent_folders(verdict: Mapping[str, Any], runs_dir: Path) -> list[str]:
    return [
        run_id
        for member in verdict["members"]
        for run_id in member["artifact_sha256"]
        if not (runs_dir / run_id).is_dir()
    ]


def _differences(recorded: Mapping[str, Any], computed: Mapping[str, Any]) -> tuple[str, ...]:
    fields = [
        key for key in sorted(VERDICT_BODY_KEYS) if key != "members" and recorded.get(key) != computed[key]
    ]
    rec_members, new_members = list(recorded.get("members", [])), list(computed["members"])
    if len(rec_members) != len(new_members):
        fields.append("members")
    else:
        for i, (old, new) in enumerate(zip(rec_members, new_members, strict=True)):
            fields.extend(f"members[{i}].{key}" for key in sorted(new) if old.get(key) != new[key])
    return tuple(fields)


def recheck_verdicts(
    state: LedgerState,
    runs_dir: Path,
    repo_root: Path,
    *,
    trade_dates_of: TradeDatesFn = calendar_trade_dates,
    book_series: BookSeriesFn | None = None,
    calendar_of: WindowCalendarFn = window_calendar,
) -> VerdictRecheck:
    """Recompute each verdict of record whose pins match and whose folders exist; compare field by field."""
    checked: list[int] = []
    unchecked: dict[int, str] = {}
    mismatched: dict[int, tuple[str, ...]] = {}
    for j, verdict in sorted(state.confirm_verdicts.items()):
        absent = _absent_folders(verdict, runs_dir)
        if absent:
            unchecked[j] = f"run folder(s) absent under {runs_dir.name}: {', '.join(absent)}"
            continue
        try:
            body = verdict_body(
                state,
                j,
                runs_dir=runs_dir,
                repo_root=repo_root,
                close_open=bool(verdict["close_open"]),
                trade_dates_of=trade_dates_of,
                book_series=book_series,
                recheck=True,
                calendar_of=calendar_of,
            )
        except VerdictRefused as exc:
            if exc.code in UNCHECKED_CODES:
                unchecked[j] = exc.code
            else:
                mismatched[j] = (exc.code,)
            continue
        except ConfirmError as exc:
            mismatched[j] = (exc.code,)
            continue
        diff = _differences(verdict, body)
        if diff:
            mismatched[j] = diff
        else:
            checked.append(j)
    return VerdictRecheck(tuple(checked), unchecked, mismatched)
