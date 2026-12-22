"""pfb.confirm.levels (rule R3): exact levels, threshold, R4-t region."""

from __future__ import annotations

from fractions import Fraction

import pytest

from pfb.confirm import constants
from pfb.confirm.errors import BAD_INDEX, R4T_OUTSIDE_REGION, ConfirmError
from pfb.confirm.levels import (
    alpha_j,
    in_r4t_region,
    member_level,
    pass_threshold,
    r4t_member_threshold,
    r4t_product,
    r4t_trade_floor,
)


def test_level_table_is_exact_at_reads_one_two_three() -> None:
    # Arrange / Act / Assert: 0.025, 1/120, 1/240 as exact fractions
    assert alpha_j(1) == Fraction(1, 40)
    assert alpha_j(2) == Fraction(1, 120)
    assert alpha_j(3) == Fraction(1, 240)
    assert float(alpha_j(1)) == 0.025


def test_levels_sum_to_budget_times_j_over_j_plus_one() -> None:
    total = sum((alpha_j(j) for j in range(1, 101)), Fraction(0))
    assert total == constants.BUDGET * Fraction(100, 101)
    assert total < constants.BUDGET


def test_member_level_is_alpha_j_over_k() -> None:
    assert member_level(1, 1) == Fraction(1, 40)
    assert member_level(2, 2) == Fraction(1, 240)
    assert member_level(1, 3) == Fraction(1, 120)


def test_pass_threshold_is_the_integer_twenty_j_j_plus_one_k() -> None:
    assert pass_threshold(1, 1) == 40
    assert pass_threshold(2, 1) == 120
    assert pass_threshold(3, 1) == 240
    assert pass_threshold(2, 3) == 360
    for j in range(1, 8):
        for k in range(1, 5):
            threshold = pass_threshold(j, k)
            assert isinstance(threshold, int)
            assert Fraction(threshold) == 1 / member_level(j, k)


def test_r4t_region_holds_exactly_four_pairs() -> None:
    inside = {(j, k) for j in range(1, 6) for k in range(1, 6) if in_r4t_region(j, k)}
    assert inside == {(1, 1), (1, 2), (1, 3), (2, 1)}
    assert r4t_product(2, 1) == 6
    assert r4t_product(1, 4) == 8


def test_r4t_floor_is_136_at_level_0_025_and_250_elsewhere_in_region() -> None:
    assert r4t_trade_floor(1, 1) == 136
    assert r4t_trade_floor(1, 2) == 250
    assert r4t_trade_floor(1, 3) == 250
    assert r4t_trade_floor(2, 1) == 250


def test_r4t_floor_refuses_outside_the_region_by_code() -> None:
    for j, k in ((2, 2), (3, 1), (1, 4)):
        with pytest.raises(ConfirmError) as info:
            r4t_trade_floor(j, k)
        assert info.value.code == R4T_OUTSIDE_REGION


def test_r4t_member_threshold_carries_the_guard_exactly() -> None:
    assert r4t_member_threshold(1, 1) == Fraction(1, 60)
    assert r4t_member_threshold(2, 1) == Fraction(1, 180)


@pytest.mark.parametrize("bad", [0, -1, True, 1.0, "1", None])
def test_index_must_be_a_positive_int(bad: object) -> None:
    with pytest.raises(ConfirmError) as info:
        alpha_j(bad)  # type: ignore[arg-type]
    assert info.value.code == BAD_INDEX
    with pytest.raises(ConfirmError) as info_k:
        member_level(1, bad)  # type: ignore[arg-type]
    assert info_k.value.code == BAD_INDEX
