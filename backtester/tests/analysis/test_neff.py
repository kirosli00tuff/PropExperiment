"""N_eff estimators on synthetic structures with a known answer (no real data).

Known answers: independent trials (every estimator should give n), exact duplicates (1 per group), blocks of
equal correlation, one common factor, near-duplicate pairs. The max-equivalent N (quantile form N*, mean form
N**) is the reference; two tests document estimators that UNDER-count it (anti-conservative for a bar).
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from pfb.analysis.neff import (
    MIN_DRAWS,
    MIN_SHARED_DAYS,
    NeffInputError,
    eigenvalues,
    galwey,
    li_ji,
    max_equivalent_n,
    n_from_bracket,
    n_from_quantile,
    nearest_psd,
    nyholt,
    onc,
    pairwise_correlation,
    participation_ratio,
    quantile_bar,
    silhouette,
    summarize,
)
from pfb.metrics.stats import bracket, norm_ppf


def equicorr(n: int, rho: float) -> np.ndarray:
    c = np.full((n, n), rho)
    np.fill_diagonal(c, 1.0)
    return c


def blocks(n_blocks: int, size: int, rho: float) -> np.ndarray:
    return np.kron(np.eye(n_blocks), equicorr(size, rho))


# --------------------------------------------------------------------------- correlation on shared days


def test_pairwise_correlation_equals_corrcoef_on_full_rows() -> None:
    x = np.random.default_rng(1).standard_normal((6, 200))
    got = pairwise_correlation(x).corr
    assert np.allclose(got, np.corrcoef(x), atol=1e-12)


def test_pairwise_correlation_uses_only_shared_days() -> None:
    rng = np.random.default_rng(2)
    x = rng.standard_normal((2, 300))
    x[0, :50] = np.nan
    x[1, 250:] = np.nan
    want = np.corrcoef(x[0, 50:250], x[1, 50:250])[0, 1]
    res = pairwise_correlation(x)
    assert res.corr[0, 1] == pytest.approx(want, abs=1e-12)
    assert res.shared[0, 1] == 200


def test_pair_below_min_shared_days_counts_as_independent() -> None:
    rng = np.random.default_rng(3)
    base = rng.standard_normal(400)
    x = np.vstack([base, base + 0.01 * rng.standard_normal(400)])
    x[0, MIN_SHARED_DAYS - 1 :] = np.nan  # 59 shared days
    res = pairwise_correlation(x)
    assert res.corr[0, 1] == 0.0
    assert res.pairs_zeroed == 1


def test_zero_variance_on_overlap_counts_as_independent() -> None:
    x = np.vstack([np.zeros(100), np.random.default_rng(4).standard_normal(100)])
    assert pairwise_correlation(x).corr[0, 1] == 0.0


def test_bad_inputs_raise() -> None:
    with pytest.raises(NeffInputError):
        pairwise_correlation(np.array([1.0, 2.0]))
    with pytest.raises(NeffInputError):
        pairwise_correlation(np.array([[1.0, np.inf]]))
    with pytest.raises(NeffInputError):
        pairwise_correlation(np.ones((2, 100)), min_shared=1)
    with pytest.raises(NeffInputError):
        eigenvalues(np.array([[1.0, 0.5], [0.4, 1.0]]))
    with pytest.raises(NeffInputError):
        max_equivalent_n(np.eye(3), n_draws=MIN_DRAWS - 1)
    with pytest.raises(NeffInputError):
        onc(np.eye(4), n_init=0)


# --------------------------------------------------------------------------- PSD repair


def test_nearest_psd_repairs_an_indefinite_matrix() -> None:
    c = np.array([[1.0, 0.9, -0.9], [0.9, 1.0, 0.9], [-0.9, 0.9, 1.0]])
    assert np.linalg.eigvalsh(c).min() < -0.5
    fixed = nearest_psd(c)
    assert np.linalg.eigvalsh(fixed).min() > -1e-10
    assert np.allclose(np.diag(fixed), 1.0)
    assert np.allclose(fixed, fixed.T)


def test_nearest_psd_leaves_a_valid_matrix_unchanged() -> None:
    c = blocks(3, 4, 0.6)
    assert np.allclose(nearest_psd(c), c, atol=1e-9)


# --------------------------------------------------------------------------- eigenvalue counts


def test_eigenvalue_counts_give_n_for_independent_trials() -> None:
    lam = eigenvalues(np.eye(40))
    for f in (nyholt, li_ji, galwey, participation_ratio):
        assert f(lam) == pytest.approx(40.0)


def test_eigenvalue_counts_match_closed_forms_for_equal_correlation() -> None:
    n, rho = 50, 0.5
    lam = eigenvalues(equicorr(n, rho))
    top, rest = 1 + (n - 1) * rho, 1 - rho
    var = ((top - 1) ** 2 + (n - 1) * (rest - 1) ** 2) / (n - 1)
    assert nyholt(lam) == pytest.approx(1 + (n - 1) * (1 - var / n))
    assert li_ji(lam) == pytest.approx(1 + (top - math.floor(top)) + (n - 1) * rest)
    assert galwey(lam) == pytest.approx((math.sqrt(top) + (n - 1) * math.sqrt(rest)) ** 2 / n)
    assert participation_ratio(lam) == pytest.approx(n**2 / (top**2 + (n - 1) * rest**2))


def test_eigenvalue_counts_give_one_for_exact_duplicates() -> None:
    lam = eigenvalues(np.ones((10, 10)))
    assert li_ji(lam) == pytest.approx(1.0)
    assert galwey(lam) == pytest.approx(1.0)
    assert participation_ratio(lam) == pytest.approx(1.0)
    assert nyholt(lam) == pytest.approx(1.0)


# --------------------------------------------------------------------------- max-equivalent N


@pytest.mark.parametrize("n", [1, 2, 10, 300, 1049])
def test_quantile_and_bracket_inversions_round_trip(n: int) -> None:
    assert n_from_quantile(quantile_bar(n)) == pytest.approx(n, rel=1e-9)
    assert n_from_bracket(bracket(n)) == pytest.approx(n, abs=1e-9)


def test_quantile_bar_matches_the_design_figure_and_norm_ppf() -> None:
    assert quantile_bar(1049) == pytest.approx(3.896, abs=1e-3)  # about 3.90
    assert quantile_bar(1) == pytest.approx(norm_ppf(0.95), abs=1e-6)


def test_max_equivalent_n_of_independent_trials_is_n() -> None:
    me = max_equivalent_n(np.eye(50), seed=11)
    assert me.n_quantile == pytest.approx(50, rel=0.12)
    # the mean form inherits bracket's approximation of E[max]: within 15 % at n = 50
    assert me.n_mean == pytest.approx(50, rel=0.15)


def test_max_equivalent_n_of_exact_duplicates_is_one_per_group() -> None:
    one = max_equivalent_n(np.ones((20, 20)), seed=12)
    assert one.n_quantile == pytest.approx(1.0, abs=0.1)
    assert one.n_mean == pytest.approx(1.0, abs=0.1)
    ten = max_equivalent_n(blocks(10, 5, 1.0), seed=13)
    assert ten.n_quantile == pytest.approx(10, rel=0.12)


def test_max_equivalent_n_is_deterministic_by_seed() -> None:
    a = max_equivalent_n(equicorr(30, 0.3), seed=5)
    b = max_equivalent_n(equicorr(30, 0.3), seed=5)
    assert a == b


def test_zeroed_pairs_can_only_raise_the_max_equivalent_n() -> None:
    c = equicorr(30, 0.6)
    zeroed = c.copy()
    zeroed[:15, 15:] = 0.0
    zeroed[15:, :15] = 0.0
    full = max_equivalent_n(c, seed=6).n_quantile
    part = max_equivalent_n(zeroed, seed=6).n_quantile
    assert part > full


# --------------------------------------------------------------------------- ONC


def test_onc_finds_clear_blocks() -> None:
    assert onc(blocks(5, 10, 0.9), seed=1).n_clusters == 5


def test_silhouette_of_a_perfect_partition_is_one_off_singletons() -> None:
    d = np.array([[0, 0, 1, 1], [0, 0, 1, 1], [1, 1, 0, 0], [1, 1, 0, 0]], dtype=float)
    assert np.allclose(silhouette(d, np.array([0, 0, 1, 1])), 1.0)
    assert silhouette(d, np.array([0, 1, 1, 1]))[0] == 0.0


def test_documented_undercount_onc_on_independent_trials() -> None:
    """ANTI-CONSERVATIVE: on 50 independent trials ONC returns a handful of clusters (k-means must group
    them), while the max-equivalent N is about 50. A bar at ONC's N_eff would be far too low."""
    rng = np.random.default_rng(21)
    c = pairwise_correlation(rng.standard_normal((50, 500))).corr
    k = onc(c, seed=21).n_clusters
    ref = max_equivalent_n(c, seed=21).n_quantile
    assert ref > 40
    assert k < 0.5 * ref


def test_documented_undercount_participation_ratio_on_one_factor() -> None:
    """ANTI-CONSERVATIVE: one common factor at rho 0.5 over 50 trials. The participation ratio (about 3.8)
    is below both forms of the max-equivalent N (about 26 quantile, about 10 mean)."""
    c = equicorr(50, 0.5)
    pr = participation_ratio(eigenvalues(c))
    me = max_equivalent_n(c, seed=22)
    assert pr == pytest.approx(3.77, abs=0.01)
    assert pr < 0.5 * me.n_mean
    assert me.n_mean < me.n_quantile


def test_distance_of_each_estimator_from_the_max_equivalent_n() -> None:
    """Pins how far each estimator sits from N* (quantile form) on four structures, as ratios estimator / N*.
    Above 1 is conservative for a bar, below 1 anti-conservative."""
    rng = np.random.default_rng(31)
    pairs = np.repeat(rng.standard_normal((20, 1000)), 2, axis=0) + 0.1 * rng.standard_normal((40, 1000))
    cases = {
        "independent": np.eye(40),
        "blocks_5x10_rho0.9": blocks(5, 10, 0.9),
        "one_factor_rho0.5": equicorr(50, 0.5),
        "near_duplicate_pairs": pairwise_correlation(pairs).corr,
    }
    ratios = {}
    for name, c in cases.items():
        s = summarize(c, seed=32)
        ratios[name] = {
            k: v / s.max_quantile for k, v in s.as_dict().items() if k not in ("n", "max_quantile")
        }
    assert ratios["independent"]["nyholt"] == pytest.approx(1.0, abs=0.12)
    assert ratios["blocks_5x10_rho0.9"]["nyholt"] > 1.5  # Nyholt over-counts strong blocks
    assert ratios["blocks_5x10_rho0.9"]["onc"] < 0.5  # ONC counts blocks, the max needs more
    assert ratios["one_factor_rho0.5"]["participation"] < 0.2
    assert 0.8 < ratios["near_duplicate_pairs"]["li_ji"] < 1.3


def test_summary_range_contains_every_estimate() -> None:
    s = summarize(blocks(4, 6, 0.7), seed=3)
    low, high = s.low_high()
    vals = [v for k, v in s.as_dict().items() if k != "n"]
    assert low == min(vals) and high == max(vals)
