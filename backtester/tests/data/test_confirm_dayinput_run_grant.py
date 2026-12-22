"""Day-input rows dated in the designated
window need the grant bars need. ConfirmationGrant(j) alone (a begun read, no open member run) is refused
(run_not_open); the member run's full grant (j, run id, begin sha256) reads them, through load_day_rows,
through run_day_rows with grant_of_permit(permit), and through the engine's own call path (run_strategy).
Synthetic tables, synthetic stores and an injected ledger view only."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for _sub in ("engine",):
    if str(TESTS / _sub) not in sys.path:
        sys.path.insert(0, str(TESTS / _sub))

from day_inputs_cases import TABLE_REL, TWO_GROUPS, rows_frame, spec_of, write_table  # noqa: E402  # pyright: ignore[reportMissingImports]
from window_guard_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    AFTER_W,
    BEGIN_SHA,
    ROOT,
    RUN_ID,
    W_FIRST,
    W_LAST,
    CountingLoader,
    LateStores,
    read_view,
)

from pfb.data.errors import GrantRefused  # noqa: E402
from pfb.data.grant import ConfirmationGrant, grant_of_permit  # noqa: E402
from pfb.data.windows import WindowTable  # noqa: E402
from pfb.engine import dayinputs  # noqa: E402
from pfb.engine.dayinputs import load_day_rows, run_day_rows  # noqa: E402
from pfb.engine.permit import RunPermit  # noqa: E402
from pfb.engine.run import run_strategy  # noqa: E402
from pfb.engine.strategy import load_strategy, params_json  # noqa: E402

FULL = ConfirmationGrant(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
J_ONLY = ConfirmationGrant(j=1)
DAY_STRATEGY = """import numpy as np

SPEC = {
    "hypothesis_id": "dayinput-grant-example",
    "root": "NQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {"a": {"default": 1, "grid": [1, 2]}},
}
DAY_INPUTS = {"table": "%s", "sha256": "%s", "groups": %r}


def generate(bars, params):
    n = len(bars["close"])
    flat = np.zeros(n, dtype=bool)
    ticks = np.full(n, 8, dtype=np.int64)
    return {"entry_long": flat, "entry_short": flat, "exit": flat, "stop_ticks": ticks, "target_ticks": ticks}
"""


class _DayRowsRead(Exception):
    """Raised by the spy once run_strategy's day rows are read (the rest of the run is not under test)."""


def _no_closed() -> WindowTable:
    return WindowTable(windows=(), sha256="none-example")


def _table_sha(ext_root: Path) -> str:
    rows = [{"trade_date": d, "a_ns": 0, "keep": 1, "r": 1, "b_ns": 0, "s": 1} for d in (W_FIRST, W_LAST)]
    return write_table(ext_root, rows_frame(rows, spec_of()))


def _load(ext_root: Path, grant: ConfirmationGrant) -> Any:
    spec = spec_of(sha=_table_sha(ext_root))
    return load_day_rows(spec, ext_root=ext_root, root=ROOT, first=W_FIRST, last=W_LAST, windows=_no_closed(),
                         grant=grant, view=read_view(), today=AFTER_W)  # fmt: skip


def _engine_seams(monkeypatch: pytest.MonkeyPatch, ext_root: Path) -> None:
    """run_day_rows' own defaults pointed at the synthetic ext root, no closed window, the injected view and
    a today after W (no real table, no real ledger)."""
    view = read_view()
    monkeypatch.setattr(dayinputs, "store_root", lambda: ext_root)
    monkeypatch.setattr(dayinputs, "load_windows", _no_closed)
    monkeypatch.setattr(dayinputs, "_repo_view", lambda: lambda: view)
    monkeypatch.setattr(dayinputs, "today_ct", lambda: AFTER_W)


def _permit(strategy_sha256: str, **override: Any) -> RunPermit:
    fields: dict[str, Any] = dict(
        run_id=RUN_ID, kind="trial", record_sha256=BEGIN_SHA, strategy_sha256=strategy_sha256, root=ROOT,
        first=W_FIRST, last=W_LAST, params_json=params_json({"a": 1}), fees="topstep", cost_model="fixed:1",
        confirmation_j=1,
    )  # fmt: skip
    return RunPermit(**{**fields, **override})


# ------------------------------------------------------------------------------- load_day_rows ----
def test_day_input_rows_in_w_are_refused_to_a_grant_naming_only_j(tmp_path: Path) -> None:
    # Arrange: the read is begun and open; its open run is RUN_ID, but the grant names no run
    ext_root = tmp_path / "ext"
    # Act / Assert
    with pytest.raises(GrantRefused) as caught:
        _load(ext_root, J_ONLY)
    assert caught.value.code == "run_not_open"


def test_day_input_rows_in_w_are_read_with_the_member_runs_full_grant(tmp_path: Path) -> None:
    got = _load(tmp_path / "ext", FULL)
    assert got["trade_date"].to_list() == [W_FIRST, W_LAST]


def test_a_full_grant_of_a_run_that_is_not_open_is_refused(tmp_path: Path) -> None:
    other = ConfirmationGrant(j=1, run_id="run-example-other", begin_sha256=BEGIN_SHA)
    with pytest.raises(GrantRefused) as caught:
        _load(tmp_path / "ext", other)
    assert caught.value.code == "run_not_open"


# ------------------------------------------------------------------- run_day_rows (engine seam) ----
def test_run_day_rows_with_the_open_members_permit_reads_w(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    ext_root = tmp_path / "ext"
    strategy = SimpleNamespace(day_inputs=spec_of(sha=_table_sha(ext_root)))
    _engine_seams(monkeypatch, ext_root)
    grant = grant_of_permit(_permit("0" * 64))
    # Act
    rows = run_day_rows(strategy, source="real", root=ROOT, first=W_FIRST, last=W_LAST, frame=None,  # type: ignore[arg-type]
                        seed=0, grant=grant)  # fmt: skip
    # Assert
    assert grant == FULL
    assert rows is not None and rows["trade_date"].to_list() == [W_FIRST, W_LAST]


def test_run_day_rows_with_a_permit_naming_no_run_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ext_root = tmp_path / "ext"
    strategy = SimpleNamespace(day_inputs=spec_of(sha=_table_sha(ext_root)))
    _engine_seams(monkeypatch, ext_root)
    with pytest.raises(GrantRefused) as caught:
        run_day_rows(strategy, source="real", root=ROOT, first=W_FIRST, last=W_LAST, frame=None,  # type: ignore[arg-type]
                     seed=0, grant=J_ONLY)  # fmt: skip
    assert caught.value.code == "run_not_open"


# ------------------------------------------------------------------------- run_strategy (end to end) ----
def test_run_strategy_of_an_open_member_run_reads_bars_and_day_rows_in_w(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: synthetic stores whose gateway view holds read 1 begun with RUN_ID open on NQ over W
    late = LateStores(tmp_path / "late")
    loader = CountingLoader(read_view())
    gateway = late.gateway(
        registry=SimpleNamespace(name="registry-example"), view_loader=loader, today=AFTER_W
    )
    monkeypatch.setattr("pfb.engine.run.DataGateway", lambda *a, **k: gateway)
    monkeypatch.setattr("pfb.engine.run.load_paths", lambda *a, **k: late.paths)
    monkeypatch.setattr("pfb.engine.run.load_catalog", lambda *a, **k: late.catalog())
    monkeypatch.setattr("pfb.engine.run.load_windows", lambda *a, **k: late.windows)
    ext_root = tmp_path / "ext"
    sha = _table_sha(ext_root)
    _engine_seams(monkeypatch, ext_root)
    seen: list[Any] = []
    real_load = dayinputs.load_day_rows

    def spy(spec: Any, **kw: Any) -> Any:
        seen.append(kw["grant"])
        rows = real_load(spec, **kw)
        seen.append(rows["trade_date"].to_list())
        raise _DayRowsRead  # the session calendar ends before W: stop once the day rows are read

    monkeypatch.setattr(dayinputs, "load_day_rows", spy)
    path = tmp_path / "dayinput_grant_strategy.py"
    path.write_text(DAY_STRATEGY % (TABLE_REL, sha, TWO_GROUPS), encoding="utf-8")
    permit = _permit(load_strategy(path).sha256)
    # Act: the gateway's bars (require_run) and then the day rows, both under the permit's grant
    with pytest.raises(_DayRowsRead):
        run_strategy(path, source="real", first=W_FIRST, last=W_LAST, fees="topstep", cost_model="fixed:1",
                     permit=permit)  # fmt: skip
    # Assert
    assert seen == [FULL, [W_FIRST, W_LAST]] and len(loader.calls) >= 1
