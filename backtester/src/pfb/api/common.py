"""Helpers every route uses: the state, JSON-safe bodies, the ledger view, a known run, a root's windows."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse

from pfb.api.context import ApiState
from pfb.api.errors import ApiError, bad_request, conflict, forbidden, not_found
from pfb.dash.data import LedgerUnreadable, LedgerView, ledger_view
from pfb.dash.windows import STATUS_CLOSED, STATUS_OPEN, WindowRow, window_rows

RUN_KINDS = ("trial", "engine_check", "synthetic")


def state_of(request: Request) -> ApiState:
    return request.app.state.api


def jsonable(value: Any) -> Any:
    """A JSON-safe copy: NaN and infinities as null, dates as ISO text, Decimal as text, tuples as lists."""
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, Mapping):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [jsonable(v) for v in value]
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, Path):
        return str(value)
    return value


def ok(payload: Any) -> JSONResponse:
    return JSONResponse(jsonable(payload))


def view_of(state: ApiState) -> LedgerView:
    try:
        return ledger_view(state.config)
    except LedgerUnreadable as exc:
        raise conflict("LedgerUnreadable", str(exc)) from exc


def check_run_id(run_id: str) -> None:
    """pfb.app's run id rule: a plain name (no separator, not hidden) starting with a run kind."""
    plain = bool(run_id) and "/" not in run_id and "\\" not in run_id and not run_id.startswith(".")
    if not plain or run_id.split("-", 1)[0] not in RUN_KINDS:
        raise conflict(
            "BadRunId", f"run id {run_id!r} is not a plain name starting with a run kind {RUN_KINDS}"
        )


@dataclass(frozen=True)
class KnownRun:
    run_id: str
    begin: Mapping[str, Any]
    directory: Path
    view: LedgerView


def known_run(state: ApiState, run_id: str) -> KnownRun:
    """A run the ledger names (404 RunNotFound otherwise); its directory is under the config's runs."""
    check_run_id(run_id)
    view = view_of(state)
    begin = view.begun.get(run_id)
    if begin is None:
        raise not_found("RunNotFound", f"the ledger has no begin record for {run_id!r}")
    return KnownRun(run_id, begin, state.config.runs_dir / run_id, view)


def require_root(root: str) -> str:
    from pfb.instruments.table import load_instruments

    if root not in load_instruments().roots():
        raise bad_request(f"root {root!r} is not in config/instruments.toml")
    return root


def root_rows(state: ApiState, root: str) -> tuple[WindowRow, ...]:
    """The root's window rows (pfb.dash.windows); refused 409 when the table or catalog cannot be read."""
    try:
        table, catalog = state.sources.load()
    except Exception as exc:  # noqa: BLE001 - WindowTableMismatch, CatalogError or an unreadable file
        raise conflict(type(exc).__name__, str(exc)) from exc
    return window_rows(root, table, catalog, date.today())


def window_refusal(rows: tuple[WindowRow, ...], first: date, last: date) -> ApiError | None:
    """None when first..last lies inside one open row; else 403 WindowClosed (it touches a closed row) or
    WindowUnknown (no open row holds it: missing, unreadable, or not catalogued)."""
    if first > last:
        return forbidden("WindowUnknown", f"first {first} is after last {last}")
    for row in rows:
        if row.status == STATUS_OPEN and row.last is not None and row.first <= first and last <= row.last:
            return None
    for row in rows:
        row_last = row.last or date.max
        if row.status == STATUS_CLOSED and not (row_last < first or row.first > last):
            return forbidden("WindowClosed", f"{first}..{last} touches a closed window: {row.reason}")
    return forbidden("WindowUnknown", f"{first}..{last} lies inside no open window on disk")


def check_window(state: ApiState, root: str, first: date, last: date) -> None:
    """Raise 403 unless first..last of root lies inside an open window; unreadable: WindowUnknown."""
    try:
        rows = root_rows(state, root)
    except ApiError as exc:
        raise forbidden("WindowUnknown", f"the window table or catalog cannot be read: {exc.reason}") from exc
    refusal = window_refusal(rows, first, last)
    if refusal is not None:
        raise refusal
