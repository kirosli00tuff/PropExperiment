"""Replay of a confirm_read's R5 block, tolerant to float noise.

Registration computes R5 (pfb.confirm.power) and records it; ledger replay recomputes it from the record's
inputs and compares as follows, refusing any difference with R5ReplayMismatch (a ChainBroken):
(i)   every integer or exact-fraction field of r5 except the decision (days, f, f_table_sha256, loss_ratio,
      target_edge_cents, trade_dates) equals the recomputed one exactly; so do every other field of the
      confirmation and power objects (levels, k, expected trades, pass rule, lam, members, ...);
(ii)  each float (R5_FLOAT_KEYS: t_conf, z_conf, k_a; t_e, required_ratio) is a finite float within a
      relative RELATIVE_TOLERANCE (1e-9) of the recorded value, in exact arithmetic;
(iii) the integer decision is re-derived from the RECORDED floats in exact arithmetic (form e:
      ceil(Fraction(required_ratio) x s_cents); form t: exact_edge_cents(t_conf, n, days, s_cents)) and must
      equal the recorded min_edge_cents; the recorded passed must be True and equal target >= that edge;
(iv)  a recomputed min_edge_cents (from the recomputed floats) that differs from the recorded one is accepted
      only when the recorded target reaches both.
The f table (form e): when the table in force has the sha256 the read recorded (f_table_sha256), f is looked
up again and compared exactly; when it differs (the table was regenerated after registration), replay uses
the recorded f and nothing else of the live table: a read's replay then depends only on its own record.
"""

from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction
from typing import Any

from pfb.confirm.power import exact_edge_cents, live_f_table_sha256, r4t_expected_trades, ratio_edge_cents
from pfb.registry.chain import canonical_bytes
from pfb.registry.confirmkeys import FORM_T, R5_FLOAT_KEYS, R5_KEYS
from pfb.registry.confirmview import parse_fraction
from pfb.registry.errors import BadRequest, ChainBroken, R5ReplayMismatch

RELATIVE_TOLERANCE = Fraction(1, 10**9)
DECISION_KEYS = ("min_edge_cents", "passed")


def recorded_f(r5: object) -> Fraction | None:
    """The f a replay must use (form e): None when the f table in force is the one the read recorded (look it
    up again), else the recorded f (an exact fraction)."""
    if not isinstance(r5, dict) or "f_table_sha256" not in r5:
        return None
    if r5["f_table_sha256"] == live_f_table_sha256():
        return None
    try:
        return parse_fraction(r5.get("f"))  # type: ignore[arg-type]
    except BadRequest as exc:
        raise ChainBroken(f"confirmation.r5.f is not an exact fraction: {exc}") from exc


def _is_float(value: object) -> bool:
    return isinstance(value, float) and value == value and abs(value) != float("inf")


def within_tolerance(recorded: object, recomputed: object) -> bool:
    """|recomputed - recorded| <= 1e-9 |recorded|, exactly, both finite floats."""
    if not (_is_float(recorded) and _is_float(recomputed)):
        return False
    rec, new = Fraction(recorded), Fraction(recomputed)  # type: ignore[arg-type]
    return abs(new - rec) <= RELATIVE_TOLERANCE * abs(rec)


def _decision_edge(
    form: str, r5: Mapping[str, Any], s_cents: int, n_t: float | None, where: str
) -> int | None:
    """(iii): the min edge from the recorded floats."""
    if form == FORM_T:
        days = r5["days"]
        if n_t is None or isinstance(days, bool) or not isinstance(days, int):
            raise R5ReplayMismatch(f"{where}: r5.days is not an int")
        return exact_edge_cents(r5["t_conf"], n_t, days, s_cents)
    return ratio_edge_cents(r5["required_ratio"], s_cents)


def _check_fields(recorded: Mapping[str, Any], derived: Mapping[str, Any], form: str, where: str) -> None:
    """(i) and (ii)."""
    floats = R5_FLOAT_KEYS[form]
    for key in sorted(R5_KEYS[form] - set(floats) - set(DECISION_KEYS)):
        if canonical_bytes(recorded[key]) != canonical_bytes(derived[key]):
            raise R5ReplayMismatch(
                f"{where}: r5.{key} {recorded[key]!r} differs from the recomputed {derived[key]!r} (an "
                "integer or exact field is compared exactly)"
            )
    for key in floats:
        if not within_tolerance(recorded[key], derived[key]):
            raise R5ReplayMismatch(
                f"{where}: r5.{key} {recorded[key]!r} and the recomputed {derived[key]!r} differ by more "
                f"than a relative {float(RELATIVE_TOLERANCE)} (or one is not a finite float)"
            )


def check_r5(
    recorded: object, derived: Mapping[str, Any], *, form: str, s_cents: int, power: Mapping[str, Any],
    where: str,
) -> dict[str, Any]:  # fmt: skip
    """The recorded r5 block when it replays (module docstring), else R5ReplayMismatch. `derived` is the
    block recomputed from the record's inputs WITHOUT R5's registration refusal (case (iv))."""
    if not isinstance(recorded, dict) or set(recorded) != R5_KEYS[form]:  # pyright: ignore[reportUnknownArgumentType]
        raise ChainBroken(f"{where}: confirmation.r5 holds exactly {sorted(R5_KEYS[form])}")
    rec: dict[str, Any] = dict(recorded)  # pyright: ignore[reportUnknownArgumentType]
    _check_fields(rec, derived, form, where)
    n_t = (
        r4t_expected_trades(float(power["trades_per_year"]), float(power["years"]))
        if form == FORM_T
        else None
    )
    edge = _decision_edge(form, rec, s_cents, n_t, where)
    target, recorded_edge = rec["target_edge_cents"], rec["min_edge_cents"]
    if isinstance(recorded_edge, bool) or not isinstance(recorded_edge, int) or edge != recorded_edge:
        raise R5ReplayMismatch(
            f"{where}: r5.min_edge_cents {recorded_edge!r} does not follow from the recorded floats "
            f"({edge!r})"
        )
    if rec["passed"] is not True or target < recorded_edge:
        raise R5ReplayMismatch(
            f"{where}: r5.passed {rec['passed']!r} with target {target} and min edge {recorded_edge}: a "
            "registered read passed R5 (passed = target >= min edge)"
        )
    new_edge = derived["min_edge_cents"]
    if new_edge != recorded_edge and (new_edge is None or target < new_edge):
        raise R5ReplayMismatch(
            f"{where}: the recomputed min edge {new_edge!r} differs from the recorded {recorded_edge} and "
            f"the target {target} does not reach both"
        )
    return rec


__all__ = ["RELATIVE_TOLERANCE", "check_r5", "recorded_f", "within_tolerance"]
