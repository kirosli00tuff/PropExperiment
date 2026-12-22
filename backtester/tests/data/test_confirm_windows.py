"""The designated never-read table (config/confirmation_windows.toml): pin, shape, matching."""

from __future__ import annotations

import hashlib
from datetime import UTC, date, datetime, time
from pathlib import Path

import polars as pl
import pytest
from gateway_synth import ct_ns  # pyright: ignore[reportMissingImports]

from pfb.data.confirmwindows import (
    CONFIRMATION_WINDOWS_SHA256,
    DEFAULT_CONFIRMATION_TOML,
    ConfirmationWindowTable,
    load_confirmation_windows,
)
from pfb.data.errors import (
    GRANT_CODES,
    ClosedWindowRefused,
    ConfirmationTableMismatch,
    ConfirmationWindowRefused,
    GrantRefused,
    WindowTableMismatch,
)
from pfb.data.guards import CT
from pfb.data.windows import datetime_to_ns

DESIGNATED = date(2027, 3, 4)


def _copy(tmp_path: Path, old: str = "", new: str = "") -> tuple[Path, str]:
    text = DEFAULT_CONFIRMATION_TOML.read_text(encoding="utf-8")
    if old:
        assert old in text
        text = text.replace(old, new)
    path = tmp_path / "confirmation_windows.toml"
    path.write_text(text, encoding="utf-8")
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def test_pinned_hash_equals_the_committed_table() -> None:
    actual = hashlib.sha256(DEFAULT_CONFIRMATION_TOML.read_bytes()).hexdigest()
    assert actual == CONFIRMATION_WINDOWS_SHA256


def test_committed_table_holds_the_one_designated_window() -> None:
    table = load_confirmation_windows()
    (window,) = table.windows
    assert table.sha256 == CONFIRMATION_WINDOWS_SHA256
    assert window.id == "demo_confirmation_window" and window.products == ("*",)
    assert window.first_trade_date == DESIGNATED and window.last_trade_date == date(2099, 12, 31)
    assert window.utc_start_ns == datetime_to_ns(datetime(2027, 3, 3, 22, 1, tzinfo=UTC))
    assert window.utc_start_ns == datetime_to_ns(datetime(2027, 3, 3, 16, 1, tzinfo=CT))  # 16:00 CT + 1 min
    assert window.kind == "designated never-read"


def test_a_changed_byte_fails_closed_against_the_pin(tmp_path: Path) -> None:
    path, _ = _copy(tmp_path, 'id = "demo_confirmation_window"', 'id = "demo_confirmation_other"')
    with pytest.raises(ConfirmationTableMismatch, match="pinned"):
        load_confirmation_windows(path)


def test_a_missing_table_fails_closed(tmp_path: Path) -> None:
    with pytest.raises(ConfirmationTableMismatch):
        load_confirmation_windows(tmp_path / "absent.toml")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('schema = "pfb.confirmation_windows/1"', 'schema = "pfb.closed_windows/1"'),
        ('kind = "designated never-read"', 'kind = "sealed holdout"'),
        ('utc_start = "2027-03-03T22:01:00Z"', 'utc_start = "2027-03-03T22:01:00"'),
        ('first_trade_date = "2027-03-04"', 'first_trade_date = "9999-12-31T"'),
        ('products = ["*"]', "products = []"),
        ('last_trade_date = "2099-12-31"', 'last_trade_date = "2027-03-03"'),
        ("[[window]]", "[[other]]"),
    ],
)
def test_a_malformed_table_is_refused_even_when_its_hash_is_given(tmp_path: Path, old: str, new: str) -> None:
    path, sha = _copy(tmp_path, old, new)
    with pytest.raises(ConfirmationTableMismatch):
        load_confirmation_windows(path, sha)


def test_duplicate_window_ids_are_refused(tmp_path: Path) -> None:
    text = DEFAULT_CONFIRMATION_TOML.read_text(encoding="utf-8")
    block = text[text.index("[[window]]") :]
    path = tmp_path / "dup.toml"
    path.write_text(text + "\n" + block, encoding="utf-8")
    with pytest.raises(ConfirmationTableMismatch, match="duplicate"):
        load_confirmation_windows(path, hashlib.sha256(path.read_bytes()).hexdigest())


def test_requests_touching_the_window_hit_it_for_every_root() -> None:
    table = load_confirmation_windows()
    assert table.request_hits("MNQ", date(2027, 3, 4), date(2027, 3, 5)) == ("demo_confirmation_window",)
    assert table.request_hits("ZL", date(2027, 2, 26), date(2027, 3, 4)) == ("demo_confirmation_window",)
    assert table.request_hits("MES", date(2027, 2, 26), date(2027, 3, 3)) == ()
    assert table.for_root("ANY") == table.windows


def test_contains_is_inside_one_window_by_label() -> None:
    table = load_confirmation_windows()
    assert table.contains("MNQ", date(2027, 3, 4), date(2027, 7, 7))
    assert not table.contains("MNQ", date(2027, 3, 3), date(2027, 3, 8))


def test_rows_are_held_by_label_or_by_time_from_one_minute_after_the_close() -> None:
    # Arrange: label 03-03 at 15:59 CT (open), label 03-03 at 16:00 CT (open), 16:01 CT (held by time),
    # label 03-04 at 08:30 CT (held by label)
    table = load_confirmation_windows()
    frame = pl.DataFrame({
        "trade_date": [date(2027, 3, 3)] * 3 + [date(2027, 3, 4)],
        "ts_event": [ct_ns(date(2027, 3, 3), time(15, 59)), ct_ns(date(2027, 3, 3), time(16, 0)),
                     ct_ns(date(2027, 3, 3), time(16, 1)), ct_ns(date(2027, 3, 4), time(8, 30))],
    })  # fmt: skip
    # Act
    held = frame.filter(table.row_mask("MNQ", "trade_date", ("ts_event",)))
    # Assert
    assert held.height == 2
    assert table.first_row_hit("MNQ", frame, "trade_date", "ts_event") == ("demo_confirmation_window", 2)
    assert table.first_row_hit("MNQ", frame.head(2), "trade_date", "ts_event") is None


def test_a_null_instant_holds_nothing_by_time() -> None:
    table = load_confirmation_windows()
    frame = pl.DataFrame({"trade_date": [date(2027, 2, 26)], "avail": pl.Series([None], dtype=pl.Int64)})
    assert table.first_holding("MNQ", frame, "trade_date", ("avail",)) is None


def test_the_empty_test_table_holds_nothing() -> None:
    table = ConfirmationWindowTable.empty()
    assert table.request_hits("MNQ", DESIGNATED, date(2027, 4, 9)) == ()


def test_refusal_classes_ride_the_closed_window_handlers() -> None:
    refusal = GrantRefused("demo_confirmation_window", "read_unknown", "no read")
    assert isinstance(refusal, ConfirmationWindowRefused) and isinstance(refusal, ClosedWindowRefused)
    assert issubclass(ConfirmationTableMismatch, WindowTableMismatch)
    assert refusal.code == "read_unknown" and refusal.window_id == "demo_confirmation_window"
    expected = {"read_unknown", "read_not_begun", "read_closed", "root_not_member", "outside_window",
                "window_not_elapsed", "row_not_before_today", "run_not_open", "grant_malformed"}  # fmt: skip
    assert expected == set(GRANT_CODES)


def test_an_unknown_grant_code_is_a_programming_error() -> None:
    with pytest.raises(ValueError, match="unknown grant refusal code"):
        GrantRefused("w", "because", "no")
