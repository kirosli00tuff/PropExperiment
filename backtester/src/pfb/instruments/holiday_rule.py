"""The stated rule for trade dates CME has not been read for (config/calendars/SOURCES.md).

The group calendars ported from upstream end at 2026-06-19. This module extends the seven CME groups (crypto
is not extended) through EXTEND_THROUGH with the rows the rule gives, marks every such row "rule-derived" in
the file (era key ``rule_derived``, flat_by key ``topstep_rule_derived``), and is the one place the rule is
written as code, so a test can show the files' rows equal this rule's.

The rule: the US holiday set CME observes (New Year's Day, Martin Luther King Jr. Day, Presidents' Day, Good
Friday, Memorial Day, Juneteenth, Independence Day, Labor Day, Thanksgiving, Christmas), dated by the federal
observance rule (Saturday to Friday, Sunday to Monday; a Saturday New Year's Day is not observed) and Good
Friday by the Easter computus; each group's treatment is the one its calendar holds for the latest years
(2024 to 2026): a Monday-to-Thursday holiday, a Friday holiday, the day after Thanksgiving, Christmas Eve, the
eve of Independence Day and the grain late opens as in the tables below. Topstep's close-by row is the equity
row less 15 minutes (Topstep's 2026 schedule), None where equity is closed.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

EXTEND_FROM = date(2026, 6, 20)  # the first date after the upstream extraction's coverage
EXTEND_THROUGH = date(2028, 12, 31)  # the new last trade date of every extended era
ROWS_THROUGH = date(2029, 1, 1)  # rows are written one day past coverage (the Sunday 2028-12-31 evening)
BASE_LAST = "2026-06-19"
EXTENDED_GROUPS = ("equity", "rates", "fx", "energy", "metals", "grains", "livestock")
TOPSTEP_LEAD_MIN = 15  # Topstep 2026: close 15 minutes before a CME early close
TOPSTEP_LEAD_YEARS = ("2027", "2028")
CLOSED = "closed"
GRAINS_LATE_OPEN = "08:30"
MONDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY = 0, 3, 4, 5, 6

# Treatment by group: CLOSED, an early-halt "HH:MM" in CT, or None (a regular day).
MON_THU_HOLIDAY: dict[str, str | None] = {
    "equity": "12:00", "rates": "12:00", "fx": None, "energy": "13:30", "metals": "13:30",
    "grains": CLOSED, "livestock": CLOSED,
}  # fmt: skip
FRIDAY_HOLIDAY: dict[str, str | None] = {
    "equity": "12:00", "rates": "12:00", "fx": "12:00", "energy": "12:00", "metals": "12:00",
    "grains": CLOSED, "livestock": CLOSED,
}  # fmt: skip
DAY_AFTER_THANKSGIVING: dict[str, str | None] = {
    "equity": "12:15", "rates": "12:15", "fx": "13:45", "energy": "13:45", "metals": "13:45",
    "grains": "12:05", "livestock": "12:05",
}  # fmt: skip
CHRISTMAS_EVE: dict[str, str | None] = {
    "equity": "12:15", "rates": "12:15", "fx": "12:45", "energy": "12:45", "metals": "12:45",
    "grains": "12:05", "livestock": "12:15",
}  # fmt: skip
INDEPENDENCE_EVE: dict[str, str | None] = {"equity": "12:15"}
FULL_CLOSURE_HOLIDAYS = ("newyear", "goodfriday", "christmas")
# Grains open at 08:30 (no evening session) on the weekday after these holidays when it is the next day;
# a Christmas or New Year's Day observed from a Sunday has none (2022-12-27, 2023-01-03 in the calendar).
GRAINS_LATE_OPEN_AFTER = ("independence", "thanksgiving", "christmas", "newyear")


class HolidayRuleError(ValueError):
    """The rule conflicts with a row the base file already holds, or the base file is not upstream's
    extraction."""


@dataclass(frozen=True)
class Holiday:
    name: str
    day: date
    shifted: bool  # observed on another date than the calendar date


@dataclass(frozen=True)
class Treatment:
    closed: bool = False
    halt: str | None = None
    late_open: str | None = None


def easter_sunday(year: int) -> date:
    """Gregorian Easter Sunday (the anonymous Gregorian computus, Meeus/Jones/Butcher)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return date(year, month, day + 1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    last = date(year, month + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(name: str, day: date) -> Holiday:
    if day.weekday() == SATURDAY:
        return Holiday(name, day - timedelta(days=1), True)
    if day.weekday() == SUNDAY:
        return Holiday(name, day + timedelta(days=1), True)
    return Holiday(name, day, False)


def us_holidays(year: int) -> tuple[Holiday, ...]:
    """CME's US holiday set of one year, by the federal observance rule, in date order."""
    out = [] if date(year, 1, 1).weekday() == SATURDAY else [_observed("newyear", date(year, 1, 1))]
    out += [
        Holiday("mlk", _nth_weekday(year, 1, MONDAY, 3), False),
        Holiday("presidents", _nth_weekday(year, 2, MONDAY, 3), False),
        Holiday("goodfriday", easter_sunday(year) - timedelta(days=2), False),
        Holiday("memorial", _last_weekday(year, 5, MONDAY), False),
        _observed("juneteenth", date(year, 6, 19)),
        _observed("independence", date(year, 7, 4)),
        Holiday("labor", _nth_weekday(year, 9, MONDAY, 1), False),
        Holiday("thanksgiving", _nth_weekday(year, 11, THURSDAY, 4), False),
        _observed("christmas", date(year, 12, 25)),
    ]
    return tuple(sorted(out, key=lambda h: h.day))


def _as_treatment(value: str | None) -> Treatment | None:
    if value is None:
        return None
    return Treatment(closed=True) if value == CLOSED else Treatment(halt=value)


def _holiday_rows(group: str, hol: Holiday) -> dict[date, Treatment]:
    if hol.name in FULL_CLOSURE_HOLIDAYS:
        return {hol.day: Treatment(closed=True)}
    table = FRIDAY_HOLIDAY if hol.day.weekday() == FRIDAY else MON_THU_HOLIDAY
    found = _as_treatment(table[group])
    return {} if found is None else {hol.day: found}


def _adjacent_rows(group: str, hol: Holiday) -> dict[date, Treatment]:
    out: dict[date, Treatment] = {}
    if hol.name == "thanksgiving":
        out[hol.day + timedelta(days=1)] = Treatment(halt=DAY_AFTER_THANKSGIVING[group])
    eve = hol.day - timedelta(days=1)
    if hol.name == "christmas" and not hol.shifted and eve.weekday() < FRIDAY:
        out[eve] = Treatment(halt=CHRISTMAS_EVE[group])
    if (
        hol.name == "independence"
        and not hol.shifted
        and eve.weekday() < FRIDAY
        and group in INDEPENDENCE_EVE
    ):
        out[eve] = Treatment(halt=INDEPENDENCE_EVE[group])
    return out


def _grains_late_open(hol: Holiday) -> date | None:
    nxt = hol.day + timedelta(days=1)
    if hol.name not in GRAINS_LATE_OPEN_AFTER or nxt.weekday() >= SATURDAY:
        return None
    if hol.shifted and hol.name in ("christmas", "newyear"):
        return None
    return nxt


def group_rows(group: str, first: date, last: date) -> dict[date, Treatment]:
    """The rule's rows of one CME group on the dates first..last (a date with no row is a regular day)."""
    if group not in EXTENDED_GROUPS:
        raise HolidayRuleError(f"the rule covers {EXTENDED_GROUPS}, not {group!r}")
    rows: dict[date, Treatment] = {}
    for year in range(first.year - 1, last.year + 2):
        for hol in us_holidays(year):
            rows.update(_adjacent_rows(group, hol))
            rows.update(_holiday_rows(group, hol))
            late = _grains_late_open(hol) if group == "grains" else None
            if late is not None:
                old = rows.get(late, Treatment())
                rows[late] = Treatment(old.closed, old.halt, GRAINS_LATE_OPEN)
    return {d: t for d, t in sorted(rows.items()) if first <= d <= last}


def topstep_rows(first: date, last: date) -> dict[date, str | None]:
    """Topstep's close-by per date: the equity halt less TOPSTEP_LEAD_MIN, None where equity is closed."""
    out: dict[date, str | None] = {}
    for day, row in group_rows("equity", first, last).items():
        if row.closed:
            out[day] = None
        elif row.halt is not None:
            minutes = int(row.halt[:2]) * 60 + int(row.halt[3:]) - TOPSTEP_LEAD_MIN
            out[day] = f"{minutes // 60:02d}:{minutes % 60:02d}"
    return out


# ------------------------------------------------------------------ the file extension ----
def _era_rows(era: dict[str, Any], first: str) -> dict[str, Treatment]:
    """The era's rows dated on or after ``first`` (ISO), as treatments (unscheduled late opens excluded)."""
    rows: dict[str, Treatment] = {d: Treatment(closed=True) for d in era["full_closures"] if d >= first}
    for day, at in era["early_halts"]:
        if day >= first:
            rows[day] = Treatment(rows.get(day, Treatment()).closed, at, None)
    for day, at, scheduled in era["late_opens"]:
        if day >= first and scheduled is True:
            old = rows.get(day, Treatment())
            rows[day] = Treatment(old.closed, old.halt, at)
    return rows


def _write_rows(era: dict[str, Any], rows: dict[str, Treatment]) -> None:
    era["full_closures"] = sorted({*era["full_closures"], *(d for d, t in rows.items() if t.closed)})
    halts = {d: at for d, at in era["early_halts"]}
    halts.update({d: t.halt for d, t in rows.items() if t.halt is not None})
    era["early_halts"] = [[d, halts[d]] for d in sorted(halts)]
    lates = {d: [d, at, scheduled] for d, at, scheduled in era["late_opens"]}
    lates.update({d: [d, t.late_open, True] for d, t in rows.items() if t.late_open is not None})
    era["late_opens"] = [lates[d] for d in sorted(lates)]


def _extend_era(era: dict[str, Any], group: str) -> None:
    if era["last"] != BASE_LAST or era["sessions"][-1]["valid_to"] != BASE_LAST:
        raise HolidayRuleError(f"{group}: the last era does not end on {BASE_LAST} (not the base extraction)")
    first = EXTEND_FROM.isoformat()
    rule = {d.isoformat(): t for d, t in group_rows(group, EXTEND_FROM, ROWS_THROUGH).items()}
    held = _era_rows(era, first)
    conflicts = sorted(d for d, t in held.items() if rule.get(d) != t)
    if conflicts:
        raise HolidayRuleError(f"{group}: the rule differs from the base file's rows on {conflicts}")
    _write_rows(era, rule)
    era["last"] = EXTEND_THROUGH.isoformat()
    era["sessions"][-1]["valid_to"] = EXTEND_THROUGH.isoformat()
    era["rule_derived"] = sorted(rule)


def _extend_flat_by(flat_by: dict[str, Any]) -> None:
    rule = {d.isoformat(): t for d, t in topstep_rows(EXTEND_FROM, ROWS_THROUGH).items()}
    held = {d: t for d, t in flat_by["topstep_close_by"] if d >= EXTEND_FROM.isoformat()}
    conflicts = sorted(d for d, t in held.items() if rule.get(d, "absent") != t)
    if conflicts:
        raise HolidayRuleError(f"Topstep rows differ from the rule on {conflicts}")
    added = sorted(set(rule) - set(held))
    rows = {d: t for d, t in flat_by["topstep_close_by"]} | {d: rule[d] for d in added}
    flat_by["topstep_close_by"] = [[d, rows[d]] for d in sorted(rows)]
    flat_by["topstep_rule_derived"] = added
    leads = flat_by["topstep_lead_min_by_year"]
    latest = leads[max(leads)]
    flat_by["topstep_lead_min_by_year"] = leads | {y: latest for y in TOPSTEP_LEAD_YEARS}


def extend_calendar(raw: dict[str, Any]) -> dict[str, Any]:
    """A new pfb.calendar/1 payload: the base extraction of one group plus the rule's rows from EXTEND_FROM
    through ROWS_THROUGH, coverage to EXTEND_THROUGH. Crypto is returned unchanged (not extended)."""
    out = copy.deepcopy(raw)
    group = out["group"]
    if group not in EXTENDED_GROUPS:
        return out
    for era in out["eras"]:
        era.setdefault("rule_derived", [])
    _extend_era(out["eras"][-1], group)
    _extend_flat_by(out["flat_by"])
    return out
