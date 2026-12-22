"""The confirmation gate as pure functions (the live code is pfb.confirm).

No I/O, no clock, no registry read. The live helpers are imported, never copied: pfb.analysis.power
(_sd_factor, _edge_cents, the input checks and constants) and pfb.metrics.stats (bracket, norm_ppf,
norm_cdf, moments, probabilistic_sharpe_ratio, unit_stats).

R3     alpha_j = alpha / (j (j + 1)); R3-cap alpha / M with read M + 1 refused; R3-recycle (fallback):
       level_j = alpha_j + level_{j-1} when every member of read j - 1 passed, else alpha_j.
       Members of a read of k are tested at level / k (Bonferroni inside the read); with a guard g >= 1
       (read_outcome, confirm_min_edge; default 1) a member passes at p <= level / (k g) (R4-t, R5).
R4     P1 = 1 - PSR(0) with the series' own (population) skew and raw kurtosis, T = len(series);
       P2 = unit_stats(x, lags=5)["p"]; P3 = max. A series where a p cannot be computed
       (sd 0, or the PSR variance term <= 0) gets p = 1.0 for that statistic: it cannot pass
       (the rule text is silent on it).
R5     t_conf = (q(1 - level / (k g)) + z_b) K(z_conf / sqrt(T - 1)), K, g3, g4 and the c -> edge step
       exactly as power.min_edge computes t_alpha (alpha rule 2); at level 0.05, k = 1 and g = 1 it IS
       min_edge_cents_alpha.
Lever0 q((1 - alpha)^(1/N)), the 95 % quantile of the largest of N independent null z-scores.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass

from pfb.analysis.power import (
    ALPHA,
    MIN_DAYS,
    NORMAL_RAW_KURTOSIS,
    POWER,
    TRADING_DAYS_PER_YEAR,
    _check_inputs,
    _check_shape,
    _edge_cents,
    _sd_factor,
)
from pfb.metrics.stats import bracket, moments, norm_cdf, norm_ppf, probabilistic_sharpe_ratio, unit_stats

NW_LAGS = 5  # R4: unit_stats(x, lags=5)
DEGENERATE_P = 1.0  # a p-value that cannot be computed is never a PASS

__all__ = [
    "ALPHA",
    "ConfirmPower",
    "GateInputError",
    "MemberPValues",
    "confirm_min_edge",
    "familywise_quantile",
    "level_cap",
    "level_r3",
    "member_level",
    "member_pvalues",
    "present_rule_size_independent",
    "read_outcome",
    "recycle_levels",
]


class GateInputError(ValueError):
    """An input of a gate v2 function is out of range."""


def _check_index(name: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise GateInputError(f"{name} {value!r} must be an int >= 1")
    return value


def _check_guard(value: object) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, int | float)
        or not math.isfinite(value)
        or value < 1.0
    ):
        raise GateInputError(
            f"guard {value!r} must be a finite number >= 1 (the member threshold is level / (k guard))"
        )
    return float(value)


def _check_level(name: str, value: object) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, int | float)
        or not math.isfinite(value)
        or not 0.0 < value < 1.0
    ):
        raise GateInputError(f"{name} {value!r} must be a number strictly inside (0, 1)")
    return float(value)


# --------------------------------------------------------------------------------------------- R3 levels


def level_r3(j: int, alpha: float = ALPHA) -> float:
    """R3: alpha / (j (j + 1)); the sum over j = 1..J is alpha J / (J + 1) < alpha."""
    _check_index("j", j)
    _check_level("alpha", alpha)
    return alpha / (j * (j + 1))


def level_cap(j: int, m_cap: int, alpha: float = ALPHA) -> float:
    """R3-cap: alpha / M for read j <= M; read M + 1 and later are refused (GateInputError)."""
    _check_index("j", j)
    _check_index("m_cap", m_cap)
    _check_level("alpha", alpha)
    if j > m_cap:
        raise GateInputError(f"read {j} refused: the cap is {m_cap} reads")
    return alpha / m_cap


def recycle_levels(all_passed: Sequence[bool], alpha: float = ALPHA) -> tuple[float, ...]:
    """R3-recycle: levels of reads 1..len(all_passed) + 1, read i's level from the outcomes of reads < i.

    all_passed[i - 1] is True when every member of read i passed. Read j is tested at alpha_j plus the level
    read j - 1 was TESTED at (itself possibly recycled) when read j - 1 passed whole; else at alpha_j."""
    levels = [level_r3(1, alpha)]
    for j, passed in enumerate(all_passed, start=2):
        if not isinstance(passed, bool):
            raise GateInputError(f"outcome of read {j - 1} {passed!r} must be a bool")
        levels.append(level_r3(j, alpha) + (levels[-1] if passed else 0.0))
    return tuple(levels)


def member_level(read_level: float, k: int) -> float:
    """R3: each of the k members of a read is tested at read_level / k."""
    _check_level("read_level", read_level)
    _check_index("k", k)
    return read_level / k


def read_outcome(
    pvalues: Sequence[float], read_level: float, *, guard: float = 1.0
) -> tuple[tuple[bool, ...], bool]:
    """R3 and R4: (member PASS flags, every member passed); PASS iff p <= read_level / (k guard).

    guard >= 1 (R4-t: 1.5); the default 1 is plain Bonferroni inside the read. A guard below 1 or not
    finite raises GateInputError (a ValueError)."""
    g = _check_guard(guard)
    if len(pvalues) == 0:
        raise GateInputError("a read names k >= 1 members")
    lvl = member_level(read_level, len(pvalues)) / g
    for p in pvalues:
        if not math.isfinite(p) or not 0.0 <= p <= 1.0:
            raise GateInputError(f"p-value {p!r} must lie in [0, 1]")
    flags = tuple(p <= lvl for p in pvalues)
    return flags, all(flags)


# --------------------------------------------------------------------------------------------- R5 power


@dataclass(frozen=True)
class ConfirmPower:
    """R5 at one read. A None edge means undetectable: the read is refused whatever the target."""

    read_level: float
    k: int
    member_level: float
    z_conf: float
    k_a: float
    t_conf: float
    days: int
    expected_trades: float
    min_edge_cents: int | None
    target_edge_cents: int | None
    passed: bool | None

    def to_json(self) -> dict[str, object]:
        """JSON-ready dict."""
        return asdict(self)


def confirm_min_edge(
    *,
    read_level: float,
    k: int,
    trades_per_year: float,
    trade_sd_cents: int,
    years: float,
    trade_skew: float = 0.0,
    trade_kurtosis: float = NORMAL_RAW_KURTOSIS,
    target_edge_cents: int | None = None,
    guard: float = 1.0,
) -> ConfirmPower:
    """R5: the minimum net edge per trade (cents) a confirmation read can detect at power 0.80.

    The critical value is q(1 - read_level / (k guard)) + z_b, guard >= 1 (R5: 1.5); the default 1 is
    the unguarded form. The returned member_level is read_level / k (before the guard); z_conf carries
    the guard. A guard below 1 or not finite raises GateInputError (a ValueError)."""
    g = _check_guard(guard)
    lvl = member_level(read_level, k)
    _check_inputs(trades_per_year, trade_sd_cents, years, 1, target_edge_cents)
    _check_shape(trade_skew, trade_kurtosis)
    days = max(MIN_DAYS, round(TRADING_DAYS_PER_YEAR * years))
    expected_trades = trades_per_year * years
    lam = trades_per_year / TRADING_DAYS_PER_YEAR
    g3 = trade_skew / math.sqrt(lam)
    g4 = NORMAL_RAW_KURTOSIS + trade_kurtosis / lam
    z_conf = norm_ppf(1.0 - lvl / g) + norm_ppf(POWER)
    k_a = _sd_factor(z_conf / math.sqrt(days - 1), g3, g4)
    t_conf = z_conf * k_a
    edge = _edge_cents(t_conf, expected_trades, days, trade_sd_cents)
    if edge is None:
        passed: bool | None = False
    elif target_edge_cents is None:
        passed = None
    else:
        passed = target_edge_cents >= edge
    return ConfirmPower(
        read_level=float(read_level),
        k=k,
        member_level=lvl,
        z_conf=z_conf,
        k_a=k_a,
        t_conf=t_conf,
        days=days,
        expected_trades=expected_trades,
        min_edge_cents=edge,
        target_edge_cents=target_edge_cents,
        passed=passed,
    )


# --------------------------------------------------------------------------------------------- R4 p-values


@dataclass(frozen=True)
class MemberPValues:
    """R4 candidates for one member's daily net series (every trade date of W, 0 on a day without a trade)."""

    n: int
    p1: float
    p2: float
    p3: float
    degenerate: bool


def _p1(series: Sequence[float]) -> float | None:
    mom = moments(series)
    if float(mom["sd"]) == 0.0:
        return None
    try:
        psr = probabilistic_sharpe_ratio(
            float(mom["sharpe"]), len(series), float(mom["skew"]), float(mom["kurtosis"])
        )
    except ValueError:
        return None
    return 1.0 - psr


def member_pvalues(series: Sequence[float]) -> MemberPValues:
    """P1 = 1 - PSR(0), P2 = unit_stats(x, lags=5)["p"], P3 = max; see the module docstring."""
    if len(series) < 2:
        raise GateInputError(f"a daily series needs at least 2 days, got {len(series)}")
    values = [float(v) for v in series]
    if not all(math.isfinite(v) for v in values):
        raise GateInputError("the daily series holds a non-finite value")
    p1 = _p1(values)
    p2_raw = unit_stats(values, lags=NW_LAGS)["p"]
    p2 = None if p2_raw is None else float(p2_raw)
    degenerate = p1 is None or p2 is None
    p1f = DEGENERATE_P if p1 is None else p1
    p2f = DEGENERATE_P if p2 is None else p2
    return MemberPValues(n=len(values), p1=p1f, p2=p2f, p3=max(p1f, p2f), degenerate=degenerate)


# --------------------------------------------------------------------------------------------- lever 0


def familywise_quantile(n_trials: int, alpha: float = ALPHA) -> float:
    """q((1 - alpha)^(1/N)): the z a single largest-of-N must clear for a family-wise alpha (Sidak)."""
    _check_index("n_trials", n_trials)
    _check_level("alpha", alpha)
    return norm_ppf((1.0 - alpha) ** (1.0 / n_trials))


def present_rule_size_independent(n_trials: int, alpha: float = ALPHA) -> float:
    """1 - Phi(b(N) + q(1 - alpha))^N: the false-pass rate of the present rule if all N trials are
    independent nulls (claim C0)."""
    _check_index("n_trials", n_trials)
    _check_level("alpha", alpha)
    return 1.0 - norm_cdf(bracket(n_trials) + norm_ppf(1.0 - alpha)) ** n_trials
