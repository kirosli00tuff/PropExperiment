"""The pinned bytes of config/calendars/*.json.

CALENDAR_FILE_SHA256 holds the sha256 of every calendar file by name; CALENDARS_SHA256 is the value of
pfb.registry.codehash.calendars_sha256 (the calendars sha256 in config_id) over exactly those files. A
calendar loaded from config/calendars whose bytes, or whose directory's file set, differ from these is refused
(pfb.instruments.calendar.CalendarPinMismatch). Changing a calendar file means changing these values in the
same commit, after config/calendars/SOURCES.md is updated.
"""

from __future__ import annotations

from types import MappingProxyType

CALENDAR_FILE_SHA256 = MappingProxyType(
    {
        "crypto.json": "945b11406fa8af63cc012f9dd691ddc9b32d984a51ef0a9a814287479919f6ab",
        "energy.json": "114dbf921510e8db9be12a109b5403214dbf2a3896d0f634c3ae22088ac28d2c",
        "equity.json": "c607b2710b8f4a843e3d93fb2bc5fa7a6fc38a1ab0dbe499a032a3365ac0d4f9",
        "fx.json": "1dda639efbd1e2d5c38c4a3d8d0b797a0e7136f19eebaec3ce795e9922f630ef",
        "grains.json": "9bc8944d83e5421cb98017551208b754379efc4f5e3280f4ca7aaa62aab964ba",
        "livestock.json": "015dec07815bf7a5013f48214f17e9e98ec1fbc4d7306dbdfa5c18e398bbb753",
        "metals.json": "3653be8f9bb62b0adc4d5d400690e5938d7f831b8d41b853b1377ca47fee6f95",
        "rates.json": "e8087fc6a7c6e5fd773e52ff77a0705b0f244bf18dded73d1a133e942457fdc3",
    }
)
CALENDARS_SHA256 = "eaa3e1108db214554cd98217f72f176ab1a6726a24ed74f1fb7a2a6fa55e3b3b"

__all__ = ["CALENDARS_SHA256", "CALENDAR_FILE_SHA256"]
