"""R5, the power gate of a confirmation read (rule R5).

R4-t: t_conf = (q(1 - alpha_j / (k g)) + z_b) k_a with g = 1.5, computed as pfb.analysis.power.min_edge
computes t_alpha: the same K factor (_sd_factor at z_conf / sqrt(T - 1), compound-Poisson daily moments), the
same c -> edge step as pfb.analysis.power._edge_cents but in exact arithmetic from the float t_conf
(exact_edge_cents), T = max(2, round(252 Y)), Y = W's length in years. Equal to
pfb.analysis.gate_v2.confirm_min_edge at guard 1.5 except where the edge lies within float rounding of an
integer.

R4-e: the target edge mu / s must reach f t_e(alpha_j / k) / sqrt(n_W), t_e the root of
Phi((t^2/2 - A) / t) + exp(A) Phi(-(t^2/2 + A) / t) = 0.80, A = ln(k / alpha_j), f from the f table (ftable).
The minimum edge in cents is ceil(that ratio x s), taken exactly from the float ratio (ratio_edge_cents);
passed is an integer comparison. Replay (pfb.registry.confirmr5) re-derives both integer decisions from the
RECORDED floats with these two functions.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

from pfb.analysis.power import (
    MIN_DAYS,
    NORMAL_RAW_KURTOSIS,
    TRADING_DAYS_PER_YEAR,
    _check_inputs,
    _check_shape,
    _sd_factor,
)
from pfb.confirm import constants
from pfb.confirm._checks import check_int, exact_positive
from pfb.confirm.errors import BAD_NUMBER, F_OUTSIDE_GRID, R5_POWER_SHORT, ROOT_NOT_BRACKETED, ConfirmError
from pfb.confirm.ftable import FTable, f_table_sha256, load_f_table, lookup_f
from pfb.confirm.levels import member_level as level_of
from pfb.confirm.levels import r4t_member_threshold, require_r4t_region
from pfb.metrics.stats import norm_cdf, norm_ppf

T_LOW = 1e-9  # bracket of the crossing root: crossing -> 0 as t -> 0
T_HIGH = 50.0
BISECTION_STEPS = 200


def live_f_table_sha256() -> str:
    """The identity of the f table in force (pfb.confirm.ftable.f_table_sha256 of constants.F_TABLE_ROWS)."""
    return f_table_sha256(constants.F_TABLE_ROWS)


# ------------------------------------------------------------------------------------------------ t_e
def crossing_probability(t: float, a: float) -> float:
    """Phi((t^2/2 - A) / t) + exp(A) Phi(-(t^2/2 + A) / t): drift-t Brownian motion crossing A by time 1."""
    if t <= 0.0:
        return 0.0
    return norm_cdf((t * t / 2.0 - a) / t) + math.exp(a) * norm_cdf(-(t * t / 2.0 + a) / t)


def t_e(level: Fraction) -> float:
    """The root t of crossing_probability(t, ln(1 / level)) = POWER by bisection, 0 < level < 1."""
    if not isinstance(level, Fraction) or not 0 < level < 1:
        raise ConfirmError(BAD_NUMBER, f"level {level!r} must be a Fraction strictly inside (0, 1)")
    a = math.log(level.denominator) - math.log(level.numerator)
    lo, hi = T_LOW, T_HIGH
    if not crossing_probability(lo, a) < constants.POWER <= crossing_probability(hi, a):
        raise ConfirmError(ROOT_NOT_BRACKETED, f"no root of the crossing equation in [{lo}, {hi}] at A {a}")
    for _ in range(BISECTION_STEPS):
        mid = (lo + hi) / 2.0
        if crossing_probability(mid, a) < constants.POWER:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


# ------------------------------------------------------------------------------------------------ R4-t
def r4t_days(years: float) -> int:
    """T = max(2, round(252 Y)) (min_edge's day count)."""
    return max(MIN_DAYS, round(TRADING_DAYS_PER_YEAR * years))


def r4t_expected_trades(trades_per_year: float, years: float) -> float:
    """n = trades_per_year x Y, one IEEE product (min_edge's expected trades; replay recomputes it)."""
    return trades_per_year * years


def exact_edge_cents(t: float, expected_trades: float, days: int, trade_sd_cents: int) -> int | None:
    """Min_edge's ceil(c s / sqrt(1 - c^2)), c = t / sqrt(n (T - 1) / T), in EXACT
    arithmetic from the floats t and n taken as exact fractions: the smallest integer e >= 0 with
    e^2 >= c^2 s^2 / (1 - c^2); None when c^2 >= 1 (undetectable). It differs from the float figure only
    where c s / sqrt(1 - c^2) lies within float rounding of an integer."""
    t_x, n_x = Fraction(t), Fraction(expected_trades)
    if t_x < 0 or n_x <= 0 or days < MIN_DAYS:
        raise ConfirmError(BAD_NUMBER, f"edge inputs t {t!r}, n {expected_trades!r}, T {days!r} are invalid")
    c2 = t_x * t_x * days / (n_x * (days - 1))
    if c2 >= 1:
        return None
    x2 = c2 * trade_sd_cents * trade_sd_cents / (1 - c2)
    edge = math.isqrt(x2.numerator // x2.denominator)
    while edge * edge < x2:
        edge += 1
    return edge


@dataclass(frozen=True)
class R4tPower:
    """R5 for an R4-t read. A None min edge means undetectable: passed is False."""

    j: int
    k: int
    member_level: Fraction
    guard: Fraction
    z_conf: float
    k_a: float
    t_conf: float
    days: int
    expected_trades: float
    min_edge_cents: int | None
    target_edge_cents: int
    passed: bool


def r4t_min_edge(
    *,
    j: int,
    k: int,
    trades_per_year: float,
    trade_sd_cents: int,
    years: float,
    target_edge_cents: int,
    trade_skew: float = 0.0,
    trade_kurtosis: float = NORMAL_RAW_KURTOSIS,
) -> R4tPower:
    """R5, R4-t: the minimum net edge per trade (cents) at power 0.80 and level alpha_j / (1.5 k)."""
    require_r4t_region(j, k)
    check_int("target_edge_cents", target_edge_cents, 0)
    try:
        _check_inputs(trades_per_year, trade_sd_cents, years, 1, target_edge_cents)
        _check_shape(trade_skew, trade_kurtosis)
    except ValueError as exc:
        raise ConfirmError(BAD_NUMBER, str(exc)) from exc
    days = r4t_days(years)
    expected_trades = r4t_expected_trades(trades_per_year, years)
    lam = trades_per_year / TRADING_DAYS_PER_YEAR
    g3 = trade_skew / math.sqrt(lam)
    g4 = NORMAL_RAW_KURTOSIS + trade_kurtosis / lam
    z_conf = norm_ppf(1.0 - float(r4t_member_threshold(j, k))) + norm_ppf(constants.POWER)
    k_a = _sd_factor(z_conf / math.sqrt(days - 1), g3, g4)
    t_conf = z_conf * k_a
    edge = exact_edge_cents(t_conf, expected_trades, days, trade_sd_cents)
    return R4tPower(
        j=j,
        k=k,
        member_level=level_of(j, k),
        guard=constants.GUARD_T,
        z_conf=z_conf,
        k_a=k_a,
        t_conf=t_conf,
        days=days,
        expected_trades=float(expected_trades),
        min_edge_cents=edge,
        target_edge_cents=target_edge_cents,
        passed=edge is not None and target_edge_cents >= edge,
    )


# ------------------------------------------------------------------------------------------------ R4-e
@dataclass(frozen=True)
class R4ePower:
    """R5 for an R4-e read: required mu / s, its cents at s, and the f cell used."""

    j: int
    k: int
    member_level: Fraction
    a: float
    t_e: float
    f: Fraction
    loss_ratio: Fraction
    expected_trades: Fraction
    required_ratio: float
    min_edge_cents: int
    target_edge_cents: int
    passed: bool


def r4e_min_edge(
    *,
    j: int,
    k: int,
    mu_cents: int,
    s_cents: int,
    l_cents: int,
    expected_trades: int | float | Fraction,
    table: FTable | None = None,
    trade_dates: int | None = None,
    f: Fraction | None = None,
) -> R4ePower:
    """R5, R4-e: mu / s >= f t_e(alpha_j / k) / sqrt(n_W); f by the conservative lookup (default table).
    With trade_dates (W's trade dates as registration counts them), a read expecting more trades a date
    than the f table was simulated at is outside the grid. With f (the replay of a
    read registered under another f table) that factor is used and no table is looked up."""
    level = level_of(j, k)
    check_int("mu_cents", mu_cents, 1)
    check_int("s_cents", s_cents, 1)
    check_int("l_cents", l_cents, 1)
    n_w = exact_positive("expected_trades", expected_trades)
    if trade_dates is not None:
        require_simulated_density(n_w, trade_dates)
    loss_ratio = Fraction(l_cents, s_cents)
    if f is None:
        grid = table if table is not None else load_f_table(constants.F_TABLE_ROWS)
        f = lookup_f(grid, level, n_w, loss_ratio)
    else:
        f = exact_positive("f", f)
    te = t_e(level)
    required = float(f) * te / math.sqrt(float(n_w))
    min_edge_cents = ratio_edge_cents(required, s_cents)
    return R4ePower(
        j=j,
        k=k,
        member_level=level,
        a=math.log(level.denominator) - math.log(level.numerator),
        t_e=te,
        f=f,
        loss_ratio=loss_ratio,
        expected_trades=n_w,
        required_ratio=required,
        min_edge_cents=min_edge_cents,
        target_edge_cents=mu_cents,
        passed=mu_cents >= min_edge_cents,
    )


def ratio_edge_cents(required_ratio: float, s_cents: int) -> int:
    """ceil(required_ratio x s) with the float ratio taken as an exact fraction."""
    return math.ceil(Fraction(required_ratio) * s_cents)


def require_simulated_density(n_w: Fraction, trade_dates: int) -> None:
    """FOutsideGrid unless n_W / trade dates <= MAX_TRADES_PER_TRADE_DATE (compared in integers)."""
    check_int("trade_dates", trade_dates, 1)
    limit = constants.MAX_TRADES_PER_TRADE_DATE
    if n_w.numerator * limit.denominator > limit.numerator * trade_dates * n_w.denominator:
        raise ConfirmError(
            F_OUTSIDE_GRID,
            f"expected trades {n_w} over {trade_dates} trade dates of W exceed {limit} a date, the largest "
            "density the f table was simulated at",
        )


def require_power(result: R4tPower | R4ePower) -> None:
    """R5 at registration: refuse (R5PowerShort) unless the target edge reaches the read's minimum edge."""
    if not result.passed:
        raise ConfirmError(
            R5_POWER_SHORT,
            f"target edge {result.target_edge_cents} cents is under the read's minimum edge "
            f"{result.min_edge_cents} cents (None: undetectable) at read {result.j}, k {result.k}",
        )
