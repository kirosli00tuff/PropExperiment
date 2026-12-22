"""Read-only endpoints, all in process.

Nothing here writes, spawns or opens a bar store: the ledger through pfb.dash.data (chain checked), run
artifacts under runs/<run_id>/, the catalogue through pfb.app, windows through pfb.dash.windows (metadata).
"""

from __future__ import annotations

import os
from typing import Any

import numpy as np
import polars as pl
from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse

import pfb
from pfb import app as pfb_app
from pfb.api.common import check_run_id, known_run, ok, require_root, root_rows, state_of, view_of
from pfb.api.context import service
from pfb.api.errors import conflict, from_refused
from pfb.dash.data import (
    equity_curve,
    load_frame,
    matrix_pivot,
    matrix_rows,
    plan_result_row,
    prop_row,
    result_doc,
    run_artifacts,
    run_list,
)

router = APIRouter()
MAX_TRADES_PAGE = 1000
DEFAULT_TRADES_PAGE = 200
PATHS_REL, CATALOG_REL = "config/paths.toml", "runs/catalog.json"


def _refused_call(fn: Any, *args: Any, **kwargs: Any) -> Any:
    try:
        return fn(*args, **kwargs)
    except pfb_app.Refused as exc:
        raise from_refused(exc.code, exc.reason) from exc


# --------------------------------------------------------------------------- status ----
@router.get("/health")
def health(request: Request) -> JSONResponse:
    state = state_of(request)
    repo = state.config.repo_root
    return ok(
        {
            "status": "ok",
            "version": pfb.__version__,
            "pid": os.getpid(),
            "paths_config": (repo / PATHS_REL).is_file(),
            "catalog": state.sources.catalog_json.is_file(),
            "busy": state.slot.busy(),
        }
    )


@router.get("/registry")
def registry(request: Request) -> JSONResponse:
    """pfb.trial_count/1 plus the header fields: dsr_bar (bracket at N, SR0) and pe_note."""
    from pfb.dash.data import dsr_bar

    state = state_of(request)
    with service(state):
        counted = _refused_call(pfb_app.trial_count)
    view = view_of(state)
    bar = dsr_bar(int(counted["n"]))
    return ok(
        {
            **counted,
            "dsr_bar": {
                "bracket": bar.bracket,
                "sr0_daily": bar.sr0_daily,
                "sr0_annual": bar.sr0_annual,
                "days": bar.days,
            },
            "pe_note": view.pe_note,
        }
    )


@router.get("/instruments")
def instruments() -> JSONResponse:
    return ok(pfb_app.list_instruments())


@router.get("/firms")
def firms() -> JSONResponse:
    listed = _refused_call(pfb_app.list_firms)
    return ok({**listed, "rows": listed["plans"]})


@router.get("/template")
def template() -> JSONResponse:
    return ok(pfb_app.describe_strategy_template())


# -------------------------------------------------------------------------- windows ----
@router.get("/windows")
def windows(request: Request, root: str = Query(..., min_length=1, max_length=16)) -> JSONResponse:
    from pfb.dash.view_data import missing_catalog_text

    state = state_of(request)
    require_root(root)
    missing = missing_catalog_text(root, state.sources)
    if missing is not None:
        return ok({"root": root, "rows": [], "catalog_missing": missing})
    rows = root_rows(state, root)
    return ok({"root": root, "rows": [r.as_dict() for r in rows], "catalog_missing": None})


# ----------------------------------------------------------------------------- runs ----
@router.get("/runs")
def runs(request: Request, kind: str | None = None, verdict: str | None = None) -> JSONResponse:
    from pfb.dash.view_runs import strategy_label

    state = state_of(request)
    view = view_of(state)
    n_at = {row.run_id: row for row in view.runs}
    rows = []
    for row in run_list(state.config, view):
        if (kind and row.kind != kind) or (verdict and row.verdict != verdict):
            continue
        ledger_row = n_at[row.run_id]
        rows.append(
            {
                "run_id": row.run_id,
                "date": row.date,
                "strategy": strategy_label(row.strategy),
                "kind": row.kind,
                "root": row.root,
                "net_cents": row.net_cents,
                "trades": row.trades,
                "verdict": row.verdict,
                "status": ledger_row.status,
                "hypothesis_id": ledger_row.hypothesis_id,
                "n_at_run": ledger_row.n_at_run,
                "time_utc": ledger_row.time_utc,
            }
        )
    return ok({"rows": rows, "total": len(rows)})


@router.get("/runs/{run_id}")
def run_detail(request: Request, run_id: str) -> JSONResponse:
    """The result contract (pfb.app.get_run) plus saved, begin facts, notes, missing, errors and costs."""
    from pfb.dash.view_detail import FACT_KEYS
    from pfb.dash.view_results import cost_rows, run_warnings

    state = state_of(request)
    check_run_id(run_id)
    with service(state):
        contract = _refused_call(pfb_app.get_run, run_id)
    run = known_run(state, run_id)
    art = run_artifacts(state.config, run_id, run.view)
    doc = result_doc(state.config, art)
    return ok(
        {
            **contract,
            "saved": art.result is not None,
            "begin": {k: art.begin.get(k) for k in FACT_KEYS if k in art.begin},
            "notes": list(art.notes),
            "missing": list(art.missing),
            "errors": list(art.errors),
            "costs": cost_rows(art.metrics, art.begin),
            "all_warnings": run_warnings(art, doc),
        }
    )


@router.get("/runs/{run_id}/equity")
def run_equity(request: Request, run_id: str) -> JSONResponse:
    run = known_run(state_of(request), run_id)
    curve = equity_curve(run.directory)
    if curve is None:
        return ok({"source": None, "points": None})
    return ok({"source": curve.source, "points": curve.frame.to_dicts()})


def _baseline_hist(suite: Any, run_dir: Any) -> dict[str, Any] | None:
    from pfb.dash.view_suite import HIST_BINS

    base = suite.get("baseline") if isinstance(suite, dict) else None
    draws = load_frame(run_dir, "baseline_draws")
    if not isinstance(base, dict) or draws is None:
        return None
    mode = str(base.get("mode") or base.get("headline") or "uniform")
    nets = draws.filter(pl.col("mode") == mode)["net_cents"].to_numpy()
    if nets.size == 0:
        return None
    counts, edges = np.histogram(nets, bins=HIST_BINS)
    raw_block = base.get(mode)
    block: dict[str, Any] = raw_block if isinstance(raw_block, dict) else {}
    raw_net = block.get("net")
    net: dict[str, Any] = raw_net if isinstance(raw_net, dict) else {}
    return {
        "mode": mode,
        "bins": edges.tolist(),
        "counts": counts.tolist(),
        "strategy_net_cents": net.get("strategy"),
    }


@router.get("/runs/{run_id}/suite")
def run_suite(request: Request, run_id: str) -> JSONResponse:
    state = state_of(request)
    run = known_run(state, run_id)
    art = run_artifacts(state.config, run_id, run.view)
    suite = dict(art.suite) if art.suite is not None else None
    rolling = load_frame(art.directory, "rolling_sharpe")
    return ok(
        {
            "suite": suite,
            "breakdowns": (suite or {}).get("breakdowns"),
            "neighbourhood": art.neighbourhood,
            "rolling_sharpe": rolling.to_dicts() if rolling is not None else None,
            "baseline_hist": _baseline_hist(suite, art.directory),
        }
    )


@router.get("/runs/{run_id}/trades")
def run_trades(
    request: Request,
    run_id: str,
    offset: int = Query(0, ge=0),
    limit: int = Query(DEFAULT_TRADES_PAGE, ge=1, le=MAX_TRADES_PAGE),
) -> JSONResponse:
    run = known_run(state_of(request), run_id)
    frame = load_frame(run.directory, "trades")
    if frame is None:
        return ok({"total": 0, "rows": None})
    return ok({"total": frame.height, "rows": frame.slice(offset, limit).to_dicts()})


def _payout(doc: dict[str, Any]) -> tuple[Any, Any]:
    """The prop output's payout_count (a number, or {value, se}), else (None, None)."""
    raw = doc.get("payout_count")
    if isinstance(raw, dict):
        return raw.get("value"), raw.get("se")
    if isinstance(raw, int | float) and not isinstance(raw, bool):
        return raw, None
    return None, None


def _eval_price(doc: dict[str, Any]) -> int | None:
    """The plan file's fees.eval_price_cents, only when the file is the one the run used (same sha256)."""
    from pfb.prop.config import load_plan
    from pfb.prop.matrix import plan_path

    firm, plan, size = doc.get("firm"), doc.get("plan"), doc.get("size")
    if not (isinstance(firm, str) and isinstance(plan, str) and isinstance(size, str)):
        return None
    try:
        rules = load_plan(plan_path(pfb_app.DEFAULT_FIRMS_DIR, firm, plan, size))
        if rules.file_sha256 != doc.get("plan_file_sha256"):
            return None
        price = rules.value("fees.eval_price_cents")
    except Exception:  # noqa: BLE001 - no file, another version, an unknown fee: "not recorded"
        return None
    return price if isinstance(price, int) and not isinstance(price, bool) else None


def _plan_row(doc: dict[str, Any]) -> dict[str, Any]:
    count, count_se = _payout(doc)
    ends = doc.get("eval_ends")
    funded = doc.get("funded_ends")
    return {
        **prop_row(doc),
        **plan_result_row(doc),
        "payout_count": count,
        "payout_count_se": count_se,
        "eval_ends": dict(ends) if isinstance(ends, dict) else None,
        "funded_ends": dict(funded) if isinstance(funded, dict) else None,
        "eval_price_cents": _eval_price(doc),
        "warnings": list(doc.get("warnings") or ()),
    }


def matrix_meta(doc: dict[str, Any]) -> dict[str, Any]:
    """The contract's matrix.meta: prop_matrix.json keeps its settings at the top level (run, n_paths, seed,
    generator, mean_block, stress_ticks, se_scope, payout_policy, counts...), not under a "meta" key, so
    meta is every top-level key except the rows (a "meta" object, if a file ever has one, is merged in)."""
    nested = doc.get("meta")
    flat = {k: v for k, v in doc.items() if k not in ("rows", "meta")}
    return {**flat, **nested} if isinstance(nested, dict) else flat


@router.get("/runs/{run_id}/prop")
def run_prop(request: Request, run_id: str) -> JSONResponse:
    state = state_of(request)
    run = known_run(state, run_id)
    art = run_artifacts(state.config, run_id, run.view)
    docs = [dict(d) for d in art.prop if d.get("firm") is not None or d.get("plan") is not None]
    matrix = None
    if art.prop_matrix is not None:
        rows = matrix_rows(art.prop_matrix)
        matrix = {
            "meta": matrix_meta(dict(art.prop_matrix)),
            "rows": rows,
            "pivot_p_pass": matrix_pivot(rows, "p_pass").to_dicts() if rows else [],
            "pivot_ev": matrix_pivot(rows, "ev_per_purchase_cents").to_dicts() if rows else [],
        }
    doc = result_doc(state.config, art)
    contract = doc.contract if doc is not None else {}
    return ok(
        {
            "plans": [_plan_row(d) for d in docs],
            "matrix": matrix,
            "warnings_by_plan": {
                f"{d.get('firm')}/{d.get('plan')}": list(d.get("warnings") or ()) for d in docs
            },
            "n": contract.get("n"),
            "dsr": contract.get("dsr"),
        }
    )


@router.get("/runs/{run_id}/export")
def run_export(request: Request, run_id: str) -> Response:
    state = state_of(request)
    run = known_run(state, run_id)
    art = run_artifacts(state.config, run_id, run.view)
    doc = result_doc(state.config, art)
    if doc is None:
        raise conflict("ResultUnreadable", "; ".join(art.errors) or "result.json cannot be read")
    headers = {
        "X-PFB-Saved": "true" if doc.saved else "false",
        "Content-Disposition": f'attachment; filename="{run_id}.json"',
    }
    return Response(content=doc.data, media_type="application/json", headers=headers)


@router.get("/runs/{run_id}/analysis")
def run_analysis(request: Request, run_id: str) -> JSONResponse:
    """Streaks and by-month (pfb.analysis.descriptive), descriptive only (TRIALS.md C4)."""
    run = known_run(state_of(request), run_id)
    try:
        from pfb.analysis import descriptive  # pyright: ignore[reportAttributeAccessIssue]
    except ImportError:
        return ok({"streaks": None, "by_month": None, "errors": ["pfb.analysis.descriptive is absent"]})
    trades = load_frame(run.directory, "trades")
    daily = load_frame(run.directory, "daily")
    errors: list[str] = []
    found: dict[str, Any] = {"streaks": None, "by_month": None}
    try:
        if trades is not None:
            found["streaks"] = descriptive.streaks(trades)
        if daily is not None:
            found["by_month"] = descriptive.by_month(daily, trades)
    except ValueError as exc:  # DescriptiveInputError: a frame lacks a column or holds nulls
        errors.append(str(exc))
    return ok({**found, "errors": errors})


# ---------------------------------------------------------------------------- books ----
@router.get("/books/{hypothesis_id}")
def book(request: Request, hypothesis_id: str) -> JSONResponse:
    """pfb.app.book_report of a registered book (pfb.book/1; reads only, N unchanged)."""
    state = state_of(request)
    with service(state):
        return ok(_refused_call(pfb_app.book_report, hypothesis_id))
