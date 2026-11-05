"""Tests for vecm36 (Stage E.36 P6.5 VECM report), written before the code (red, then green).

Every test works on synthetic bars or on M2's published numbers. No real market data is read.
Run: uv run python -m pytest reports/stage_e36_briefs/work/d/vecm/test_vecm36.py -q -p no:cacheprovider
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import optimize

sys.path.insert(0, str(Path(__file__).resolve().parent))

import vecm36 as v  # noqa: E402

# ---------------------------------------------------------------- truth used by the simulations
# M2's hypothetical loadings, on physical beta (-1, 0.11, 0.22); normalised on ZL for the fits.
ALPHA_PHYS = np.array([0.02, -0.05, -0.06])
BETA_PHYS0 = np.array([-1.0, 0.11, 0.22])
ALPHA_NORM = ALPHA_PHYS * 0.11
BETA_NORM = BETA_PHYS0 / 0.11
Z_MEAN_PHYS = 196.0  # c/bu, M2's illustrative crush level
LEVEL0 = np.array([1300.0, 6000.0, 3800.0])  # z_phys = 196 at this level
SD_U = np.array([1.0, 5.0, 3.0])
CORR_U = 0.5
GAMMAS = np.array(
    [
        [[0.05, 0.00, 0.00], [0.02, 0.08, 0.01], [0.00, 0.01, 0.06]],
        [[0.02, 0.00, 0.00], [0.00, 0.03, 0.00], [0.00, 0.00, 0.02]],
        [[0.01, 0.00, 0.00], [0.00, 0.02, 0.00], [0.00, 0.00, 0.01]],
        [[0.00, 0.00, 0.00], [0.00, 0.01, 0.00], [0.00, 0.00, 0.00]],
        [[0.00, 0.00, 0.00], [0.00, 0.01, 0.00], [0.00, 0.00, 0.00]],
    ]
)
N_DATES = 20
GAP_MIN = 60  # unobserved minutes between two sessions in the simulation
BURN = 300
BASE_NS = 1_700_000_000 * 10**9 - (1_700_000_000 * 10**9) % (60 * 10**9)
DAY_NS = 86_400 * 10**9
MIN_NS = 60 * 10**9


def _chol_u() -> np.ndarray:
    corr = np.full((3, 3), CORR_U) + (1 - CORR_U) * np.eye(3)
    return np.linalg.cholesky(np.outer(SD_U, SD_U) * corr)


def _open_ns(k: int) -> int:
    return BASE_NS + k * DAY_NS


def _levels_batch(seeds: list[int], alpha_phys: np.ndarray = ALPHA_PHYS) -> np.ndarray:
    n_steps = BURN + N_DATES * v.N_STAMPS + (N_DATES - 1) * GAP_MIN
    const = -alpha_phys * Z_MEAN_PHYS
    return v.simulate_batch(
        seeds, n_steps, alpha_phys, BETA_PHYS0, GAMMAS, const, _chol_u(), LEVEL0
    )[:, BURN:, :]


def _session_slices() -> list[slice]:
    out = []
    for k in range(N_DATES):
        a = k * (v.N_STAMPS + GAP_MIN)
        out.append(slice(a, a + v.N_STAMPS))
    return out


def _bars_of(levels: np.ndarray, open_ns: int, ids: tuple[int, int, int]) -> dict[str, np.ndarray]:
    """[quote removed: 16 words]"""
    n = len(levels)
    out = {}
    for j, root in enumerate(v.ROOTS):
        arr = np.empty(n, dtype=v.BAR_FIELDS)
        close = np.rint(levels[:, j] * v.UNIT_1E9[root]).astype(np.int64)
        arr["ts_event"] = open_ns + np.arange(n, dtype=np.int64) * MIN_NS
        arr["instrument_id"] = ids[j]
        arr["open"] = arr["high"] = arr["low"] = arr["close"] = close
        arr["volume"] = 1
        out[root] = arr
    return out


def _drop_minutes(bars: dict[str, np.ndarray], root: str, idx: np.ndarray) -> dict[str, np.ndarray]:
    keep = np.ones(len(bars[root]), dtype=bool)
    keep[idx] = False
    return {**bars, root: bars[root][keep]}


def _grids_from_levels(
    levels: np.ndarray,
    seed: int,
    jump_ticks: float = 0.0,
    roll: bool = True,
    missing_p: float = 0.005,
) -> tuple[list[v.SessionGrid], list[int]]:
    """20 sessions with missing bars, release marks, a mid-session gap and (optionally) a roll."""
    rng = np.random.default_rng(10_000_000 + seed)
    roll_at = 11  # the 12th date starts segment 2
    grids, segs = [], []
    for k, sl in enumerate(_session_slices()):
        lev = levels[sl].copy()
        after = roll and k >= roll_at
        ids = (101, 202 if after else 201, 301)
        if after:
            lev[:, 1] += jump_ticks
        bars = _bars_of(lev, _open_ns(k), ids)
        for root in v.ROOTS:
            idx = np.flatnonzero(rng.random(v.N_STAMPS) < missing_p)
            bars = _drop_minutes(bars, root, idx)
        if k == 6:  # a session gap: 15 minutes with no bar of any root
            for root in v.ROOTS:
                mask = np.isin(
                    (bars[root]["ts_event"] - _open_ns(k)) // MIN_NS, np.arange(100, 115)
                )
                bars = {**bars, root: bars[root][~mask]}
        rel = [_open_ns(k) + 150 * MIN_NS] if k in (3, 9, 14, 18) else []
        grids.append(v.make_grid(f"d{k:02d}", bars, _open_ns(k), rel))
        segs.append(1 if after else 0)
    return grids, segs


def _fit_levels(levels: np.ndarray, seed: int, **kw) -> v.VecmFit:
    grids, segs = _grids_from_levels(levels, seed, **kw)
    blocks = [v.rows_from_grid(g) for g in grids]
    return v.fit_vecm(v.design_from_blocks(blocks, segs))


def _small_fit(seed: int = 7, rows_per: int = 60) -> tuple[v.Design, v.VecmFit]:
    """A small case: few rows, so that a direct numerical optimisation is cheap and sharp."""
    levels = _levels_batch([seed])[0]
    grids, segs = [], []
    for k, sl in enumerate(_session_slices()[:6]):
        lev = levels[sl][: rows_per + 7]
        ids = (101, 201, 301)
        grids.append(v.make_grid(f"s{k}", _bars_of(lev, _open_ns(k), ids), _open_ns(k), []))
        segs.append(0)
    blocks = [v.rows_from_grid(g) for g in grids]
    d = v.design_from_blocks(blocks, segs)
    return d, v.fit_vecm(d)


def _z(est: np.ndarray, truth: float) -> float:
    return (float(np.mean(est)) - truth) / (float(np.std(est, ddof=1)) / math.sqrt(len(est)))


# ---------------------------------------------------------------- M2's worked example
def test_worked_example_matches_m2_lines_966_970() -> None:
    a = v.adjustment(ALPHA_PHYS, BETA_PHYS0, np.zeros((3, 3)), 5000)
    assert a["beta_alpha"] == pytest.approx(-0.0387, abs=1e-12)
    assert a["phi"] == pytest.approx(0.9613, abs=1e-12)
    assert a["hl"] == pytest.approx(17.56, abs=0.005)
    assert a["s"] == pytest.approx([0.517, 0.142, 0.341], abs=0.0005)
    zl_move = ALPHA_PHYS[1] / (-a["beta_alpha"])
    assert zl_move == pytest.approx(-1.292, abs=0.0005)
    # Gamma = 0: alpha~ = alpha and s~ = s
    assert a["st"] == pytest.approx(list(a["s"]), abs=1e-12)


def test_worked_example_iterated_error_correction_reaches_m2_moves() -> None:
    p = np.array([0.0, 0.0, 0.0])
    p0 = np.array([-1.0, 0.0, 0.0])  # z0 = beta'p0 = +1 c
    p = p0.copy()
    for _ in range(5000):
        p = p + ALPHA_PHYS * float(BETA_PHYS0 @ p)
    move = p - p0
    assert move == pytest.approx([0.517, -1.292, -1.550], abs=0.0005)
    assert float(BETA_PHYS0 @ p) == pytest.approx(0.0, abs=1e-10)


# ---------------------------------------------------------------- shares and invariance
def test_shares_and_phi_are_invariant_to_the_normalisation_of_beta() -> None:
    sg = GAMMAS.sum(axis=0)
    base = v.adjustment(ALPHA_PHYS, BETA_PHYS0, sg, 5000)
    for c in (1 / 0.11, -3.7, 12.5):
        alt = v.adjustment(ALPHA_PHYS / c, BETA_PHYS0 * c, sg, 5000)
        assert alt["phi"] == pytest.approx(base["phi"], abs=1e-12)
        assert alt["s"] == pytest.approx(list(base["s"]), abs=1e-12)
        assert alt["st"] == pytest.approx(list(base["st"]), abs=1e-12)


def test_shares_sum_to_one_with_and_without_gamma() -> None:
    rng = np.random.default_rng(3)
    for _ in range(50):
        al, be = rng.normal(size=3), rng.normal(size=3)
        sg = rng.normal(scale=0.1, size=(3, 3))
        a = v.adjustment(al, be, sg, 5000)
        assert float(np.sum(a["s"])) == pytest.approx(1.0, abs=1e-10)
        assert float(np.sum(a["st"])) == pytest.approx(1.0, abs=1e-10)


def test_alpha_tilde_matches_the_simulated_long_run_impulse_response() -> None:
    """Start at z0 with no past differences and iterate dP = alpha z + sum Gamma dP(-j): the eventual
    move is -alpha~ z0 / (beta'alpha~), so s~_i = -beta_i move_i / z0."""
    z0 = 2.5
    p0 = np.array([-z0, 0.0, 0.0])
    lags = np.zeros((5, 3))
    p = p0.copy()
    for _ in range(20000):
        dp = ALPHA_PHYS * float(BETA_PHYS0 @ p) + sum(
            GAMMAS[j] @ lags[j] for j in range(5)
        )
        lags = np.vstack([dp, lags[:-1]])
        p = p + dp
    move = p - p0
    a = v.adjustment(ALPHA_PHYS, BETA_PHYS0, GAMMAS.sum(axis=0), 5000)
    predicted = -np.asarray(a["alpha_t"]) * z0 / a["beta_alpha_t"]
    assert move == pytest.approx(list(predicted), abs=1e-9)
    assert list(-BETA_PHYS0 * move / z0) == pytest.approx(list(a["st"]), abs=1e-9)
    # and the plain share differs here, so the test can tell the two apart
    assert abs(a["st"][1] - a["s"][1]) > 0.005


def test_half_life_is_undefined_outside_the_unit_interval_and_phi_c_follows_m2() -> None:
    assert v.half_life(0.95) == pytest.approx(13.51, abs=0.005)
    assert v.half_life(0.90) == pytest.approx(6.58, abs=0.005)
    assert v.half_life(0.99) == pytest.approx(68.97, abs=0.005)
    for phi in (1.0, 1.2, 0.0, -0.3, float("nan")):
        assert math.isnan(v.half_life(phi))
    a = v.adjustment(ALPHA_PHYS, BETA_PHYS0, np.zeros((3, 3)), 290)
    assert a["phi_c"] == pytest.approx((290 * 0.9613 + 1) / 287, abs=1e-12)
    assert a["hl_c"] == pytest.approx(v.half_life(a["phi_c"]), abs=1e-12)


# ---------------------------------------------------------------- units
def test_units_reproduce_m2s_crush_example() -> None:
    bars = {
        "ZS": 1_300_000_000_000,  # 1,300.00 c/bu
        "ZL": 60_000_000_000,  # 60.00 c/lb
        "ZM": 380_000_000_000,  # 380.0 USD/short ton
    }
    lev = {r: bars[r] / v.UNIT_1E9[r] for r in v.ROOTS}
    assert lev == {"ZS": 1300.0, "ZL": 6000.0, "ZM": 3800.0}
    assert v.physical_z(lev["ZS"], lev["ZL"], lev["ZM"]) == pytest.approx(196.0, abs=1e-9)
    assert list(v.BETA_PHYS) == pytest.approx([-1 / 0.11, 1.0, 2.0], abs=1e-12)


def test_off_tick_close_prices_are_counted() -> None:
    lev = np.tile(LEVEL0, (10, 1))
    bars = _bars_of(lev, _open_ns(0), (1, 2, 3))
    bars["ZS"]["close"][3] += 100_000_000  # 0.10 c/bu is not a multiple of 0.25
    bars["ZL"]["close"][4] += 5_000_000  # half a ZL tick
    g = v.make_grid("x", bars, _open_ns(0), [])
    assert g.counts["off_tick_ZS"] == 1
    assert g.counts["off_tick_ZL"] == 1
    assert g.counts["off_tick_ZM"] == 0


# ---------------------------------------------------------------- the row rule (R-V1, R-V2)
def _flat_grid(
    n: int = v.N_STAMPS, rel: list[int] | None = None, ids: tuple[int, int, int] = (1, 2, 3)
) -> v.SessionGrid:
    rng = np.random.default_rng(1)
    lev = LEVEL0 + np.cumsum(rng.normal(size=(n, 3)), axis=0)
    return v.make_grid("x", _bars_of(lev, _open_ns(0), ids), _open_ns(0), rel or [])


def _minute(block: v.RowBlock) -> np.ndarray:
    return ((block.stamps - _open_ns(0)) // MIN_NS).astype(int)


def test_full_session_gives_284_rows_of_seven_consecutive_stamps() -> None:
    g = _flat_grid()
    b = v.rows_from_grid(g)
    assert len(b.stamps) == 284
    assert list(_minute(b)) == list(range(6, 290))
    assert b.counts["candidates"] == 290
    assert b.counts["kept"] == 284
    assert b.counts["no_stack"] == 6
    # the row values are the plain differences of the level grid
    i = 40
    k = int(np.flatnonzero(_minute(b) == i)[0])
    assert list(b.dP[k]) == pytest.approx(list(g.levels[i] - g.levels[i - 1]))
    assert list(b.P1[k]) == pytest.approx(list(g.levels[i - 1]))
    for j in range(1, 6):
        want = g.levels[i - j] - g.levels[i - j - 1]
        assert list(b.lags[k, 3 * (j - 1) : 3 * j]) == pytest.approx(list(want))


def test_stamps_outside_the_day_session_are_ignored() -> None:
    n = v.N_STAMPS + 40
    lev = LEVEL0 + np.cumsum(np.random.default_rng(2).normal(size=(n, 3)), axis=0)
    bars = _bars_of(lev, _open_ns(0) - 20 * MIN_NS, (1, 2, 3))
    g = v.make_grid("x", bars, _open_ns(0), [])
    assert g.levels.shape == (290, 3)
    assert bool(np.isfinite(g.levels).all())
    assert g.stamps[0] == _open_ns(0)
    assert g.stamps[-1] == _open_ns(0) + 289 * MIN_NS


def test_no_bar_is_filled_a_hole_removes_exactly_the_rows_whose_stack_holds_it() -> None:
    lev = LEVEL0 + np.cumsum(np.random.default_rng(3).normal(size=(v.N_STAMPS, 3)), axis=0)
    bars = _bars_of(lev, _open_ns(0), (1, 2, 3))
    bars = _drop_minutes(bars, "ZM", np.array([100]))
    g = v.make_grid("x", bars, _open_ns(0), [])
    assert math.isnan(g.levels[100, 2])
    assert bool(np.isfinite(g.levels[100, :2]).all())
    b = v.rows_from_grid(g)
    got = set(_minute(b))
    assert got == set(range(6, 290)) - set(range(100, 107))
    assert b.counts["missing"] == 7
    assert bool(np.isfinite(b.dP).all() and np.isfinite(b.P1).all() and np.isfinite(b.lags).all())


def test_a_marked_stamp_removes_every_row_whose_stack_holds_it_with_closed_ends() -> None:
    r_i = 150  # R at the open + 150 min: marks 148..180, rows 148..186 go
    g = _flat_grid(rel=[_open_ns(0) + r_i * MIN_NS])
    assert list(np.flatnonzero(g.marked)) == list(range(148, 181))
    b = v.rows_from_grid(g)
    got = set(_minute(b))
    assert got == set(range(6, 290)) - set(range(148, 187))
    assert b.counts["marked"] == 39
    assert 147 in got and 187 in got  # just outside on both sides


def test_a_stack_may_not_mix_instrument_ids() -> None:
    lev = LEVEL0 + np.cumsum(np.random.default_rng(4).normal(size=(v.N_STAMPS, 3)), axis=0)
    bars = _bars_of(lev, _open_ns(0), (1, 2, 3))
    bars["ZL"]["instrument_id"][200:] = 9  # the ZL id changes at minute 200
    g = v.make_grid("x", bars, _open_ns(0), [])
    b = v.rows_from_grid(g)
    assert set(_minute(b)) == set(range(6, 290)) - set(range(200, 206))
    assert b.counts["id_change"] == 6
    ids = b.ids[_minute(b) == 206][0]
    assert list(ids) == [1, 9, 3]
    assert list(b.ids[_minute(b) == 199][0]) == [1, 2, 3]


def test_no_row_bridges_two_sessions() -> None:
    lev = LEVEL0 + np.cumsum(np.random.default_rng(5).normal(size=(2 * v.N_STAMPS, 3)), axis=0)
    g0 = v.make_grid("a", _bars_of(lev[:290], _open_ns(0), (1, 2, 3)), _open_ns(0), [])
    g1 = v.make_grid("b", _bars_of(lev[290:], _open_ns(1), (1, 2, 3)), _open_ns(1), [])
    b0, b1 = v.rows_from_grid(g0), v.rows_from_grid(g1)
    assert b1.stamps[0] == _open_ns(1) + 6 * MIN_NS  # first row of b uses only b's bars
    assert b0.stamps[-1] == _open_ns(0) + 289 * MIN_NS
    d = v.design_from_blocks([b0, b1], [0, 0])
    assert d.dP.shape[0] == 568
    assert list(d.P1[284]) == pytest.approx(list(g1.levels[5]))


def test_lag_four_uses_a_stack_of_six_stamps() -> None:
    g = _flat_grid()
    b = v.rows_from_grid(g, lag=4)
    assert list(_minute(b)) == list(range(5, 290))
    assert b.lags.shape[1] == 12
    assert b.counts["no_stack"] == 5


def test_two_bars_on_one_stamp_are_counted_and_the_stamp_is_unusable() -> None:
    lev = LEVEL0 + np.cumsum(np.random.default_rng(6).normal(size=(v.N_STAMPS, 3)), axis=0)
    bars = _bars_of(lev, _open_ns(0), (1, 2, 3))
    extra = bars["ZS"][50:51].copy()
    extra["instrument_id"] = 8
    bars = {**bars, "ZS": np.concatenate([bars["ZS"], extra])}
    g = v.make_grid("x", bars, _open_ns(0), [])
    assert g.counts["dup_stamps"] == 1
    assert math.isnan(g.levels[50, 0])


def test_a_bar_off_the_minute_grid_refuses_to_run() -> None:
    lev = np.tile(LEVEL0, (10, 1))
    bars = _bars_of(lev, _open_ns(0), (1, 2, 3))
    bars["ZS"]["ts_event"][3] += 1
    with pytest.raises(ValueError, match="minute"):
        v.make_grid("x", bars, _open_ns(0), [])


# ---------------------------------------------------------------- constants and groups (R-V4)
def test_constant_groups_per_segment_per_session_and_inside_a_date_with_two_ids() -> None:
    g0 = _flat_grid()
    lev = LEVEL0 + np.cumsum(np.random.default_rng(8).normal(size=(v.N_STAMPS, 3)), axis=0)
    bars = _bars_of(lev, _open_ns(1), (1, 2, 3))
    bars["ZM"]["instrument_id"][100:] = 33
    g1 = v.make_grid("y", bars, _open_ns(1), [])
    g2 = v.make_grid("z", _bars_of(lev, _open_ns(2), (1, 2, 33)), _open_ns(2), [])
    blocks = [v.rows_from_grid(g) for g in (g0, g1, g2)]
    d_seg = v.design_from_blocks(blocks, [0, 1, 2])
    # dates 0, 1 (before the change), 1 (after it), 2: a two-id date breaks where the id changes
    assert d_seg.n_groups == 4
    d_merge = v.design_from_blocks(blocks, [0, 0, 0])
    # same segment number but different ids: the id still splits the constant
    assert d_merge.n_groups == 2
    d_sess = v.design_from_blocks([blocks[0], blocks[2]], [0, 0], mode="session")
    assert d_sess.n_groups == 2


def test_gamma_and_constants_are_the_ols_given_beta() -> None:
    d, f = _small_fit()
    z = d.P1 @ f.beta
    dummies = np.eye(d.n_groups)[d.groups]
    x = np.column_stack([z, d.lags, dummies])
    coef, *_ = np.linalg.lstsq(x, d.dP, rcond=None)
    assert list(coef[0]) == pytest.approx(list(f.alpha), rel=1e-7)
    assert coef[1:16].T == pytest.approx(f.gammas.transpose(1, 0, 2).reshape(3, 15), rel=1e-6, abs=1e-8)
    assert coef[16:] == pytest.approx(f.const, rel=1e-6, abs=1e-8)


def test_cr1_standard_error_equals_the_full_sandwich() -> None:
    d, f = _small_fit()
    z = d.P1 @ f.beta
    dummies = np.eye(d.n_groups)[d.groups]
    x = np.column_stack([z, d.lags, dummies])
    y = d.dP[:, 1]
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    e = y - x @ coef
    xtxi = np.linalg.inv(x.T @ x)
    meat = np.zeros((x.shape[1], x.shape[1]))
    for g in np.unique(d.clusters):
        s = x[d.clusters == g].T @ e[d.clusters == g]
        meat += np.outer(s, s)
    n, k, g = x.shape[0], x.shape[1], len(np.unique(d.clusters))
    c = g / (g - 1) * (n - 1) / (n - k)
    se = math.sqrt(c * (xtxi @ meat @ xtxi)[0, 0])
    assert f.se_alpha_l == pytest.approx(se, rel=1e-6)
    assert f.t_alpha_l == pytest.approx(coef[0] / se, rel=1e-6)


# ---------------------------------------------------------------- Johansen cross-checks
def test_root_solves_the_determinant_equation() -> None:
    d, f = _small_fit()
    s00, s01, s11 = v.moment_matrices(d)
    m = f.lam1 * s11 - s01.T @ np.linalg.solve(s00, s01)
    assert abs(np.linalg.det(m)) / abs(np.linalg.det(f.lam1 * s11)) < 1e-9
    assert 0.0 < f.lam1 < 1.0


def test_lambda_and_beta_match_a_direct_minimisation_of_the_concentrated_likelihood() -> None:
    d, f = _small_fit()
    s00, s01, s11 = v.moment_matrices(d)

    def objective(b2: np.ndarray) -> float:
        b = np.array([b2[0], 1.0, b2[1]])
        c = s01 @ b
        return float(np.linalg.slogdet(s00 - np.outer(c, c) / (b @ s11 @ b))[1])

    start = np.array([f.beta[0] * 1.2 + 0.3, f.beta[2] * 0.8 - 0.2])
    res = optimize.minimize(objective, start, method="Nelder-Mead",
                            options={"xatol": 1e-9, "fatol": 1e-13, "maxiter": 20000})
    assert res.success
    assert res.x[0] == pytest.approx(f.beta[0], rel=1e-5, abs=1e-5)
    assert res.x[1] == pytest.approx(f.beta[2], rel=1e-5, abs=1e-5)
    ld00 = float(np.linalg.slogdet(s00)[1])
    assert res.fun == pytest.approx(ld00 + math.log(1 - f.lam1), abs=1e-9)
    assert objective(np.array([f.beta[0], f.beta[2]])) == pytest.approx(res.fun, abs=1e-9)


def _direct_logdet(r0: np.ndarray, r1: np.ndarray, restricted: bool):  # returns the objective
    t = len(r0)

    def objective(par: np.ndarray) -> float:
        if restricted:
            al = np.array([par[0], 0.0, par[1]])
            b = np.array([par[2], 1.0, par[3]])
        else:
            al = par[:3]
            b = np.array([par[3], 1.0, par[4]])
        u = r0 - np.outer(r1 @ b, al)
        return float(np.linalg.slogdet(u.T @ u / t)[1])

    return objective


def test_lr_matches_a_direct_restricted_likelihood_and_is_not_negative() -> None:
    d, f = _small_fit()
    r0, r1 = v.residual_matrices(d)
    t = len(r0)
    obj_r = _direct_logdet(r0, r1, True)
    obj_u = _direct_logdet(r0, r1, False)
    opts = {"xatol": 1e-9, "fatol": 1e-13, "maxiter": 100000, "maxfev": 100000}
    # unrestricted, from the Johansen point
    best_u = optimize.minimize(
        obj_u, np.array([*f.alpha, f.beta[0], f.beta[2]]), method="Nelder-Mead", options=opts
    ).fun
    # restricted, by alternating restarts from the Johansen point
    x0 = np.array([f.alpha[0], f.alpha[2], f.beta[0], f.beta[2]])
    best_r = np.inf
    for _ in range(8):
        res = optimize.minimize(obj_r, x0, method="Nelder-Mead", options=opts)
        x0, best_r = res.x, min(best_r, res.fun)
    lr_direct = t * (best_r - best_u)
    assert lr_direct == pytest.approx(f.lr, abs=max(1e-3, 1e-3 * f.lr))
    assert f.lr >= 0.0
    assert f.lam_star <= f.lam1 + 1e-12


def test_lr_is_not_negative_over_many_cases() -> None:
    for seed in range(40):
        _, f = _small_fit(seed=1000 + seed)
        assert f.lr >= -1e-9
        assert f.lr_p == pytest.approx(math.erfc(math.sqrt(max(f.lr, 0.0) / 2)), abs=1e-12)


def test_fixed_beta_uses_the_given_vector_and_the_lr_given_beta_matches_two_ols_likelihoods() -> None:
    d, f = _small_fit()
    fx = v.fit_vecm(d, beta_fixed=v.BETA_PHYS)
    assert list(fx.beta) == pytest.approx(list(v.BETA_PHYS))
    r0, r1 = v.residual_matrices(d)
    t = len(r0)
    z = r1 @ v.BETA_PHYS
    al = (r0.T @ z) / (z @ z)
    assert list(fx.alpha) == pytest.approx(list(al), rel=1e-9)
    u = r0 - np.outer(z, al)
    ld_u = float(np.linalg.slogdet(u.T @ u / t)[1])
    # restricted: ZL row is pure noise; S and M regress on z and on the ZL residual
    x = np.column_stack([z, r0[:, 1]])
    coef, *_ = np.linalg.lstsq(x, r0[:, [0, 2]], rcond=None)
    e = r0[:, [0, 2]] - x @ coef
    ld_r = float(np.linalg.slogdet(e.T @ e / t)[1]) + math.log(r0[:, 1] @ r0[:, 1] / t)
    assert fx.lr == pytest.approx(t * (ld_r - ld_u), abs=1e-8)


# ---------------------------------------------------------------- synthetic recovery
@pytest.fixture(scope="module")
def recovery() -> dict[str, np.ndarray]:
    seeds = list(range(240))
    levels = _levels_batch(seeds)
    out: dict[str, list] = {k: [] for k in
                            ("beta_S", "beta_M", "alpha_S", "alpha_L", "alpha_M", "phi", "phi_c",
                             "st_L", "s_L", "T", "c_S", "c_L", "c_M")}
    gam = []
    for i, seed in enumerate(seeds):
        grids, segs = _grids_from_levels(levels[i], seed, roll=False)
        f = v.fit_vecm(v.design_from_blocks([v.rows_from_grid(g) for g in grids], segs))
        for name, val in (("beta_S", f.beta[0]), ("beta_M", f.beta[2]), ("alpha_S", f.alpha[0]),
                          ("alpha_L", f.alpha[1]), ("alpha_M", f.alpha[2]), ("phi", f.adj["phi"]),
                          ("phi_c", f.adj["phi_c"]), ("st_L", f.adj["st"][1]),
                          ("s_L", f.adj["s"][1]), ("T", f.T), ("c_S", f.const[0, 0]),
                          ("c_L", f.const[0, 1]), ("c_M", f.const[0, 2])):
            out[name].append(val)
        gam.append(f.gammas)
    res = {k: np.array(x, dtype=float) for k, x in out.items()}
    res["gammas"] = np.array(gam)
    return res


def _truth_adj() -> dict:
    return v.adjustment(ALPHA_PHYS, BETA_PHYS0, GAMMAS.sum(axis=0), 5000)


@pytest.mark.parametrize(
    "name,truth",
    [
        ("beta_S", BETA_NORM[0]),
        ("beta_M", BETA_NORM[2]),
        ("alpha_S", ALPHA_NORM[0]),
        ("alpha_L", ALPHA_NORM[1]),
        ("alpha_M", ALPHA_NORM[2]),
        ("phi_c", 1 + float(BETA_PHYS0 @ ALPHA_PHYS)),
        ("s_L", 0.05 * 0.11 / 0.0387),
        ("c_S", -ALPHA_PHYS[0] * Z_MEAN_PHYS),
        ("c_L", -ALPHA_PHYS[1] * Z_MEAN_PHYS),
        ("c_M", -ALPHA_PHYS[2] * Z_MEAN_PHYS),
    ],
)
def test_mean_estimates_lie_within_sampling_error_of_the_truth(
    recovery: dict[str, np.ndarray], name: str, truth: float
) -> None:
    est = recovery[name]
    assert abs(_z(est, truth)) < 4.0, f"{name}: mean {est.mean():.6f}, truth {truth:.6f}"


def test_headline_share_recovered_and_gamma_recovered(recovery: dict[str, np.ndarray]) -> None:
    assert abs(_z(recovery["st_L"], _truth_adj()["st"][1])) < 4.0
    g = recovery["gammas"]
    for j in range(5):
        for a in range(3):
            for b in range(3):
                assert abs(_z(g[:, j, a, b], GAMMAS[j, a, b])) < 4.5, (j, a, b)
    # Rows actually lost to the bad minutes: well below 20 x 284 and above 80% of it
    assert 0.8 * 5680 < recovery["T"].mean() < 5680


def test_uncorrected_phi_is_biased_down_about_as_m2_says(recovery: dict[str, np.ndarray]) -> None:
    truth = 1 + float(BETA_PHYS0 @ ALPHA_PHYS)
    bias = float(recovery["phi"].mean()) - truth
    t = float(recovery["T"].mean())
    assert -3.0 * (1 + 3 * truth) / t < bias < 0.0


def test_adding_the_jump_changes_nothing_beyond_the_segment_constant() -> None:
    lev = _levels_batch([55])[0]
    f0 = _fit_levels(lev, 55, jump_ticks=0.0, roll=True)
    f1 = _fit_levels(lev, 55, jump_ticks=137.0, roll=True)
    assert f0.T == f1.T and f0.n_groups == 2 and f1.n_groups == 2
    tol = 1e-7
    assert f1.lam1 == pytest.approx(f0.lam1, rel=tol)
    assert list(f1.beta) == pytest.approx(list(f0.beta), rel=tol)
    assert list(f1.alpha) == pytest.approx(list(f0.alpha), rel=tol)
    assert f1.gammas == pytest.approx(f0.gammas, rel=tol, abs=1e-10)
    assert f1.lr == pytest.approx(f0.lr, rel=1e-6, abs=1e-6)
    assert f1.t_alpha_l == pytest.approx(f0.t_alpha_l, rel=tol)
    assert f1.const[0] == pytest.approx(f0.const[0], rel=1e-6, abs=1e-8)
    # segment 2's constant takes the whole jump: -alpha (beta'J)
    moved = f1.const[1] - f0.const[1]
    assert list(moved) == pytest.approx(list(-f0.alpha * f0.beta[1] * 137.0), rel=1e-6, abs=1e-8)


def test_a_pooled_constant_would_be_damaged_by_the_same_jump() -> None:
    """Negative control: with no per-segment constant the jump moves the estimates."""
    lev = _levels_batch([55])[0]
    grids, _ = _grids_from_levels(lev, 55, jump_ticks=137.0, roll=True)
    blocks = [v.rows_from_grid(g) for g in grids]
    f_ok = v.fit_vecm(v.design_from_blocks(blocks, [0] * 11 + [1] * 9))
    # the pooled design ignores segments and instrument ids
    d = v.design_from_blocks(blocks, [0] * 20)
    pooled = v.Design(d.dP, d.P1, d.lags, np.zeros_like(d.groups), d.clusters, d.stamps, d.lag, 1)
    f_bad = v.fit_vecm(pooled)
    assert abs(f_bad.beta[0] - f_ok.beta[0]) > 0.05 * abs(f_ok.beta[0])


# ---------------------------------------------------------------- LR size and power
def _lr_rejections(alpha_phys: np.ndarray, n_windows: int, first_seed: int) -> tuple[float, float]:
    seeds = [first_seed + i for i in range(n_windows)]
    levels = _levels_batch(seeds, alpha_phys)
    rej, rej_t = 0, 0
    for i, seed in enumerate(seeds):
        f = _fit_levels(levels[i], seed, roll=False)
        rej += int(f.lr > v.CHI2_1_95)
        rej_t += int(abs(f.t_alpha_l) > v.T_19_975)
    return rej / n_windows, rej_t / n_windows


def test_lr_size_is_about_five_percent_under_alpha_l_zero() -> None:
    size, size_t = _lr_rejections(np.array([0.02, 0.0, -0.06]), 500, 200_000)
    # 99.9% binomial band around 0.05 at n = 500
    assert 0.02 <= size <= 0.085, size
    assert size_t <= 0.15, size_t


def test_lr_power_is_near_one_under_a_large_alpha_l() -> None:
    power, power_t = _lr_rejections(np.array([0.02, -0.5, -0.06]), 500, 300_000)
    assert power >= 0.99, power
    assert power_t >= 0.95, power_t


# ---------------------------------------------------------------- causality
def _synthetic_calendar(seed: int = 77) -> tuple[list[str], dict[str, v.SessionGrid]]:
    n = 30
    n_steps = BURN + n * v.N_STAMPS + (n - 1) * GAP_MIN
    lev = v.simulate_batch([seed], n_steps, ALPHA_PHYS, BETA_PHYS0, GAMMAS,
                           -ALPHA_PHYS * Z_MEAN_PHYS, _chol_u(), LEVEL0)[0, BURN:, :]
    dates = [f"d{k:02d}" for k in range(n)]
    grids = {}
    for k, day in enumerate(dates):
        a = k * (v.N_STAMPS + GAP_MIN)
        bars = _bars_of(lev[a: a + v.N_STAMPS], _open_ns(k), (101, 201, 301))
        grids[day] = v.make_grid(day, bars, _open_ns(k), [])
    return dates, grids


def _scramble_from(dates: list[str], grids: dict[str, v.SessionGrid], d: str) -> dict[str, v.SessionGrid]:
    rng = np.random.default_rng(99)
    k_d = dates.index(d)
    out = dict(grids)
    for k, day in enumerate(dates):
        if k < k_d:
            continue
        lev = LEVEL0 + rng.normal(scale=500.0, size=(v.N_STAMPS, 3))
        out[day] = v.make_grid(day, _bars_of(lev, _open_ns(k), (7, 8, 9)), _open_ns(k), [])
    return out


def test_scrambling_every_bar_on_or_after_d_leaves_the_fit_unchanged_exactly() -> None:
    dates, grids = _synthetic_calendar()
    d = dates[25]
    seg = {day: 0 for day in dates}
    base = v.fit_for_date(d, dates, grids.__getitem__, seg.__getitem__)
    other = v.fit_for_date(d, dates, _scramble_from(dates, grids, d).__getitem__, seg.__getitem__)
    assert base.lam1 == other.lam1
    assert np.array_equal(base.beta, other.beta)
    assert np.array_equal(base.alpha, other.alpha)
    assert np.array_equal(base.gammas, other.gammas)
    assert np.array_equal(base.const, other.const)
    assert base.lr == other.lr and base.t_alpha_l == other.t_alpha_l
    assert base.last_row_ns < _open_ns(25)
    # And the check bites: scrambling the last date of W(D) does change the fit
    worse = _scramble_from(dates, grids, dates[24])
    changed = v.fit_for_date(d, dates, worse.__getitem__, seg.__getitem__)
    assert changed.lam1 != base.lam1


def test_only_the_twenty_dates_before_d_are_requested() -> None:
    dates, grids = _synthetic_calendar()
    asked: list[str] = []

    def spy(day: str) -> v.SessionGrid:
        asked.append(day)
        return grids[day]

    f = v.fit_for_date(dates[25], dates, spy, lambda _: 0)
    assert asked == dates[5:25]
    assert f.n_dates == 20


def test_last_segment_only_keeps_that_segment_and_needs_three_dates() -> None:
    dates, grids = _synthetic_calendar()
    seg = {day: (0 if i < 22 else 1) for i, day in enumerate(dates)}
    f = v.fit_for_date(dates[25], dates, grids.__getitem__, seg.__getitem__, last_segment_only=True)
    assert f.n_dates == 3 and f.n_groups == 1
    seg2 = {day: (0 if i < 23 else 1) for i, day in enumerate(dates)}
    with pytest.raises(v.UndefinedFit):
        v.fit_for_date(dates[25], dates, grids.__getitem__, seg2.__getitem__, last_segment_only=True)


def test_session_mode_has_one_constant_per_session() -> None:
    dates, grids = _synthetic_calendar()
    f = v.fit_for_date(dates[25], dates, grids.__getitem__, lambda _: 0, mode="session")
    assert f.n_groups == 20
    assert f.n_dates == 20


# ---------------------------------------------------------------- bootstrap
def test_bootstrap_is_reproducible_and_the_identity_resample_is_the_point_estimate() -> None:
    dates, grids = _synthetic_calendar()
    blocks = [v.rows_from_grid(grids[d]) for d in dates[5:25]]
    segs = [0] * 20
    a = v.bootstrap_st_l(blocks, segs, seed=20261105, n_boot=20)
    b = v.bootstrap_st_l(blocks, segs, seed=20261105, n_boot=20)
    assert a == b
    c = v.bootstrap_st_l(blocks, segs, seed=20261106, n_boot=20)
    assert a["q025"] != c["q025"]
    assert a["n_boot"] == 20 and a["n_defined"] == 20
    point = v.fit_vecm(v.design_from_blocks(blocks, segs)).adj["st"][1]
    same = v.st_l_of_draw(blocks, segs, np.arange(20))
    assert same == pytest.approx(point, abs=1e-12)
    # a draw with repeats equals a fit on the same sessions repeated by hand
    draw = np.array([3, 3, 7] + list(range(17)))
    want = v.fit_vecm(
        v.design_from_blocks([blocks[i] for i in draw], [segs[i] for i in draw])
    ).adj["st"][1]
    assert v.st_l_of_draw(blocks, segs, draw) == pytest.approx(want, abs=1e-12)


def test_bootstrap_ci_covers_the_true_share_in_most_windows() -> None:
    seeds = list(range(400_000, 400_100))  # first version: 30 windows, too noisy; see the progress file
    levels = _levels_batch(seeds)
    truth = _truth_adj()["st"][1]
    cover = 0
    for i, seed in enumerate(seeds):
        grids, segs = _grids_from_levels(levels[i], seed, roll=False)
        blocks = [v.rows_from_grid(g) for g in grids]
        ci = v.bootstrap_st_l(blocks, segs, seed=seed, n_boot=99)
        cover += int(ci["q025"] <= truth <= ci["q975"])
    assert cover >= 85, cover  # just below the 0.1% binomial quantile (86) at n = 100 and the 94% measured on 400 windows


# ---------------------------------------------------------------- summaries
def test_summary_quantiles_means_and_undefined_counts() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0, float("nan")])
    s = v.summarise(x)
    assert s["n"] == 5 and s["n_defined"] == 4 and s["n_undefined"] == 1
    assert s["median"] == pytest.approx(2.5)
    assert s["mean"] == pytest.approx(2.5)
    assert s["q25"] == pytest.approx(1.75)
    assert s["q05"] == pytest.approx(1.15)
    assert s["q95"] == pytest.approx(3.85)
    empty = v.summarise(np.array([float("nan")]))
    assert empty["n_defined"] == 0 and math.isnan(empty["median"])


def test_t_interval_of_a_mean_uses_n_minus_one_degrees() -> None:
    x = np.arange(40, dtype=float)
    lo, hi = v.t_ci(x)
    se = float(np.std(x, ddof=1)) / math.sqrt(40)
    assert (hi - lo) / 2 == pytest.approx(2.02269 * se, rel=1e-4)
    assert (lo + hi) / 2 == pytest.approx(19.5)
    assert all(math.isnan(u) for u in v.t_ci(np.array([1.0])))


def test_forty_non_overlapping_windows() -> None:
    idx = v.non_overlap_indices(796)
    assert len(idx) == 40 and idx[0] == 0 and idx[-1] == 780
    # OOF index i is position i + 20 of the 816 list, so W(D) spans positions i .. i + 19.
    spans = [set(range(i, i + 20)) for i in idx]
    assert all(not (spans[a] & spans[a + 1]) for a in range(39))
    assert len(set().union(*spans)) == 800


def test_kill_line_values_are_m2s() -> None:
    assert v.break_even_share(1.0, None) == pytest.approx(0.2618, abs=1e-4)
    assert v.break_even_share(1.0, 30 / 20) == pytest.approx(0.405, abs=5e-4)
    assert v.break_even_share(1.0, 1.0) == pytest.approx(0.5236, abs=1e-4)
