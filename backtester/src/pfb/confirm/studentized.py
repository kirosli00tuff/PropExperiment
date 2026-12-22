"""R4-t, the studentized form (rule R4).

p = max(1 - PSR(0), unit_stats(x, lags=5)["p"]) over the member's daily net (integer cents, every trade date
of W, 0 on a date without a trade), with the unchanged functions of pfb.metrics.stats: the same mathematics as
pfb.analysis.gate_v2.member_pvalues (p3). A p that cannot be computed (sd 0, or the PSR variance term <= 0)
is 1.0: it cannot pass. PASS iff p <= alpha_j / (1.5 k) AND realized trades in W >= the floor; refused
outside the region j (j + 1) k <= 6.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from pfb.confirm import constants
from pfb.confirm._checks import check_int, exact_positive, is_int
from pfb.confirm.errors import BAD_SERIES, R4T_TRADES_BELOW_FLOOR, ConfirmError
from pfb.confirm.levels import r4t_member_threshold, r4t_trade_floor, require_r4t_region
from pfb.metrics.stats import moments, probabilistic_sharpe_ratio, unit_stats

PASS = "PASS"
FAIL = "FAIL"
DEGENERATE_P = 1.0  # a p that cannot be computed is never a PASS
MIN_DATES = 2


@dataclass(frozen=True)
class StudentizedP:
    """P3 of one member's daily series: p = max(p_psr, p_unit)."""

    n: int
    p_psr: float
    p_unit: float
    p: float
    degenerate: bool


@dataclass(frozen=True)
class StudentizedResult:
    """An R4-t verdict of one member."""

    outcome: str
    pvalues: StudentizedP
    threshold: Fraction
    floor: int
    realized_trades: int
    p_passes: bool
    trades_pass: bool


def _check_series(series: Sequence[int]) -> list[float]:
    if len(series) < MIN_DATES:
        raise ConfirmError(BAD_SERIES, f"a daily series needs at least {MIN_DATES} dates, got {len(series)}")
    for value in series:
        if not is_int(value):
            raise ConfirmError(BAD_SERIES, f"net {value!r} must be an int (cents)")
    return [float(v) for v in series]


def _p_psr(values: list[float]) -> float | None:
    mom = moments(values)
    if float(mom["sd"]) == 0.0:
        return None
    try:
        psr = probabilistic_sharpe_ratio(
            float(mom["sharpe"]), len(values), float(mom["skew"]), float(mom["kurtosis"])
        )
    except ValueError:
        return None
    return 1.0 - psr


def studentized_p(series: Sequence[int]) -> StudentizedP:
    """P3 = max(1 - PSR(0), unit_stats(x, lags=5)["p"]); degenerate parts are 1.0."""
    values = _check_series(series)
    p_psr = _p_psr(values)
    p_unit_raw = unit_stats(values, lags=constants.NW_LAGS)["p"]
    p_unit = None if p_unit_raw is None else float(p_unit_raw)
    degenerate = p_psr is None or p_unit is None
    psr_f = DEGENERATE_P if p_psr is None else p_psr
    unit_f = DEGENERATE_P if p_unit is None else p_unit
    return StudentizedP(
        n=len(values), p_psr=psr_f, p_unit=unit_f, p=max(psr_f, unit_f), degenerate=degenerate
    )


def check_r4t_registration(j: int, k: int, expected_trades: int | float | Fraction) -> int:
    """Registration of an R4-t read: inside the region and expected trades in W >= the floor; returns it."""
    require_r4t_region(j, k)
    floor = r4t_trade_floor(j, k)
    if exact_positive("expected_trades", expected_trades) < floor:
        raise ConfirmError(
            R4T_TRADES_BELOW_FLOOR,
            f"expected trades in W {expected_trades!r} are under the floor {floor} (read {j}, k {k})",
        )
    return floor


def studentized_read(series: Sequence[int], j: int, k: int, realized_trades: int) -> StudentizedResult:
    """The R4-t verdict: PASS iff p <= alpha_j / (1.5 k) and realized trades >= the floor (exact compare)."""
    require_r4t_region(j, k)
    check_int("realized_trades", realized_trades, 0)
    floor = r4t_trade_floor(j, k)
    threshold = r4t_member_threshold(j, k)
    pvalues = studentized_p(series)
    p_passes = Fraction(pvalues.p) <= threshold
    trades_pass = realized_trades >= floor
    return StudentizedResult(
        outcome=PASS if p_passes and trades_pass else FAIL,
        pvalues=pvalues,
        threshold=threshold,
        floor=floor,
        realized_trades=realized_trades,
        p_passes=p_passes,
        trades_pass=trades_pass,
    )
