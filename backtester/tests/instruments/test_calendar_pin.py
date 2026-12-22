"""The calendar pin: the pinned files and the calendars sha256 of config_id; a one-byte change,
an added or a missing file is refused by name on load, on the pin check and at a verdict's trade-date
count."""

from __future__ import annotations

import hashlib
import shutil
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from pfb.confirm.trade_dates import calendar_trade_dates
from pfb.confirm.verdict_errors import CALENDAR_NOT_COVERING, VerdictRefused
from pfb.instruments import calendar as calmod
from pfb.instruments import sessions
from pfb.instruments.calendar import (
    CALENDAR_DIR,
    CalendarPinMismatch,
    load_calendar,
    pinned_calendars_sha256,
    verify_calendars_pin,
)
from pfb.instruments.calendar_pin import CALENDAR_FILE_SHA256, CALENDARS_SHA256
from pfb.registry.codehash import calendars_sha256


def _clear_caches() -> None:
    load_calendar.cache_clear()
    sessions._root_groups.cache_clear()
    sessions._booked_group.cache_clear()


@pytest.fixture
def tampered(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """A copy of config/calendars standing in for it (CALENDAR_DIR patched), caches cleared both ways."""
    folder = tmp_path / "calendars"
    shutil.copytree(CALENDAR_DIR, folder)
    monkeypatch.setattr(calmod, "CALENDAR_DIR", folder)
    _clear_caches()
    yield folder
    _clear_caches()


def _flip_one_byte(path: Path) -> None:
    data = bytearray(path.read_bytes())
    at = data.index(b"12:00")
    data[at + 1] = ord("3")  # "12:00" -> "13:00": still a valid calendar
    path.write_bytes(bytes(data))


def test_the_pin_is_the_calendars_sha256_of_config_id() -> None:
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(CALENDAR_DIR.glob("*.json"))}

    assert files == dict(CALENDAR_FILE_SHA256)
    assert calendars_sha256() == CALENDARS_SHA256 == pinned_calendars_sha256()
    assert verify_calendars_pin() == CALENDARS_SHA256


def test_sources_md_is_not_part_of_the_pin() -> None:
    assert (CALENDAR_DIR / "SOURCES.md").is_file()
    assert "SOURCES.md" not in CALENDAR_FILE_SHA256


def test_a_one_byte_change_is_refused_on_load_and_by_the_check(tampered: Path) -> None:
    _flip_one_byte(tampered / "rates.json")

    with pytest.raises(CalendarPinMismatch, match=r"rates\.json"):
        load_calendar("rates")
    with pytest.raises(CalendarPinMismatch, match=r"rates\.json"):
        load_calendar("equity")  # the directory's file set is checked on every load
    with pytest.raises(CalendarPinMismatch):
        verify_calendars_pin(tampered)


def test_an_added_or_missing_file_is_refused(tampered: Path) -> None:
    (tampered / "extra.json").write_text("{}\n")
    with pytest.raises(CalendarPinMismatch, match=r"extra\.json"):
        verify_calendars_pin(tampered)

    (tampered / "extra.json").unlink()
    (tampered / "crypto.json").unlink()
    with pytest.raises(CalendarPinMismatch, match=r"crypto\.json"):
        load_calendar("equity")


def test_a_verdict_trade_date_count_is_refused_on_a_pin_mismatch(tampered: Path) -> None:
    _flip_one_byte(tampered / "equity.json")

    with pytest.raises(VerdictRefused) as info:
        calendar_trade_dates("MES", date(2027, 1, 4), date(2027, 1, 29))

    assert info.value.code == CALENDAR_NOT_COVERING
    assert "calendar pin mismatch" in info.value.reason


def test_an_unpinned_fixture_directory_still_loads(tmp_path: Path) -> None:
    folder = tmp_path / "fixture"
    shutil.copytree(CALENDAR_DIR, folder)
    _flip_one_byte(folder / "rates.json")

    cal = load_calendar("rates", folder)

    assert cal.sha256 != CALENDAR_FILE_SHA256["rates.json"]


def test_the_pinned_calendars_give_a_verdict_its_trade_dates() -> None:
    got = calendar_trade_dates("MES", date(2027, 2, 8), date(2027, 2, 19))

    assert date(2027, 2, 15) in got  # Presidents' Day: equity trades to the 12:00 CT halt
    assert len(got) == 10
