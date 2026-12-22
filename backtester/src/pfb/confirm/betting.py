"""R4-e, the betting form, in exact rational arithmetic (rule R4).

lam = min(mu / s^2, 1 / (2 L)) from the registered integers (cents), a reduced Fraction (per cent of net).
K_0 = 1, K_t = K_(t-1) max(0, 1 + lam x_t) over every trade date of W (x_t the date's net in integer cents,
0 on a date without a trade). PASS iff K_t >= threshold (20 j (j + 1) k) on some date; a date with
1 + lam x_t <= 0 is ruin (K stays 0, FAIL). The read ends on the PASS date, at ruin, or on W's last date.

The read can be fed one date at a time (start_read, step, finish) or whole (betting_read); both give the same
result. States and results are frozen: step returns a new state.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction

from pfb.confirm import constants
from pfb.confirm._checks import check_int, is_int
from pfb.confirm.errors import (
    BAD_NUMBER,
    BAD_SERIES,
    LAMBDA_MISMATCH,
    LOSS_BOUND_BELOW_COMPONENTS,
    LOSS_BOUND_BELOW_SIX_SD,
    LOSS_COMPONENTS_INCOMPLETE,
    READ_ENDED,
    ConfirmError,
)

PASS = "PASS"
FAIL = "FAIL"
REASON_PASS = "pass"
REASON_RUIN = "ruin"
REASON_WINDOW_END = "window_end"
BRANCH_EDGE = "edge"  # lam = mu / s^2
BRANCH_CAP = "cap"  # lam = 1 / (2 L) (also on a tie)


# ------------------------------------------------------------------------------------------------ L and lam
@dataclass(frozen=True)
class LossBoundDerivation:
    """How L was derived: free text, and the four integer components when declared (all or none)."""

    note: str
    stop_loss_cents: int | None = None
    max_trades_per_day: int | None = None
    gap_allowance_cents: int | None = None
    stressed_cost_cents: int | None = None

    def components(self) -> tuple[int | None, int | None, int | None, int | None]:
        """(stop loss, max trades a day, gap allowance, stressed cost), each None when not declared."""
        return (
            self.stop_loss_cents,
            self.max_trades_per_day,
            self.gap_allowance_cents,
            self.stressed_cost_cents,
        )


def _component_floor(derivation: LossBoundDerivation) -> int | None:
    """max_trades_per_day (stop + cost) + gap, or None when no component is declared."""
    parts = derivation.components()
    if all(p is None for p in parts):
        return None
    if any(p is None for p in parts):
        raise ConfirmError(
            LOSS_COMPONENTS_INCOMPLETE,
            "declare all four components of L (stop loss, max trades a day, gap allowance, stressed cost) "
            "or none",
        )
    stop = check_int("stop_loss_cents", derivation.stop_loss_cents, 0)
    trades = check_int("max_trades_per_day", derivation.max_trades_per_day, 1)
    gap = check_int("gap_allowance_cents", derivation.gap_allowance_cents, 0)
    cost = check_int("stressed_cost_cents", derivation.stressed_cost_cents, 0)
    return trades * (stop + cost) + gap


def check_loss_bound(l_cents: int, s_cents: int, derivation: LossBoundDerivation) -> None:
    """the registration checks: L >= 6 s, and L >= trades a day (stop + cost) + gap when declared."""
    check_int("l_cents", l_cents, 1)
    check_int("s_cents", s_cents, 1)
    if l_cents < constants.MIN_LOSS_BOUND_SDS * s_cents:
        raise ConfirmError(
            LOSS_BOUND_BELOW_SIX_SD,
            f"L {l_cents} cents is under {constants.MIN_LOSS_BOUND_SDS} x s = "
            f"{constants.MIN_LOSS_BOUND_SDS * s_cents} cents",
        )
    floor = _component_floor(derivation)
    if floor is not None and l_cents < floor:
        raise ConfirmError(
            LOSS_BOUND_BELOW_COMPONENTS,
            f"L {l_cents} cents is under max trades a day x (stop + stressed cost) + gap = {floor} cents",
        )


@dataclass(frozen=True)
class BettingLambda:
    """lam as a reduced Fraction, its stored integer pair, and which branch of the min was taken."""

    lam: Fraction
    lam_num: int
    lam_den: int
    branch: str


def betting_lambda(mu_cents: int, s_cents: int, l_cents: int) -> BettingLambda:
    """Lam = min(mu / s^2, 1 / (2 L)), exact; every input an int > 0."""
    check_int("mu_cents", mu_cents, 1)
    check_int("s_cents", s_cents, 1)
    check_int("l_cents", l_cents, 1)
    edge = Fraction(mu_cents, s_cents * s_cents)
    cap = Fraction(1, constants.LAMBDA_CAP_DIVISOR * l_cents)
    lam, branch = (cap, BRANCH_CAP) if cap <= edge else (edge, BRANCH_EDGE)
    return BettingLambda(lam=lam, lam_num=lam.numerator, lam_den=lam.denominator, branch=branch)


def register_betting(
    mu_cents: int, s_cents: int, l_cents: int, derivation: LossBoundDerivation
) -> BettingLambda:
    """Registration of an R4-e member: the checks on L, then lam."""
    check_loss_bound(l_cents, s_cents, derivation)
    return betting_lambda(mu_cents, s_cents, l_cents)


def verify_lambda(lam_num: int, lam_den: int, mu_cents: int, s_cents: int, l_cents: int) -> Fraction:
    """Verdict time: recompute lam and refuse (LambdaMismatch) unless the stored reduced pair equals it."""
    expected = betting_lambda(mu_cents, s_cents, l_cents)
    if (lam_num, lam_den) != (expected.lam_num, expected.lam_den):
        raise ConfirmError(
            LAMBDA_MISMATCH,
            f"stored lam {lam_num!r}/{lam_den!r} differs from the recomputed reduced "
            f"{expected.lam_num}/{expected.lam_den}",
        )
    return expected.lam


# ------------------------------------------------------------------------------------------------ the K path
@dataclass(frozen=True)
class BettingState:
    """The read so far. outcome is None while the read is open."""

    lam: Fraction
    threshold: int
    k_value: Fraction
    max_k: Fraction
    dates_used: int
    last_date: date | None
    outcome: str | None
    reason: str | None


@dataclass(frozen=True)
class BettingResult:
    """An ended R4-e read of one member."""

    outcome: str
    reason: str
    end_date: date
    final_k: Fraction
    max_k: Fraction
    max_k_float: float
    dates_used: int
    lam: Fraction
    threshold: int


def start_read(lam: Fraction, threshold: int) -> BettingState:
    """K_0 = 1 for a member with constant lam (a Fraction > 0) and PASS threshold (an int >= 1)."""
    if not isinstance(lam, Fraction) or lam <= 0:
        raise ConfirmError(BAD_NUMBER, f"lam {lam!r} must be a Fraction > 0")
    check_int("threshold", threshold, 1)
    one = Fraction(1)
    return BettingState(
        lam=lam,
        threshold=threshold,
        k_value=one,
        max_k=one,
        dates_used=0,
        last_date=None,
        outcome=None,
        reason=None,
    )


def _check_point(trade_date: object, net_cents: object, previous: date | None) -> date:
    if isinstance(trade_date, datetime) or not isinstance(trade_date, date):
        raise ConfirmError(BAD_SERIES, f"trade date {trade_date!r} must be a datetime.date")
    if previous is not None and trade_date <= previous:
        raise ConfirmError(BAD_SERIES, f"trade date {trade_date} is not after {previous}")
    if not is_int(net_cents):
        raise ConfirmError(BAD_SERIES, f"net {net_cents!r} on {trade_date} must be an int (cents)")
    return trade_date


def step(state: BettingState, trade_date: date, net_cents: int) -> BettingState:
    """Feed one trade date of W; returns the new state (the read may end on it)."""
    if state.outcome is not None:
        raise ConfirmError(READ_ENDED, f"the read ended on {state.last_date} ({state.reason})")
    _check_point(trade_date, net_cents, state.last_date)
    factor = 1 + state.lam * net_cents
    if factor <= 0:
        k_value, outcome, reason = Fraction(0), FAIL, REASON_RUIN
    else:
        k_value = state.k_value * factor
        passed = k_value >= state.threshold
        outcome, reason = (PASS, REASON_PASS) if passed else (None, None)
    return BettingState(
        lam=state.lam,
        threshold=state.threshold,
        k_value=k_value,
        max_k=max(state.max_k, k_value),
        dates_used=state.dates_used + 1,
        last_date=trade_date,
        outcome=outcome,
        reason=reason,
    )


def finish(state: BettingState) -> BettingResult:
    """The result: the ended read's, or FAIL at window_end when W's last date was fed with the read open."""
    if state.last_date is None:
        raise ConfirmError(BAD_SERIES, "no trade date of W was fed")
    outcome = state.outcome if state.outcome is not None else FAIL
    reason = state.reason if state.reason is not None else REASON_WINDOW_END
    return BettingResult(
        outcome=outcome,
        reason=reason,
        end_date=state.last_date,
        final_k=state.k_value,
        max_k=state.max_k,
        max_k_float=float(state.max_k),
        dates_used=state.dates_used,
        lam=state.lam,
        threshold=state.threshold,
    )


def betting_read(series: Sequence[tuple[date, int]], lam: Fraction, threshold: int) -> BettingResult:
    """The whole read over (trade_date, net_cents) for every trade date of W, in date order.

    Every point is validated first (also those after the read ends); the read then stops at PASS or ruin."""
    if len(series) == 0:
        raise ConfirmError(BAD_SERIES, "the series names no trade date")
    previous: date | None = None
    for point in series:
        if not isinstance(point, tuple) or len(point) != 2:
            raise ConfirmError(BAD_SERIES, f"point {point!r} must be a (trade_date, net_cents) pair")
        previous = _check_point(point[0], point[1], previous)
    state = start_read(lam, threshold)
    for trade_date, net_cents in series:
        state = step(state, trade_date, net_cents)
        if state.outcome is not None:
            break
    return finish(state)
