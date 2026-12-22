"""The book gate (pfb.analysis.book_gate) on seeded synthetic series only.

Closed forms against simulation: the pooled test's size is at its level whatever the members' correlation
(it uses the pooled series' own variance); its power is about 0.80 at the computed per-rule minimum edge; a
stated correlation below the true one flatters the power figure but not the size; dilution and unequal sds
follow the closed forms; pooling is exact in integer cents. No market data.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest

from pfb.analysis import book_gate as bg
from pfb.analysis.power import min_edge
from pfb.metrics.stats import norm_cdf, norm_ppf

M = 250.0  # trades a year per member
Y = 1.0
DAYS = 252
LAM = M / 252


def _se(p: float, n: int) -> float:
    return math.sqrt(p * (1 - p) / n)


def _member_daily(edge_sigma: float) -> tuple[float, float]:
    """Daily mean and sd of a member with Poisson(LAM) trades of net mean d and sd 1 (compound Poisson)."""
    return LAM * edge_sigma, math.sqrt(LAM * (1 + edge_sigma**2))


# ------------------------------------------------------------------------------ pooling ----
def test_pool_daily_sums_exactly_in_int_cents_over_the_union_of_dates() -> None:
    big = 10**15 + 7  # beyond float53 precision when added to small values
    a = [(20200102, big), (20200103, -1), (20200106, 3)]
    b = [(20200103, 5), (20200107, -big)]
    c = [(20200101, 2)]
    pooled = bg.pool_daily([a, b, c])
    assert pooled.dates == (20200101, 20200102, 20200103, 20200106, 20200107)
    assert pooled.net_cents == (2, big, 4, 3, -big)
    assert pooled.member_net_cents[1] == (0, 0, 5, 0, -big)
    assert pooled.total_cents() == sum(v for m in (a, b, c) for _, v in m) == 9
    assert all(type(v) is int for v in pooled.net_cents)


@pytest.mark.parametrize(
    "members",
    [[[(20200102, 1), (20200102, 2)]], [[(20200102, 1.0)]], [[(20200102, True)]], []],
)
def test_pool_daily_refuses_duplicate_dates_non_int_values_and_no_member(members: list) -> None:
    with pytest.raises(bg.BookInputError):
        bg.pool_daily(members)


def test_book_t_is_the_student_t_of_the_pooled_series() -> None:
    x = [3, -1, 4, 1, -5, 9, 2, 6]
    mean = sum(x) / len(x)
    sd = math.sqrt(sum((v - mean) ** 2 for v in x) / (len(x) - 1))
    assert bg.book_t(x) == pytest.approx(mean / (sd / math.sqrt(len(x))), rel=1e-12)
    with pytest.raises(bg.BookInputError):
        bg.book_t([5, 5, 5])


# --------------------------------------------------------------------------- size and power ----
@pytest.mark.parametrize("rho", [0.0, 0.5, 0.9])
def test_size_is_at_the_level_whatever_the_correlation(rho: float) -> None:
    rng = np.random.default_rng(20261100 + int(rho * 10))
    paths, level = 8000, 0.05
    t = bg.simulate_book_t(rng, member_means=[0.0] * 4, sds=[1.0, 2.0, 1.0, 3.0],
                           corr=bg.equicorrelation(4, rho), days=DAYS, paths=paths)  # fmt: skip
    rate = float(np.mean(t >= norm_ppf(1 - level)))
    assert abs(rate - level) <= 4 * _se(level, paths)


def _power_at_bar(rng: np.random.Generator, k: int, rho_stated: float, rho_true: float, j: int,
                  paths: int) -> float:  # fmt: skip
    gate = bg.Gate(bg.GATE_CONFIRM, j=j)
    edge = bg.bar(k, rho_stated, gate, M, Y).edge_sigma
    assert edge is not None
    mu, sd = _member_daily(edge)
    t = bg.simulate_book_t(rng, member_means=[mu] * k, sds=[sd] * k, corr=bg.equicorrelation(k, rho_true),
                           days=DAYS, paths=paths)  # fmt: skip
    return float(np.mean(t >= norm_ppf(1 - bg.confirm_level(j))))


@pytest.mark.parametrize(("k", "rho", "j"), [(4, 0.3, 1), (6, 0.0, 2), (3, 0.5, 5)])
def test_power_is_about_080_at_the_computed_minimum_edge(k: int, rho: float, j: int) -> None:
    paths = 6000
    power = _power_at_bar(np.random.default_rng(7 + k + j), k, rho, rho, j, paths)
    assert 0.80 - 4 * _se(0.8, paths) <= power <= 0.80 + 0.03


def test_power_is_about_080_on_compound_poisson_trades() -> None:
    rng = np.random.default_rng(31)
    k, paths, j = 3, 6000, 1
    edge = bg.bar(k, 0.0, bg.Gate(bg.GATE_CONFIRM, j=j), M, Y).edge_sigma
    assert edge is not None
    counts = rng.poisson(LAM, size=(paths, DAYS, k))
    daily = counts * edge + np.sqrt(counts) * rng.standard_normal((paths, DAYS, k))
    t = bg.book_t_many(daily.sum(axis=2))
    power = float(np.mean(t >= norm_ppf(1 - bg.confirm_level(j))))
    assert 0.80 - 4 * _se(0.8, paths) <= power <= 0.80 + 0.03


def test_a_stated_rho_below_the_true_one_flatters_power_but_not_size() -> None:
    k, j, paths = 6, 1, 6000
    flattered = _power_at_bar(np.random.default_rng(41), k, 0.1, 0.5, j, paths)
    honest = _power_at_bar(np.random.default_rng(42), k, 0.5, 0.5, j, paths)
    level = bg.confirm_level(j)
    t_member = bg.bar(k, 0.1, bg.Gate(bg.GATE_CONFIRM, j=j), M, Y).t_member
    expected = norm_cdf(t_member * math.sqrt(k / (1 + (k - 1) * 0.5)) - norm_ppf(1 - level))
    assert flattered < 0.6 < honest
    assert abs(flattered - expected) <= 0.04
    t_null = bg.simulate_book_t(np.random.default_rng(43), member_means=[0.0] * k, sds=[1.0] * k,
                                corr=bg.equicorrelation(k, 0.5), days=DAYS, paths=paths)  # fmt: skip
    assert abs(float(np.mean(t_null >= norm_ppf(1 - level))) - level) <= 4 * _se(level, paths)


# ----------------------------------------------------------------------------- closed forms ----
def test_dilution_follows_the_closed_form() -> None:
    k, r, rho, mu = 4, 1, 0.2, 0.15
    t = bg.simulate_book_t(np.random.default_rng(51), member_means=[mu] * r + [0.0] * (k - r), sds=[1.0] * k,
                           corr=bg.equicorrelation(k, rho), days=DAYS, paths=4000)  # fmt: skip
    t_one = math.sqrt(DAYS - 1) * mu
    assert float(t.mean()) == pytest.approx(bg.diluted_t(t_one, k, r, rho), abs=0.06)
    assert bg.diluted_t(t_one, k, r, rho) < t_one  # one real edge among four rules: the book reads weaker


def test_unequal_sds_follow_the_general_form() -> None:
    sds, rho, sharpe = [4.0, 1.0, 1.0], 0.3, 0.12
    corr = bg.equicorrelation(3, rho)
    t = bg.simulate_book_t(np.random.default_rng(61), member_means=[sharpe * s for s in sds], sds=sds,
                           corr=corr, days=DAYS, paths=4000)  # fmt: skip
    t_one = math.sqrt(DAYS - 1) * sharpe
    closed = bg.pooled_t([t_one] * 3, sds, corr)
    assert closed == pytest.approx(bg.pooled_t_from_moments([sharpe * s for s in sds], sds, corr, DAYS))
    assert float(t.mean()) == pytest.approx(closed, abs=0.06)
    assert closed < t_one * math.sqrt(3 / (1 + 2 * rho))  # one member dominating: fewer effective members


@pytest.mark.parametrize(("k", "rho"), [(1, 0.0), (3, 0.0), (6, 0.3), (12, 0.8)])
def test_equal_members_reduce_to_t_one_sqrt_k_over_1_plus_k_minus_1_rho(k: int, rho: float) -> None:
    corr = bg.equicorrelation(k, rho)
    assert bg.effective_members([2.5] * k, corr) == pytest.approx(k / (1 + (k - 1) * rho))
    assert bg.pooled_t([1.7] * k, [2.5] * k, corr) == pytest.approx(1.7 * math.sqrt(k / (1 + (k - 1) * rho)))
    assert bg.member_t_needed(5.0, k, rho) * math.sqrt(k / (1 + (k - 1) * rho)) == pytest.approx(5.0)


def test_measured_and_equivalent_correlation() -> None:
    rng = np.random.default_rng(71)
    chol = np.linalg.cholesky(bg.equicorrelation(3, 0.4))
    x = (rng.standard_normal((4000, 3)) @ chol.T).T
    measured = bg.measured_correlation(x)
    assert np.allclose(measured[np.triu_indices(3, 1)], 0.4, atol=0.05)
    sds = [3.0, 1.0, 2.0]
    assert bg.equivalent_rho(sds, bg.equicorrelation(3, 0.25)) == pytest.approx(0.25)
    r = np.array([[1.0, 0.6, 0.0], [0.6, 1.0, 0.2], [0.0, 0.2, 1.0]])
    rho_eq = bg.equivalent_rho(sds, r)
    assert bg.pooled_variance(sds, bg.equicorrelation(3, rho_eq)) == pytest.approx(bg.pooled_variance(sds, r))


def test_stated_rho_must_be_at_or_above_the_measured_one() -> None:
    assert bg.stated_rho_ok(0.3, 0.3)
    assert bg.stated_rho_ok(Fraction(3, 10), 0.2999999)
    assert not bg.stated_rho_ok(0.3, 0.3000001)  # measured rounded UP to 0.300001
    assert not bg.stated_rho_ok(0.2, 0.25)
    assert bg.stated_rho_ok(0.0, -0.1)


# ------------------------------------------------------------------------------- the bar ----
def test_present_gate_for_one_member_is_the_live_gate_at_n_1049() -> None:
    live = min_edge(trades_per_year=M, trade_sd_cents=31600, years=Y, n_trials=1049).t_dsr
    assert bg.t_present(1, 1048, M, Y) == live
    assert live == pytest.approx(5.953, abs=0.001)


@pytest.mark.parametrize(
    ("j", "level", "q_plus_z"), [(1, 0.025, 2.80), (2, 0.05 / 6, 3.24), (5, 0.05 / 30, 3.78)]
)
def test_confirm_level_and_t(j: int, level: float, q_plus_z: float) -> None:
    assert bg.confirm_level(j) == pytest.approx(level, rel=1e-12)
    assert bg.confirm_level(j, 4) == pytest.approx(level / 4, rel=1e-12)
    t = bg.t_confirm(j, M, Y)
    assert norm_ppf(1 - level) + norm_ppf(0.8) == pytest.approx(q_plus_z, abs=0.005)
    assert q_plus_z - 0.005 <= t <= q_plus_z * 1.04  # the K factor is at least 1 and small at one year


def test_edge_of_t_inverts_t_of_edge() -> None:
    for d in (0.0575, 0.1, 0.407):
        t = bg.t_of_edge(d, M, Y)
        edge = bg.edge_of_t(t, M, Y)
        assert edge is not None and edge == pytest.approx(d, abs=2e-8)
    assert bg.edge_of_t(100.0, M, Y) is None


def test_registered_clause7_route_equals_direct_at_rho_0_and_is_close_otherwise() -> None:
    gate = bg.Gate(bg.GATE_PRESENT, n_live=1049)
    for k, rho in ((3, 0.0), (12, 0.0), (6, 0.3), (4, 0.8)):
        b = bg.bar(k, rho, gate, M, Y)
        c7 = bg.edge_clause7(b.t_book, k, rho, M, Y)
        assert b.edge_sigma is not None and c7 is not None
        if rho == 0.0:
            assert c7 == pytest.approx(b.edge_sigma, abs=2e-8)
        else:
            assert c7 <= b.edge_sigma <= c7 * 1.05  # gap grows with d^2 (k - 1) rho: 4.6 % at k 4, rho 0.8


def test_pooling_raises_the_per_rule_bar_with_rho_and_never_lowers_the_pooled_bar() -> None:
    gate = bg.Gate(bg.GATE_CONFIRM, j=1)
    for k in (2, 3, 6, 12):
        edges = [bg.bar(k, rho, gate, M, Y).edge_sigma for rho in (0.0, 0.3, 0.8)]
        known = [e for e in edges if e is not None]
        assert len(known) == 3 and known == sorted(known)
        assert bg.bar(k, 0.3, gate, M, Y).t_book >= norm_ppf(1 - bg.confirm_level(1)) + norm_ppf(0.8)


def test_rules_needed() -> None:
    confirm = bg.Gate(bg.GATE_CONFIRM, j=1)
    k = bg.rules_needed(0.0575, 0.0, confirm, 252.0, 1.0)
    assert k is not None
    t_one = bg.t_of_edge(0.0575, 252.0, 1.0)
    assert t_one * math.sqrt(k) >= bg.gate_t(confirm, k, 252.0, 1.0)
    assert t_one * math.sqrt(k - 1) < bg.gate_t(confirm, k - 1, 252.0, 1.0)
    assert bg.rules_needed(0.0575, 0.2, bg.Gate(bg.GATE_PRESENT, n_live=1049), 252.0, 1.0, cap=500) is None


@pytest.mark.parametrize(
    "call",
    [
        lambda: bg.member_t_needed(1.0, 0, 0.0),
        lambda: bg.member_t_needed(1.0, 2, 1.5),
        lambda: bg.pooled_variance([1.0, 1.0], [[1.0, 0.2], [0.3, 1.0]]),
        lambda: bg.pooled_variance([1.0, -1.0], bg.equicorrelation(2, 0.0)),
        lambda: bg.diluted_t(1.0, 2, 3, 0.0),
        lambda: bg.confirm_level(0),
        lambda: bg.gate_t(bg.Gate("other"), 2, M, Y),
        lambda: bg.equivalent_rho([1.0], [[1.0]]),
        lambda: bg.stated_rho_ok(0.1, float("nan")),
    ],
)
def test_input_refusals(call) -> None:  # noqa: ANN001
    with pytest.raises(bg.BookInputError):
        call()
