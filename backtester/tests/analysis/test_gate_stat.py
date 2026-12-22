"""Tests for pfb.analysis.gate_stat: fast, seeded, small R."""

from __future__ import annotations

import math
from typing import cast

import numpy as np
import pytest
from scipy import stats

from pfb.analysis import gate_stat as g

SERIES = [0.8, -0.3, 0.0, 1.2, -2.5, 0.4, 0.0, 0.9, 0.3, -0.1]


def _hand_moments(x: list[float]) -> tuple[float, float, float, int]:
    a = np.asarray(x, dtype=float)
    n = a.size
    xb = float(a.mean())
    s = float(a.std(ddof=1))
    mu3 = float(np.mean((a - xb) ** 3))
    return xb, s, mu3, n


def test_johnson_matches_hand_value() -> None:
    xb, s, mu3, n = _hand_moments(SERIES)
    t = (xb + mu3 / (6 * s * s * n) + mu3 * xb * xb / (3 * s**4)) * math.sqrt(n) / s
    assert g.johnson_p(SERIES) == pytest.approx(stats.t.sf(t, n - 1), rel=1e-10)


def test_hall_matches_hand_value() -> None:
    xb, s, mu3, n = _hand_moments(SERIES)
    big_s, gam = xb / s, mu3 / s**3
    z = math.sqrt(n) * (big_s + gam * big_s**2 / 3 + gam**2 * big_s**3 / 27 + gam / (6 * n))
    assert g.hall_p(SERIES) == pytest.approx(stats.norm.sf(z), rel=1e-10)


def test_johnson_and_hall_reduce_to_t_and_z_without_skew() -> None:
    sym = [1.0, -1.0, 2.0, -2.0, 0.5, -0.5]  # mean 0 and mu3 0: both statistics are 0, p = 0.5
    assert g.johnson_p(sym) == pytest.approx(0.5, abs=1e-9)
    assert g.hall_p(sym) == pytest.approx(0.5, abs=1e-9)


def _boot_reference(x: list[float], seed: int, b: int) -> float:
    a = np.asarray(x, dtype=float)
    n = a.size
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(1, b, n), dtype=np.int32)[0]
    xb, s = a.mean(), a.std(ddof=1)
    t_obs = math.sqrt(n) * xb / s
    hits = 0
    for row in idx:
        r = a[row]
        sd = r.std(ddof=1)
        t_star = math.inf if sd <= 1e-12 else math.sqrt(n) * (r.mean() - xb) / sd
        hits += t_star >= t_obs
    return (1 + hits) / (b + 1)


def test_boot_t_matches_loop_reference() -> None:
    assert g.boot_t_p(SERIES, seed=5, b=199) == pytest.approx(_boot_reference(SERIES, 5, 199), abs=1e-12)


def test_boot_t_is_small_for_a_clear_edge_and_counts_zero_sd_as_inf() -> None:
    edge = [1.0 + 0.1 * (i % 3) for i in range(30)]
    assert g.boot_t_p(edge, seed=1, b=199) < 0.2
    spike = [0.0] * 29 + [5.0]  # (29/30)^30 = 36 % of resamples have s* = 0 -> t* = +inf, counted
    p = g.boot_t_p(spike, seed=1, b=199)
    assert p == pytest.approx(_boot_reference(spike, 1, 199), abs=1e-12) and p > 0.3


def test_betting_hand_values_and_ruin() -> None:
    p_sup, p_term = g.betting_p([0.5, -0.2, 1.0], lam=0.5)
    k = 1.25 * 0.9 * 1.5
    assert p_sup == pytest.approx(1 / k) and p_term == pytest.approx(1 / k)
    p_sup, p_term = g.betting_p([1.0, -3.0, 5.0], lam=0.5)  # day 2: 1 - 1.5 <= 0 -> ruin, K stays 0
    assert p_sup == pytest.approx(1 / 1.5) and p_term == 1.0
    r = g.betting_rows(np.array([[1.0, -3.0, 5.0], [-0.5, -0.5, -0.5]]), 0.5)
    assert r.ruined.tolist() == [True, False] and r.p_sup[1] == 1.0


def test_betting_holds_its_level_on_a_bounded_loss_null_and_passes_an_edge() -> None:
    rng = np.random.default_rng(11)
    lives, days, level, lam = 20_000, 200, 0.05, 0.9
    null = rng.uniform(-1.0, 1.0, size=(lives, days))  # 1 + lam x >= 0.1 > 0: Ville applies
    rate = float((g.betting_rows(null, lam).p_sup <= level).mean())
    assert rate <= level + 3 * math.sqrt(level * (1 - level) / lives)
    alt = rng.uniform(-1.0, 1.0, size=(2_000, days)) + 0.15
    assert float((g.betting_rows(alt, 0.4).p_sup <= level).mean()) > 0.8


def test_t_e_sup_pinned_values() -> None:
    assert g.t_e_sup(0.025) == pytest.approx(3.236, abs=0.005)
    assert g.t_e_sup(0.05 / 6) == pytest.approx(3.655, abs=0.005)
    assert g.t_e_sup(0.0025) == pytest.approx(4.054, abs=0.005)


def test_betting_lam_variants() -> None:
    assert g.betting_lam(0.025, 100.0) == pytest.approx(g.t_e_sup(0.025) / 10.0)
    assert g.betting_lam(0.025, 100.0, loss_bound=6.0) == pytest.approx(0.5 / 6.0)
    assert g.betting_lam(0.025, 4000.0, loss_bound=6.0) == pytest.approx(g.t_e_sup(0.025) / math.sqrt(4000))


def test_johnson_and_hall_move_size_toward_nominal_under_gamma_skew() -> None:
    shape = g.make_shape("gamma", -2.0, None)
    r = g.simulate_size_cell(shape, 50, 1.0, 20_000, [3, 1], [0.025], [1.0], [])
    pt, p2, p4, p5 = (cast(list[list[float]], r[k])[0][0] for k in ("pt", "p2", "p4", "p5"))
    assert p4 < pt and p5 < pt  # against the plain t they share the series with
    assert p4 < p2 and p5 < p2  # and against P2 (the sign check)


def test_region_floor_and_crossing() -> None:
    ok, bad = (0, 10_000), (500, 10_000)  # 0 % and 5 % at nominal 0.025
    cells = [(50.0, *bad), (100.0, *ok), (100.0, *bad), (250.0, *ok), (1000.0, *ok)]
    assert g.region_floor(cells, 0.025) == 250.0
    assert g.region_floor([(50.0, *ok)], 0.025) == 50.0
    assert g.region_floor([(50.0, *ok), (99.0, *bad)], 0.025) is None
    assert g.crossing([1, 2], [0.6, 1.0]) == pytest.approx(1.5)
    assert g.crossing([1, 2], [0.9, 1.0]) == 1.0
    assert g.crossing([1, 2], [0.1, 0.2]) is None


def test_price_is_one_for_the_matching_studentized_edge() -> None:
    level = 0.025
    f = float((stats.norm.ppf(1 - level) + stats.norm.ppf(0.8)) / g.t_e_sup(level))
    assert g.price_vs_studentized(f, level, 1.0) == pytest.approx(1.0)


def test_ruin_bound_is_one_without_ruin_and_above_one_with_it() -> None:
    normal = g.make_shape("jump", 0.0, 3.0)
    assert g.ruin_bound(normal, 50, 0.01, 252, 20_000, 1).product_tight == 1.0
    jump = g.make_shape("jump", -2.0, 20.0)
    rb = g.ruin_bound(jump, 250, 0.5, 252, 200_000, 2)
    assert rb.product >= rb.product_tight > 1.0


def test_size_cell_counts_have_the_promised_shape() -> None:
    shape = g.make_shape("jump", -1.0, 10.0)
    bets = [g.BetSpec("e1", g.betting_lam(0.05, 50.0), 0.05)]
    r = g.simulate_size_cell(shape, 50, 0.42, 500, 7, [0.05, 0.025], [1.0, 2.0], bets)
    p4_rows = cast(list[list[int]], r["p4"])
    assert (
        r["days"] == 106
        and len(p4_rows) == 2
        and len(p4_rows[0]) == 2
        and len(cast(list[object], r["e1"])) == 3
    )
    b = g.simulate_boot_cell(shape, 121, 0.42, 20, 7, [0.05], [1.0], b=99)
    assert 0 <= cast(list[list[int]], b["p6"])[0][0] <= 20


@pytest.mark.parametrize(
    "call",
    [
        lambda: g.t_e_sup(0.0),
        lambda: g.t_e_sup(1.5),
        lambda: g.betting_lam(0.025, 0.0),
        lambda: g.betting_rows(np.zeros((2, 5)), -1.0),
        lambda: g.johnson_p([1.0, 2.0]),
        lambda: g.hall_p([1.0, float("nan"), 2.0]),
        lambda: g.boot_t_p(SERIES, seed=1, b=0),
        lambda: g.make_shape("jump", -1.0, None),
        lambda: g.region_floor([], 0.025),
        lambda: g.crossing([], []),
        lambda: g.johnson_rows(np.zeros(5)),
    ],
)
def test_input_checks_raise(call) -> None:
    with pytest.raises(g.GateStatInputError):
        call()


def test_degenerate_series_is_never_a_pass() -> None:
    zeros = [0.0] * 10
    assert g.johnson_p(zeros) == 1.0 and g.hall_p(zeros) == 1.0 and g.boot_t_p(zeros, 1, 9) == 1.0
