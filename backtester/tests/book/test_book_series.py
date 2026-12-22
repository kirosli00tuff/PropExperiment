"""The pooled daily series of a book (pfb.book.inputs, pfb.book.series): exact to the cent on the union of
member trade dates, with and without the plan's eval cap; a trade spanning two trade dates, or a member whose
daily net differs from its trades' sum on a date, is refused (TradeSpansDates). Synthetic run folders only."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl
import pytest
from book_env import T, daily_trades, window_days, write_run  # pyright: ignore[reportMissingImports]

from pfb.book.errors import (
    DATE_NOT_TRADE_DATE,
    DATE_OUTSIDE_WINDOW,
    SERIES_INVALID,
    TRADE_SPANS_DATES,
    BookRefused,
)
from pfb.book.inputs import BookInputs, read_member
from pfb.book.series import pooled_series

DAYS = window_days()  # 22 weekdays of 2025-04


def _inputs(
    tmp_path: Path, members: list[tuple[str, int, list[T], list[date]]], cap_units: int = 50
) -> BookInputs:
    read = []
    for index, (root, cpm, trades, days) in enumerate(members):
        run_id = f"trial-{index}"
        write_run(tmp_path / run_id, days, trades)
        read.append(read_member(tmp_path / run_id, run_id, root, index))
        assert read[-1].contracts_per_mini == cpm
    return BookInputs(hypothesis_id="B1", record={}, n=0, members=tuple(read), cap_units=cap_units)


def test_the_pooled_series_is_exact_to_the_cent_at_ten_to_the_fifteen(tmp_path: Path) -> None:
    # Arrange
    big = 10**15
    a = [T(day=i, entry=1, exit=2, net=big + i) for i in range(5)]
    b = [T(day=i, entry=1, exit=2, net=-(big - 3 * i)) for i in range(5)]
    inputs = _inputs(tmp_path, [("MNQ", 10, a, DAYS[:5]), ("MNQ", 10, b, DAYS[:5])])
    # Act
    series = pooled_series(inputs, capped=False)
    # Assert
    assert series.net_cents == tuple(4 * i for i in range(5))
    assert series.total_cents == sum(4 * i for i in range(5))
    assert series.dates == tuple(DAYS[:5])


def test_the_union_of_member_dates_fills_a_member_with_zero_off_its_window(tmp_path: Path) -> None:
    a = daily_trades(10, [100])
    b = daily_trades(10, [7])
    inputs = _inputs(tmp_path, [("MNQ", 10, a, DAYS[:10]), ("MNQ", 10, b, DAYS[5:15])])
    series = pooled_series(inputs, capped=False)
    assert len(series.dates) == 15 and series.dates == tuple(DAYS[:15])
    assert series.net_cents == (100,) * 5 + (107,) * 5 + (7,) * 5


def test_the_cap_skips_the_lower_priority_member_and_the_uncapped_series_keeps_it(tmp_path: Path) -> None:
    # Arrange: two ES members (10 units a contract) in the same minutes under a one-mini cap (10 units)
    a = daily_trades(4, [100])
    b = daily_trades(4, [30])
    inputs = _inputs(tmp_path, [("ES", 1, a, DAYS[:4]), ("ES", 1, b, DAYS[:4])], cap_units=10)
    # Act
    capped = pooled_series(inputs, capped=True)
    uncapped = pooled_series(inputs, capped=False)
    # Assert
    assert capped.net_cents == (100,) * 4 and capped.skipped_trades == 4
    assert capped.skipped_by_member == (0, 4) and capped.trades == 4
    assert uncapped.net_cents == (130,) * 4 and uncapped.skipped_trades == 0 and uncapped.trades == 8


def test_micro_members_fit_under_a_cap_that_stops_the_same_minis(tmp_path: Path) -> None:
    a = daily_trades(3, [100])
    b = daily_trades(3, [30])
    inputs = _inputs(tmp_path, [("MNQ", 10, a, DAYS[:3]), ("MNQ", 10, b, DAYS[:3])], cap_units=10)
    assert pooled_series(inputs, capped=True).net_cents == (130,) * 3


def test_a_trade_spanning_two_trade_dates_is_refused(tmp_path: Path) -> None:
    # Arrange: entered on day 0 at the last minute, exited on day 1 at the first
    trades = [T(day=0, entry=3, exit=0, exit_day=1, net=50), T(day=2, entry=1, exit=2, net=5)]
    write_run(tmp_path / "trial-0", DAYS[:3], trades)
    member = read_member(tmp_path / "trial-0", "trial-0", "MNQ", 0)
    inputs = BookInputs(hypothesis_id="B1", record={}, n=0, members=(member,), cap_units=50)
    # Act / Assert
    with pytest.raises(BookRefused) as info:
        pooled_series(inputs, capped=True)
    assert info.value.code == TRADE_SPANS_DATES


def test_a_daily_net_unlike_its_trades_on_a_date_is_refused(tmp_path: Path) -> None:
    # Arrange: rewrite daily.parquet so one date's net moves to the next (the totals still agree)
    write_run(tmp_path / "trial-0", DAYS[:3], daily_trades(3, [100]))
    pl.DataFrame(
        {"trade_date": DAYS[:3], "eq_close": [50, 200, 300]},
        schema={"trade_date": pl.Date, "eq_close": pl.Int64},
    ).write_parquet(tmp_path / "trial-0" / "daily.parquet")
    member = read_member(tmp_path / "trial-0", "trial-0", "MNQ", 0)
    inputs = BookInputs(hypothesis_id="B1", record={}, n=0, members=(member,), cap_units=50)
    # Act / Assert
    with pytest.raises(BookRefused) as info:
        pooled_series(inputs, capped=False)
    assert info.value.code == TRADE_SPANS_DATES


def test_a_frame_without_a_column_is_refused_as_series_invalid(tmp_path: Path) -> None:
    write_run(tmp_path / "trial-0", DAYS[:3], daily_trades(3, [1]))
    pl.DataFrame({"trade_date": DAYS[:3]}, schema={"trade_date": pl.Date}).write_parquet(
        tmp_path / "trial-0" / "daily.parquet"
    )
    with pytest.raises(BookRefused) as info:
        read_member(tmp_path / "trial-0", "trial-0", "MNQ", 0)
    assert info.value.code == SERIES_INVALID


def test_on_given_trade_dates_the_series_covers_every_one_with_zero_where_no_row(tmp_path: Path) -> None:
    # Arrange: the member trades on days 1 and 3 only (its daily rows are those two dates)
    write_run(tmp_path / "trial-0", [DAYS[1], DAYS[3]], daily_trades(2, [40, 60]))
    member = read_member(tmp_path / "trial-0", "trial-0", "MNQ", 0)
    inputs = BookInputs(hypothesis_id="B1", record={}, n=0, members=(member,), cap_units=50)
    # Act
    series = pooled_series(inputs, capped=True, dates=tuple(DAYS[:5]), window=(DAYS[0], DAYS[4]))
    # Assert
    assert series.dates == tuple(DAYS[:5]) and series.net_cents == (0, 40, 0, 60, 0)


@pytest.mark.parametrize(
    ("dates", "window", "code"),
    [
        (DAYS[:5], (DAYS[1], DAYS[4]), DATE_OUTSIDE_WINDOW),  # a daily row before W
        (DAYS[1:5], (DAYS[0], DAYS[4]), DATE_NOT_TRADE_DATE),  # a daily row on no given trade date
    ],
)
def test_a_daily_row_outside_w_or_off_the_trade_dates_is_refused(
    tmp_path: Path, dates: list[date], window: tuple[date, date], code: str
) -> None:
    write_run(tmp_path / "trial-0", DAYS[:5], daily_trades(5, [1]))
    member = read_member(tmp_path / "trial-0", "trial-0", "MNQ", 0)
    inputs = BookInputs(hypothesis_id="B1", record={}, n=0, members=(member,), cap_units=50)
    with pytest.raises(BookRefused) as info:
        pooled_series(inputs, capped=True, dates=tuple(dates), window=window)
    assert info.value.code == code
