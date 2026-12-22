"""pfb.confirm.power (rule R5) and pfb.confirm.ftable (the f lookup)."""

from __future__ import annotations

import math
from fractions import Fraction

import pytest

from pfb.analysis.gate_v2 import confirm_min_edge
from pfb.confirm import constants
from pfb.confirm.errors import (
    BAD_NUMBER,
    F_ABOVE_TWO,
    F_OUTSIDE_GRID,
    F_TABLE_INVALID,
    R4T_OUTSIDE_REGION,
    R5_POWER_SHORT,
    ConfirmError,
)
from pfb.confirm.ftable import F_CELL_ABOVE_TWO, load_f_table, lookup_f
from pfb.confirm.power import (
    crossing_probability,
    r4e_min_edge,
    r4t_min_edge,
    require_power,
    t_e,
)

SD = 1_000_000  # cents a sigma: edges in 1e-6 sigma


# ------------------------------------------------------------------------------------------------ t_e
@pytest.mark.parametrize(
    ("level", "expected"),
    [
        (Fraction(1, 40), 3.236),
        (Fraction(1, 120), 3.655),
        (Fraction(1, 400), 4.054),
        (Fraction(1, 2000), 4.522),
    ],
)
def test_t_e_matches_gate_v2_section_4(level: Fraction, expected: float) -> None:
    assert round(t_e(level), 3) == expected


def test_t_e_solves_the_crossing_equation_at_power_080() -> None:
    for level in (Fraction(1, 40), Fraction(1, 240), Fraction(1, 7)):
        a = math.log(1 / level)
        assert crossing_probability(t_e(level), a) == pytest.approx(constants.POWER, abs=1e-10)


def test_t_e_refuses_a_level_outside_zero_one() -> None:
    for bad in (Fraction(0), Fraction(1), Fraction(3, 2), 0.025):
        with pytest.raises(ConfirmError) as info:
            t_e(bad)  # type: ignore[arg-type]
        assert info.value.code == BAD_NUMBER


# ------------------------------------------------------------------------------------------------ R4-t
def test_r4t_min_edge_is_0_196_sigma_at_250_trades_one_year_read_one() -> None:
    # Arrange / Act: the design's own figure, R4-t at read 1, guard 1.5
    result = r4t_min_edge(j=1, k=1, trades_per_year=250, trade_sd_cents=SD, years=1.0, target_edge_cents=0)
    # Assert
    assert result.min_edge_cents is not None
    assert round(result.min_edge_cents / SD, 3) == 0.196
    assert result.guard == Fraction(3, 2)
    assert result.member_level == Fraction(1, 40)
    assert not result.passed


@pytest.mark.parametrize(("j", "k"), [(1, 1), (1, 2), (1, 3), (2, 1)])
@pytest.mark.parametrize(("m", "years"), [(250, 1.0), (136, 1.0), (50, 3.0), (1000, 0.5)])
def test_r4t_min_edge_equals_the_design_figure_at_guard_1_5(
    j: int, k: int, m: float, years: float
) -> None:
    ours = r4t_min_edge(j=j, k=k, trades_per_year=m, trade_sd_cents=SD, years=years, target_edge_cents=1)
    proto = confirm_min_edge(
        read_level=0.05 / (j * (j + 1)), k=k, trades_per_year=m, trade_sd_cents=SD, years=years, guard=1.5
    )
    assert ours.t_conf == pytest.approx(proto.t_conf, rel=1e-13)
    assert ours.min_edge_cents == proto.min_edge_cents
    assert ours.days == proto.days


def test_r4t_target_at_the_minimum_passes_and_one_cent_under_fails() -> None:
    base = r4t_min_edge(j=1, k=1, trades_per_year=250, trade_sd_cents=1000, years=1.0, target_edge_cents=0)
    assert base.min_edge_cents is not None
    at = r4t_min_edge(
        j=1, k=1, trades_per_year=250, trade_sd_cents=1000, years=1.0, target_edge_cents=base.min_edge_cents
    )
    under = r4t_min_edge(
        j=1,
        k=1,
        trades_per_year=250,
        trade_sd_cents=1000,
        years=1.0,
        target_edge_cents=base.min_edge_cents - 1,
    )
    assert at.passed
    assert not under.passed
    require_power(at)
    with pytest.raises(ConfirmError) as info:
        require_power(under)
    assert info.value.code == R5_POWER_SHORT


def test_r4t_undetectable_edge_fails() -> None:
    result = r4t_min_edge(j=1, k=1, trades_per_year=2, trade_sd_cents=SD, years=1.0, target_edge_cents=10**9)
    assert result.min_edge_cents is None
    assert not result.passed


def test_r4t_power_is_refused_outside_the_region() -> None:
    with pytest.raises(ConfirmError) as info:
        r4t_min_edge(j=2, k=2, trades_per_year=250, trade_sd_cents=SD, years=1.0, target_edge_cents=1)
    assert info.value.code == R4T_OUTSIDE_REGION


# ------------------------------------------------------------------------------------------------ R4-e
def test_r4e_min_edge_at_read_one_250_trades_uses_f_1_37() -> None:
    # Arrange: s 1000 cents, L = 6 s, n_W 250
    expected_ratio = 1.37 * t_e(Fraction(1, 40)) / math.sqrt(250)
    # Act
    result = r4e_min_edge(j=1, k=1, mu_cents=281, s_cents=1000, l_cents=6000, expected_trades=250)
    # Assert
    assert result.f == Fraction("1.37")
    assert result.required_ratio == pytest.approx(expected_ratio, rel=1e-15)
    assert result.required_ratio == pytest.approx(0.2804, abs=1e-4)
    assert result.min_edge_cents == 281
    assert result.passed
    short = r4e_min_edge(j=1, k=1, mu_cents=280, s_cents=1000, l_cents=6000, expected_trades=250)
    assert not short.passed


def test_r4e_lookup_takes_the_bracket_maximum_on_trades_and_the_level_at_or_below() -> None:
    # Arrange: the frozen table
    table = load_f_table(constants.F_TABLE_ROWS)
    # Act: n_W 300 brackets 250 and 363; k 2 at read 1 is the 1/80 row; n_W 3000 brackets 2475 and 4950
    a = r4e_min_edge(j=1, k=1, mu_cents=10**6, s_cents=1000, l_cents=6000, expected_trades=300)
    b = r4e_min_edge(j=1, k=2, mu_cents=10**6, s_cents=1000, l_cents=6000, expected_trades=500)
    c = r4e_min_edge(j=1, k=1, mu_cents=10**6, s_cents=1000, l_cents=6000, expected_trades=3000)

    # Assert
    def cell(n_w: int) -> Fraction:
        value = table.cells[(Fraction(1, 40), n_w, Fraction(6))]
        assert value is not None
        return value

    assert a.f == max(cell(250), cell(363))
    assert b.f == table.cells[(Fraction(1, 80), 500, Fraction(6))]
    assert c.f == max(cell(2475), cell(4950))


@pytest.mark.parametrize(
    ("j", "k", "l_cents", "n_w"),
    [(1, 1, 6000, 99), (1, 1, 6000, 4951), (10, 2, 6000, 1000), (1, 1, 12001, 1000)],
)
def test_r4e_keys_outside_the_frozen_grid_are_refused(j: int, k: int, l_cents: int, n_w: int) -> None:
    with pytest.raises(ConfirmError) as info:
        r4e_min_edge(j=j, k=k, mu_cents=10**6, s_cents=1000, l_cents=l_cents, expected_trades=n_w)
    assert info.value.code == F_OUTSIDE_GRID


# ------------------------------------------------------------------------------------------------ table
def test_frozen_table_is_the_full_precheck_grid() -> None:
    table = load_f_table(constants.F_TABLE_ROWS)
    assert len(table.cells) == 484
    assert (
        len(table.levels) == 11
        and table.levels[0] == Fraction(1, 2200)
        and table.levels[-1] == Fraction(1, 40)
    )
    assert table.trades[0] == 100 and table.trades[-1] == 4950 and Fraction(6783, 50) in table.trades
    assert table.ratios == (Fraction(6), Fraction(8), Fraction(10), Fraction(12))
    doc = constants.__doc__ or ""
    assert "PROVISIONAL" not in doc
    assert "frozen from a pre-check simulation" in doc


def test_lookup_takes_the_larger_f_of_the_two_bracketing_ratios() -> None:
    rows = [
        (Fraction(1, 40), 250, Fraction(6), Fraction("1.3")),
        (Fraction(1, 40), 250, Fraction(8), Fraction("1.5")),
    ]
    table = load_f_table(rows)
    assert lookup_f(table, Fraction(1, 40), 250, Fraction(13, 2)) == Fraction("1.5")
    assert lookup_f(table, Fraction(1, 40), 250, Fraction(6)) == Fraction("1.3")


def test_cell_marked_above_two_is_refused() -> None:
    rows = [
        (Fraction(1, 40), 100, Fraction(6), F_CELL_ABOVE_TWO),
        (Fraction(1, 40), 250, Fraction(6), Fraction("1.37")),
    ]
    table = load_f_table(rows)
    with pytest.raises(ConfirmError) as info:
        lookup_f(table, Fraction(1, 40), 200, Fraction(6))
    assert info.value.code == F_ABOVE_TWO


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [
            (Fraction(1, 40), 250, Fraction(6), Fraction("1.3")),
            (Fraction(1, 40), 250, Fraction(6), Fraction(2)),
        ],
        [(Fraction(1, 40), 250, Fraction(6), Fraction(1)), (Fraction(1, 120), 500, Fraction(6), Fraction(1))],
        [(Fraction(0), 250, Fraction(6), Fraction("1.3"))],
        [(Fraction(1, 40), 0, Fraction(6), Fraction("1.3"))],
        [(Fraction(1, 40), 250, Fraction(-6), Fraction("1.3"))],
        [(Fraction(1, 40), 250, Fraction(6), Fraction(0))],
        [(Fraction(1, 40), 250, Fraction(6), "two")],
        [(0.025, 250, Fraction(6), Fraction("1.3"))],
    ],
)
def test_invalid_tables_are_refused(rows: list[tuple[object, object, object, object]]) -> None:
    with pytest.raises(ConfirmError) as info:
        load_f_table(rows)  # type: ignore[arg-type]
    assert info.value.code == F_TABLE_INVALID
