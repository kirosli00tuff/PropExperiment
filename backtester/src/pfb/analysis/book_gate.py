"""Book gate: pure functions on synthetic inputs; nothing here is live.

Design only. No caller in the runner, the registry or the CLI; no I/O, no clock, no
bar read. A book (docs/TRIALS.md section 8) is ONE test of the pooled daily net of its K members at one
contract each; this module gives that test's pieces:

- pool_daily: the members' daily nets (int cents) summed over the UNION of their trade dates, a member with
  no row on a date adding 0, exact in Python ints;
- book_t: the pooled series' own t (mean / (sd / sqrt(T)), sd with ddof 1). Because the test uses the pooled
  series' own variance, its size does not depend on the members' correlation; the correlation moves only the
  POWER (how large the pooled t is when the members have edges);
- pooled_t / effective_members: the closed forms. With member t_i = sqrt(T - 1) mu_i / sigma_i, dollar sds
  sigma and correlation matrix R: t_book = sum_i sigma_i t_i / sqrt(sigma' R sigma); for equal members
  t_book = t_one sqrt(k_eff) with k_eff = (sum sigma)^2 / (sigma' R sigma) = k / (1 + (k - 1) rho);
- measured_correlation / equivalent_rho / stated_rho_ok: the correlation measured on discovery data, the
  single rho that gives the same pooled variance (the figure clause 7's derived sd uses), and the check
  "stated at or above measured" compared in exact fractions after rounding the measured figure UP;
- t_present / t_confirm / bar: the pooled t the book must reach under (i) the present gate at N_live + K (the
  book's derived trades a year, TRIALS section 8 clause 5) and (ii) a draft confirmation read j at
  alpha_j = 0.05 / (j (j + 1)) with the book as ONE member (rules R3, R5); and the
  per-rule edge (sigma of net a trade) each of k equal members then needs;
- diluted_t / rules_needed: k rules of which r have an edge; the number of rules a given edge needs.

The t_confirm figure is recomputed here from pfb.metrics.stats and the K factor of pfb.analysis.power; the
figure of record is pfb.analysis.gate_v2's.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from pfb.analysis.power import (
    ALPHA,
    MIN_DAYS,
    NORMAL_RAW_KURTOSIS,
    POWER,
    TRADING_DAYS_PER_YEAR,
    _edge_cents,  # pyright: ignore[reportPrivateUsage]
    _sd_factor,  # pyright: ignore[reportPrivateUsage]
    min_edge,
)
from pfb.metrics.stats import norm_ppf

EDGE_READ_SD_CENTS = 10**8  # _edge_cents read at this sd gives the edge in sigma to 1e-8
RHO_SCALE = 10**6  # a measured correlation is rounded UP to a multiple of 1e-6 before the comparison
GATE_PRESENT = "present"
GATE_CONFIRM = "confirm"
DEFAULT_RULES_CAP = 5000


class BookInputError(ValueError):
    """An input of the book gate is out of range."""


@dataclass(frozen=True)
class PooledDaily:
    """The pooled book on the union of member trade dates: dates ascending (int yyyymmdd), the pooled net
    per date and each member's net per date (0 where the member has no row), all int cents."""

    dates: tuple[int, ...]
    net_cents: tuple[int, ...]
    member_net_cents: tuple[tuple[int, ...], ...]

    def total_cents(self) -> int:
        return sum(self.net_cents)


@dataclass(frozen=True)
class Gate:
    """GATE_PRESENT: the live gate t_dsr at n_live + k; GATE_CONFIRM: read j, members_in_read members."""

    kind: str
    n_live: int = 0
    j: int = 0
    members_in_read: int = 1


@dataclass(frozen=True)
class BookBar:
    """The bar a book of k equal members at correlation rho faces: the pooled t it must reach, the t each
    member must reach on its own, and the per-rule net edge per trade in sigma (None: undetectable)."""

    k: int
    rho: float
    gate: Gate
    trades_per_year: float
    years: float
    t_book: float
    t_member: float
    edge_sigma: float | None


# ------------------------------------------------------------------------------ pooling ----
def _member_map(member: Sequence[tuple[int, int]], index: int) -> dict[int, int]:
    out: dict[int, int] = {}
    for date, cents in member:
        for name, value in (("date", date), ("net", cents)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise BookInputError(f"member {index + 1}: {name} {value!r} must be an int")
        if date in out:
            raise BookInputError(f"member {index + 1}: trade date {date} appears twice")
        out[date] = cents
    return out


def pool_daily(members: Sequence[Sequence[tuple[int, int]]]) -> PooledDaily:
    """Sum the members' (trade_date, net_cents) rows over the union of their dates, exactly in int cents."""
    if len(members) < 1:
        raise BookInputError("a book needs at least one member")
    maps = [_member_map(m, i) for i, m in enumerate(members)]
    dates = tuple(sorted(set().union(*(m.keys() for m in maps))))
    per_member = tuple(tuple(m.get(d, 0) for d in dates) for m in maps)
    pooled = tuple(sum(col) for col in zip(*per_member, strict=True)) if dates else ()
    return PooledDaily(dates=dates, net_cents=pooled, member_net_cents=per_member)


def book_t(net_cents: Sequence[int] | np.ndarray) -> float:
    """The pooled series' own t: mean / (sd / sqrt(T)), sd with ddof 1; refuses T < 2 or a zero sd."""
    x = np.asarray(net_cents, dtype=np.float64)
    if x.ndim != 1 or x.shape[0] < MIN_DAYS:
        raise BookInputError("book_t needs a 1-d series of at least two days")
    sd = float(x.std(ddof=1))
    if sd == 0.0:
        raise BookInputError("book_t: the pooled series has a zero sd")
    return float(x.mean()) / (sd / math.sqrt(x.shape[0]))


def book_t_many(paths: np.ndarray) -> np.ndarray:
    """book_t of each row of a (paths, days) array (simulation helper)."""
    sd = paths.std(axis=1, ddof=1)
    return paths.mean(axis=1) / (sd / math.sqrt(paths.shape[1]))


# --------------------------------------------------------------------------- closed forms ----
def _corr_matrix(corr: Sequence[Sequence[float]] | np.ndarray, k: int) -> np.ndarray:
    r = np.asarray(corr, dtype=np.float64)
    if r.shape != (k, k) or not np.allclose(r, r.T) or not np.allclose(np.diag(r), 1.0):
        raise BookInputError(f"corr must be a symmetric {k} x {k} matrix with a unit diagonal")
    return r


def equicorrelation(k: int, rho: float) -> np.ndarray:
    """The k x k matrix with 1 on the diagonal and rho elsewhere."""
    if k < 1 or not -1.0 / max(k - 1, 1) <= rho <= 1.0:
        raise BookInputError(f"no valid equicorrelation matrix for k {k}, rho {rho}")
    return np.full((k, k), rho) + (1.0 - rho) * np.eye(k)


def pooled_variance(sds: Sequence[float], corr: Sequence[Sequence[float]] | np.ndarray) -> float:
    """sigma' R sigma: the variance of the pooled daily net at one contract each."""
    s = np.asarray(sds, dtype=np.float64)
    if s.ndim != 1 or s.shape[0] < 1 or np.any(s <= 0):
        raise BookInputError("sds must be a non-empty list of positive numbers")
    return float(s @ _corr_matrix(corr, s.shape[0]) @ s)


def effective_members(sds: Sequence[float], corr: Sequence[Sequence[float]] | np.ndarray) -> float:
    """k_eff = (sum sigma)^2 / (sigma' R sigma); k / (1 + (k - 1) rho) for equal members."""
    return float(np.sum(sds)) ** 2 / pooled_variance(sds, corr)


def pooled_t(member_t: Sequence[float], sds: Sequence[float],
             corr: Sequence[Sequence[float]] | np.ndarray) -> float:  # fmt: skip
    """t_book = sum_i sigma_i t_i / sqrt(sigma' R sigma) (each t_i = sqrt(T - 1) mu_i / sigma_i)."""
    if len(member_t) != len(sds):
        raise BookInputError("one member t per member sd")
    weighted = float(np.dot(np.asarray(sds, dtype=np.float64), np.asarray(member_t, dtype=np.float64)))
    return weighted / math.sqrt(pooled_variance(sds, corr))


def pooled_t_from_moments(means: Sequence[float], sds: Sequence[float],
                          corr: Sequence[Sequence[float]] | np.ndarray, days: int) -> float:  # fmt: skip
    """The general form from member daily means and sds: sqrt(T - 1) sum mu / sqrt(sigma' R sigma)."""
    if days < MIN_DAYS:
        raise BookInputError(f"days {days} must be >= {MIN_DAYS}")
    return math.sqrt(days - 1) * float(np.sum(means)) / math.sqrt(pooled_variance(sds, corr))


def member_t_needed(t_book: float, k: int, rho: float) -> float:
    """Equal members: each must reach t_book sqrt((1 + (k - 1) rho) / k) on its own."""
    if k < 1 or not 0.0 <= rho <= 1.0:
        raise BookInputError(f"k {k} must be >= 1 and rho {rho} in [0, 1]")
    return t_book * math.sqrt((1.0 + (k - 1) * rho) / k)


def diluted_t(t_one: float, k: int, r: int, rho: float) -> float:
    """k equal-sd members, r at member t t_one, k - r with none: r t_one / sqrt(k (1 + (k - 1) rho))."""
    if not 0 <= r <= k or k < 1 or not 0.0 <= rho <= 1.0:
        raise BookInputError(f"need 0 <= r <= k, k >= 1, 0 <= rho <= 1; got k {k}, r {r}, rho {rho}")
    return r * t_one / math.sqrt(k * (1.0 + (k - 1) * rho))


# --------------------------------------------------------------------------- correlation ----
def measured_correlation(series: Sequence[Sequence[float]] | np.ndarray) -> np.ndarray:
    """Pearson correlation of aligned member (or tie-group) daily nets, one row per member."""
    x = np.asarray(series, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] < 2 or x.shape[1] < 3:
        raise BookInputError("measured_correlation needs at least two aligned series of three days")
    if np.any(x.std(axis=1) == 0):
        raise BookInputError("a series with a zero sd has no correlation")
    return np.atleast_2d(np.corrcoef(x))


def equivalent_rho(sds: Sequence[float], corr: Sequence[Sequence[float]] | np.ndarray) -> float:
    """The single rho that gives the same pooled variance: (sigma'R sigma - sum sigma^2) /
    ((sum sigma)^2 - sum sigma^2), the sd-weighted mean off-diagonal correlation (clause 7's rho)."""
    s = np.asarray(sds, dtype=np.float64)
    if s.shape[0] < 2:
        raise BookInputError("equivalent_rho needs at least two members")
    own = float(np.sum(s * s))
    return (pooled_variance(sds, corr) - own) / (float(np.sum(s)) ** 2 - own)


def stated_rho_ok(stated: float | Fraction, measured: float) -> bool:
    """the stated member_correlation is at or above the measured one. The measured float
    is rounded UP to a multiple of 1 / RHO_SCALE and compared in exact fractions; a stated float is read as
    the decimal it prints as (the figure its author wrote in the book file)."""
    if not math.isfinite(measured):
        raise BookInputError(f"measured correlation {measured!r} must be finite")
    measured_up = Fraction(math.ceil(Fraction(measured) * RHO_SCALE), RHO_SCALE)
    stated_exact = stated if isinstance(stated, Fraction) else Fraction(repr(float(stated)))
    return stated_exact >= measured_up


# ------------------------------------------------------------------------------- the bar ----
def _days(years: float) -> int:
    return max(MIN_DAYS, round(TRADING_DAYS_PER_YEAR * years))


def confirm_level(j: int, members_in_read: int = 1) -> float:
    """Draft R3: a member of read j is tested at alpha / (j (j + 1)) / k (a book is one member)."""
    if j < 1 or members_in_read < 1:
        raise BookInputError(f"j {j} and members_in_read {members_in_read} must be >= 1")
    return ALPHA / (j * (j + 1)) / members_in_read


def t_confirm(j: int, trades_per_year: float, years: float, *, members_in_read: int = 1,
              trade_skew: float = 0.0, trade_kurtosis: float = NORMAL_RAW_KURTOSIS) -> float:  # fmt: skip
    """Draft R5: (q(1 - alpha_j / k) + q(0.80)) K, K at the test's own Sharpe as min_edge takes t_alpha."""
    lam = trades_per_year / TRADING_DAYS_PER_YEAR
    g3 = trade_skew / math.sqrt(lam)
    g4 = NORMAL_RAW_KURTOSIS + trade_kurtosis / lam
    q = norm_ppf(1.0 - confirm_level(j, members_in_read)) + norm_ppf(POWER)
    return q * _sd_factor(q / math.sqrt(_days(years) - 1), g3, g4)


def t_present(k: int, n_live: int, member_trades_per_year: float, years: float) -> float:
    """The live gate's t_dsr for a book of k members: N = n_live + k, the book's trades a year k m."""
    result = min_edge(trades_per_year=k * member_trades_per_year, trade_sd_cents=EDGE_READ_SD_CENTS,
                      years=years, n_trials=n_live + k)  # fmt: skip
    return result.t_dsr


def edge_of_t(t: float, trades_per_year: float, years: float) -> float | None:
    """The net edge per trade (sigma) whose expected t is t: min_edge's c -> edge step; None: undetectable."""
    cents = _edge_cents(t, trades_per_year * years, _days(years), EDGE_READ_SD_CENTS)
    return None if cents is None else cents / EDGE_READ_SD_CENTS


def t_of_edge(edge_sigma: float, trades_per_year: float, years: float) -> float:
    """The inverse: t = sqrt(n (T - 1) / T) d / sqrt(1 + d^2) for one member of m trades a year."""
    days = _days(years)
    return math.sqrt(trades_per_year * years * (days - 1) / days) * edge_sigma / math.sqrt(1 + edge_sigma**2)


def gate_t(gate: Gate, k: int, member_trades_per_year: float, years: float) -> float:
    """The pooled t a book of k members (m trades a year each) must reach under the gate."""
    if gate.kind == GATE_PRESENT:
        return t_present(k, gate.n_live, member_trades_per_year, years)
    if gate.kind == GATE_CONFIRM:
        return t_confirm(gate.j, k * member_trades_per_year, years, members_in_read=gate.members_in_read)
    raise BookInputError(f"gate kind {gate.kind!r} must be {GATE_PRESENT!r} or {GATE_CONFIRM!r}")


def bar(k: int, rho: float, gate: Gate, member_trades_per_year: float, years: float) -> BookBar:
    """The bar for k equal members at correlation rho: pooled t, member t and per-rule edge (sigma)."""
    t_book = gate_t(gate, k, member_trades_per_year, years)
    t_member = member_t_needed(t_book, k, rho)
    return BookBar(k=k, rho=rho, gate=gate, trades_per_year=member_trades_per_year, years=years,
                   t_book=t_book, t_member=t_member,
                   edge_sigma=edge_of_t(t_member, member_trades_per_year, years))  # fmt: skip


def edge_clause7(t_book: float, k: int, rho: float, member_trades_per_year: float,
                 years: float) -> float | None:  # fmt: skip
    """The same per-rule edge by the registered route (clauses 5 and 7): min_edge's step at the book's
    derived m = k m_i and sd s sqrt(1 + (k - 1) rho), read back per member. It adds the edge's own square
    once for the book where the direct route adds it per member, so it differs slightly for large edges."""
    d_book = edge_of_t(t_book, k * member_trades_per_year, years)
    return None if d_book is None else d_book * math.sqrt(1.0 + (k - 1) * rho)


def rules_needed(edge_sigma: float, rho: float, gate: Gate, member_trades_per_year: float, years: float,
                 cap: int = DEFAULT_RULES_CAP) -> int | None:  # fmt: skip
    """The smallest k of equal members at the edge whose expected pooled t reaches the gate; None up to cap
    (with rho > 0 the pooled t never exceeds t_one / sqrt(rho))."""
    t_one = t_of_edge(edge_sigma, member_trades_per_year, years)
    for k in range(1, cap + 1):
        if t_one * math.sqrt(k / (1.0 + (k - 1) * rho)) >= gate_t(gate, k, member_trades_per_year, years):
            return k
    return None


def table(ks: Sequence[int], rhos: Sequence[float], gate: Gate, member_trades_per_year: float,
          years: float) -> Mapping[tuple[int, float], BookBar]:  # fmt: skip
    """bar() over a grid of k and rho."""
    return {(k, rho): bar(k, rho, gate, member_trades_per_year, years) for k in ks for rho in rhos}


def simulate_book_t(rng: np.random.Generator, *, member_means: Sequence[float], sds: Sequence[float],
                    corr: Sequence[Sequence[float]] | np.ndarray, days: int, paths: int) -> np.ndarray:
    """book_t of `paths` synthetic pooled books: member daily nets normal with mean mu_i, sd sigma_i and
    correlation R, pooled at one contract each (a synthetic check of the closed forms, not a trade model)."""
    k = len(sds)
    chol = np.linalg.cholesky(_corr_matrix(corr, k))
    shocks = rng.standard_normal((paths, days, k))
    members = shocks @ chol.T * np.asarray(sds) + np.asarray(member_means)
    return book_t_many(members.sum(axis=2))
