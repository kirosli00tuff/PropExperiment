"""The R4-e power factor f over a grid (rule R5).

Synthetic draws only. R4-e in per-trade sd units (s = 1): the registered edge d is the true
edge, lam = min(d, E2_FRACTION / Ls) with Ls = L / s, K_0 = 1, K_t = K_(t-1) max(0, 1 + lam x_t) over the
daily nets x_t, PASS iff K_t >= 1 / level on some date (sup form), a date with 1 + lam x_t <= 0 ends the read
as a FAIL (ruin). The read ends at PASS, at ruin or on the last date.

Common random numbers: the daily net with true edge d is x = d n + e, n the Poisson trade count of the
date and e the zero-mean sum of its trades (gate_sim.daily_net, unchanged, at mu 0; n is replayed from the
same generator state, since daily_net draws n first). One draw of (n, e) therefore serves every (level, f,
Ls) of a (shape, trades) pair; each cell's estimate keeps its exact marginal law, and cells are positively
correlated.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

import numpy as np
from numba import njit

from pfb.analysis import gate_sim as gs
from pfb.analysis import gate_stat as gst

E2_FRACTION = 0.5  # lam <= 1 / (2 L): R4-e's cap
LEVEL_DEN = 20  # alpha_j = 1 / (20 j (j + 1))
CHUNK_ELEMS = 2_000_000  # (lives x days) elements per drawn chunk
F80_STEP = Fraction(1, 100)  # f_80 is rounded UP to this step


class GateFGridInputError(ValueError):
    """An input of a gate_fgrid function is out of range."""


def member_level(j: int, k: int = 1) -> Fraction:
    """alpha_j / k = 1 / (20 j (j + 1) k), exact."""
    if not (isinstance(j, int) and isinstance(k, int) and j >= 1 and k >= 1):
        raise GateFGridInputError(f"j {j!r} and k {k!r} must be ints >= 1")
    return Fraction(1, LEVEL_DEN * j * (j + 1) * k)


def lam_rule(d: float, ls: float) -> float:
    """R4-e's lam in per-trade sd units: min(d, 0.5 / Ls)."""
    if not (math.isfinite(d) and d > 0.0 and math.isfinite(ls) and ls > 0.0):
        raise GateFGridInputError(f"d {d!r} and Ls {ls!r} must be finite and > 0")
    return min(d, E2_FRACTION / ls)


def target_edge(f: float, level: float, n_w: float) -> float:
    """d = f t_e(level) / sqrt(n_W), t_e of gate_stat (the root rule R5 names, A = ln(1 / level))."""
    if not (math.isfinite(f) and f > 0.0 and math.isfinite(n_w) and n_w > 0.0):
        raise GateFGridInputError(f"f {f!r} and n_W {n_w!r} must be finite and > 0")
    return f * gst.t_e_sup(level) / math.sqrt(n_w)


def draw_split(
    rng: np.random.Generator, shape: gs.TradeShape, trades_per_day: float, lives: int, days: int
) -> tuple[np.ndarray, np.ndarray]:
    """(n, e): the Poisson counts and the zero-mean daily nets of gate_sim.daily_net, so that
    daily_net(mu = d) equals d n + e for the same generator state."""
    state = rng.bit_generator.state
    n = rng.poisson(trades_per_day, size=(lives, days))
    rng.bit_generator.state = state
    e = gs.daily_net(rng, shape, trades_per_day, 0.0, lives, days)
    return n, e


@njit(cache=False)
def _sup_counts(
    n: np.ndarray, e: np.ndarray, d: np.ndarray, lam: np.ndarray, log_thr: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    lives, days = e.shape
    c = d.size
    passes = np.zeros(c, dtype=np.int64)
    ruins = np.zeros(c, dtype=np.int64)
    for i in range(lives):
        for k in range(c):
            lk = 0.0
            for t in range(days):
                y = 1.0 + lam[k] * (d[k] * n[i, t] + e[i, t])
                if y <= 0.0:
                    ruins[k] += 1
                    break
                lk += math.log(y)
                if lk >= log_thr[k]:
                    passes[k] += 1
                    break
    return passes, ruins


@dataclass(frozen=True)
class Bet:
    """One R4-e configuration on a (shape, trades) pair: true edge d, lam, PASS threshold 1 / level."""

    d: float
    lam: float
    level: float


def sup_counts(n: np.ndarray, e: np.ndarray, bets: Sequence[Bet]) -> tuple[np.ndarray, np.ndarray]:
    """Per bet: (lives that PASS, lives whose read ended by ruin) on x = d n + e."""
    if n.shape != e.shape or e.ndim != 2:
        raise GateFGridInputError("n and e must be (lives, days) arrays of one shape")
    if not bets:
        raise GateFGridInputError("no bets")
    for b in bets:
        if not (b.d >= 0.0 and b.lam > 0.0 and 0.0 < b.level < 1.0):
            raise GateFGridInputError(f"bad bet {b!r}")
    d = np.asarray([b.d for b in bets], dtype=float)
    lam = np.asarray([b.lam for b in bets], dtype=float)
    log_thr = np.asarray([math.log(1.0 / b.level) for b in bets], dtype=float)
    return _sup_counts(np.ascontiguousarray(n, dtype=np.float64), np.ascontiguousarray(e), d, lam, log_thr)


def simulate_block(
    shape: gs.TradeShape,
    trades_per_year: float,
    years: float,
    lives: int,
    seed: gst.Seed,
    bets: Sequence[Bet],
) -> dict[str, object]:
    """PASS and ruin counts per bet over `lives` lives of T = round(252 Y) dates."""
    days = gst.cell_days(years)
    if not (isinstance(lives, int) and lives >= 1):
        raise GateFGridInputError(f"lives {lives!r} must be an int >= 1")
    rng = np.random.default_rng(seed)
    passes = np.zeros(len(bets), dtype=np.int64)
    ruins = np.zeros(len(bets), dtype=np.int64)
    size = max(1, CHUNK_ELEMS // days)
    for start in range(0, lives, size):
        n, e = draw_split(rng, shape, trades_per_year / gst.TRADE_DAYS, min(size, lives - start), days)
        p, r = sup_counts(n, e, bets)
        passes += p
        ruins += r
    return {"lives": lives, "days": days, "passes": passes.tolist(), "ruins": ruins.tolist()}


def round_up(x: float) -> float:
    """x rounded UP to F80_STEP (a tolerance of 1e-9 keeps an exact grid value where it is)."""
    steps = math.ceil(Fraction(x) / F80_STEP - Fraction(1, 10**9))
    return float(steps * F80_STEP)


def f80(fs: Sequence[float], powers: Sequence[float], target: float = gst.POWER_TARGET) -> float | None:
    """The smallest f with power `target` by linear interpolation, rounded UP to 0.01; fs[0] when power at
    fs[0] already reaches it; None when no f in the grid does ("> fs[-1]")."""
    x = gst.crossing(list(fs), list(powers), target)
    return None if x is None else round_up(x)


def f80_worst(fs: Sequence[float], powers_by_shape: Sequence[Sequence[float]]) -> float | None:
    """The worst (largest) shape's f_80, from the unrounded crossings, rounded up; None if any shape has
    none."""
    if not powers_by_shape:
        raise GateFGridInputError("no shapes")
    xs = [gst.crossing(list(fs), list(p)) for p in powers_by_shape]
    if any(x is None for x in xs):
        return None
    return round_up(max(x for x in xs if x is not None))
