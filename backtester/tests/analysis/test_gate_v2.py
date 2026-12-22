"""The confirmation gate (rules R3, R4, R5): pure-function tests.

The anchor: at read level 0.05 and k = 1 the confirmation minimum edge equals the live
pfb.analysis.power.min_edge(..., n_trials=1).min_edge_cents_alpha to the cent (synthetic inputs only)."""

from __future__ import annotations

import itertools
import math
from typing import cast

import numpy as np
import pytest

from pfb.analysis.gate_v2 import (
    ALPHA,
    GateInputError,
    confirm_min_edge,
    familywise_quantile,
    level_cap,
    level_r3,
    member_level,
    member_pvalues,
    present_rule_size_independent,
    read_outcome,
    recycle_levels,
)
from pfb.analysis.power import min_edge
from pfb.metrics.stats import bracket, moments, norm_cdf, norm_ppf, probabilistic_sharpe_ratio, unit_stats


# ----------------------------------------------------------------------------------------------- R3 levels
def test_r3_first_levels() -> None:
    assert level_r3(1) == pytest.approx(0.025, abs=1e-15)
    assert level_r3(2) == pytest.approx(0.05 / 6, abs=1e-15)
    assert level_r3(3) == pytest.approx(0.05 / 12, abs=1e-15)
    assert level_r3(4) == pytest.approx(0.0025, abs=1e-15)


def test_r3_partial_sums_stay_below_alpha_and_tend_to_it() -> None:
    for big_j in (1, 5, 50, 10_000):
        total = sum(level_r3(j) for j in range(1, big_j + 1))
        assert total == pytest.approx(ALPHA * big_j / (big_j + 1), rel=1e-12)
        assert total < ALPHA


@pytest.mark.parametrize("bad", [0, -1, True, 1.0, "1"])
def test_r3_rejects_bad_index(bad: object) -> None:
    with pytest.raises(GateInputError):
        level_r3(bad)  # type: ignore[arg-type]


def test_cap_level_and_refusal_of_read_m_plus_1() -> None:
    assert level_cap(1, 10) == pytest.approx(0.005)
    assert level_cap(10, 10) == pytest.approx(0.005)
    assert sum(level_cap(j, 7) for j in range(1, 8)) == pytest.approx(ALPHA)
    with pytest.raises(GateInputError):
        level_cap(11, 10)
    with pytest.raises(GateInputError):
        level_cap(1, 0)


# ----------------------------------------------------------------------------------------------- recycle
def test_recycle_no_pass_gives_r3() -> None:
    levels = recycle_levels([False, False, False])
    assert levels == pytest.approx(tuple(level_r3(j) for j in range(1, 5)))


def test_recycle_carries_the_previous_tested_level() -> None:
    a1, a2, a3 = level_r3(1), level_r3(2), level_r3(3)
    assert recycle_levels([True]) == pytest.approx((a1, a2 + a1))
    assert recycle_levels([True, True]) == pytest.approx((a1, a2 + a1, a3 + a2 + a1))
    assert recycle_levels([True, False]) == pytest.approx((a1, a2 + a1, a3))
    assert recycle_levels([False, True]) == pytest.approx((a1, a2, a3 + a2))


def test_recycle_along_a_pass_chain_never_exceeds_alpha() -> None:
    for outcomes in itertools.product([True, False], repeat=8):
        assert max(recycle_levels(list(outcomes))) < ALPHA


def test_read_outcome_bonferroni_inside_the_read() -> None:
    members, all_passed = read_outcome([0.004, 0.0049], read_level=0.01)
    assert members == (True, True) and all_passed
    members, all_passed = read_outcome([0.004, 0.0051], read_level=0.01)
    assert members == (True, False) and not all_passed
    with pytest.raises(GateInputError):
        read_outcome([], read_level=0.01)


def test_member_level_checks() -> None:
    assert member_level(0.025, 4) == pytest.approx(0.00625)
    for bad_k in (0, -2, True, 2.0):
        with pytest.raises(GateInputError):
            member_level(0.025, bad_k)  # type: ignore[arg-type]
    for bad_level in (0.0, 1.0, -0.1, math.nan):
        with pytest.raises(GateInputError):
            member_level(bad_level, 1)


# ----------------------------------------------------------------------------------------------- R5 anchor
GRID = list(
    itertools.product(
        (50.0, 121.0, 250.0, 1000.0),  # trades a year
        (6320, 21000),  # trade sd, cents
        (0.42, 1.0, 3.0, 9.9),  # years
        ((0.0, 3.0), (-1.0, 10.0), (-2.0, 20.0)),  # trade skew, raw kurtosis
    )
)


@pytest.mark.parametrize(("m", "s", "y", "shape"), GRID)
def test_anchor_equals_min_edge_alpha_at_level_005_k1(
    m: float, s: int, y: float, shape: tuple[float, float]
) -> None:
    skew, kurt = shape
    live = min_edge(
        trades_per_year=m, trade_sd_cents=s, years=y, n_trials=1, trade_skew=skew, trade_kurtosis=kurt
    )
    mine = confirm_min_edge(
        read_level=0.05,
        k=1,
        trades_per_year=m,
        trade_sd_cents=s,
        years=y,
        trade_skew=skew,
        trade_kurtosis=kurt,
    )
    assert mine.min_edge_cents == live.min_edge_cents_alpha
    assert mine.t_conf == pytest.approx(live.t_alpha, abs=1e-12)
    assert mine.days == live.days


def test_k_splits_the_level() -> None:
    a = confirm_min_edge(read_level=0.05, k=2, trades_per_year=250.0, trade_sd_cents=21000, years=1.0)
    b = confirm_min_edge(read_level=0.025, k=1, trades_per_year=250.0, trade_sd_cents=21000, years=1.0)
    assert a.min_edge_cents == b.min_edge_cents
    assert a.member_level == pytest.approx(0.025)


def test_min_edge_rises_with_the_read_index() -> None:
    edges = [
        confirm_min_edge(read_level=level_r3(j), k=1, trades_per_year=250.0, trade_sd_cents=21000, years=1.0)
        for j in (1, 2, 5, 10, 100)
    ]
    cents = [e.min_edge_cents for e in edges]
    assert all(c is not None for c in cents)
    assert cents == sorted(cast(list[int], cents))
    assert edges[0].z_conf == pytest.approx(norm_ppf(1 - 0.025) + norm_ppf(0.80), abs=1e-12)


def test_power_gate_pass_and_refusal() -> None:
    ref = confirm_min_edge(read_level=0.025, k=1, trades_per_year=250.0, trade_sd_cents=21000, years=1.0)
    assert ref.min_edge_cents is not None and ref.passed is None
    edge = ref.min_edge_cents
    kw = dict(read_level=0.025, k=1, trades_per_year=250.0, trade_sd_cents=21000, years=1.0)
    assert confirm_min_edge(**kw, target_edge_cents=edge).passed is True  # type: ignore[arg-type]
    assert confirm_min_edge(**kw, target_edge_cents=edge - 1).passed is False  # type: ignore[arg-type]
    tiny = confirm_min_edge(read_level=1e-9, k=1, trades_per_year=1.0, trade_sd_cents=100, years=0.01)
    assert tiny.min_edge_cents is None and tiny.passed is False


def test_power_gate_input_checks() -> None:
    with pytest.raises(ValueError):
        confirm_min_edge(read_level=0.025, k=1, trades_per_year=0.0, trade_sd_cents=1, years=1.0)
    with pytest.raises(ValueError):
        confirm_min_edge(
            read_level=0.025, k=1, trades_per_year=1.0, trade_sd_cents=1, years=1.0, trade_kurtosis=0.5
        )
    with pytest.raises(GateInputError):
        confirm_min_edge(read_level=0.0, k=1, trades_per_year=1.0, trade_sd_cents=1, years=1.0)


# ----------------------------------------------------------------------------------------------- guard
CONFIRM_KW = dict(
    trades_per_year=250.0, trade_sd_cents=21000, years=1.0, trade_skew=-1.0, trade_kurtosis=10.0
)


def test_guard_one_equals_the_unguarded_behaviour() -> None:
    # Arrange
    pvalues = [0.004, 0.0051, 0.0049]
    # Act
    default_read = read_outcome(pvalues, read_level=0.015)
    guarded_read = read_outcome(pvalues, read_level=0.015, guard=1.0)
    default_power = confirm_min_edge(read_level=0.025, k=2, **CONFIRM_KW)  # type: ignore[arg-type]
    guarded_power = confirm_min_edge(read_level=0.025, k=2, guard=1.0, **CONFIRM_KW)  # type: ignore[arg-type]
    # Assert
    assert guarded_read == default_read
    assert guarded_power == default_power
    assert guarded_power.to_json() == default_power.to_json()


def test_guard_15_critical_value_at_read_1_is_2970() -> None:
    # Arrange
    level, guard = level_r3(1), 1.5
    # Act
    res = confirm_min_edge(read_level=level, k=1, guard=guard, **CONFIRM_KW)  # type: ignore[arg-type]
    # Assert
    assert res.z_conf == pytest.approx(norm_ppf(1 - 0.025 / 1.5) + norm_ppf(0.80), abs=1e-12)
    assert round(res.z_conf, 3) == 2.970
    assert res.member_level == pytest.approx(0.025)
    unguarded = confirm_min_edge(read_level=level, k=1, **CONFIRM_KW)  # type: ignore[arg-type]
    assert res.t_conf > unguarded.t_conf
    assert res.min_edge_cents is not None and unguarded.min_edge_cents is not None
    assert res.min_edge_cents > unguarded.min_edge_cents


def test_pvalue_between_level_over_guard_and_level_passes_at_guard_1_only() -> None:
    # Arrange
    level, guard = 0.025, 1.5
    p = 0.02  # level / guard = 0.01667 < p <= level
    # Act
    flags_g1, all_g1 = read_outcome([p], read_level=level)
    flags_g15, all_g15 = read_outcome([p], read_level=level, guard=guard)
    # Assert
    assert flags_g1 == (True,) and all_g1
    assert flags_g15 == (False,) and not all_g15
    assert read_outcome([level / guard], read_level=level, guard=guard)[1]  # the boundary passes


@pytest.mark.parametrize("bad", [0.5, 0.999, 0.0, -1.0, math.nan, math.inf, True, "1.5"])
def test_invalid_guard_raises_value_error(bad: object) -> None:
    with pytest.raises(ValueError, match="guard"):
        read_outcome([0.01], read_level=0.025, guard=bad)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="guard"):
        confirm_min_edge(read_level=0.025, k=1, guard=bad, **CONFIRM_KW)  # type: ignore[arg-type]


# ----------------------------------------------------------------------------------------------- R4 p-values
def _series(seed: int, n: int, drift: float) -> list[float]:
    rng = np.random.default_rng(seed)
    x = rng.standard_t(5, size=n) + drift
    x[rng.random(n) < 0.3] = 0.0  # days without a trade
    return [float(v) for v in x]


@pytest.mark.parametrize(
    ("seed", "n", "drift"), [(1, 252, 0.0), (2, 756, 0.05), (3, 40, -0.2), (4, 2495, 0.02)]
)
def test_member_pvalues_use_the_live_functions(seed: int, n: int, drift: float) -> None:
    x = _series(seed, n, drift)
    got = member_pvalues(x)
    mom = moments(x)
    p1 = 1.0 - probabilistic_sharpe_ratio(float(mom["sharpe"]), n, float(mom["skew"]), float(mom["kurtosis"]))
    p2 = unit_stats(x, lags=5)["p"]
    assert got.p1 == pytest.approx(p1, abs=1e-15)
    assert got.p2 == p2
    assert got.p3 == max(got.p1, got.p2)
    assert not got.degenerate


def test_member_pvalues_strong_drift_is_small() -> None:
    got = member_pvalues(_series(5, 2000, 0.5))
    assert got.p1 < 1e-6 and got.p2 < 1e-6


def test_member_pvalues_degenerate_series_cannot_pass() -> None:
    got = member_pvalues([0.0] * 30)
    assert got.degenerate and got.p1 == 1.0 and got.p2 == 1.0 and got.p3 == 1.0
    with pytest.raises(GateInputError):
        member_pvalues([1.0])
    with pytest.raises(GateInputError):
        member_pvalues([1.0, math.nan, 2.0])


# ----------------------------------------------------------------------------------------------- lever 0
def test_familywise_quantile() -> None:
    assert familywise_quantile(1) == pytest.approx(norm_ppf(0.95), abs=1e-12)
    q = familywise_quantile(1049)
    assert q == pytest.approx(3.896, abs=5e-4)
    assert norm_cdf(q) ** 1049 == pytest.approx(0.95, abs=1e-7)  # Acklam ppf: relative error about 1e-9
    with pytest.raises(GateInputError):
        familywise_quantile(0)


def test_present_rule_size_independent() -> None:
    size = present_rule_size_independent(1049)
    assert size == pytest.approx(1 - norm_cdf(bracket(1049) + norm_ppf(0.95)) ** 1049, rel=1e-12)
    assert 0.0004 < size < 0.0006
    assert present_rule_size_independent(1) == pytest.approx(0.05, abs=1e-8)
