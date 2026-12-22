"""The calendars from 2026-06-20 through 2028-12-31: coverage, named holidays, the stated rule,
the rule-derived marks and their listing."""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from pfb.instruments import holiday_rule as hr
from pfb.instruments import sessions
from pfb.instruments.calendar import (
    CALENDAR_DIR,
    CalendarCoverageError,
    CalendarFileError,
    ct_ns,
    load_calendar,
    parse_calendar,
)

EXTENDED = hr.EXTENDED_GROUPS
ROOT_OF = {"equity": "NQ", "rates": "ZN", "fx": "6E", "energy": "CL", "metals": "GC", "grains": "ZC",
           "livestock": "HE"}  # fmt: skip


def _weekdays(first: date, last: date) -> list[date]:
    return [
        first + timedelta(days=n)
        for n in range((last - first).days + 1)
        if (first + timedelta(days=n)).weekday() < 5
    ]


def _treatment(group: str, day: date) -> str:
    """The file's treatment of one date in words ("" for a regular day)."""
    era = load_calendar(group).era_for(day)
    parts = ["closed"] if day in era.full_closures else []
    if day in era.early_halts:
        parts.append(f"halt {era.early_halts[day] // 60:02d}:{era.early_halts[day] % 60:02d}")
    if day in era.late_opens:
        parts.append(f"late open {era.late_opens[day] // 60:02d}:{era.late_opens[day] % 60:02d}")
    return ", ".join(parts)


# ------------------------------------------------------------------ coverage ----
@pytest.mark.parametrize("group", EXTENDED)
def test_every_extended_group_covers_through_2028_12_31(group: str) -> None:
    cal = load_calendar(group)

    cal.check_coverage(date(2026, 6, 20), date(2028, 12, 31))
    starts, _ends, _days = sessions.open_intervals(ROOT_OF[group], date(2026, 6, 20), date(2028, 12, 31))

    assert cal.last == date(2028, 12, 31)
    assert starts.size > 0
    with pytest.raises(CalendarCoverageError):
        cal.check_coverage(date(2028, 12, 31), date(2029, 1, 2))


@pytest.mark.parametrize("group", EXTENDED)
def test_every_weekday_without_a_closure_is_booked(group: str) -> None:
    cal = load_calendar(group)
    closed = {d for d, t in hr.group_rows(group, hr.EXTEND_FROM, hr.EXTEND_THROUGH).items() if t.closed}

    booked = [d for d in _weekdays(hr.EXTEND_FROM, hr.EXTEND_THROUGH) if cal.books(d)]

    assert booked == [d for d in _weekdays(hr.EXTEND_FROM, hr.EXTEND_THROUGH) if d not in closed]


def test_crypto_is_not_extended() -> None:
    cal = load_calendar("crypto")

    assert cal.last == date(2026, 6, 22)
    assert cal.rule_derived_in(date(2026, 6, 20), date(2029, 1, 1)) == ()


# ------------------------------------------------------------------ named holidays ----
@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (
            date(2026, 7, 3),
            ["halt 12:00", "halt 12:00", "halt 12:00", "halt 12:00", "halt 12:00", "closed", "closed"],
        ),
        (
            date(2026, 11, 27),
            [
                "halt 12:15",
                "halt 12:15",
                "halt 13:45",
                "halt 13:45",
                "halt 13:45",
                "halt 12:05, late open 08:30",
                "halt 12:05",
            ],
        ),
        (
            date(2026, 12, 24),
            [
                "halt 12:15",
                "halt 12:15",
                "halt 12:45",
                "halt 12:45",
                "halt 12:45",
                "halt 12:05",
                "halt 12:15",
            ],
        ),
        (date(2027, 1, 18), ["halt 12:00", "halt 12:00", "", "halt 13:30", "halt 13:30", "closed", "closed"]),
        (date(2027, 3, 26), ["closed"] * 7),
        (date(2027, 6, 18), ["halt 12:00"] * 5 + ["closed", "closed"]),
        (date(2027, 7, 6), ["", "", "", "", "", "late open 08:30", ""]),
        (date(2027, 12, 24), ["closed"] * 7),
        (date(2027, 12, 31), [""] * 7),
        (date(2028, 7, 3), ["halt 12:15", "", "", "", "", "", ""]),
        (date(2028, 12, 25), ["closed"] * 7),
        (date(2028, 12, 26), ["", "", "", "", "", "late open 08:30", ""]),
    ],
    ids=str,
)
def test_named_holidays_are_treated_as_the_rule_says(day: date, expected: list[str]) -> None:
    assert [_treatment(g, day) for g in EXTENDED] == expected


def test_holiday_halt_ends_the_session_and_the_topstep_row_flattens_every_group() -> None:
    day = date(2027, 1, 18)  # MLK Day: equity halts 12:00 CT (UTC-6); fx trades, Topstep closes by 11:45

    nq_end = sessions.session_window_ns("NQ", day, "globex")[1]
    starts, ends = sessions.must_be_flat_intervals_ns("6E", day, day)
    flat_from = ct_ns(day, 11 * 60 + 45)

    assert nq_end == ct_ns(day, 12 * 60)
    assert any(lo <= flat_from < hi for lo, hi in zip(starts.tolist(), ends.tolist(), strict=True))
    assert not any(
        lo <= flat_from - 60_000_000_000 < hi for lo, hi in zip(starts.tolist(), ends.tolist(), strict=True)
    )


def test_federal_observance_and_computus() -> None:
    days = {h.name: h.day for h in hr.us_holidays(2027)}

    assert days["juneteenth"] == date(2027, 6, 18) and days["independence"] == date(2027, 7, 5)
    assert days["christmas"] == date(2027, 12, 24) and days["goodfriday"] == date(2027, 3, 26)
    assert "newyear" not in {h.name for h in hr.us_holidays(2028)}  # a Saturday New Year's Day
    assert hr.easter_sunday(2028) == date(2028, 4, 16) and hr.easter_sunday(2026) == date(2026, 4, 5)


# ------------------------------------------------------------------ the rule ----
@pytest.mark.parametrize("group", EXTENDED)
def test_the_rule_reproduces_2024_to_2026_rows_but_two_one_off_days(group: str) -> None:
    era = json.loads((CALENDAR_DIR / f"{group}.json").read_text())["eras"][-1]
    held = {d: t for d, t in hr._era_rows(era, "2024-01-01").items() if d < hr.EXTEND_FROM.isoformat()}
    rule = {d.isoformat(): t for d, t in hr.group_rows(group, date(2024, 1, 1), date(2026, 6, 19)).items()}

    differ = {d for d in set(held) | set(rule) if held.get(d) != rule.get(d)}

    assert differ <= {"2025-01-09", "2026-04-03"}  # Day of Mourning; Good Friday with the jobs report


@pytest.mark.parametrize("group", EXTENDED)
def test_the_files_from_2026_06_20_are_the_rule_and_all_marked(group: str) -> None:
    raw = json.loads((CALENDAR_DIR / f"{group}.json").read_text())
    era = raw["eras"][-1]
    rule = {d.isoformat(): t for d, t in hr.group_rows(group, hr.EXTEND_FROM, hr.ROWS_THROUGH).items()}

    assert hr._era_rows(era, hr.EXTEND_FROM.isoformat()) == rule
    assert era["rule_derived"] == sorted(rule)
    assert raw["flat_by"]["topstep_rule_derived"] == sorted(
        d.isoformat() for d in hr.topstep_rows(date(2027, 1, 2), hr.ROWS_THROUGH)
    )


def test_extending_an_extended_file_is_refused() -> None:
    raw = json.loads((CALENDAR_DIR / "rates.json").read_text())

    with pytest.raises(hr.HolidayRuleError, match="not the base extraction"):
        hr.extend_calendar(raw)


def test_a_conflicting_base_row_is_refused() -> None:
    raw = json.loads((CALENDAR_DIR / "rates.json").read_text())
    era = raw["eras"][-1]
    era["last"] = era["sessions"][-1]["valid_to"] = hr.BASE_LAST
    era["early_halts"].append(["2027-01-18", "13:30"])

    with pytest.raises(hr.HolidayRuleError, match="2027-01-18"):
        hr.extend_calendar(raw)


# ------------------------------------------------------------------ marks and listing ----
def test_rule_derived_listing_by_root_and_range() -> None:
    got = sessions.rule_derived_dates("ZC", date(2027, 7, 1), date(2027, 7, 31))

    assert got == (date(2027, 7, 5), date(2027, 7, 6))
    assert sessions.rule_derived_dates("6E", date(2027, 1, 1), date(2027, 2, 28)) == (
        date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15),
    )  # fx: the closure, then two Topstep rows on days the fx session itself runs  # fmt: skip
    assert sessions.rule_derived_dates("NQ", date(2019, 5, 1), date(2026, 6, 19)) == ()
    with pytest.raises(CalendarCoverageError):
        sessions.rule_derived_dates("NQ", date(2027, 2, 1), date(2027, 1, 1))


def test_a_mark_without_a_row_is_refused() -> None:
    raw = json.loads((CALENDAR_DIR / "fx.json").read_text())
    raw["eras"][-1]["rule_derived"].append("2027-01-19")

    with pytest.raises(CalendarFileError, match="rule_derived dates without a row"):
        parse_calendar(json.dumps(raw).encode(), Path("fx.json"), "fx")
