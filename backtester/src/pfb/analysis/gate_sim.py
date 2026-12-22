"""Gate simulation: layers F and T, seeded numpy.

Every function takes a seed (an int or a sequence of ints for np.random.default_rng), draws in chunks of
lives, keeps no global state and returns counts, so a rate and its Monte Carlo standard error follow.

Layer F (z-scores). Discovery z of trial i in family f: sqrt(rb) g + sqrt(rw - rb) h_f + sqrt(1 - rw) e_i.
A confirmation z is N(0, 1) independent of everything unless a loophole says otherwise; members of one read
correlate at rw (a shared sqrt(rw) H). A read PASSES a member iff z >= q(1 - level / k).

Layer T (trades). Per-trade net in units of its sd: X = B + sqrt(1 - v) sqrt(W) N, with B a two-point jump
(mean 0, variance v, carrying all the skew), W a two-point scale (mean 1, P(W = w_hi) = Q_W) giving N's
mixture the raw kurtosis kz, N standard normal. v = 0 when skew = 0; else v = max(v0, V_PREF) where v0 is the
variance share at which a normal N (kz = 3) alone meets the target kurtosis. Exact moments: mean 0, sd 1,
skew S = v^1.5 g_B, raw kurtosis v^2 (g_B^2 + 1) + 6 v (1 - v) + kz (1 - v)^2. Feasible iff K >= S^2 + 1
(every distribution obeys this); skew 0 also needs K >= 3. A day's net is the exact sum of its Poisson(lam)
trades: mu n + (J low + (n - J) high) + sqrt((1 - v) sum W) N', J ~ Bin(n, p_jump), sum W from Bin(n, Q_W).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

import numpy as np
from scipy.special import ndtr, ndtri, stdtr

from pfb.analysis.gate_v2 import familywise_quantile, level_r3
from pfb.metrics.stats import bracket, norm_ppf

ALPHA = 0.05
Z95 = norm_ppf(1.0 - ALPHA)
NW_LAGS = 5
V_PREF = 0.5  # share of the trade variance carried by the jump part when skew != 0
Q_W = 0.02  # probability of the large scale in W
CHUNK_ELEMS = 4_000_000  # array elements per chunk (memory bound)
SCHEMES = ("r3", "cap", "const", "over_j", "live_b")

Seed = int | Sequence[int]


class GateSimInputError(ValueError):
    """An input of a gate simulation function is out of range."""


@dataclass(frozen=True)
class Count:
    """passes out of lives: rate = passes / lives, se = sqrt(rate (1 - rate) / lives)."""

    passes: int
    lives: int

    def __post_init__(self) -> None:
        if self.lives < 1 or not 0 <= self.passes <= self.lives:
            raise GateSimInputError(f"count {self.passes} of {self.lives} is not a rate")

    @property
    def rate(self) -> float:
        return self.passes / self.lives

    @property
    def se(self) -> float:
        r = self.rate
        return math.sqrt(r * (1.0 - r) / self.lives)

    def to_json(self) -> dict[str, float | int]:
        return {**asdict(self), "rate": self.rate, "se": self.se}


def _chunks(lives: int, per_life: int) -> list[int]:
    if lives < 1:
        raise GateSimInputError(f"lives {lives!r} must be >= 1")
    size = max(1, CHUNK_ELEMS // max(1, per_life))
    return [min(size, lives - s) for s in range(0, lives, size)]


def _thresholds(levels: Sequence[float], k: int) -> np.ndarray:
    """q(1 - level / k) per read; +inf for a refused read (level 0)."""
    lv = np.asarray(levels, dtype=float) / k
    out = np.full(lv.shape, np.inf)
    ok = lv > 0
    out[ok] = -ndtri(lv[ok])
    return out


# --------------------------------------------------------------------------------------------- levels


def scheme_levels(scheme: str, m_reads: int, m_cap: int | None = None) -> list[float]:
    """Per-read level of F3's schemes: r3 alpha/(j(j+1)); cap alpha/M_cap (0 = refused past the cap);
    const alpha; over_j alpha/j; live_b 1 - Phi(b(j) + q(0.95)) (the present formula, N = live count j)."""
    js = range(1, m_reads + 1)
    if scheme == "r3":
        return [level_r3(j) for j in js]
    if scheme == "cap":
        if m_cap is None or m_cap < 1:
            raise GateSimInputError("scheme cap needs m_cap >= 1")
        return [ALPHA / m_cap if j <= m_cap else 0.0 for j in js]
    if scheme == "const":
        return [ALPHA for _ in js]
    if scheme == "over_j":
        return [ALPHA / j for j in js]
    if scheme == "live_b":
        return [float(ndtr(-(bracket(j) + Z95))) for j in js]
    raise GateSimInputError(f"scheme {scheme!r} not in {SCHEMES}")


# --------------------------------------------------------------------------------------------- layer F


def deal_blocks(sizes: Sequence[int], m_reads: int) -> tuple[np.ndarray, ...]:
    """Column indices of M blocks. Trials are laid out family by family in the given order. Families,
    largest first (ties by position), are dealt round-robin when M <= number of families; else trials are
    dealt round-robin by index (a choice: the spec's family dealing leaves blocks empty past 27)."""
    if m_reads < 1 or any(s < 1 for s in sizes):
        raise GateSimInputError("m_reads and every family size must be >= 1")
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(int)
    n = int(sum(sizes))
    if m_reads > len(sizes):
        idx = np.arange(n)
        return tuple(idx[b::m_reads] for b in range(m_reads))
    order = sorted(range(len(sizes)), key=lambda f: (-sizes[f], f))
    blocks: list[list[int]] = [[] for _ in range(m_reads)]
    for pos, f in enumerate(order):
        blocks[pos % m_reads].extend(range(starts[f], starts[f] + sizes[f]))
    return tuple(np.array(sorted(b), dtype=int) for b in blocks)


def discovery_z(rng: np.random.Generator, sizes: Sequence[int], rw: float, rb: float, n: int) -> np.ndarray:
    """(n, N) null discovery z-scores with within-family correlation rw and between-family rb."""
    if not 0.0 <= rb <= rw <= 1.0:
        raise GateSimInputError(f"need 0 <= rb <= rw <= 1, got rw {rw}, rb {rb}")
    reps = np.asarray(sizes, dtype=int)
    g = rng.standard_normal((n, 1))
    h = np.repeat(rng.standard_normal((n, len(reps))), reps, axis=1)
    e = rng.standard_normal((n, int(reps.sum())))
    return math.sqrt(rb) * g + math.sqrt(rw - rb) * h + math.sqrt(1.0 - rw) * e


def simulate_discovery(
    sizes: Sequence[int],
    rw: float,
    rb: float,
    lives: int,
    seed: Seed,
    m_values: Sequence[int] = (1, 2, 3, 5, 10, 20, 50),
    leak_lams: Sequence[float] = (0.1, 0.3, 0.5),
    leak_m: int = 5,
) -> dict[str, object]:
    """F1 (present rule on the max; each trial at its live count b(i) + 1.645), F2 (exact quantile), the
    mean discovery z of the trial each read sends (block top) per M, and F4e (leak) at M = leak_m, R3."""
    n_tot = int(sum(sizes))
    thr_present = bracket(n_tot) + Z95
    thr_live = np.array([bracket(i) + Z95 for i in range(1, n_tot + 1)])
    thr_q = familywise_quantile(n_tot)
    blocks = {m: deal_blocks(sizes, m) for m in set(m_values) | {leak_m}}
    thr_leak = _thresholds([level_r3(j) for j in range(1, leak_m + 1)], 1)
    rng = np.random.default_rng(seed)
    acc = {"f1_present": 0, "f1_live": 0, "f2_quantile": 0, **{f"leak:{lam}": 0 for lam in leak_lams}}
    top_sum = dict.fromkeys(m_values, 0.0)
    max_sum, max_sq = 0.0, 0.0
    for n in _chunks(lives, n_tot):
        z = discovery_z(rng, sizes, rw, rb, n)
        zmax = z.max(axis=1)
        max_sum, max_sq = max_sum + float(zmax.sum()), max_sq + float(zmax @ zmax)
        acc["f1_present"] += int((zmax >= thr_present).sum())
        acc["f1_live"] += int((z >= thr_live).any(axis=1).sum())
        acc["f2_quantile"] += int((zmax >= thr_q).sum())
        tops = {m: np.stack([z[:, b].max(axis=1) for b in blocks[m]], axis=1) for m in blocks}
        for m in m_values:
            top_sum[m] += float(tops[m].mean(axis=1).sum())
        noise = rng.standard_normal((n, leak_m))
        for lam in leak_lams:
            conf = lam * tops[leak_m] + math.sqrt(1.0 - lam * lam) * noise
            acc[f"leak:{lam}"] += int((conf >= thr_leak).any(axis=1).sum())
    out: dict[str, object] = {key: Count(v, lives) for key, v in acc.items()}
    out["mean_top_z"] = {m: top_sum[m] / lives for m in m_values}
    mean_max = max_sum / lives
    out["max_z"] = {"mean": mean_max, "sd": math.sqrt(max(0.0, max_sq / lives - mean_max**2))}
    out["thresholds"] = {"present": thr_present, "quantile": thr_q}
    return out


def _conf(rng: np.random.Generator, n: int, m: int, k: int, rw: float) -> np.ndarray:
    """(n, m, k) confirmation z: members of one read correlate at rw, reads independent."""
    shared = rng.standard_normal((n, m, 1))
    return math.sqrt(rw) * shared + math.sqrt(1.0 - rw) * rng.standard_normal((n, m, k))


def _recycle_null_fail(conf: np.ndarray, real: Sequence[bool], mu_real: float) -> np.ndarray:
    """R3-recycle read by read; True where some NULL read had a member PASS (the family-wise error)."""
    n, m, k = conf.shape
    if len(real) != m:
        raise GateSimInputError(f"pattern length {len(real)} != reads {m}")
    error = np.zeros(n, dtype=bool)
    prev_level = np.zeros(n)
    prev_all = np.zeros(n, dtype=bool)
    for j in range(m):
        level = level_r3(j + 1) + np.where(prev_all, prev_level, 0.0)
        thr = -ndtri(level / k)
        passes = conf[:, j, :] + (mu_real if real[j] else 0.0) >= thr[:, None]
        if not real[j]:
            error |= passes.any(axis=1)
        prev_all, prev_level = passes.all(axis=1), level
    return error


def simulate_pipeline(
    level_sets: Mapping[str, Sequence[float]],
    k: int,
    rw: float,
    lives: int,
    seed: Seed,
    recycle_patterns: Mapping[str, Sequence[bool]] | None = None,
    mu_real: float = 6.0,
) -> dict[str, Count]:
    """F3: P(at least one null member PASSES) per level set (common random numbers across sets). Each
    recycle pattern marks which reads are real rules (confirmation z shifted by mu_real); key recycle:<n>."""
    patterns = dict(recycle_patterns or {})
    lengths = {len(v) for v in level_sets.values()} | {len(p) for p in patterns.values()}
    if len(lengths) != 1 or k < 1:
        raise GateSimInputError("all level sets and patterns need one common length, and k >= 1")
    m = lengths.pop()
    thr = {name: _thresholds(levels, k) for name, levels in level_sets.items()}
    acc = dict.fromkeys([*thr, *(f"recycle:{p}" for p in patterns)], 0)
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, m * k):
        conf = _conf(rng, n, m, k, rw)
        for name, t in thr.items():
            acc[name] += int((conf >= t[None, :, None]).any(axis=(1, 2)).sum())
        for name, pattern in patterns.items():
            acc[f"recycle:{name}"] += int(_recycle_null_fail(conf, pattern, mu_real).sum())
    return {name: Count(v, lives) for name, v in acc.items()}


def simulate_adversarial(levels: Sequence[float], lives: int, seed: Seed) -> Count:
    """Worst-case dependence with valid marginal p-values: one U, read j passes iff U lies in its own slice
    [S_{j-1}, S_j) of the cumulative levels, so the events are disjoint and the rate is min(1, sum)."""
    total = float(np.sum(levels))
    rng = np.random.default_rng(seed)
    hits = sum(int((rng.random(n) < total).sum()) for n in _chunks(lives, 1))
    return Count(hits, lives)


def simulate_best_of(levels: Sequence[float], copies: int, rho: float, lives: int, seed: Seed) -> Count:
    """F4a (re-run: copies tries on one window, z correlated rho) and F4b (window picked after a look:
    copies independent windows, rho 0): each read reports the largest of its copies."""
    m = len(levels)
    thr = _thresholds(levels, 1)
    rng = np.random.default_rng(seed)
    hits = 0
    for n in _chunks(lives, m * copies):
        z = _conf(rng, n, m, copies, rho).max(axis=2)
        hits += int((z >= thr).any(axis=1).sum())
    return Count(hits, lives)


def simulate_peeking(levels: Sequence[float], looks: int, lives: int, seed: Seed) -> Count:
    """F4c: each window seen at `looks` equal steps; PASS at the first step whose cumulative z clears."""
    m = len(levels)
    thr = _thresholds(levels, 1)
    scale = np.sqrt(np.arange(1, looks + 1))
    rng = np.random.default_rng(seed)
    hits = 0
    for n in _chunks(lives, m * looks):
        cum = np.cumsum(rng.standard_normal((n, m, looks)), axis=2) / scale
        hits += int((cum >= thr[None, :, None]).any(axis=(1, 2)).sum())
    return Count(hits, lives)


def _best_published(rng: np.random.Generator, n: int, n_effects: int, z_min: float, n_candidates: int | None):
    if n_candidates is None:
        z = rng.standard_normal((n, n_effects))
        z = np.where(z >= z_min, z, -np.inf)
        best = z.max(axis=1)
        return best, np.isfinite(best)
    tail = float(ndtr(-z_min))
    z = -ndtri(rng.random((n, n_candidates)) * tail)  # null z conditional on z >= z_min
    return z.max(axis=1), np.ones(n, dtype=bool)


def simulate_published(
    shares: Sequence[float],
    levels: Sequence[float],
    lives: int,
    seed: Seed,
    n_effects: int = 300,
    z_min: float = 1.96,
    n_candidates: int | None = None,
) -> dict[tuple[float, float], Count]:
    """F4f: null effects published when z_pub >= z_min; the desk takes the largest published z. It is
    tested on a window sharing a share s of the published sample (s = 0: a fresh window): z_W = sqrt(s)
    z_pub + sqrt(1 - s) e. n_candidates: the desk instead sees that many published nulls."""
    acc = {(s, lv): 0 for s in shares for lv in levels}
    thr = dict(zip(levels, _thresholds(levels, 1), strict=True))
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, n_candidates or n_effects):
        best, has = _best_published(rng, n, n_effects, z_min, n_candidates)
        best = np.where(has, best, 0.0)
        e = rng.standard_normal(n)
        for s in shares:
            z_w = math.sqrt(s) * best + math.sqrt(1.0 - s) * e
            for lv in levels:
                acc[(s, lv)] += int((has & (z_w >= thr[lv])).sum())
    return {key: Count(v, lives) for key, v in acc.items()}


def power_top(mu_disc: float, n_block: int, lives: int, seed: Seed) -> Count:
    """F5: P(a real rule with discovery z ~ N(mu_disc, 1) tops its block of n_block - 1 independent nulls);
    the null maximum is drawn exactly as q(U^(1 / (n_block - 1)))."""
    if n_block < 1:
        raise GateSimInputError(f"n_block {n_block!r} must be >= 1")
    rng = np.random.default_rng(seed)
    hits = 0
    for n in _chunks(lives, 2):
        real = mu_disc + rng.standard_normal(n)
        if n_block == 1:
            hits += n
            continue
        null_max = ndtri(rng.random(n) ** (1.0 / (n_block - 1)))
        hits += int((real > null_max).sum())
    return Count(hits, lives)


# --------------------------------------------------------------------------------------------- layer T


@dataclass(frozen=True)
class TradeShape:
    """Per-trade net generator in sd units (see the module docstring)."""

    skew: float
    kurt: float
    v: float
    p_jump: float
    low: float
    high: float
    kz: float
    w_hi: float
    w_lo: float
    family: str = "jump"
    gamma_a: float = 0.0


def _solve_v0(skew: float, kurt: float) -> float:
    """v in (0, 1] with S^2 / v - 2 v^2 = K - 3 (f decreases in v); bisection."""
    lo, hi = 1e-12, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if skew * skew / mid - 2.0 * mid * mid > kurt - 3.0:
            lo = mid
        else:
            hi = mid
    return hi


def _two_point(skew_b: float, v: float) -> tuple[float, float, float]:
    """(p_jump, jump value, common value) of a mean-0, variance-v two-point law with skew skew_b."""
    u = 1.0 / (skew_b * skew_b + 4.0)
    p = (1.0 - math.sqrt(max(0.0, 1.0 - 4.0 * u))) / 2.0
    sign = math.copysign(1.0, skew_b)
    return p, sign * math.sqrt(v * (1.0 - p) / p), -sign * math.sqrt(v * p / (1.0 - p))


def trade_shape(skew: float, kurt: float) -> TradeShape:
    """The generator for a target skew and raw kurtosis; GateSimInputError when infeasible."""
    if kurt < skew * skew + 1.0 - 1e-12 or (skew == 0.0 and kurt < 3.0):
        raise GateSimInputError(f"no generator for skew {skew}, raw kurtosis {kurt} (needs K >= S^2 + 1)")
    if skew == 0.0:
        v, p, low, high, kz = 0.0, 0.0, 0.0, 0.0, kurt
    else:
        v = min(1.0, max(_solve_v0(skew, kurt), V_PREF))
        kz = 3.0 if v >= 1.0 else (kurt - skew**2 / v - v * v - 6.0 * v * (1.0 - v)) / (1.0 - v) ** 2
        p, low, high = _two_point(skew / v**1.5, v)
    var_w = max(0.0, kz / 3.0 - 1.0)
    if var_w > (1.0 - Q_W) / Q_W:
        raise GateSimInputError(f"kurtosis {kurt} beyond the scale mixture's reach")
    w_hi = 1.0 + math.sqrt(var_w * (1.0 - Q_W) / Q_W)
    w_lo = 1.0 - math.sqrt(var_w * Q_W / (1.0 - Q_W))
    return TradeShape(skew, kurt, v, p, low, high, max(kz, 3.0), w_hi, w_lo)


def trade_shape_gamma(skew: float) -> TradeShape:
    """Sensitivity generator: a reflected, standardized gamma, X = -(G - a) / sqrt(a), G ~ Gamma(a)
    with a = 4 / S^2; continuous, no jumps; skew S < 0, raw kurtosis 3 + 1.5 S^2 (fixed by S)."""
    if not skew < 0.0:
        raise GateSimInputError(f"the gamma generator needs skew < 0, got {skew}")
    return TradeShape(
        skew, 3.0 + 1.5 * skew * skew, -1.0, 0.0, 0.0, 0.0, 3.0, 1.0, 1.0, "gamma", 4.0 / skew**2
    )


def shape_moments(shape: TradeShape) -> tuple[float, float, float, float]:
    """Exact (mean, variance, skew, raw kurtosis) of the generator from its parts."""
    if shape.family == "gamma":
        return 0.0, 1.0, -2.0 / math.sqrt(shape.gamma_a), 3.0 + 6.0 / shape.gamma_a
    p, a, b, v = shape.p_jump, shape.low, shape.high, shape.v
    m1 = p * a + (1 - p) * b
    m2b, m3b, m4b = (p * a**k + (1 - p) * b**k for k in (2, 3, 4))
    ew2 = Q_W * shape.w_hi**2 + (1 - Q_W) * shape.w_lo**2
    ew = Q_W * shape.w_hi + (1 - Q_W) * shape.w_lo
    var = m2b + (1 - v) * ew
    m4 = m4b + 6 * m2b * (1 - v) * ew + 3 * (1 - v) ** 2 * ew2
    return m1, var, m3b / var**1.5, m4 / var**2


def sample_trades(rng: np.random.Generator, shape: TradeShape, n: int) -> np.ndarray:
    """n single trades from the generator (for the moment check)."""
    if shape.family == "gamma":
        a = shape.gamma_a
        return -(rng.gamma(a, size=n) - a) / math.sqrt(a)
    b = np.where(rng.random(n) < shape.p_jump, shape.low, shape.high) if shape.v > 0 else np.zeros(n)
    w = np.where(rng.random(n) < Q_W, shape.w_hi, shape.w_lo)
    return b + math.sqrt(1.0 - shape.v) * np.sqrt(w) * rng.standard_normal(n)


def daily_net(
    rng: np.random.Generator, shape: TradeShape, lam: float, mu: float, lives: int, days: int
) -> np.ndarray:
    """(lives, days) daily net: the exact sum of Poisson(lam) trades of mean mu (sd units)."""
    n = rng.poisson(lam, size=(lives, days))
    total = mu * n.astype(float)
    if shape.family == "gamma":  # a sum of n Gamma(a) is Gamma(n a); Gamma(0) is 0
        a = shape.gamma_a
        return total - (rng.gamma(n * a) - n * a) / math.sqrt(a)
    if shape.v > 0:
        jumps = rng.binomial(n, shape.p_jump)
        total += jumps * shape.low + (n - jumps) * shape.high
    if shape.v < 1:
        big = rng.binomial(n, Q_W) if shape.kz > 3.0 else np.zeros_like(n)
        sum_w = big * shape.w_hi + (n - big) * shape.w_lo if shape.kz > 3.0 else n.astype(float)
        total += np.sqrt((1.0 - shape.v) * sum_w) * rng.standard_normal((lives, days))
    return total


def _p1_rows(e: np.ndarray, mean: np.ndarray, n_obs: int) -> np.ndarray:
    var = np.einsum("ij,ij->i", e, e) / n_obs
    sd = np.sqrt(var)
    ok = sd > 0
    safe = np.where(ok, sd, 1.0)
    skew = np.mean(e**3, axis=1) / safe**3
    kurt = np.mean(e**4, axis=1) / safe**4
    sharpe = mean / safe
    den = 1.0 - skew * sharpe + 0.25 * (kurt - 1.0) * sharpe**2
    ok &= den > 0
    z = sharpe * math.sqrt(n_obs - 1) / np.sqrt(np.where(ok, den, 1.0))
    return np.where(ok, ndtr(-z), 1.0)


def _p2_rows(e: np.ndarray, mean: np.ndarray, n_obs: int) -> np.ndarray:
    ss = np.einsum("ij,ij->i", e, e)
    sd1 = np.sqrt(ss / (n_obs - 1))
    ok = sd1 > 0
    t = mean / (np.where(ok, sd1, 1.0) / math.sqrt(n_obs))
    s = ss / n_obs
    for lag in range(1, min(NW_LAGS, n_obs - 1) + 1):
        s = s + 2.0 * (1.0 - lag / (NW_LAGS + 1.0)) * np.einsum("ij,ij->i", e[:, lag:], e[:, :-lag]) / n_obs
    se = np.sqrt(np.maximum(s, 0.0) / n_obs)
    with np.errstate(divide="ignore", invalid="ignore"):
        t_nw = np.where(se > 0, mean / np.where(se > 0, se, 1.0), np.copysign(np.inf, mean))
    p = np.maximum(stdtr(n_obs - 1, -t), ndtr(-t_nw))
    return np.where(ok, p, 1.0)


def pvalues_vectorized(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Row-wise P1 and P2 of gate_v2.member_pvalues (same formulas; a test pins the equality)."""
    if x.ndim != 2 or x.shape[1] < 2:
        raise GateSimInputError("x must be (lives, days) with days >= 2")
    mean = x.mean(axis=1)
    e = x - mean[:, None]
    return _p1_rows(e, mean, x.shape[1]), _p2_rows(e, mean, x.shape[1])


def simulate_member_test(
    shape: TradeShape,
    trades_per_year: float,
    years: float,
    mu: float,
    lives: int,
    seed: Seed,
    levels: Sequence[float],
    guards: Sequence[float] = (1.0,),
) -> dict[str, object]:
    """T1 / T2: counts of p <= level / g for P1, P2, P3 (arrays [level][guard]) on T = round(252 Y) days."""
    days = max(2, round(252 * years))
    lam = trades_per_year / 252.0
    cut = np.asarray(levels, dtype=float)[:, None] / np.asarray(guards, dtype=float)[None, :]
    acc = {s: np.zeros(cut.shape, dtype=np.int64) for s in ("p1", "p2", "p3")}
    rng = np.random.default_rng(seed)
    for n in _chunks(lives, days * 3):
        p1, p2 = pvalues_vectorized(daily_net(rng, shape, lam, mu, n, days))
        for name, p in (("p1", p1), ("p2", p2), ("p3", np.maximum(p1, p2))):
            acc[name] += (p[:, None, None] <= cut[None, :, :]).sum(axis=0)
    return {"lives": lives, "days": days, **{k: v.tolist() for k, v in acc.items()}}
