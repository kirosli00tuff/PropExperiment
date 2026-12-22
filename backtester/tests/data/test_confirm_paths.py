"""A crafted request for a bar dated on or after 2027-03-04 is refused on EVERY entry path. Synthetic stores
only (window_guard_support: the one closed window lies in 2021, so the designated window is the only refusal);
the gateway's loaders are monkeypatched at the call site and a spy proves no store file opens before the
refusal. Temporary ledgers only."""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for _sub in ("registry", "trials", "engine"):
    sys.path.insert(0, str(TESTS / _sub))

from day_inputs_cases import rows_frame, spec_of, write_table  # noqa: E402  # pyright: ignore[reportMissingImports]
from registry_env import HYPOTHESIS_REL, STRATEGY_REL, Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from trial_support import FakeTrialEngine  # noqa: E402  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner  # noqa: E402
from window_guard_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    AFTER_W,
    BEGIN_SHA,
    ROOT,
    RUN_ID,
    RUNNER_ROOT,
    W_FIRST,
    W_LAST,
    CountingLoader,
    LateStores,
    forbid_store_opens,
    read_view,
)

import pfb.data.gateway as gateway_module  # noqa: E402
from pfb import app  # noqa: E402
from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused, GrantRefused  # noqa: E402
from pfb.data.gateway import DataGateway  # noqa: E402
from pfb.data.grant import ConfirmationGrant  # noqa: E402
from pfb.data.windows import WindowTable, datetime_to_ns  # noqa: E402
from pfb.engine.dayinputs import load_day_rows  # noqa: E402
from pfb.engine.permit import RunPermit  # noqa: E402
from pfb.engine.run import run_strategy  # noqa: E402
from pfb.engine.strategy import load_strategy, params_json  # noqa: E402
from pfb.registry.api import create_genesis, register_hypothesis  # noqa: E402
from pfb.registry.chain import read_ledger  # noqa: E402
from pfb.registry.errors import ClosedWindowTouched  # noqa: E402
from pfb.runner.api import RunRefused, run  # noqa: E402
from pfb.runner.deps import RunnerDeps  # noqa: E402
from pfb.runner.register import dry_run, register  # noqa: E402

REPO = TESTS.parent
FIRST, LAST = date(2027, 3, 4), date(2027, 3, 5)  # the crafted request: two days of the designated window
LATE_WINDOWS = f"[[window]]\nfirst = {FIRST.isoformat()}\nlast = {LAST.isoformat()}\n"
ENGINE_STRATEGY = """import numpy as np

SPEC = {
    "hypothesis_id": "window-guard-example",
    "root": "NQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {"a": {"default": 1, "grid": [1, 2]}},
}


def generate(bars, params):
    n = len(bars["close"])
    flat = np.zeros(n, dtype=bool)
    ticks = np.full(n, 8, dtype=np.int64)
    return {"entry_long": flat, "entry_short": flat, "exit": flat, "stop_ticks": ticks, "target_ticks": ticks}
"""


# ------------------------------------------------------------------------------- fixtures ----
@pytest.fixture
def late(tmp_path: Path) -> LateStores:
    return LateStores(tmp_path / "late")


@pytest.fixture
def env(tmp_path: Path) -> Env:
    env = Env(tmp_path)
    create_genesis(env.config)
    env.checkpoint()
    return env


def _files(gateway: DataGateway) -> Any:
    def data_files(root: str, first: date, last: date, **kwargs: Any) -> tuple[tuple[str, str], ...]:
        return tuple((e.path, e.sha256) for e in gateway.files_for(root, first, last, **kwargs))

    return data_files


def _deps(env: Env, late: LateStores) -> RunnerDeps:
    """The runner fakes of trial_support with data_files through a synthetic DataGateway (pinned table)."""
    return replace(FakeTrialEngine().deps(env), data_files=_files(late.gateway()))


@pytest.fixture
def patched_loaders(late: LateStores, monkeypatch: pytest.MonkeyPatch) -> Iterator[LateStores]:
    """Every gateway construction site (module-level and on-use imports) builds a synthetic gateway over
    the late stores, with the PINNED designated table and no registry (any grant: read_unknown)."""

    def factory(*args: Any, **kwargs: Any) -> DataGateway:
        return late.gateway()

    for target in ("pfb.engine.run.DataGateway", "pfb.data.gateway.DataGateway"):
        monkeypatch.setattr(target, factory)
    for target in ("pfb.engine.run.load_paths", "pfb.data.paths.load_paths"):
        monkeypatch.setattr(target, lambda *a, **k: late.paths)
    for target in ("pfb.engine.run.load_catalog", "pfb.data.catalog.load_catalog"):
        monkeypatch.setattr(target, lambda *a, **k: late.catalog())
    monkeypatch.setattr("pfb.engine.run.load_windows", lambda *a, **k: late.windows)
    forbid_store_opens(monkeypatch)
    yield late


def _ledger(env: Env) -> bytes:
    return env.config.registry_path.read_bytes()


def _engine_check_env(env: Env) -> Env:
    env.write(
        "config/engine_checks.toml", env.engine_checks_text(first=FIRST.isoformat(), last=LAST.isoformat())
    )
    env.commit()
    return env


# ------------------------------------------------------------------- runner: register, dry run ----
def test_register_of_an_ordinary_file_on_the_window_is_closed_window_touched(
    env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    env.write(HYPOTHESIS_REL, env.hypothesis_text(windows=LATE_WINDOWS))
    env.commit()
    before = _ledger(env)
    forbid_store_opens(monkeypatch)
    # Act
    with pytest.raises(ClosedWindowTouched) as caught:
        register(env.repo / HYPOTHESIS_REL, _deps(env, late))
    found = dry_run(env.repo / HYPOTHESIS_REL, _deps(env, late))
    # Assert
    assert isinstance(caught.value.__cause__, ConfirmationWindowRefused)
    assert any(isinstance(e, ClosedWindowTouched) for e in found)
    assert _ledger(env) == before


# ------------------------------------------------------------------- runner: trial, engine check ----
def test_runner_trial_on_the_window_is_refused_before_begin(
    env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: the hypothesis is registered straight in the registry (the runner's register refuses it); a
    # two-year window and many trades so that its power check passes
    long_window = "[[window]]\nfirst = 2027-03-04\nlast = 2028-12-29\n"
    env.write(HYPOTHESIS_REL, env.hypothesis_text(windows=long_window, power__trades_per_year="100000.0"))
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    env.checkpoint()
    before = _ledger(env)
    forbid_store_opens(monkeypatch)
    # Act
    with pytest.raises(RunRefused, match="ConfirmationWindowRefused"):
        run(env.repo / STRATEGY_REL, kind="trial", hypothesis_path=Path(HYPOTHESIS_REL),
            deps=_deps(env, late), runs_dir=env.repo / "runs")  # fmt: skip
    # Assert
    assert _ledger(env) == before


def test_runner_engine_check_on_the_window_is_refused_before_begin(
    env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    _engine_check_env(env)
    before = _ledger(env)
    forbid_store_opens(monkeypatch)
    with pytest.raises(RunRefused, match="ConfirmationWindowRefused"):
        run(env.repo / STRATEGY_REL, kind="engine_check", check_id="E3", deps=_deps(env, late),
            runs_dir=env.repo / "runs")  # fmt: skip
    assert [line.record["kind"] for line in read_ledger(env.config.registry_path)] == ["genesis"]
    assert _ledger(env) == before


def test_default_deps_data_files_goes_through_the_gateway_and_is_refused(patched_loaders: LateStores) -> None:
    from pfb.runner.deps import default_deps

    with pytest.raises(ConfirmationWindowRefused):
        default_deps().data_files(RUNNER_ROOT, FIRST, LAST)


# ------------------------------------------------------------------------- engine, forged permit ----
def _forged(strategy_path: Path, confirmation_j: int | None) -> RunPermit:
    strategy = load_strategy(strategy_path)
    return RunPermit(run_id="forged-example", kind="trial", record_sha256="f" * 64,
                     strategy_sha256=strategy.sha256, root=ROOT, first=FIRST, last=LAST,
                     params_json=params_json({"a": 1}), fees="topstep", cost_model="fixed:1",
                     confirmation_j=confirmation_j)  # fmt: skip


@pytest.mark.parametrize(("confirmation_j", "expected"), [(None, None), (1, "read_unknown")])
def test_run_strategy_with_a_forged_permit_is_refused(
    patched_loaders: LateStores, tmp_path: Path, confirmation_j: int | None, expected: str | None
) -> None:
    # Arrange
    path = tmp_path / "window_guard_strategy.py"
    path.write_text(ENGINE_STRATEGY, encoding="utf-8")
    # Act
    with pytest.raises(ConfirmationWindowRefused) as caught:
        run_strategy(path, source="real", first=FIRST, last=LAST, fees="topstep", cost_model="fixed:1",
                     permit=_forged(path, confirmation_j))  # fmt: skip
    # Assert
    if expected is None:
        assert not isinstance(caught.value, GrantRefused)
    else:
        assert isinstance(caught.value, GrantRefused) and caught.value.code == expected


def test_run_strategy_grant_is_verified_against_the_ledger_view_not_trusted(
    late: LateStores, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: a gateway with a registry; its view (the registry's real dataclasses) has read 1 begun but not
    # this run
    loader = CountingLoader(read_view(first=FIRST, last=LAST))
    gateway = late.gateway(
        registry=SimpleNamespace(name="registry-example"), view_loader=loader, today=AFTER_W
    )
    monkeypatch.setattr("pfb.engine.run.DataGateway", lambda *a, **k: gateway)
    monkeypatch.setattr("pfb.engine.run.load_paths", lambda *a, **k: late.paths)
    monkeypatch.setattr("pfb.engine.run.load_catalog", lambda *a, **k: late.catalog())
    monkeypatch.setattr("pfb.engine.run.load_windows", lambda *a, **k: late.windows)
    forbid_store_opens(monkeypatch)
    path = tmp_path / "window_guard_strategy.py"
    path.write_text(ENGINE_STRATEGY, encoding="utf-8")
    # Act
    with pytest.raises(GrantRefused) as caught:
        run_strategy(path, source="real", first=FIRST, last=LAST, fees="topstep", cost_model="fixed:1",
                     permit=_forged(path, 1))  # fmt: skip
    # Assert
    assert caught.value.code == "run_not_open" and len(loader.calls) == 1


# ------------------------------------------------------------------------- app, MCP, CLI ----
def test_app_run_backtest_is_refused(env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch) -> None:
    _engine_check_env(env)
    forbid_store_opens(monkeypatch)
    with app.using(deps=_deps(env, late), runs_dir=env.repo / "runs"), pytest.raises(app.Refused) as caught:
        app.run_backtest(str(env.repo / STRATEGY_REL), kind="engine_check", check_id="E3")
    assert caught.value.code == "RunRefused" and "ConfirmationWindowRefused" in caught.value.reason


def test_mcp_run_backtest_returns_the_refusal_json(
    env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pfb.mcp import server

    _engine_check_env(env)
    forbid_store_opens(monkeypatch)
    with app.using(deps=_deps(env, late), runs_dir=env.repo / "runs"):
        out = server.run_backtest(str(env.repo / STRATEGY_REL), kind="engine_check", check_id="E3")
    assert out["status"] == "refused" and out["error"]["code"] == "RunRefused"


def test_pfb_run_cli_exits_2_with_the_refused_envelope(
    env: Env, late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pfb.cli.main import app as cli_app

    _engine_check_env(env)
    forbid_store_opens(monkeypatch)
    args = ["run", str(env.repo / STRATEGY_REL), "--kind", "engine_check", "--check-id", "E3", "--json"]
    with app.using(deps=_deps(env, late), runs_dir=env.repo / "runs"):
        result = CliRunner().invoke(cli_app, args)
    assert result.exit_code == 2
    out = json.loads(result.stdout.strip().splitlines()[-1])
    assert out["status"] == "refused" and "ConfirmationWindowRefused" in out["error"]["reason"]


# ------------------------------------------------------------------------- API bars ----
def test_api_gateway_bars_is_refused(patched_loaders: LateStores) -> None:
    from pfb.api.bars import gateway_bars

    with pytest.raises(ConfirmationWindowRefused):
        gateway_bars(RUNNER_ROOT, FIRST, LAST)


def test_api_run_bars_maps_the_refusal_to_403_window_closed(
    patched_loaders: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pfb.api import bars
    from pfb.api.errors import ApiError

    monkeypatch.setattr(bars, "check_window", lambda *a, **k: None)  # the API's own table check passes
    begin = {"kind": "trial", "root": RUNNER_ROOT, "first": FIRST.isoformat(), "last": LAST.isoformat()}
    with pytest.raises(ApiError) as caught:
        bars._source_frame(None, begin, (FIRST, LAST), (FIRST, LAST), bars.gateway_bars)  # pyright: ignore[reportPrivateUsage]
    assert caught.value.status == 403 and caught.value.code == "WindowClosed"


# ------------------------------------------------------------------------- day inputs ----
def _table(tmp_path: Path, rows: list[dict[str, Any]]) -> Any:
    spec = spec_of()
    return spec_of(sha=write_table(tmp_path, rows_frame(rows, spec)))


def _no_closed() -> WindowTable:
    return WindowTable(windows=(), sha256="none-example")


def test_day_inputs_request_on_the_window_is_refused_before_the_table_opens(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def opened(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("the day-input table was opened before the refusal")

    monkeypatch.setattr("pfb.engine.dayinputs.read_table", opened)
    with pytest.raises(ConfirmationWindowRefused):
        load_day_rows(spec_of(sha="1" * 64), ext_root=tmp_path, root=ROOT, first=FIRST, last=LAST,
                      windows=_no_closed())  # fmt: skip


def test_day_inputs_row_held_by_its_availability_instant_is_refused_not_filtered(tmp_path: Path) -> None:
    # Arrange: a row labelled 2027-03-03 whose group b became available at 22:30Z (after the 16:00 CT close)
    late_ns = datetime_to_ns(datetime(2027, 3, 3, 22, 30, tzinfo=UTC))
    spec = _table(tmp_path, [{"trade_date": date(2027, 3, 3), "a_ns": 0, "keep": 1, "r": 1, "b_ns": late_ns,
                              "s": 1}])  # fmt: skip
    # Act / Assert
    with pytest.raises(ConfirmationWindowRefused, match="1 row"):
        load_day_rows(spec, ext_root=tmp_path, root=ROOT, first=date(2027, 3, 1), last=date(2027, 3, 3),
                      windows=_no_closed())  # fmt: skip


def test_day_inputs_under_a_verified_grant_read_w_and_closed_windows_stay_on_top(tmp_path: Path) -> None:
    # Arrange
    rows = [{"trade_date": d, "a_ns": 0, "keep": 1, "r": 1, "b_ns": 0, "s": 1} for d in (W_FIRST, W_LAST)]
    spec = _table(tmp_path, rows)
    view = read_view()
    grant = ConfirmationGrant(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)  # the open member run's
    # Act
    got = load_day_rows(spec, ext_root=tmp_path, root=ROOT, first=W_FIRST, last=W_LAST, windows=_no_closed(),
                        grant=grant, view=view, today=AFTER_W)  # fmt: skip
    # Assert
    assert got["trade_date"].to_list() == [W_FIRST, W_LAST]
    with pytest.raises(GrantRefused) as caught:
        load_day_rows(spec, ext_root=tmp_path, root=ROOT, first=W_FIRST, last=W_LAST, windows=_no_closed(),
                      grant=grant, view=view, today=W_LAST)  # fmt: skip
    assert caught.value.code == "window_not_elapsed"


def test_run_day_rows_passes_the_permit_grant(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from pfb.engine import dayinputs

    seen: list[Any] = []
    monkeypatch.setattr(dayinputs, "store_root", lambda: tmp_path)
    monkeypatch.setattr(dayinputs, "load_day_rows", lambda spec, **kw: seen.append(kw["grant"]))
    strategy = SimpleNamespace(day_inputs=spec_of(sha="1" * 64))
    grant = ConfirmationGrant(j=1)
    dayinputs.run_day_rows(strategy, source="real", root=ROOT, first=W_FIRST, last=W_LAST, frame=None,  # type: ignore[arg-type]
                           seed=0, grant=grant)  # fmt: skip
    assert seen == [grant]


def test_closed_window_refusal_is_the_parent_of_every_designated_refusal() -> None:
    assert issubclass(ConfirmationWindowRefused, ClosedWindowRefused)
    assert gateway_module.DataGateway is DataGateway


def test_the_gateway_verifies_a_grant_with_the_real_view_loader_on_a_tmp_ledger(
    env: Env, late: LateStores
) -> None:
    # Arrange: the default view_loader (pfb.registry.confirmview.load_confirmation_view) on a genesis ledger
    gateway = late.gateway(registry=env.config, today=AFTER_W)
    # Act
    with pytest.raises(GrantRefused) as caught:
        gateway.files_for(ROOT, W_FIRST, W_LAST, grant=ConfirmationGrant(j=1))
    # Assert
    assert caught.value.code == "read_unknown"
