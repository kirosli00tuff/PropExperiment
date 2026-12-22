"""The pure core of a confirmation verdict (rules R4 and R6(b)).

`member_verdict(confirmation, series)` reads one member's daily series (every trade date of W, integer cents)
under the registered record's "confirmation" object:
- form e (R4-e): the stored lam must equal the one recomputed from mu, s, L (LambdaMismatch) and the stored
  threshold 20 j (j + 1) k the recomputed one (ThresholdMismatch); then the exact betting read, date by date.
- form t (R4-t): the stored p_max and floor must equal the recomputed ones (ThresholdMismatch); then the
  studentized read on the nets with the realized trade count.
- a FAIL-only condition (a book's clause 8 at the realized inputs) is asked only when the statistic
  says PASS; when it names a reason, PASS turns into FAIL with that reason ("book_underpowered");
- a read registered as an in-sample replication (R6(b)) can kill, never pass: PASS turns into FAIL
  "in_sample_replication".
No I/O, no ledger, no clock. No per-date value leaves this module: series_sha256 names the series.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Any

from pfb.confirm.betting import betting_read, verify_lambda
from pfb.confirm.errors import LAMBDA_MISMATCH as CONFIRM_LAMBDA_MISMATCH
from pfb.confirm.errors import ConfirmError
from pfb.confirm.levels import alpha_j, member_level, pass_threshold
from pfb.confirm.studentized import studentized_read
from pfb.confirm.verdict_errors import LAMBDA_MISMATCH, THRESHOLD_MISMATCH, VerdictRefused
from pfb.registry.chain import canonical_bytes, sha256_hex
from pfb.registry.confirmview import fraction_text

FORM_E, FORM_T = "e", "t"
PASS, FAIL = "PASS", "FAIL"
STATUS_OK, STATUS_RUN_FAILED, STATUS_RUN_OPEN = "ok", "run_failed", "run_open"
STATUS_NEVER_BEGUN = "never_begun"  # a member closed by --close-open with no trial begin
REASON_P_ABOVE_MAX = "p_above_max"
REASON_TRADES_BELOW_FLOOR = "trades_below_floor"
REASON_PASS = "pass"
REASON_IN_SAMPLE = "in_sample_replication"
REASON_BOOK_UNDERPOWERED = "book_underpowered"  # a book's clause 8 at the realized inputs
FailCondition = Callable[[], str | None]  # None: the condition holds; else the FAIL reason


@dataclass(frozen=True)
class MemberSeries:
    """One member's series over EVERY trade date of W (0 where no trade), its realized trades and net."""

    dates_nets: tuple[tuple[date, int], ...]
    realized_trades: int
    net_cents: int
    # a book member: (accepted trades, their per-trade population sd in whole cents) per book
    # member, in member order: the realized inputs of clause 8; None for a single member
    book_realized: tuple[tuple[int, int], ...] | None = None


@dataclass(frozen=True)
class MemberVerdict:
    """The verdict fields of one member without its run ids and artifact hashes."""

    status: str
    outcome: str
    reason: str
    end_date: str | None
    dates_read: int
    trade_dates_in_w: int
    realized_trades: int
    net_cents: int
    series_sha256: str | None
    stat: Mapping[str, Any] | None

    def to_json(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "outcome": self.outcome,
            "reason": self.reason,
            "end_date": self.end_date,
            "dates_read": self.dates_read,
            "trade_dates_in_w": self.trade_dates_in_w,
            "realized_trades": self.realized_trades,
            "net_cents": self.net_cents,
            "series_sha256": self.series_sha256,
            "stat": None if self.stat is None else dict(self.stat),
        }


def series_sha256(dates_nets: Sequence[tuple[date, int]]) -> str:
    """sha256 of canonical_bytes([[date, net_cents], ...]): the name of a series (never its rows)."""
    return sha256_hex(canonical_bytes([[d.isoformat(), int(net)] for d, net in dates_nets]))


def unread_stat(confirmation: Mapping[str, Any]) -> dict[str, Any]:
    """The stat of a member whose series was never read: the registered rule, null figures."""
    rule = confirmation["pass_rule"]
    if confirmation["form"] == FORM_E:
        bet = confirmation["betting"]
        lam = fraction_text(Fraction(bet["lam_num"], bet["lam_den"]))
        return {"max_k": None, "final_k": None, "lam": lam, "threshold": rule["threshold"]}
    return {
        "p": None,
        "p_psr": None,
        "p_unit": None,
        "p_max": rule["p_max"],
        "floor": rule["floor_trades"],
        "degenerate": None,
    }


def not_read(status: str, confirmation: Mapping[str, Any]) -> MemberVerdict:
    """A member whose run failed, stayed open or never began (the last two closed by --close-open): FAIL
    with the status as the reason."""
    if status not in (STATUS_RUN_FAILED, STATUS_RUN_OPEN, STATUS_NEVER_BEGUN):
        raise ValueError(f"status {status!r} is not a status of an unread member")
    return MemberVerdict(
        status=status,
        outcome=FAIL,
        reason=status,
        end_date=None,
        dates_read=0,
        trade_dates_in_w=0,
        realized_trades=0,
        net_cents=0,
        series_sha256=None,
        stat=unread_stat(confirmation),
    )


def _require_equal(name: str, stored: object, computed: object, code: str = THRESHOLD_MISMATCH) -> None:
    if stored != computed:
        raise VerdictRefused(code, f"the record's {name} {stored!r} differs from the recomputed {computed!r}")


def _check_levels(confirmation: Mapping[str, Any]) -> tuple[int, int]:
    j, k = confirmation["j"], confirmation["k"]
    _require_equal("level", confirmation["level"], fraction_text(alpha_j(j)))
    _require_equal("member_level", confirmation["member_level"], fraction_text(member_level(j, k)))
    return j, k


def _betting(confirmation: Mapping[str, Any], series: MemberSeries) -> tuple[str, str, date, int, dict]:
    j, k = _check_levels(confirmation)
    bet = confirmation["betting"]
    try:
        lam = verify_lambda(bet["lam_num"], bet["lam_den"], bet["mu_cents"], bet["s_cents"], bet["l_cents"])
    except ConfirmError as exc:
        if exc.code == CONFIRM_LAMBDA_MISMATCH:
            raise VerdictRefused(LAMBDA_MISMATCH, exc.reason) from exc
        raise
    threshold = pass_threshold(j, k)
    _require_equal("pass_rule.threshold", confirmation["pass_rule"]["threshold"], threshold)
    result = betting_read(series.dates_nets, lam, threshold)
    stat = {
        "max_k": float(result.max_k),
        "final_k": float(result.final_k),
        "lam": fraction_text(lam),
        "threshold": threshold,
    }
    return result.outcome, result.reason, result.end_date, result.dates_used, stat


def _studentized(confirmation: Mapping[str, Any], series: MemberSeries) -> tuple[str, str, date, int, dict]:
    j, k = _check_levels(confirmation)
    nets = [net for _, net in series.dates_nets]
    result = studentized_read(nets, j, k, series.realized_trades)
    rule = confirmation["pass_rule"]
    _require_equal("pass_rule.p_max", rule["p_max"], fraction_text(result.threshold))
    _require_equal("pass_rule.floor_trades", rule["floor_trades"], result.floor)
    if result.outcome == PASS:
        reason = REASON_PASS
    elif not result.trades_pass:
        reason = REASON_TRADES_BELOW_FLOOR
    else:
        reason = REASON_P_ABOVE_MAX
    p = result.pvalues
    stat = {
        "p": p.p,
        "p_psr": p.p_psr,
        "p_unit": p.p_unit,
        "p_max": fraction_text(result.threshold),
        "floor": result.floor,
        "degenerate": p.degenerate,
    }
    return result.outcome, reason, series.dates_nets[-1][0], len(nets), stat


def member_verdict(
    confirmation: Mapping[str, Any], series: MemberSeries, *, fail_condition: FailCondition | None = None
) -> MemberVerdict:
    """One member's verdict under the record's confirmation object (form from the record, never a flag);
    fail_condition is asked only when the statistic says PASS."""
    form = confirmation["form"]
    if not series.dates_nets:
        raise ConfirmError("BadSeries", "the member series names no trade date of W")
    if form == FORM_E:
        outcome, reason, end, dates_read, stat = _betting(confirmation, series)
    elif form == FORM_T:
        outcome, reason, end, dates_read, stat = _studentized(confirmation, series)
    else:
        raise VerdictRefused(THRESHOLD_MISMATCH, f"the record's form {form!r} is neither 'e' nor 't'")
    failed = fail_condition() if outcome == PASS and fail_condition is not None else None
    if failed is not None:
        outcome, reason = FAIL, failed
    if outcome == PASS and confirmation["in_sample_replication"]:
        outcome, reason = FAIL, REASON_IN_SAMPLE
    return MemberVerdict(
        status=STATUS_OK,
        outcome=outcome,
        reason=reason,
        end_date=end.isoformat(),
        dates_read=dates_read,
        trade_dates_in_w=len(series.dates_nets),
        realized_trades=series.realized_trades,
        net_cents=series.net_cents,
        series_sha256=series_sha256(series.dates_nets),
        stat=stat,
    )
