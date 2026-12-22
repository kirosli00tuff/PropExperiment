"""The frozen f table: printed cells, lookup."""

from __future__ import annotations

from fractions import Fraction

import pytest

from pfb.confirm import constants, ftable_data
from pfb.confirm.errors import F_ABOVE_TWO, F_OUTSIDE_GRID, ConfirmError
from pfb.confirm.ftable import F_CELL_ABOVE_TWO, load_f_table, lookup_f

TABLE = load_f_table(constants.F_TABLE_ROWS)
L40, L120, L2200 = Fraction(1, 40), Fraction(1, 120), Fraction(1, 2200)


def test_the_constants_use_the_generated_rows() -> None:
    assert ftable_data.ABOVE_TWO == F_CELL_ABOVE_TWO
    assert constants.F_TABLE_ROWS is ftable_data.F_TABLE_ROWS


@pytest.mark.parametrize(
    ("level", "n_w", "expected"),
    [
        (L40, 250, "1.37"),
        (L40, 500, "1.19"),
        (L40, 1000, "1.15"),
        (L40, 2475, "1.12"),
        (L120, 250, "1.46"),
        (L120, 500, "1.23"),
        (L120, 1000, "1.16"),
        (L120, 2475, "1.16"),
    ],
)
def test_the_eight_printed_cells_hold_the_larger_value(level: Fraction, n_w: int, expected: str) -> None:
    assert TABLE.cells[(level, n_w, Fraction(6))] == Fraction(expected)
    assert lookup_f(TABLE, level, n_w, Fraction(6)) == Fraction(expected)


def test_a_non_monotone_bracket_takes_the_larger_cell() -> None:
    # Arrange: at 1/2200, L / s 6: 2475 -> 1.13, 4950 -> 1.18
    assert TABLE.cells[(L2200, 2475, Fraction(6))] == Fraction("1.13")
    assert TABLE.cells[(L2200, 4950, Fraction(6))] == Fraction("1.18")
    # Act
    f = lookup_f(TABLE, L2200, 3000, Fraction(6))
    # Assert
    assert f == Fraction("1.18")


def test_expected_trades_above_the_grid_are_refused() -> None:
    with pytest.raises(ConfirmError) as info:
        lookup_f(TABLE, L40, 5000, Fraction(6))
    assert info.value.code == F_OUTSIDE_GRID


def test_expected_trades_on_the_top_and_bottom_grid_counts_are_looked_up() -> None:
    assert lookup_f(TABLE, L40, 4950, Fraction(6)) == TABLE.cells[(L40, 4950, Fraction(6))]
    assert lookup_f(TABLE, L40, 100, Fraction(6)) == TABLE.cells[(L40, 100, Fraction(6))]
    with pytest.raises(ConfirmError) as info:
        lookup_f(TABLE, L40, Fraction(9999, 100), Fraction(6))
    assert info.value.code == F_OUTSIDE_GRID


def test_loss_ratio_above_twelve_is_refused() -> None:
    with pytest.raises(ConfirmError) as info:
        lookup_f(TABLE, L40, 1000, Fraction(25, 2))
    assert info.value.code == F_OUTSIDE_GRID


def test_loss_ratio_between_grid_values_takes_the_larger_of_both() -> None:
    lo, hi = TABLE.cells[(L40, 1000, Fraction(6))], TABLE.cells[(L40, 1000, Fraction(8))]
    assert lo is not None and hi is not None
    assert lookup_f(TABLE, L40, 1000, Fraction(7)) == max(lo, hi)


def test_level_below_the_grid_is_refused() -> None:
    with pytest.raises(ConfirmError) as info:
        lookup_f(TABLE, Fraction(1, 2201), 1000, Fraction(6))
    assert info.value.code == F_OUTSIDE_GRID


def test_a_bracket_touching_above_two_is_refused() -> None:
    # Arrange: at 1/2200, L / s 6, 150 is "> 2" and 250 is finite; n_W 200 brackets both
    assert TABLE.cells[(L2200, 150, Fraction(6))] is None
    assert TABLE.cells[(L2200, 250, Fraction(6))] is not None
    # Act / Assert
    with pytest.raises(ConfirmError) as info:
        lookup_f(TABLE, L2200, 200, Fraction(6))
    assert info.value.code == F_ABOVE_TWO


def test_fractional_grid_count_135_66_is_exact() -> None:
    n = Fraction(6783, 50)
    assert n in TABLE.trades
    assert lookup_f(TABLE, L40, n, Fraction(6)) == TABLE.cells[(L40, n, Fraction(6))]
