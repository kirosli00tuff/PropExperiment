"""Effective number of trials: pure functions on a trials x dates matrix of daily net.

Desk design only: nothing here is called by the live gate (pfb.analysis.power, pfb.metrics.stats stay as
they are). N_eff is an ESTIMATE, never a bound: only Bonferroni or
Sidak at the full N hold under any dependence. Every estimator below is reported with its range; a bar may
use the upper end only.

    corr        pairwise correlation on shared days (NaN = no day); below MIN_SHARED_DAYS shared days, or a
                zero variance on the overlap, the pair is set to 0 (independent: this can only raise N_eff)
    nearest_psd Higham (2002) alternating projections with Dykstra's correction, unit diagonal kept
    ONC         Lopez de Prado and Lewis (2019): k-means on the rows of D = sqrt((1 - rho) / 2), quality
                mean / sd of the silhouette, re-clustering of the clusters below the mean cluster quality;
                N_eff = number of clusters
    Nyholt      1 + (M - 1)(1 - Var(lambda) / M)                (Nyholt 2004; Var with ddof 1)
    Li and Ji   sum over i of I(|l_i| >= 1) + (|l_i| - floor(|l_i|))
    Galwey      (sum sqrt(l_i+))^2 / sum l_i+
    PR          participation ratio (sum l)^2 / sum l^2
    max-equivalent (the primary definition): draw z ~ MVN(0, C) (seeded); the largest z of each draw;
                N* solves q(0.95^(1 / N*)) = its 95 % quantile, i.e. N* = ln 0.95 / ln Phi(q95) (quantile
                form); N** solves bracket(N**) = its mean (mean form; pfb.metrics.stats.bracket, bisection on
                integers then linear interpolation)
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from pfb.metrics.stats import bracket, norm_ppf

MIN_SHARED_DAYS = 60
MIN_DRAWS = 20_000
QUANTILE_LEVEL = 0.95
PSD_MAX_ITER = 200
PSD_TOL = 1e-9
KMEANS_MAX_ITER = 100
MAX_BRACKET_N = 10**9


class NeffInputError(ValueError):
    """An input of an N_eff function is out of range."""


@dataclass(frozen=True)
class PairwiseCorrelation:
    """Pairwise-complete correlation; shared[i, j] = days both i and j have a value."""

    corr: np.ndarray
    shared: np.ndarray
    pairs_zeroed: int


@dataclass(frozen=True)
class MaxEquivalent:
    """Max-equivalent N from simulated maxima of correlated null z-scores."""

    n_quantile: float
    n_mean: float
    max_q95: float
    max_mean: float
    n_draws: int


@dataclass(frozen=True)
class OncResult:
    """ONC clustering: number of clusters, labels (0..k-1) and the partition's quality (mean / sd)."""

    n_clusters: int
    labels: np.ndarray
    quality: float


@dataclass(frozen=True)
class NeffSummary:
    """Every estimator on one correlation matrix."""

    n: int
    onc: int
    nyholt: float
    li_ji: float
    galwey: float
    participation: float
    max_quantile: float
    max_mean: float

    def as_dict(self) -> dict[str, float | int]:
        """JSON-ready dict."""
        return dict(self.__dict__)

    def low_high(self) -> tuple[float, float]:
        """The smallest and the largest estimate (the range; the bar may use the upper end only)."""
        vals = [
            self.onc,
            self.nyholt,
            self.li_ji,
            self.galwey,
            self.participation,
            self.max_quantile,
            self.max_mean,
        ]
        return float(min(vals)), float(max(vals))


# --------------------------------------------------------------------------- correlation


def _check_matrix(x: np.ndarray) -> np.ndarray:
    arr = np.asarray(x, dtype=float)
    if arr.ndim != 2 or arr.shape[0] < 1 or arr.shape[1] < 1:
        raise NeffInputError(f"matrix must be 2-d trials x dates with at least one of each, got {arr.shape}")
    if np.isinf(arr).any():
        raise NeffInputError("matrix holds an infinite value (use NaN for a day without a value)")
    return arr


def pairwise_correlation(x: np.ndarray, min_shared: int = MIN_SHARED_DAYS) -> PairwiseCorrelation:
    """Correlation of every pair of rows on the days both have a value (NaN = no value).

    Exact pairwise-complete Pearson correlation by matrix products. A pair with fewer than ``min_shared``
    shared days, or a zero variance on its overlap, gets 0; the diagonal is 1.
    """
    arr = _check_matrix(x)
    if isinstance(min_shared, bool) or not isinstance(min_shared, int) or min_shared < 2:
        raise NeffInputError(f"min_shared {min_shared!r} must be an int >= 2")
    m = (~np.isnan(arr)).astype(float)
    v = np.where(m > 0, arr, 0.0)
    n = m @ m.T
    sx = v @ m.T  # sum of x_i over days j also has
    sxx = (v * v) @ m.T
    sxy = v @ v.T
    with np.errstate(divide="ignore", invalid="ignore"):
        cov = sxy - sx * sx.T / n
        var_i = sxx - sx * sx / n
        var_j = var_i.T
        den = np.sqrt(var_i * var_j)
        scale = np.maximum(np.abs(sxx), np.abs(sxx.T)) + 1.0
        ok = (n >= min_shared) & (var_i > 1e-12 * scale) & (var_j > 1e-12 * scale)
        corr = np.where(ok, cov / np.where(ok, den, 1.0), 0.0)
    corr = np.clip((corr + corr.T) / 2.0, -1.0, 1.0)
    np.fill_diagonal(corr, 1.0)
    off = ~np.eye(arr.shape[0], dtype=bool)
    zeroed = int(np.count_nonzero(~ok & off) // 2)
    return PairwiseCorrelation(corr=corr, shared=n.astype(np.int64), pairs_zeroed=zeroed)


def _check_corr(c: np.ndarray) -> np.ndarray:
    arr = np.asarray(c, dtype=float)
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] < 1:
        raise NeffInputError(f"correlation matrix must be square and non-empty, got {arr.shape}")
    if not np.isfinite(arr).all():
        raise NeffInputError("correlation matrix holds a non-finite value")
    if not np.allclose(arr, arr.T, atol=1e-10) or not np.allclose(np.diag(arr), 1.0, atol=1e-10):
        raise NeffInputError("correlation matrix must be symmetric with a unit diagonal")
    return arr


def nearest_psd(c: np.ndarray, max_iter: int = PSD_MAX_ITER, tol: float = PSD_TOL) -> np.ndarray:
    """Nearest correlation matrix (Higham 2002): alternate the PSD cone and the unit-diagonal set."""
    y = _check_corr(c).copy()
    ds = np.zeros_like(y)
    for _ in range(max_iter):
        r = y - ds
        w, v = np.linalg.eigh((r + r.T) / 2.0)
        x = (v * np.maximum(w, 0.0)) @ v.T
        ds = x - r
        y_new = x.copy()
        np.fill_diagonal(y_new, 1.0)
        done = np.linalg.norm(y_new - y) <= tol * max(1.0, np.linalg.norm(y))
        y = y_new
        if done:
            break
    w, v = np.linalg.eigh((y + y.T) / 2.0)
    y = (v * np.maximum(w, 0.0)) @ v.T
    d = np.sqrt(np.clip(np.diag(y), 1e-300, None))
    y = y / np.outer(d, d)
    np.fill_diagonal(y, 1.0)
    return (y + y.T) / 2.0


# --------------------------------------------------------------------------- eigenvalue counts


def eigenvalues(c: np.ndarray) -> np.ndarray:
    """Eigenvalues of a correlation matrix, largest first."""
    return np.sort(np.linalg.eigvalsh(_check_corr(c)))[::-1]


def nyholt(lam: np.ndarray) -> float:
    """Nyholt (2004): 1 + (M - 1)(1 - Var(lambda) / M), Var with ddof 1; M for M = 1."""
    lam = np.asarray(lam, dtype=float)
    m = lam.size
    if m < 2:
        return float(m)
    return float(1.0 + (m - 1) * (1.0 - np.var(lam, ddof=1) / m))


def li_ji(lam: np.ndarray) -> float:
    """Li and Ji (2005): sum of I(|l| >= 1) + (|l| - floor(|l|))."""
    a = np.abs(np.asarray(lam, dtype=float))
    return float(np.sum((a >= 1.0).astype(float) + (a - np.floor(a))))


def galwey(lam: np.ndarray) -> float:
    """Galwey (2009): (sum sqrt(l+))^2 / sum l+, negative eigenvalues set to 0."""
    lp = np.maximum(np.asarray(lam, dtype=float), 0.0)
    return float(np.sum(np.sqrt(lp)) ** 2 / np.sum(lp))


def participation_ratio(lam: np.ndarray) -> float:
    """(sum l)^2 / sum l^2."""
    lam = np.asarray(lam, dtype=float)
    return float(np.sum(lam) ** 2 / np.sum(lam * lam))


# --------------------------------------------------------------------------- max-equivalent N


def n_from_quantile(x: float, level: float = QUANTILE_LEVEL) -> float:
    """The N with q(level^(1/N)) = x, i.e. ln(level) / ln Phi(x) (continuous)."""
    log_phi = math.log1p(-0.5 * math.erfc(x / math.sqrt(2.0)))
    if log_phi >= 0.0:
        return math.inf
    return max(1.0, math.log(level) / log_phi)


def quantile_bar(n: float, level: float = QUANTILE_LEVEL) -> float:
    """q(level^(1/N)): the level-quantile of the largest of N independent standard normals (lever 0)."""
    if not n >= 1.0:
        raise NeffInputError(f"n {n!r} must be >= 1")
    p = math.exp(math.log(level) / n)
    return float(_norm_isf(1.0 - p))


def _norm_isf(tail: float) -> float:
    """x with P(Z > x) = tail, by Newton on erfc (accurate for tails down to 1e-300)."""
    x = -norm_ppf(tail) if tail > 1e-12 else math.sqrt(-2.0 * math.log(tail))
    for _ in range(50):
        f = 0.5 * math.erfc(x / math.sqrt(2.0)) - tail
        step = f / (math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi))
        x += step
        if abs(step) < 1e-13:
            break
    return x


def n_from_bracket(target: float) -> float:
    """The N with bracket(N) = target: integer bisection on the live bracket, then linear interpolation."""
    if target <= 0.0:
        return 1.0
    lo, hi = 1, 2
    while bracket(hi) < target:
        lo, hi = hi, hi * 2
        if hi > MAX_BRACKET_N:
            return math.inf
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if bracket(mid) < target else (lo, mid)
    b_lo, b_hi = bracket(lo), bracket(hi)
    return float(lo + (target - b_lo) / (b_hi - b_lo))


def simulated_maxima(c: np.ndarray, n_draws: int, seed: int, chunk: int = 5_000) -> np.ndarray:
    """The largest coordinate of n_draws draws of MVN(0, C), C repaired to PSD; seeded, chunked."""
    arr = nearest_psd(c)
    w, v = np.linalg.eigh(arr)
    root = v * np.sqrt(np.maximum(w, 0.0))
    rng = np.random.default_rng(seed)
    out = np.empty(n_draws)
    for start in range(0, n_draws, chunk):
        stop = min(n_draws, start + chunk)
        g = rng.standard_normal((stop - start, arr.shape[0]))
        out[start:stop] = (g @ root.T).max(axis=1)
    return out


def max_equivalent_n(c: np.ndarray, n_draws: int = MIN_DRAWS, seed: int = 0) -> MaxEquivalent:
    """N* (quantile form) and N** (mean form) of the largest of correlated null z-scores."""
    if isinstance(n_draws, bool) or not isinstance(n_draws, int) or n_draws < MIN_DRAWS:
        raise NeffInputError(f"n_draws {n_draws!r} must be an int >= {MIN_DRAWS}")
    mx = simulated_maxima(c, n_draws, seed)
    q95 = float(np.quantile(mx, QUANTILE_LEVEL))
    mean = float(mx.mean())
    return MaxEquivalent(
        n_quantile=n_from_quantile(q95),
        n_mean=n_from_bracket(mean),
        max_q95=q95,
        max_mean=mean,
        n_draws=n_draws,
    )


# --------------------------------------------------------------------------- ONC clustering


def _kmeans(x: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    """Lloyd's k-means with k-means++ seeding; an emptied cluster is reseeded at the farthest point."""
    n = x.shape[0]
    centers = [x[rng.integers(n)]]
    d2 = np.sum((x - centers[0]) ** 2, axis=1)
    for _ in range(1, k):
        p = d2 / d2.sum() if d2.sum() > 0 else np.full(n, 1.0 / n)
        centers.append(x[rng.choice(n, p=p)])
        d2 = np.minimum(d2, np.sum((x - centers[-1]) ** 2, axis=1))
    cen = np.array(centers)
    labels = np.full(n, -1)
    xx = np.sum(x * x, axis=1)[:, None]
    for _ in range(KMEANS_MAX_ITER):
        dist = xx - 2.0 * x @ cen.T + np.sum(cen * cen, axis=1)[None, :]
        new = np.argmin(dist, axis=1)
        if np.array_equal(new, labels):
            break
        labels = new
        for j in range(k):
            members = labels == j
            if members.any():
                cen[j] = x[members].mean(axis=0)
            else:
                far = int(np.argmax(dist[np.arange(n), labels]))
                cen[j], labels[far] = x[far], j
    return labels


def silhouette(dist: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """Silhouette of every point from a distance matrix; a point alone in its cluster gets 0."""
    ks = np.unique(labels)
    onehot = (labels[:, None] == ks[None, :]).astype(float)
    sizes = onehot.sum(axis=0)
    sums = dist @ onehot
    own = np.searchsorted(ks, labels)
    n_own = sizes[own] - 1.0
    a = np.where(n_own > 0, sums[np.arange(labels.size), own] / np.maximum(n_own, 1.0), 0.0)
    other = sums / sizes[None, :]
    other[np.arange(labels.size), own] = np.inf
    b = other.min(axis=1) if ks.size > 1 else np.zeros(labels.size)
    den = np.maximum(a, b)
    s = np.where((n_own > 0) & (den > 0), (b - a) / np.where(den > 0, den, 1.0), 0.0)
    return s


def _quality(s: np.ndarray) -> float:
    sd = float(np.std(s))
    return float(np.mean(s)) / sd if sd > 0 else 0.0


def _features(c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    x = np.sqrt(np.clip((1.0 - c) / 2.0, 0.0, None))
    sq = np.sum(x * x, axis=1)
    dist = np.sqrt(np.clip(sq[:, None] + sq[None, :] - 2.0 * x @ x.T, 0.0, None))
    np.fill_diagonal(dist, 0.0)
    return x, dist


def _onc_base(c: np.ndarray, max_k: int, n_init: int, rng: np.random.Generator) -> OncResult:
    n = c.shape[0]
    if n <= 2:
        return OncResult(n_clusters=n, labels=np.arange(n), quality=0.0)
    x, dist = _features(c)
    best = OncResult(n_clusters=1, labels=np.zeros(n, dtype=int), quality=-math.inf)
    for _ in range(n_init):
        for k in range(2, min(max_k, n - 1) + 1):
            lab = _kmeans(x, k, rng)
            q = _quality(silhouette(dist, lab))
            if q > best.quality:
                best = OncResult(n_clusters=int(np.unique(lab).size), labels=lab, quality=q)
    _, relab = np.unique(best.labels, return_inverse=True)
    return OncResult(n_clusters=best.n_clusters, labels=relab, quality=best.quality)


def _cluster_qualities(dist: np.ndarray, labels: np.ndarray) -> np.ndarray:
    s = silhouette(dist, labels)
    return np.array([_quality(s[labels == j]) for j in range(labels.max() + 1)])


def onc(c: np.ndarray, max_k: int | None = None, n_init: int = 5, seed: int = 0, depth: int = 3) -> OncResult:
    """ONC (Lopez de Prado and Lewis 2019) on a correlation matrix; N_eff = number of clusters.

    For n <= 2 every trial is its own cluster. max_k defaults to n - 1. The clusters whose silhouette
    quality is below the mean cluster quality are re-clustered (recursively, ``depth`` levels) and the new
    partition is kept when its mean cluster quality is not lower.
    """
    arr = _check_corr(c)
    if isinstance(n_init, bool) or not isinstance(n_init, int) or n_init < 1:
        raise NeffInputError(f"n_init {n_init!r} must be an int >= 1")
    rng = np.random.default_rng(seed)
    return _onc_top(arr, max_k or arr.shape[0] - 1, n_init, rng, depth)


def _onc_top(c: np.ndarray, max_k: int, n_init: int, rng: np.random.Generator, depth: int) -> OncResult:
    base = _onc_base(c, max_k, n_init, rng)
    if depth <= 0 or base.n_clusters < 3 or c.shape[0] <= 2:
        return base
    _, dist = _features(c)
    cq = _cluster_qualities(dist, base.labels)
    redo = np.flatnonzero(cq < cq.mean())
    if redo.size <= 1:
        return base
    members = np.flatnonzero(np.isin(base.labels, redo))
    sub = _onc_top(c[np.ix_(members, members)], max_k, n_init, rng, depth - 1)
    labels = base.labels.copy()
    keep = [j for j in range(base.n_clusters) if j not in set(redo.tolist())]
    remap = {old: new for new, old in enumerate(keep)}
    labels = np.array([remap.get(int(lab), -1) for lab in labels])
    labels[members] = sub.labels + len(keep)
    new_q = float(_cluster_qualities(dist, labels).mean())
    if new_q < float(cq.mean()):
        return base
    return OncResult(
        n_clusters=int(labels.max() + 1), labels=labels, quality=_quality(silhouette(dist, labels))
    )


# --------------------------------------------------------------------------- all estimators


def summarize(
    c: np.ndarray, n_draws: int = MIN_DRAWS, seed: int = 0, onc_max_k: int | None = None, onc_n_init: int = 5
) -> NeffSummary:
    """Every estimator on one correlation matrix (repaired to PSD first)."""
    arr = nearest_psd(_check_corr(c))
    lam = eigenvalues(arr)
    me = max_equivalent_n(arr, n_draws=n_draws, seed=seed)
    cl = onc(arr, max_k=onc_max_k, n_init=onc_n_init, seed=seed)
    return NeffSummary(
        n=int(arr.shape[0]),
        onc=cl.n_clusters,
        nyholt=nyholt(lam),
        li_ji=li_ji(lam),
        galwey=galwey(lam),
        participation=participation_ratio(lam),
        max_quantile=me.n_quantile,
        max_mean=me.n_mean,
    )
