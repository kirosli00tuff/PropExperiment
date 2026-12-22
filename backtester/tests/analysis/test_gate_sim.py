"""Gate simulation: small, seeded checks of each claim.

Synthetic draws only. Each test that checks a rate allows 4 Monte Carlo standard errors."""

from __future__ import annotations

import math
from typing import cast

import numpy as np
import pytest

from pfb.analysis.gate_sim import (
    Count,
    GateSimInputError,
    daily_net,
    deal_blocks,
    power_top,
    pvalues_vectorized,
    sample_trades,
    scheme_levels,
    shape_moments,
    simulate_adversarial,
    simulate_best_of,
    simulate_discovery,
    simulate_member_test,
    simulate_peeking,
    simulate_pipeline,
    simulate_published,
    trade_shape,
    trade_shape_gamma,
)
from pfb.analysis.gate_v2 import level_r3, member_pvalues, present_rule_size_independent

R3_5 = [level_r3(j) for j in range(1, 6)]


def within(c: Count, expected: float, n_se: float = 4.0) -> bool:
    se = math.sqrt(max(expected * (1 - expected), 1e-12) / c.lives)
    return abs(c.rate - expected) <= n_se * se


def test_count_rate_and_se() -> None:
    c = Count(passes=25, lives=1000)
    assert c.rate == pytest.approx(0.025)
    assert c.se == pytest.approx(math.sqrt(0.025 * 0.975 / 1000))
    assert c.to_json()["rate"] == pytest.approx(0.025)
    with pytest.raises(GateSimInputError):
        Count(passes=3, lives=2)


def test_scheme_levels() -> None:
    assert scheme_levels("r3", 3) == pytest.approx([0.025, 0.05 / 6, 0.05 / 12])
    assert scheme_levels("cap", 4, m_cap=2) == pytest.approx([0.025, 0.025, 0.0, 0.0])
    assert scheme_levels("const", 2) == pytest.approx([0.05, 0.05])
    assert scheme_levels("over_j", 3) == pytest.approx([0.05, 0.025, 0.05 / 3])
    live = scheme_levels("live_b", 3)
    assert live[0] == pytest.approx(0.05, abs=1e-8) and live[1] < live[0] and live[2] < live[1]
    with pytest.raises(GateSimInputError):
        scheme_levels("nope", 3)


def test_deal_blocks_partition() -> None:
    sizes = [5, 3, 2, 1]
    for m in (1, 2, 3, 4, 7, 11):
        blocks = deal_blocks(sizes, m)
        assert len(blocks) == m
        assert sorted(np.concatenate(blocks).tolist()) == list(range(11))
    two = deal_blocks(sizes, 2)
    assert sorted(two[0].tolist()) == [0, 1, 2, 3, 4, 8, 9]  # families 0 and 2


# ----------------------------------------------------------------------------------------------- layer F
def test_f1_f2_closed_forms_at_independence() -> None:
    out = simulate_discovery([10, 10], rw=0.0, rb=0.0, lives=60_000, seed=1, m_values=(2,), leak_lams=())
    assert within(cast(Count, out["f1_present"]), present_rule_size_independent(20))
    assert within(cast(Count, out["f2_quantile"]), 0.05)
    assert cast(Count, out["f1_live"]).rate > 0.05  # trial 1 alone is judged at b(1) + 1.645 = 1.645


def test_correlation_lowers_the_present_rule_rate() -> None:
    ind = simulate_discovery([20, 20], rw=0.0, rb=0.0, lives=40_000, seed=2, m_values=(2,), leak_lams=())
    cor = simulate_discovery([20, 20], rw=0.9, rb=0.2, lives=40_000, seed=2, m_values=(2,), leak_lams=())
    assert cast(Count, cor["f2_quantile"]).rate < cast(Count, ind["f2_quantile"]).rate


def test_r3_holds_and_over_j_does_not() -> None:
    out = simulate_pipeline(
        {"r3": R3_5, "over_j": scheme_levels("over_j", 5), "const": scheme_levels("const", 5)},
        k=1,
        rw=0.0,
        lives=60_000,
        seed=3,
    )
    assert within(out["r3"], 1 - float(np.prod([1 - a for a in R3_5])))
    assert out["r3"].rate < 0.05
    assert within(out["const"], 1 - 0.95**5)
    assert out["over_j"].rate > 0.05 + 4 * out["over_j"].se


def test_k_members_bonferroni_holds_under_correlation() -> None:
    out = simulate_pipeline({"r3": R3_5}, k=4, rw=0.5, lives=40_000, seed=4)
    assert out["r3"].rate <= 0.05


def test_recycle_with_real_rules_keeps_the_null_rate() -> None:
    alt = tuple(j % 2 == 0 for j in range(10))  # reads 1, 3, 5, ... are real rules that nearly always pass
    out = simulate_pipeline({}, k=1, rw=0.0, lives=60_000, seed=5, recycle_patterns={"alt": alt}, mu_real=6.0)
    c = out["recycle:alt"]
    assert c.rate <= 0.05 + 3 * c.se
    # without recycling only the null reads' own alpha_j are spent (real reads' level set to 0 here)
    null_only = [0.0 if real else level_r3(j + 1) for j, real in enumerate(alt)]
    plain = simulate_pipeline({"r3_null_reads": null_only}, k=1, rw=0.0, lives=60_000, seed=5)
    assert plain["r3_null_reads"].rate + 4 * c.se < c.rate  # recycling spends level plain R3 leaves unused


def test_adversarial_dependence_attains_the_sum() -> None:
    c = simulate_adversarial(scheme_levels("over_j", 5), lives=100_000, seed=6)
    assert within(c, 0.05 * sum(1 / j for j in range(1, 6)))


# ----------------------------------------------------------------------------------------------- loopholes
def test_rerun_breaks_the_level() -> None:
    base = simulate_pipeline({"r3": R3_5}, k=1, rw=0.0, lives=60_000, seed=7)["r3"]
    rerun = simulate_best_of(R3_5, copies=5, rho=0.0, lives=60_000, seed=7)
    assert rerun.rate > base.rate + 4 * rerun.se


def test_peeking_breaks_the_level() -> None:
    base = simulate_pipeline({"r3": R3_5}, k=1, rw=0.0, lives=60_000, seed=8)["r3"]
    peek = simulate_peeking(R3_5, looks=4, lives=60_000, seed=8)
    assert peek.rate > base.rate + 4 * peek.se


def test_leak_breaks_the_level() -> None:
    out = simulate_discovery(
        [30, 30, 30, 30, 30], rw=0.0, rb=0.0, lives=20_000, seed=9, m_values=(5,), leak_lams=(0.5,)
    )
    assert cast(Count, out["leak:0.5"]).rate > 0.05


def test_published_sample_overlap_breaks_fresh_window_does_not() -> None:
    out = simulate_published(shares=(0.0, 1.0), levels=(0.025,), lives=40_000, seed=10)
    assert within(out[(0.0, 0.025)], 0.025 * (1 - 0.975**300), n_se=4.5)
    assert out[(1.0, 0.025)].rate > 0.9


def test_power_top() -> None:
    assert power_top(0.0, 1, lives=100, seed=11).rate == 1.0
    assert within(power_top(0.0, 10, lives=40_000, seed=11), 0.1)


def test_seeded_and_deterministic() -> None:
    a = simulate_pipeline({"r3": R3_5}, k=2, rw=0.5, lives=5_000, seed=12)["r3"]
    b = simulate_pipeline({"r3": R3_5}, k=2, rw=0.5, lives=5_000, seed=12)["r3"]
    assert a == b


# ----------------------------------------------------------------------------------------------- layer T
@pytest.mark.parametrize(
    ("skew", "kurt"), [(0.0, 3.0), (0.0, 20.0), (-1.0, 3.0), (-1.0, 10.0), (-2.0, 10.0), (-2.0, 20.0)]
)
def test_trade_shape_moments(skew: float, kurt: float) -> None:
    shape = trade_shape(skew, kurt)
    mean, var, s, k = shape_moments(shape)
    assert (mean, var, s, k) == pytest.approx((0.0, 1.0, skew, kurt), abs=1e-9)
    x = sample_trades(np.random.default_rng(13), shape, 2_000_000)
    e = x - x.mean()
    sd = math.sqrt(float(e @ e) / len(x))
    assert float(np.mean(e**3)) / sd**3 == pytest.approx(skew, abs=0.15)
    assert float(np.mean(e**4)) / sd**4 == pytest.approx(kurt, rel=0.2)


def test_infeasible_shape_refused() -> None:
    with pytest.raises(GateSimInputError):
        trade_shape(-2.0, 3.0)  # raw kurtosis must be >= skew^2 + 1
    with pytest.raises(GateSimInputError):
        trade_shape_gamma(0.0)


@pytest.mark.parametrize("skew", [-1.0, -2.0])
def test_gamma_shape_moments_and_daily_sum(skew: float) -> None:
    shape = trade_shape_gamma(skew)
    assert shape_moments(shape) == pytest.approx((0.0, 1.0, skew, 3.0 + 1.5 * skew**2), abs=1e-12)
    x = sample_trades(np.random.default_rng(16), shape, 2_000_000)
    e = x - x.mean()
    sd = math.sqrt(float(e @ e) / len(x))
    assert sd == pytest.approx(1.0, abs=0.01)
    assert float(np.mean(e**3)) / sd**3 == pytest.approx(skew, abs=0.1)
    days = daily_net(np.random.default_rng(17), shape, lam=2.0, mu=0.0, lives=200, days=2000)
    assert float(days.mean()) == pytest.approx(0.0, abs=0.01)
    assert float(days.var()) == pytest.approx(2.0, rel=0.03)  # compound Poisson: lam E[X^2]


def test_vectorized_pvalues_equal_the_live_ones() -> None:
    shape = trade_shape(-2.0, 20.0)
    x = daily_net(np.random.default_rng(14), shape, lam=250 / 252, mu=0.02, lives=6, days=252)
    p1, p2 = pvalues_vectorized(x)
    for i in range(6):
        live = member_pvalues(x[i].tolist())
        assert p1[i] == pytest.approx(live.p1, abs=1e-10)
        assert p2[i] == pytest.approx(live.p2, abs=1e-10)


def test_member_test_size_near_nominal_for_normal_trades() -> None:
    out = simulate_member_test(
        trade_shape(0.0, 3.0),
        trades_per_year=250,
        years=1.0,
        mu=0.0,
        lives=20_000,
        seed=15,
        levels=(0.05,),
        guards=(1.0,),
    )
    assert out["lives"] == 20_000
    for stat in ("p1", "p2", "p3"):
        cell = cast(list[list[int]], out[stat])[0][0]
        assert within(Count(int(cell), 20_000), 0.05) or cell / 20_000 < 0.05
