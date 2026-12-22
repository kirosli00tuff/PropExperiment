"""pfb.analysis.descriptive: streaks over trades in exit order and nets by month.

Synthetic frames only (hand-written nets and dates)."""

from __future__ import annotations

import datetime as dt

import polars as pl
import pytest

from pfb.analysis.descriptive import DescriptiveInputError, by_month, streaks


def _trades(
    nets: list[int], exits: list[int] | None = None, dates: list[dt.date] | None = None
) -> pl.DataFrame:
    n = len(nets)
    return pl.DataFrame(
        {
            "exit_ts": pl.Series(list(range(n)) if exits is None else exits, dtype=pl.Int64),
            "net_cents": pl.Series(nets, dtype=pl.Int64),
            "trade_date": pl.Series([dt.date(2024, 1, 2)] * n if dates is None else dates, dtype=pl.Date),
        }
    )


def _daily(dates: list[dt.date], nets: list[int]) -> pl.DataFrame:
    return pl.DataFrame(
        {"trade_date": pl.Series(dates, dtype=pl.Date), "net_cents": pl.Series(nets, dtype=pl.Int64)}
    )


# ---------------------------------------------------------------------------------- streaks ----
def test_streaks_counts_runs_and_the_current_streak() -> None:
    out = streaks(_trades([5, 7, -1, 3, 3, 3, -2, -2]))
    assert out == {
        "longest_win": 3,
        "longest_loss": 2,
        "current": -2,
        "win_runs": [[2, 1], [3, 1]],
        "loss_runs": [[1, 1], [2, 1]],
    }


def test_a_flat_trade_breaks_both_kinds_and_ends_the_current_streak() -> None:
    out = streaks(_trades([4, 4, 0, 4, -3, 0]))
    assert out["win_runs"] == [[1, 1], [2, 1]] and out["longest_win"] == 2
    assert out["loss_runs"] == [[1, 1]]
    assert out["current"] == 0


def test_streaks_follow_exit_order_not_ledger_order() -> None:
    # ledger order: win, loss, win; exit order: win, win, loss
    out = streaks(_trades([10, -5, 10], exits=[1, 3, 2]))
    assert out["longest_win"] == 2 and out["current"] == -1


def test_equal_exit_times_keep_ledger_order() -> None:
    out = streaks(_trades([1, -1, -1], exits=[7, 7, 7]))
    assert out["current"] == -2 and out["win_runs"] == [[1, 1]]


def test_current_streak_of_wins_is_positive() -> None:
    assert streaks(_trades([-1, 2, 2, 2]))["current"] == 3


def test_no_trades_gives_empty_streaks() -> None:
    out = streaks(_trades([]))
    assert out == {"longest_win": 0, "longest_loss": 0, "current": 0, "win_runs": [], "loss_runs": []}


def test_streaks_without_exit_ts_use_frame_order() -> None:
    frame = pl.DataFrame({"net_cents": pl.Series([-1, 1, 1], dtype=pl.Int64)})
    assert streaks(frame)["current"] == 2


def test_streak_values_are_plain_ints() -> None:
    out = streaks(_trades([3, -1, -1]))
    assert all(type(v) is int for v in (out["longest_win"], out["longest_loss"], out["current"]))
    assert all(type(x) is int for pair in out["win_runs"] + out["loss_runs"] for x in pair)


@pytest.mark.parametrize(
    "frame",
    [
        pl.DataFrame({"exit_ts": [1]}),
        pl.DataFrame({"net_cents": pl.Series([1, None], dtype=pl.Int64)}),
        pl.DataFrame({"net_cents": [1.5]}),
    ],
)
def test_streaks_refuse_a_bad_ledger(frame: pl.DataFrame) -> None:
    with pytest.raises(DescriptiveInputError):
        streaks(frame)


# --------------------------------------------------------------------------------- by month ----
JAN2, JAN3, FEB1, MAR4 = dt.date(2024, 1, 2), dt.date(2024, 1, 3), dt.date(2024, 2, 1), dt.date(2024, 3, 4)


def test_by_month_sums_days_and_counts_trades() -> None:
    daily = _daily([JAN2, JAN3, FEB1, MAR4], [100, -40, 0, 25])
    trades = _trades([60, 30, -30, 25], dates=[JAN2, JAN3, JAN3, MAR4])
    assert by_month(daily, trades) == [
        {"month": "2024-01", "net_cents": 60, "days": 2, "trades": 3},
        {"month": "2024-02", "net_cents": 0, "days": 1, "trades": 0},
        {"month": "2024-03", "net_cents": 25, "days": 1, "trades": 1},
    ]


def test_by_month_without_a_ledger_has_no_trade_counts() -> None:
    rows = by_month(_daily([FEB1, JAN2], [5, 7]), None)
    assert [r["month"] for r in rows] == ["2024-01", "2024-02"]
    assert all(r["trades"] is None for r in rows)


def test_by_month_nets_sum_to_the_run_net() -> None:
    dates = [dt.date(2023, 12, 29) + dt.timedelta(days=i) for i in range(70)]
    nets = [(i * 37) % 11 - 5 for i in range(70)]
    rows = by_month(_daily(dates, nets), None)
    assert sum(r["net_cents"] for r in rows) == sum(nets)
    assert sum(r["days"] for r in rows) == 70
    assert [r["month"] for r in rows] == ["2023-12", "2024-01", "2024-02", "2024-03"]


def test_by_month_lists_a_trade_only_month_with_zero_days() -> None:
    rows = by_month(_daily([JAN2], [5]), _trades([1], dates=[FEB1]))
    assert rows[-1] == {"month": "2024-02", "net_cents": 0, "days": 0, "trades": 1}


def test_by_month_reads_yyyymmdd_integers_and_iso_strings() -> None:
    ints = pl.DataFrame({"trade_date": [20240102, 20240201], "net_cents": [1, 2]})
    text = pl.DataFrame({"trade_date": ["2024-01-02", "2024-02-01"], "net_cents": [1, 2]})
    assert by_month(ints, None) == by_month(text, None) == by_month(_daily([JAN2, FEB1], [1, 2]), None)


def test_by_month_empty_daily_is_an_empty_list() -> None:
    assert by_month(_daily([], []), _trades([])) == []


@pytest.mark.parametrize(
    "daily",
    [
        pl.DataFrame({"net_cents": [1]}),
        pl.DataFrame({"trade_date": [JAN2], "net_cents": [0.5]}),
        pl.DataFrame({"trade_date": [7], "net_cents": [1]}),
    ],
)
def test_by_month_refuses_a_bad_daily_frame(daily: pl.DataFrame) -> None:
    with pytest.raises(DescriptiveInputError):
        by_month(daily, None)


def test_by_month_refuses_a_ledger_without_trade_dates() -> None:
    with pytest.raises(DescriptiveInputError):
        by_month(_daily([JAN2], [1]), pl.DataFrame({"net_cents": [1]}))
