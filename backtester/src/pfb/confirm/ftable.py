"""The R5 f table of the betting form: loader and the bracket-maximum lookup.

Rows are (member level, expected trades in W, L / s, f): member level and L / s exact Fractions, trades an
int or an exact Fraction (the grid holds 135.66 = 6783/50), f a Fraction > 0 or the marker "> 2". The rows
must fill the whole grid (every level x trades x ratio).

Lookup (the bracket maximum, because f_80 is not monotone in n_W or L / s):
- level: the grid level at or BELOW the member level (refused below the smallest);
- n_W: refused below the smallest and ABOVE the largest grid count; otherwise the two grid counts that
  bracket n_W (one when n_W is on the grid);
- L / s: refused above the largest grid ratio; otherwise the two grid ratios that bracket it (below the
  smallest grid ratio only that one; R4-e refuses L / s < 6 before any lookup);
- f = the LARGEST f over those (up to four) cells at that level; a "> 2" among them is refused (FAboveTwo).
Keys outside the grid are refused with FOutsideGrid.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction

from pfb.confirm._checks import exact_positive, is_int
from pfb.confirm.errors import F_ABOVE_TWO, F_OUTSIDE_GRID, F_TABLE_INVALID, ConfirmError

F_CELL_ABOVE_TWO = "> 2"

FKey = tuple[Fraction, int | Fraction, Fraction]
FRow = tuple[Fraction, int | Fraction, Fraction, Fraction | str]


@dataclass(frozen=True)
class FTable:
    """A complete f grid; axes sorted ascending; a cell value None means "> 2"."""

    levels: tuple[Fraction, ...]
    trades: tuple[int | Fraction, ...]
    ratios: tuple[Fraction, ...]
    cells: Mapping[FKey, Fraction | None]


def _check_row(row: object) -> tuple[FKey, Fraction | None]:
    if not isinstance(row, tuple) or len(row) != 4:
        raise ConfirmError(F_TABLE_INVALID, f"row {row!r} must be (level, trades, L / s, f)")
    level, trades, ratio, value = row
    if not isinstance(level, Fraction) or not 0 < level < 1:
        raise ConfirmError(F_TABLE_INVALID, f"level {level!r} must be a Fraction in (0, 1)")
    if not (is_int(trades) or isinstance(trades, Fraction)) or trades < 1:
        raise ConfirmError(F_TABLE_INVALID, f"trades {trades!r} must be an int or a Fraction >= 1")
    if not isinstance(ratio, Fraction) or ratio <= 0:
        raise ConfirmError(F_TABLE_INVALID, f"L / s {ratio!r} must be a Fraction > 0")
    if value == F_CELL_ABOVE_TWO:
        return (level, trades, ratio), None
    if not isinstance(value, Fraction) or value <= 0:
        raise ConfirmError(F_TABLE_INVALID, f"f {value!r} must be a Fraction > 0 or {F_CELL_ABOVE_TWO!r}")
    return (level, trades, ratio), value


def load_f_table(rows: Iterable[FRow]) -> FTable:
    """Validate the rows into an FTable: no duplicate key, and the grid complete."""
    cells: dict[FKey, Fraction | None] = {}
    for row in rows:
        key, value = _check_row(row)
        if key in cells:
            raise ConfirmError(F_TABLE_INVALID, f"duplicate f cell {key!r}")
        cells[key] = value
    if not cells:
        raise ConfirmError(F_TABLE_INVALID, "the f table has no row")
    levels = tuple(sorted({k[0] for k in cells}))
    trades = tuple(sorted({k[1] for k in cells}))
    ratios = tuple(sorted({k[2] for k in cells}))
    if len(cells) != len(levels) * len(trades) * len(ratios):
        raise ConfirmError(
            F_TABLE_INVALID,
            f"the f grid is incomplete: {len(cells)} cells for {len(levels)} levels x {len(trades)} "
            f"trade counts x {len(ratios)} ratios",
        )
    return FTable(levels=levels, trades=trades, ratios=ratios, cells=dict(cells))


def f_table_sha256(rows: Iterable[FRow]) -> str:
    """sha256 of the rows in a canonical text, one line "level|trades|L/s|f" (fractions as num/den) per row in
    sorted key order: the identity of an f table a read's record names."""

    def text(value: object) -> str:
        if isinstance(value, Fraction):
            return f"{value.numerator}/{value.denominator}"
        return f"{value}/1" if is_int(value) else str(value)

    lines = sorted("|".join(text(v) for v in row) for row in rows)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _bracket[T: (int | Fraction)](axis: tuple[T, ...], value: Fraction) -> tuple[T, ...]:
    """The grid values bracketing value: the largest at or below, the smallest at or above (one if equal)."""
    below = [v for v in axis if v <= value]
    above = [v for v in axis if v >= value]
    return tuple(dict.fromkeys([*below[-1:], *above[:1]]))


def lookup_f(
    table: FTable, member_level: Fraction, expected_trades: int | float | Fraction, loss_ratio: Fraction
) -> Fraction:
    """The f for (member level, n_W, L / s): the largest f of the bracketing cells; refused off the grid."""
    level = exact_positive("member_level", member_level)
    n_w = exact_positive("expected_trades", expected_trades)
    ratio = exact_positive("loss_ratio", loss_ratio)
    levels = [v for v in table.levels if v <= level]
    if not levels:
        raise ConfirmError(F_OUTSIDE_GRID, f"member level {level} is below the f grid's {table.levels[0]}")
    if n_w < table.trades[0]:
        raise ConfirmError(
            F_OUTSIDE_GRID, f"expected trades {expected_trades!r} are below the f grid's {table.trades[0]}"
        )
    if n_w > table.trades[-1]:
        raise ConfirmError(
            F_OUTSIDE_GRID, f"expected trades {expected_trades!r} are above the f grid's {table.trades[-1]}"
        )
    if ratio > table.ratios[-1]:
        raise ConfirmError(F_OUTSIDE_GRID, f"L / s {ratio} is above the f grid's {table.ratios[-1]}")
    keys = [(levels[-1], n, r) for n in _bracket(table.trades, n_w) for r in _bracket(table.ratios, ratio)]
    values = [table.cells[key] for key in keys]
    finite = [value for value in values if value is not None]
    above_two = [key for key, value in zip(keys, values, strict=True) if value is None]
    if above_two or not finite:
        raise ConfirmError(
            F_ABOVE_TWO, f"the f cell {above_two[0]!r} is marked {F_CELL_ABOVE_TWO!r}: refused"
        )
    return max(finite)
