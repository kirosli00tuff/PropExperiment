"""Tmp calendar folders for the calendar-digest tests: a copy of config/calendars (read only), whole
or cut to end on a given date. The copies are not pinned (pfb.instruments.calendar pins only the repo's
folder), so a test can change one row and see W's digest move."""

from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path
from typing import Any

from pfb.instruments.calendar import CALENDAR_DIR

DATED_LIST_KEYS = (
    "early_halts", "full_closures", "late_opens", "rule_derived", "unsourced", "delayed_starts",
    "booked_forward",
)  # fmt: skip


def copied_calendars(dest: Path) -> Path:
    """dest holding a byte copy of every config/calendars/*.json."""
    dest.mkdir(parents=True, exist_ok=True)
    for path in sorted(CALENDAR_DIR.glob("*.json")):
        shutil.copyfile(path, dest / path.name)
    return dest


def _row_date(row: Any) -> str:
    return row if isinstance(row, str) else str(row[0])


def _cut(rows: list[Any], last: str) -> list[Any]:
    return [row for row in rows if _row_date(row) <= last]


def truncated_calendars(dest: Path, last: date) -> Path:
    """dest holding every calendar cut to end on `last` (eras after it dropped, rows after it removed)."""
    copied_calendars(dest)
    cutoff = last.isoformat()
    for path in sorted(dest.glob("*.json")):
        payload = json.loads(path.read_text())
        eras = [era for era in payload["eras"] if era["first"] <= cutoff]
        for era in eras:
            era["last"] = min(era["last"], cutoff)
            for key in DATED_LIST_KEYS:
                if isinstance(era.get(key), list):
                    era[key] = _cut(era[key], cutoff)
        payload["eras"] = eras
        flat = payload["flat_by"]
        for key in ("topstep_close_by", "topstep_rule_derived"):
            if isinstance(flat.get(key), list):
                flat[key] = _cut(flat[key], cutoff)
        path.write_text(json.dumps(payload, indent=1))
    return dest


def with_extra_closure(dest: Path, group: str, day: date) -> Path:
    """dest's copy of `group` with `day` added as a full closure of its last era (and its rule mark)."""
    path = dest / f"{group}.json"
    payload = json.loads(path.read_text())
    era = payload["eras"][-1]
    era["full_closures"] = sorted({*era["full_closures"], day.isoformat()})
    path.write_text(json.dumps(payload, indent=1))
    return dest


__all__ = ["copied_calendars", "truncated_calendars", "with_extra_closure"]
