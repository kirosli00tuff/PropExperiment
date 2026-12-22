"""Layer T extension (member statistics P4-P7, region floors, the betting test's lambda).

Every statistic is a one-sided p-value of "mean <= 0" on
the daily net x_1..x_T (days without a trade kept as 0), computed row-wise on a (lives, days) array:
- P4 Johnson's modified t: t_J = (xbar + mu3 / (6 s^2 n) + mu3 xbar^2 / (3 s^4)) sqrt(n) / s, Student t
  with n - 1 df (s with ddof 1, mu3 = mean((x - xbar)^3), n = T).
- P5 Hall's transformation: S = xbar / s, g = mu3 / s^3, z_H = sqrt(n) (S + g S^2 / 3 + g^2 S^3 / 27
  + g / (6 n)), p = 1 - Phi(z_H).
- P6 bootstrap-t: B resamples of the T days with replacement, t*_b = sqrt(n) (xbar*_b - xbar) / s*_b,
  p = (1 + #{t*_b >= t_obs}) / (B + 1); a resample with s* = 0 counts as t* = +inf.
- P7 betting (an e-process): K_0 = 1, K_t = K_{t-1} max(0, 1 + lam x_t); sup form p = min(1, 1 / max_t K_t),
  terminal form p = min(1, 1 / K_T). By Ville's inequality the sup form is valid at every T when
  1 + lam x_t > 0 always and the conditional mean is <= 0.
A p-value that cannot be computed (s = 0) is 1.0, never a PASS. The trade generators are gate_sim's
(imported, unchanged); a trade's sd is 1, so lam is in 1 / (trade sd) units.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass

import numpy as np
from scipy.special import ndtr, ndtri, stdtr

from pfb.analysis import gate_sim as gs

Seed = int | Sequence[int]

POWER_TARGET = 0.80
LOSS_BOUND_SD = 6.0  # L_b: the registered loss bound, in trade sd
E2_FRACTION = 0.5  # e2: lam <= E2_FRACTION / L_b, so 1 + lam x > 0 down to a 2 L_b loss
BOOT_B = 999
DEGENERATE_P = 1.0
CHUNK_ELEMS = 2_000_000  # array elements per chunk (several temporaries of this size live at once)
TRADE_DAYS = 252
SHAPE_SPECS: tuple[tuple[str, float, float | None], ...] = (
    ("jump", 0.0, 3.0),
    ("jump", 0.0, 10.0),
    ("jump", 0.0, 20.0),
    ("jump", -1.0, 3.0),
    ("jump", -1.0, 10.0),
    ("jump", -1.0, 20.0),
    ("jump", -2.0, 10.0),
    ("jump", -2.0, 20.0),
    ("gamma", -1.0, None),
    ("gamma", -2.0, None),
)


class GateStatInputError(ValueError):
    """An input of a gate_stat function is out of range."""


# --------------------------------------------------------------------------------------------- checks


def _check_level(level: float) -> float:
    if not (isinstance(level, (int, float)) and 0.0 < float(level) < 1.0):
        raise GateStatInputError(f"level {level!r} must be in (0, 1)")
    return float(level)


def _check_rows(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] < 3:
        raise GateStatInputError("x must be (lives, days) with days >= 3")
    if not np.all(np.isfinite(x)):
        raise GateStatInputError("x holds a non-finite value")
    return x


def _check_positive(name: str, value: float) -> float:
    if not (isinstance(value, (int, float)) and math.isfinite(value) and value > 0):
        raise GateStatInputError(f"{name} {value!r} must be a finite number > 0")
    return float(value)


def _chunks(lives: int, per_life: int) -> list[int]:
    if lives < 1:
        raise GateStatInputError(f"lives {lives!r} must be >= 1")
    size = max(1, CHUNK_ELEMS // max(1, per_life))
    return [min(size, lives - s) for s in range(0, lives, size)]


# --------------------------------------------------------------------------------------------- P4, P5


@dataclass(frozen=True)
class RowMoments:
    """Per-row mean, sd (ddof 1), third central moment (ddof 0) and whether sd > 0."""

    mean: np.ndarray
    sd: np.ndarray
    mu3: np.ndarray
    ok: np.ndarray


def row_moments(x: np.ndarray) -> RowMoments:
    x = _check_rows(x)
    n = x.shape[1]
    mean = x.mean(axis=1)
    e = x - mean[:, None]
    ss = np.einsum("ij,ij->i", e, e)
    sd = np.sqrt(ss / (n - 1))
    ok = sd > 1e-12 * np.maximum(1.0, np.abs(x).max(axis=1))
    return RowMoments(mean, np.where(ok, sd, 1.0), np.mean(e**3, axis=1), ok)


def johnson_rows(x: np.ndarray, mom: RowMoments | None = None) -> np.ndarray:
    """P4: Johnson's (1978) modified t, p from Student t with n - 1 df."""
    mom = mom if mom is not None else row_moments(x)
    n = np.shape(x)[1]
    s, xb, m3 = mom.sd, mom.mean, mom.mu3
    t = (xb + m3 / (6.0 * s**2 * n) + m3 * xb**2 / (3.0 * s**4)) * math.sqrt(n) / s
    return np.where(mom.ok, stdtr(n - 1, -t), DEGENERATE_P)


def hall_rows(x: np.ndarray, mom: RowMoments | None = None) -> np.ndarray:
    """P5: Hall's (1992) cubic transformation of the studentized mean, p = 1 - Phi(z_H)."""
    mom = mom if mom is not None else row_moments(x)
    n = np.shape(x)[1]
    big_s = mom.mean / mom.sd
    g = mom.mu3 / mom.sd**3
    z = math.sqrt(n) * (big_s + g * big_s**2 / 3.0 + g**2 * big_s**3 / 27.0 + g / (6.0 * n))
    return np.where(mom.ok, ndtr(-z), DEGENERATE_P)


# --------------------------------------------------------------------------------------------- P6


def _boot_block(x: np.ndarray, t_obs: np.ndarray, rng: np.random.Generator, b: int) -> np.ndarray:
    """#{t*_b >= t_obs} per row of a small block of rows."""
    c, n = x.shape
    idx = rng.integers(0, n, size=(c, b, n), dtype=np.int32)
    idx += (np.arange(c, dtype=np.int32) * n)[:, None, None]
    xs = x.ravel()[idx]
    sums = xs.sum(axis=2)
    sq = np.einsum("ijk,ijk->ij", xs, xs)
    mean_s = sums / n
    var_s = np.maximum(sq - n * mean_s**2, 0.0) / (n - 1)
    scale = 1e-12 * np.maximum(1.0, np.abs(x).max(axis=1)) ** 2
    zero = var_s <= scale[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        t_star = math.sqrt(n) * (mean_s - x.mean(axis=1)[:, None]) / np.sqrt(np.where(zero, 1.0, var_s))
    t_star = np.where(zero, np.inf, t_star)
    return (t_star >= t_obs[:, None]).sum(axis=1)


def boot_t_rows(x: np.ndarray, rng: np.random.Generator, b: int = BOOT_B) -> np.ndarray:
    """P6: the bootstrap-t p-value per row (B resamples of the days with replacement)."""
    x = _check_rows(x)
    if not (isinstance(b, int) and b >= 1):
        raise GateStatInputError(f"b {b!r} must be an int >= 1")
    mom = row_moments(x)
    n = x.shape[1]
    t_obs = math.sqrt(n) * mom.mean / mom.sd
    hits = np.zeros(x.shape[0], dtype=np.int64)
    step = max(1, CHUNK_ELEMS // (b * n))
    for s in range(0, x.shape[0], step):
        hits[s : s + step] = _boot_block(x[s : s + step], t_obs[s : s + step], rng, b)
    return np.where(mom.ok, (1.0 + hits) / (b + 1.0), DEGENERATE_P)


# --------------------------------------------------------------------------------------------- P7


@dataclass(frozen=True)
class BettingRows:
    """Per row: the sup-form and terminal-form p-values and whether a ruin day (1 + lam x <= 0) occurred."""

    p_sup: np.ndarray
    p_term: np.ndarray
    ruined: np.ndarray


def betting_rows(x: np.ndarray, lam: float) -> BettingRows:
    """P7 on each row at the constant lam: K_t = K_{t-1} max(0, 1 + lam x_t), K_0 = 1."""
    x = _check_rows(x)
    lam = _check_positive("lam", lam)
    y = 1.0 + lam * x
    ruin = y <= 0.0
    log_k = np.cumsum(np.log(np.where(ruin, 1.0, y)), axis=1)
    dead = np.logical_or.accumulate(ruin, axis=1)
    log_k[dead] = -np.inf
    max_log = np.maximum(log_k.max(axis=1), 0.0)
    with np.errstate(over="ignore"):
        p_term = np.minimum(1.0, np.exp(-log_k[:, -1]))
    return BettingRows(np.exp(-max_log), p_term, dead[:, -1].copy())


def _hit_prob(t: float, big_l: float) -> float:
    """P(sup of a Brownian motion with drift t^2 / 2 and variance t^2 over unit time reaches L)."""
    return float(ndtr((t * t / 2.0 - big_l) / t) + math.exp(big_l) * ndtr(-(t * t / 2.0 + big_l) / t))


def t_e_sup(level: float, power: float = POWER_TARGET) -> float:
    """The edge in t units (d sqrt(n_W)) at which the sup-form betting test at full Kelly passes with the
    given probability, in the Brownian approximation: Phi((t^2/2 - L)/t) + e^L Phi(-(t^2/2 + L)/t)
    = power, L = ln(1 / level). Bisection (the left side rises in t)."""
    level = _check_level(level)
    if not 0.0 < power < 1.0:
        raise GateStatInputError(f"power {power!r} must be in (0, 1)")
    big_l = math.log(1.0 / level)
    lo, hi = 1e-6, 60.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _hit_prob(mid, big_l) < power:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def betting_lam(level: float, n_w: float, loss_bound: float | None = None) -> float:
    """lam = d_e = t_e_sup(level) / sqrt(n_W) (variant e1); with a loss bound L_b, min(d_e, 0.5 / L_b)
    (variant e2)."""
    d_e = t_e_sup(level) / math.sqrt(_check_positive("n_w", n_w))
    if loss_bound is None:
        return d_e
    return min(d_e, E2_FRACTION / _check_positive("loss_bound", loss_bound))


# --------------------------------------------------------------------------------------------- scalar forms


def _one_row(series: Sequence[float]) -> np.ndarray:
    return _check_rows(np.asarray(series, dtype=float)[None, :])


def johnson_p(series: Sequence[float]) -> float:
    return float(johnson_rows(_one_row(series))[0])


def hall_p(series: Sequence[float]) -> float:
    return float(hall_rows(_one_row(series))[0])


def boot_t_p(series: Sequence[float], seed: Seed, b: int = BOOT_B) -> float:
    return float(boot_t_rows(_one_row(series), np.random.default_rng(seed), b)[0])


def betting_p(series: Sequence[float], lam: float) -> tuple[float, float]:
    """(sup-form p, terminal-form p) of one series."""
    r = betting_rows(_one_row(series), lam)
    return float(r.p_sup[0]), float(r.p_term[0])


# --------------------------------------------------------------------------------------------- generators


def make_shape(family: str, skew: float, kurt: float | None) -> gs.TradeShape:
    """the jump generator (skew, raw kurtosis) or the reflected gamma (skew only)."""
    if family == "gamma":
        return gs.trade_shape_gamma(skew)
    if family != "jump" or kurt is None:
        raise GateStatInputError(f"unknown generator {family!r} (kurt {kurt!r})")
    return gs.trade_shape(skew, kurt)


def shape_key(family: str, skew: float, kurt: float | None) -> str:
    return f"gamma|skew={skew:g}" if family == "gamma" else f"jump|skew={skew:g}|kurt={kurt:g}"


def cell_days(years: float) -> int:
    return max(3, round(TRADE_DAYS * _check_positive("years", years)))


def _null_draws(
    rng: np.random.Generator, shape: gs.TradeShape, m: float, mu: float, n: int, days: int
) -> np.ndarray:
    return gs.daily_net(rng, shape, m / TRADE_DAYS, mu, n, days)


# --------------------------------------------------------------------------------------------- cells


@dataclass(frozen=True)
class BetSpec:
    """One betting configuration: its lam and the level its PASS is read at (PASS iff p <= level)."""

    name: str
    lam: float
    level: float


def _bet_counts(x: np.ndarray, bets: Sequence[BetSpec], acc: dict[str, np.ndarray]) -> None:
    cache: dict[float, BettingRows] = {}
    for bet in bets:
        if bet.lam not in cache:
            cache[bet.lam] = betting_rows(x, bet.lam)
        r = cache[bet.lam]
        acc[bet.name] += np.array(
            [int((r.p_sup <= bet.level).sum()), int((r.p_term <= bet.level).sum()), int(r.ruined.sum())]
        )


def simulate_betting_cell(
    shape: gs.TradeShape, m: float, years: float, mu: float, lives: int, seed: Seed, bets: Sequence[BetSpec]
) -> dict[str, object]:
    """Counts per bet: [sup-form passes, terminal-form passes, lives with a ruin day]."""
    days = cell_days(years)
    acc = {b.name: np.zeros(3, dtype=np.int64) for b in bets}
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, days):
        _bet_counts(_null_draws(rng, shape, m, mu, n, days), bets, acc)
    return {"lives": lives, "days": days, **{k: v.tolist() for k, v in acc.items()}}


def _studentized(x: np.ndarray) -> dict[str, np.ndarray]:
    """P2-P5 per row, and the plain Student t p-value "pt" (a reference column, not a candidate)."""
    p1, p2 = gs.pvalues_vectorized(x)
    mom = row_moments(x)
    n = x.shape[1]
    pt = np.where(mom.ok, stdtr(n - 1, -mom.mean * math.sqrt(n) / mom.sd), DEGENERATE_P)
    return {
        "pt": pt,
        "p2": p2,
        "p3": np.maximum(p1, p2),
        "p4": johnson_rows(x, mom),
        "p5": hall_rows(x, mom),
    }


def simulate_size_cell(
    shape: gs.TradeShape,
    m: float,
    years: float,
    lives: int,
    seed: Seed,
    levels: Sequence[float],
    guards: Sequence[float],
    bets: Sequence[BetSpec],
) -> dict[str, object]:
    """S1 under the null: counts of p <= level / g for P2-P5 ([level][guard]) and the bets' counts."""
    days = cell_days(years)
    cut = np.asarray(levels, dtype=float)[:, None] / np.asarray(guards, dtype=float)[None, :]
    acc = {s: np.zeros(cut.shape, dtype=np.int64) for s in ("pt", "p2", "p3", "p4", "p5")}
    bet_acc = {b.name: np.zeros(3, dtype=np.int64) for b in bets}
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, days):
        x = _null_draws(rng, shape, m, 0.0, n, days)
        for name, p in _studentized(x).items():
            acc[name] += (p[:, None, None] <= cut[None, :, :]).sum(axis=0)
        _bet_counts(x, bets, bet_acc)
    out = {k: v.tolist() for k, v in acc.items()} | {k: v.tolist() for k, v in bet_acc.items()}
    return {"lives": lives, "days": days, **out}


def simulate_boot_cell(
    shape: gs.TradeShape,
    m: float,
    years: float,
    lives: int,
    seed: Seed,
    levels: Sequence[float],
    guards: Sequence[float],
    b: int = BOOT_B,
) -> dict[str, object]:
    """S1 for P6 under the null: counts of p <= level / g ([level][guard])."""
    days = cell_days(years)
    cut = np.asarray(levels, dtype=float)[:, None] / np.asarray(guards, dtype=float)[None, :]
    acc = np.zeros(cut.shape, dtype=np.int64)
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, days * 50):
        p = boot_t_rows(_null_draws(rng, shape, m, 0.0, n, days), rng, b)
        acc += (p[:, None, None] <= cut[None, :, :]).sum(axis=0)
    return {"lives": lives, "days": days, "b": b, "p6": acc.tolist()}


# --------------------------------------------------------------------------------------------- C4's bound


@dataclass(frozen=True)
class RuinBound:
    """C4's ruin factor: c = E[(lam |x| - 1)^+] per day (as the claim states it), c_tight = E[(-1 - lam x)^+]
    (the exact excess of E[max(0, 1 + lam x)] over 1 + lam E[x]); the bounds are (1 + c)^T."""

    c: float
    c_tight: float
    days: int
    product: float
    product_tight: float
    draws: int

    def to_json(self) -> dict[str, float | int]:
        return asdict(self)


def ruin_factors(
    shape: gs.TradeShape, m: float, lams: Sequence[float], draws: int, seed: Seed
) -> list[tuple[float, float]]:
    """(c, c_tight) per lam from one Monte Carlo sample of the null daily net (see RuinBound)."""
    lam_arr = np.asarray([_check_positive("lam", v) for v in lams], dtype=float)
    rng = np.random.default_rng(seed)
    tot = np.zeros(lam_arr.size)
    tot_tight = np.zeros(lam_arr.size)
    for n in _chunks(draws, 8 * max(1, lam_arr.size)):
        x = _null_draws(rng, shape, m, 0.0, n, 1)[:, 0]
        lx = lam_arr[:, None] * x[None, :]
        tot += np.maximum(np.abs(lx) - 1.0, 0.0).sum(axis=1)
        tot_tight += np.maximum(-1.0 - lx, 0.0).sum(axis=1)
    return [(float(a / draws), float(b / draws)) for a, b in zip(tot, tot_tight, strict=True)]


def ruin_bound(shape: gs.TradeShape, m: float, lam: float, days: int, draws: int, seed: Seed) -> RuinBound:
    """Monte Carlo of C4's per-day factor on the null daily net, then the product over T days."""
    ((c, ct),) = ruin_factors(shape, m, [lam], draws, seed)
    return RuinBound(c, ct, days, (1.0 + c) ** days, (1.0 + ct) ** days, draws)


# --------------------------------------------------------------------------------------------- analysis


def se_nominal(nominal: float, lives: int) -> float:
    return math.sqrt(nominal * (1.0 - nominal) / lives)


def holds(count: int, lives: int, nominal: float, n_se: float = 2.0) -> bool:
    """Realized size count / lives at most nominal + n_se SE (SE at the nominal)."""
    return count / lives <= nominal + n_se * se_nominal(nominal, lives)


def region_floor(cells: Sequence[tuple[float, int, int]], nominal: float, n_se: float = 2.0) -> float | None:
    """The smallest n_W in the cells' grid such that every cell (n_W, count, lives) with n_W at or above it
    holds its size; None when even the largest n_W fails."""
    if not cells:
        raise GateStatInputError("no cells")
    grid = sorted({c[0] for c in cells})
    bad = [c[0] for c in cells if not holds(c[1], c[2], nominal, n_se)]
    if not bad:
        return grid[0]
    above = [g for g in grid if g > max(bad)]
    return above[0] if above else None


def crossing(xs: Sequence[float], ys: Sequence[float], target: float = POWER_TARGET) -> float | None:
    """The x where y first reaches target by linear interpolation; xs[0] if ys[0] already does; None if
    no y does."""
    if len(xs) != len(ys) or not xs:
        raise GateStatInputError("xs and ys must be non-empty and of one length")
    if ys[0] >= target:
        return float(xs[0])
    for i in range(1, len(xs)):
        if ys[i] >= target:
            w = (target - ys[i - 1]) / (ys[i] - ys[i - 1])
            return float(xs[i - 1] + w * (xs[i] - xs[i - 1]))
    return None


def price_vs_studentized(f_80: float, level: float, guard: float) -> float:
    """f_80 t_e(level) / (q(1 - level / g) + q(0.80)): P7's edge to 80 % power over a studentized test's."""
    return (
        f_80 * t_e_sup(level) / (float(ndtri(1.0 - _check_level(level) / guard)) + float(ndtri(POWER_TARGET)))
    )
