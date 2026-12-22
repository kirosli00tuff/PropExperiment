"""The account side of a book: the members' runs pooled on one minute clock
(prop.pool.pool_detail, at each member root's own contracts per mini), the plan's eval and funded caps checked
on that UNCAPPED pooled path (prop.pool.check_caps; a breach is reported as {limit, contracts} in minis, never
its date), and the prop Monte Carlo of the pooled path under [book].account (prop.matrix.evaluate_plan, which
runs prop.mc.run_mc with the funded scaling tiers). Descriptive only; nothing is written and N does not move.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pfb.book.errors import PROP_ARGUMENTS, SERIES_INVALID, BookRefused
from pfb.book.inputs import BookInputs

PHASES = ("eval", "funded")
PROP_KIND = "trial"  # the members are trials; the Monte Carlo labels its source kind with it


def require_prop_arguments(prop_mc: int | None, prop_seed: int | None) -> None:
    if prop_mc is None and prop_seed is None:
        return
    valid = (
        isinstance(prop_mc, int)
        and not isinstance(prop_mc, bool)
        and prop_mc >= 1
        and isinstance(prop_seed, int)
        and not isinstance(prop_seed, bool)
        and prop_seed >= 0
    )
    if not valid:
        raise BookRefused(
            PROP_ARGUMENTS, f"prop_mc ({prop_mc!r}, >= 1) and prop_seed ({prop_seed!r}, >= 0) go together"
        )


def pooled_runs(inputs: BookInputs, runs_dir: Path) -> Any:
    """prop.pool.PooledRuns of the members' run folders (member order)."""
    from pfb.prop.pool import PoolError, pool_detail

    try:
        return pool_detail(
            [runs_dir / m.run_id for m in inputs.members],
            contracts_per_mini=[m.contracts_per_mini for m in inputs.members],
        )
    except (PoolError, ValueError) as exc:
        raise BookRefused(SERIES_INVALID, f"the members' runs cannot be pooled: {exc}") from exc


def cap_breaches(pooled: Any, plan: Any) -> tuple[dict[str, Any], list[str]]:
    """{eval_breach, funded_breach}: None, or {limit, contracts} (whole minis) of the first breach."""
    from pfb.prop.pool import PoolOverLimit, check_caps
    from pfb.prop.types import RuleUnknown

    out: dict[str, Any] = {}
    warnings: list[str] = []
    for phase in PHASES:
        try:
            check_caps(pooled, plan, phase=phase)
            out[f"{phase}_breach"] = None
        except PoolOverLimit as exc:
            out[f"{phase}_breach"] = {"limit": exc.limit, "contracts": exc.contracts}
        except RuleUnknown as exc:
            out[f"{phase}_breach"] = None
            warnings.append(f"{phase} cap not checked: {exc}")
    return out, warnings


def prop_rows(
    inputs: BookInputs, pooled: Any, *, prop_mc: int, prop_seed: int, repo_root: Path
) -> list[dict[str, Any]]:
    """One prop row (result-contract shape, prop.matrix.prop_row) for [book].account on the pooled path."""
    from pfb.prop.matrix import McSettings, PlanRefused, evaluate_plan, prop_row

    if inputs.plan_path is None:
        raise BookRefused(PROP_ARGUMENTS, "no plan file for the prop Monte Carlo")
    firm, stem = inputs.plan_path.parent.name, inputs.plan_path.stem
    settings = McSettings(n_paths=prop_mc, seed=prop_seed, kind=PROP_KIND)
    try:
        record, _ = evaluate_plan(inputs.plan_path, pooled.days, settings, repo_root=repo_root)
    except PlanRefused as exc:
        return [prop_row(firm, stem, "skipped", exc.reason, None)]
    return [prop_row(firm, stem, "ok", None, record)]
