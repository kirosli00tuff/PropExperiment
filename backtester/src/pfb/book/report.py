"""`pfb book <hypothesis_id>`: the pfb.book/1 object of a registered schema-3 book.

The tested series is the pooled daily net WITH the plan's eval cap (the uncapped series for information).
gate.discovery is the book's present gate, unchanged: the DSR of the tested series at the live N (which
already counts the K members; floor variance 1 / (T - 1)), and "positive" iff its own t (mean / (sd / sqrt
T)) reaches t_dsr = analysis.power.min_edge(...).t_dsr at the registered [power] inputs, the union years and
the live N. gate.confirmation (a book that is the one member of a confirmation read) is the verdict of record
in the ledger (written by scripts/confirm_verdict.py only), or null. positive needs clause 8 not underpowered
and the rho check ok (FAIL-only conditions), and the gate's PASS. A confirmation book is read at
its REGISTERED cap and its clause 8 on the accepted (capped) trades, the figures its verdict uses; a
discovery book's clause 8 reads every member trade. No per-date value is printed; nothing is written.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pfb.analysis.book_gate import BookInputError, book_t
from pfb.book.inputs import REPO_FIRMS_DIR, REPO_ROOT, BookInputs, load_book_inputs, registered_cap_units
from pfb.book.power import Realized, clause8_of, group_correlation, group_sums, realized_of, rho_verdict
from pfb.book.prop import cap_breaches, pooled_runs, prop_rows, require_prop_arguments
from pfb.book.rho import RHO_TOLERANCE, source_groups
from pfb.book.series import PooledSeries, capped_realized, pooled_series

if TYPE_CHECKING:
    from pfb.registry.api import RegistryConfig
    from pfb.registry.records import LedgerState

SCHEMA = "pfb.book/1"
REPORT_KEYS = (
    "schema",
    "hypothesis_id",
    "hypothesis_sha256",
    "n",
    "run_ids",
    "artifact_sha256",
    "union_days",
    "trade_dates",
    "capped",
    "uncapped",
    "gate",
    "clause8",
    "correlation",
    "cap",
    "prop",
    "positive",
    "warnings",
)
PASS, FAIL = "PASS", "FAIL"
UNCAPPED_PATH_NOTE = (
    "cap breaches and the prop Monte Carlo read the UNCAPPED pooled minute path (every member trade); the "
    "tested series is the capped one"
)


def _t(nets: Sequence[int]) -> float | None:
    try:
        return book_t(nets)
    except BookInputError:
        return None


def _series_json(series: PooledSeries, *, capped: bool) -> dict[str, Any]:
    out: dict[str, Any] = {"net_cents": series.total_cents, "t": _t(series.net_cents)}
    if capped:
        out.update(skipped_trades=series.skipped_trades, skipped_by_member=list(series.skipped_by_member))
    return out


def discovery_gate(series: PooledSeries, record: Mapping[str, Any], n: int) -> dict[str, Any]:
    from pfb.analysis.power import min_edge
    from pfb.metrics.stats import dsr_of, moments
    from pfb.registry.powercheck import book_years

    power = record["power"]
    t_dsr = min_edge(
        trades_per_year=float(power["trades_per_year"]),
        trade_sd_cents=int(power["trade_sd_cents"]),
        years=book_years([m["window"] for m in record["book"]["members"]]),
        n_trials=n,
        trade_skew=float(power["trade_skew"]),
        trade_kurtosis=float(power["trade_kurtosis"]),
    ).t_dsr
    nets = series.net_cents
    dsr = dsr_of(moments(nets), n, 1.0 / (len(nets) - 1))[0] if len(nets) >= 2 else None
    t = _t(nets)
    return {"kind": "dsr", "t": t, "t_dsr": t_dsr, "dsr": dsr, "positive": t is not None and t >= t_dsr}


def confirmation_gate(state: LedgerState, hypothesis_id: str) -> dict[str, Any] | None:
    for j, read in sorted(state.confirm_reads.items()):
        if read["hypothesis_id"] == hypothesis_id:
            verdict = state.confirm_verdicts.get(j)
            outcome = None if verdict is None else (PASS if verdict["passed_members"] else FAIL)
            return {"kind": "confirmation", "j": j, "verdict": outcome}
    return None


# ----------------------------------------------------------------------------------------- correlation ----
def _test_window_rho(inputs: BookInputs) -> float | None:
    groups = inputs.record["book"]["derived"]["groups"]
    nets = [dict(m.daily_nets) for m in inputs.members]
    try:
        return group_correlation(group_sums(nets, [m.index for m in inputs.members], groups))[0]
    except ValueError:
        return None


def correlation_block(
    inputs: BookInputs, state: LedgerState, runs_dir: Path
) -> tuple[dict[str, Any], list[str]]:
    book = inputs.record["book"]
    stated = float(book["member_correlation"])
    source = book.get("correlation")
    out: dict[str, Any] = {
        "runs": list(source["runs"]) if source else [],
        "measured": None,
        "measured_up": None,
        "bound": None,
        "stated": stated,
        "ok": True,
        "test_window_rho": _test_window_rho(inputs),
    }
    if len(book["derived"]["groups"]) < 2:
        return out, []  # one tie group: clause 7 moves it as one and rho is not used
    if source is None:
        return {**out, "ok": False}, ["two or more tie groups and no [book.correlation]: rho is unchecked"]
    groups, warnings = source_groups(
        book["members"], book["derived"]["groups"], state, runs_dir, source["runs"]
    )
    try:
        measured, shared = group_correlation(groups)
        checked = rho_verdict(stated, measured, shared)
    except ValueError as exc:
        return {**out, "ok": False}, [*warnings, f"rho could not be measured on the correlation runs: {exc}"]
    if abs(measured - float(source["measured"])) > RHO_TOLERANCE:
        warnings.append(
            f"the recorded measured rho {source['measured']} differs from the recomputed {measured:.6f}"
        )
    return {**out, **checked}, warnings


# ------------------------------------------------------------------------------------------------ report ----
def realized_members(inputs: BookInputs) -> tuple[Realized, ...]:
    """Clause 8's realized inputs: a confirmation book's accepted trades at its registered cap (as its
    verdict reads them); a discovery book's every member trade."""
    if registered_cap_units(inputs.record) is not None:
        return capped_realized(inputs)
    return tuple(realized_of([t.net_cents for t in m.trades]) for m in inputs.members)


def book_report(
    config: RegistryConfig,
    hypothesis_id: str,
    runs_dir: Path,
    *,
    prop_mc: int | None,
    prop_seed: int | None,
    firms_dir: Path = REPO_FIRMS_DIR,
) -> dict[str, Any]:
    """The pfb.book/1 object (module docstring); refusals: registry errors (BookIncomplete, ...) and
    BookRefused."""
    from pfb.registry.api import read_state

    require_prop_arguments(prop_mc, prop_seed)
    inputs = load_book_inputs(config, hypothesis_id, runs_dir, firms_dir=firms_dir)
    state = read_state(config)
    record = inputs.record
    capped, uncapped = pooled_series(inputs, capped=True), pooled_series(inputs, capped=False)
    clause8 = clause8_of(record, realized_members(inputs))
    correlation, rho_warnings = correlation_block(inputs, state, runs_dir)
    pooled = pooled_runs(inputs, runs_dir)
    breaches, cap_warnings = cap_breaches(pooled, inputs.cap_plan)
    prop = None
    if prop_mc is not None and prop_seed is not None:
        prop = prop_rows(inputs, pooled, prop_mc=prop_mc, prop_seed=prop_seed, repo_root=REPO_ROOT)
    gate = {
        "discovery": discovery_gate(capped, record, inputs.n),
        "confirmation": confirmation_gate(state, hypothesis_id),
    }
    passed = (
        gate["confirmation"]["verdict"] == PASS if gate["confirmation"] else gate["discovery"]["positive"]
    )
    return {
        "schema": SCHEMA,
        "hypothesis_id": hypothesis_id,
        "hypothesis_sha256": record["hypothesis_sha256"],
        "n": inputs.n,
        "run_ids": list(inputs.run_ids),
        "artifact_sha256": {run_id: dict(shas) for run_id, shas in inputs.artifact_sha256.items()},
        "union_days": record["book"]["derived"]["union_days"],
        "trade_dates": len(capped.dates),
        "capped": _series_json(capped, capped=True),
        "uncapped": _series_json(uncapped, capped=False),
        "gate": gate,
        "clause8": clause8.to_json(),
        "correlation": correlation,
        "cap": {"account": record["book"]["account"], "cap_units": inputs.cap_units, **breaches},
        "prop": prop,
        "positive": bool(passed and not clause8.underpowered and correlation["ok"] is True),
        "warnings": [*inputs.warnings, *rho_warnings, *cap_warnings, UNCAPPED_PATH_NOTE],
    }
