"""pfb.confirm.studentized (rule R4-t, P3): p, guard, floors, region."""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest

from pfb.analysis.gate_v2 import member_pvalues
from pfb.confirm.errors import BAD_SERIES, R4T_OUTSIDE_REGION, R4T_TRADES_BELOW_FLOOR, ConfirmError
from pfb.confirm.studentized import (
    FAIL,
    PASS,
    check_r4t_registration,
    studentized_p,
    studentized_read,
)
from pfb.metrics.stats import moments, probabilistic_sharpe_ratio, unit_stats


def _strong_series(n: int = 252) -> list[int]:
    rng = np.random.default_rng(20261100)
    return [int(v) for v in np.round(rng.normal(400.0, 1000.0, n))]


def _null_series(n: int = 252) -> list[int]:
    rng = np.random.default_rng(7)
    return [int(v) for v in np.round(rng.normal(0.0, 1000.0, n))]


def test_p_is_the_larger_of_one_minus_psr_and_unit_stats_p() -> None:
    # Arrange
    series = _null_series()
    mom = moments([float(v) for v in series])
    p_psr = 1.0 - probabilistic_sharpe_ratio(
        float(mom["sharpe"]), len(series), float(mom["skew"]), float(mom["kurtosis"])
    )
    p_unit = unit_stats([float(v) for v in series], lags=5)["p"]
    # Act
    result = studentized_p(series)
    # Assert
    assert result.p_psr == p_psr
    assert result.p_unit == p_unit
    assert result.p == max(p_psr, float(p_unit or 1.0))
    assert result.n == len(series)
    assert not result.degenerate


def test_p_equals_the_design_p3_on_random_series() -> None:
    rng = np.random.default_rng(11)
    for _ in range(50):
        series = [int(v) for v in rng.integers(-3000, 3200, size=int(rng.integers(5, 400)))]
        assert studentized_p(series).p == member_pvalues([float(v) for v in series]).p3


def test_degenerate_series_gets_p_one_and_fails() -> None:
    result = studentized_p([0] * 200)
    assert result.degenerate
    assert result.p == 1.0
    read = studentized_read([0] * 200, 1, 1, realized_trades=500)
    assert read.outcome == FAIL


def test_strong_series_passes_at_read_one_with_the_floor_met() -> None:
    read = studentized_read(_strong_series(), 1, 1, realized_trades=136)
    assert read.p_passes
    assert read.trades_pass
    assert read.outcome == PASS
    assert read.threshold == Fraction(1, 60)
    assert read.floor == 136


def test_strong_series_fails_one_trade_short_of_the_floor() -> None:
    read = studentized_read(_strong_series(), 1, 1, realized_trades=135)
    assert read.p_passes
    assert not read.trades_pass
    assert read.outcome == FAIL


def test_floor_is_250_below_level_0_025() -> None:
    read = studentized_read(_strong_series(), 2, 1, realized_trades=249)
    assert read.floor == 250
    assert read.outcome == FAIL


def test_null_series_fails_on_p() -> None:
    read = studentized_read(_null_series(), 1, 1, realized_trades=1000)
    assert not read.p_passes
    assert read.outcome == FAIL


def test_guard_applies_p_between_level_over_guard_and_level_fails() -> None:
    # a p in (1/60, 1/40] passes plain Bonferroni but not the guarded rule
    rng = np.random.default_rng(3)
    for _ in range(4000):
        series = [int(v) for v in np.round(rng.normal(130.0, 1000.0, 252))]
        p = studentized_p(series).p
        if Fraction(1, 60) < p <= Fraction(1, 40):
            break
    else:
        pytest.fail("no series with p in (1/60, 1/40] found")
    read = studentized_read(series, 1, 1, realized_trades=300)
    assert not read.p_passes
    assert read.outcome == FAIL


def test_read_outside_the_region_is_refused() -> None:
    for j, k in ((2, 2), (3, 1), (1, 4)):
        with pytest.raises(ConfirmError) as info:
            studentized_read(_strong_series(), j, k, realized_trades=1000)
        assert info.value.code == R4T_OUTSIDE_REGION


def test_registration_checks_expected_trades_against_the_floor() -> None:
    assert check_r4t_registration(1, 1, 136) == 136
    assert check_r4t_registration(1, 2, Fraction(500, 2)) == 250
    with pytest.raises(ConfirmError) as info:
        check_r4t_registration(1, 1, 135.99)
    assert info.value.code == R4T_TRADES_BELOW_FLOOR
    with pytest.raises(ConfirmError) as info_region:
        check_r4t_registration(2, 2, 10_000)
    assert info_region.value.code == R4T_OUTSIDE_REGION


@pytest.mark.parametrize("series", [[1], [1, 2.0], [True, 1], []])
def test_series_must_be_ints_with_at_least_two_dates(series: list[object]) -> None:
    with pytest.raises(ConfirmError) as info:
        studentized_p(series)  # type: ignore[arg-type]
    assert info.value.code == BAD_SERIES


def test_realized_trades_must_be_a_non_negative_int() -> None:
    with pytest.raises(ConfirmError):
        studentized_read(_strong_series(), 1, 1, realized_trades=-1)
    with pytest.raises(ConfirmError):
        studentized_read(_strong_series(), 1, 1, realized_trades=136.0)  # type: ignore[arg-type]
