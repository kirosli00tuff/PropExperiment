"""What the runner needs from the other packages, as injectable callables (tests pass fakes).

`default_deps()` wires the real modules. The engine modules are imported by name at call time (importlib)
so that
the runner imports and type-checks while pfb.engine is still being written; a missing name fails loudly there.
"""

from __future__ import annotations

import functools
import importlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from pfb.registry.api import RegistryConfig
from pfb.registry.codehash import calendars_sha256
from pfb.runner.secondary import grid_dsr, prop_secondary

DataFiles = tuple[tuple[str, str], ...]


def event_coverage(first: date, last: date, paths_toml: Path | None = None) -> None:
    """The pinned release calendar (config/costs.toml [events]) covers first..last, else
    pfb.costs.events.EventCoverageError."""
    from pfb.costs.events import load_pinned_calendar
    from pfb.data.paths import DEFAULT_PATHS_TOML, load_paths

    calendar = load_paths(paths_toml or DEFAULT_PATHS_TOML).release_calendar
    load_pinned_calendar(calendar).require_covers(first, last)


def today_ct() -> date:
    """Today's America/Chicago calendar date ("today" of a confirmation read)."""
    from datetime import UTC, datetime
    from zoneinfo import ZoneInfo

    return datetime.now(UTC).astimezone(ZoneInfo("America/Chicago")).date()


def confirmation_windows() -> Any:
    """The pinned designated-window table (pfb.data.confirmwindows; fails closed on a changed file)."""
    from pfb.data.confirmwindows import load_confirmation_windows

    return load_confirmation_windows()


def closed_window_refusal(root: str, first: date, last: date) -> Exception | None:
    """config/closed_windows.toml's refusal of a request (WindowTable.request_refusal), None when open."""
    from pfb.data.windows import load_windows

    return load_windows().request_refusal(root, first, last)


def catalogued_roots() -> frozenset[str]:
    from pfb.data.catalog import load_catalog

    return load_catalog().roots()


def catalog_last_trade_date() -> date | None:
    """The latest last_trade_date over every file of every root in the catalog (no file is opened)."""
    from pfb.data.catalog import load_catalog

    lasts = [e.last_trade_date for e in load_catalog().files if e.last_trade_date]
    return date.fromisoformat(max(lasts)) if lasts else None


def confirmation_gap(roots: Sequence[str], lineage: date, first: date) -> tuple[int, int]:
    """(trade dates strictly between lineage and first, the count R6(c) requires): pfb.runner.confirm."""
    from pfb.runner.confirm import trade_gap

    return trade_gap(roots, lineage, first)


def _lineage_unwired() -> date:
    raise RuntimeError("lineage_last_read is wired by default_deps (or a test fake)")


def root_costs_unchecked(firm: str, cost_model: str, event_costs: str, root: str, contracts: int) -> None:
    """RunnerDeps.root_costs default: checks nothing. default_deps wires the real lookups (root_costs_of);
    a test fake that fakes fees_sha256 and cost_model_ids passes its own check when it needs one."""


def root_costs_of(
    fees_of: Callable[[str], Any], model_of: Callable[[str, str], Any]
) -> Callable[[str, str, str, str, int], None]:
    """The real pre-begin root check: the firm's fee row (FeeSchedule.entry) and the cost model's
    slippage row (CostModel.slippage_cents) of the root, so a root the engine would refuse is refused
    before begin. Raises pfb.costs UnknownFeeRoot or UnknownCostRoot (or CostModelError); returns None."""

    def check(firm: str, cost_model: str, event_costs: str, root: str, contracts: int) -> None:
        fees_of(firm).entry(root)
        model_of(cost_model, event_costs).slippage_cents(root, contracts)

    return check


def day_store_root() -> Path:
    """The day-store root of config/paths.toml (pfb.data.daystore.store_root), where day-input tables live."""
    from pfb.data.daystore import store_root

    return store_root()


@dataclass(frozen=True)
class RunnerDeps:
    load_strategy: Callable[[Path], Any]
    lint_strategy: Callable[[Path], Sequence[object]]
    lookahead_check: Callable[[Any, Mapping[str, Any], int], Sequence[str] | None]
    run_strategy: Callable[..., Any]
    make_permit: Callable[..., Any]
    engine_version: Callable[[], str]
    instruments_sha256: Callable[[], str]
    # (cost spec, event_costs) -> (model id, config sha256): "off" is the spec's own model, "on" its
    # EventCostModel (id <spec>+events)
    cost_model_ids: Callable[[str, str], tuple[str, str]]
    fees_sha256: Callable[[str], str]
    closed_windows_sha256: Callable[[], str]
    data_files: Callable[..., DataFiles]  # (root, first, last, *, grant=None): grant only for a read member
    provenance_files: Callable[[Any], DataFiles]
    registry_config: Callable[[], RegistryConfig]
    store_roots: Callable[[], Mapping[str, Path]]  # the bar-store roots the engine reads
    # (docs/TRIALS.md); defaults are the real functions, tests pass fakes
    calendars_sha256: Callable[[], str] = calendars_sha256
    grid_dsr: Callable[[Any, int, Sequence[float]], Mapping[str, Any]] = grid_dsr
    prop_secondary: Callable[[Path, str, Mapping[str, Any]], Mapping[str, Any]] = prop_secondary
    # raises (pfb.costs.events.EventCoverageError) when the pinned release calendar does not
    # cover first..last; called for event_costs "on" at registration (every declared window) and before
    # each begin
    event_coverage: Callable[[date, date], None] = event_coverage
    # the day-store root a DAY_INPUTS table is read under (pre-begin checks, registration and
    # `pfb check`); raises pfb.data.daystore.DayStoreError when it is not configured
    day_inputs_root: Callable[[], Path] = day_store_root
    # the designated window table, the last date the
    # lineage read (catalog and ledger), today's CT date, and the registration-side window checks
    confirmation_windows: Callable[[], Any] = confirmation_windows
    lineage_last_read: Callable[[], date] = _lineage_unwired
    today_ct: Callable[[], date] = today_ct
    closed_window_refusal: Callable[[str, date, date], Exception | None] = closed_window_refusal
    catalogued_roots: Callable[[], frozenset[str]] = catalogued_roots
    confirmation_gap: Callable[[Sequence[str], date, date], tuple[int, int]] = confirmation_gap
    # (fees firm, cost spec, event_costs, root, contracts) -> None, raising when the firm's
    # fee file or the cost model has no row for the root; run before any begin (registration, its dry run,
    # the runner's prepare). default_deps wires root_costs_of; the default checks nothing (test fakes)
    root_costs: Callable[[str, str, str, str, int], None] = root_costs_unchecked


def _engine(module: str, name: str) -> Any:
    return getattr(importlib.import_module(f"pfb.engine.{module}"), name)


def store_relative(path: str, roots: Mapping[str, Path]) -> str:
    """'<store>/<path inside it>' (research, step2 or hist): no home path enters a tracked record."""
    candidate = Path(path)
    for name, root in roots.items():
        for base in (root, root.resolve()):
            for target in (candidate, candidate.resolve()):
                if target.is_relative_to(base):
                    return f"{name}/{target.relative_to(base).as_posix()}"
    raise ValueError(f"data file {candidate.name} lies under no configured store root")


def _field(item: Any, key: str) -> str:
    value = item.get(key) if isinstance(item, Mapping) else getattr(item, key)
    if not isinstance(value, str):
        raise TypeError(f"provenance item has no string {key!r}")
    return value


def provenance_pairs(provenance: Any, roots: Mapping[str, Path]) -> DataFiles:
    """(path, sha256) of every data file a RunResult's provenance names, in its order."""
    items = provenance
    if isinstance(provenance, Mapping):
        items = provenance.get("data_files", provenance.get("files", ()))
    return tuple((store_relative(_field(i, "path"), roots), _field(i, "sha256")) for i in items)


def _lookahead(strategy: Any, params: Mapping[str, Any], seed: int) -> tuple[str, ...]:
    """Step 1's check on synthetic bars (pfb.engine.lookahead.lookahead_check): 20 seeded
    random cuts, cuts after entry then exit bars, a cut after every bar of SWEEP_SESSIONS sessions spread
    evenly, the full call last. A DAY_INPUTS strategy's bars carry in_<column> arrays joined from seeded
    synthetic rows (pfb.engine.dayinputs; no table is read). Returns the check's warnings ("look-ahead check
    saw no signal") for the result; raises LookAheadDetected."""
    bars = _engine("synthetic", "synthetic_bars")(strategy.spec.root, seed=seed)
    bars = _engine("dayinputs", "with_synthetic_inputs")(bars, strategy, seed)  # synthetic day rows
    sessions = _engine("lookahead", "SWEEP_SESSIONS")
    check = _engine("lookahead", "lookahead_check")(strategy.generate, bars, dict(params), seed,
                                                    sweep_sessions=sessions)  # fmt: skip
    return tuple(check.warnings)


def default_deps(paths_toml: Path | None = None) -> RunnerDeps:
    """The real modules: instruments, costs, data (gateway files_for) and the engine. config/paths.toml is
    read on first use (without it, the demo store's paths); a broken paths file raises PathsConfigError at
    the first step that needs it (registry config, store roots, data files, costs, coverage)."""
    from pfb.costs.events import load_cost_model_for, load_pinned_calendar
    from pfb.costs.fees import load_fees
    from pfb.data.catalog import load_catalog
    from pfb.data.daystore import store_root
    from pfb.data.gateway import DataGateway
    from pfb.data.paths import DEFAULT_PATHS_TOML, StorePaths, load_paths
    from pfb.data.windows import load_windows
    from pfb.instruments.table import load_instruments

    instruments = load_instruments()

    @functools.cache
    def paths() -> StorePaths:
        return load_paths(paths_toml or DEFAULT_PATHS_TOML)

    def roots() -> Mapping[str, Path]:
        return paths().store_roots()

    def data_files(root: str, first: date, last: date, *, grant: Any = None) -> DataFiles:
        gateway = DataGateway(
            paths(), load_windows(), load_catalog(), instruments.tick_fixed_of, instruments.price_factor_of
        )
        named = roots()
        entries = gateway.files_for(root, first, last, grant=grant) if grant is not None else (
            gateway.files_for(root, first, last))  # fmt: skip
        return tuple((store_relative(e.path, named), e.sha256) for e in entries)

    def lineage() -> date:
        from pfb.runner.confirm import lineage_last_read

        return lineage_last_read(
            catalog_last_trade_date(), RegistryConfig.for_repo(paths().upstream_root)
        )

    def cost_model(spec: str, event_costs: str) -> Any:
        return load_cost_model_for(spec, event_costs, instruments, paths())

    def cost_ids(spec: str, event_costs: str) -> tuple[str, str]:
        model = cost_model(spec, event_costs)
        return model.model_id, model.config_sha256

    def coverage(first: date, last: date) -> None:
        load_pinned_calendar(paths().release_calendar).require_covers(first, last)

    return RunnerDeps(
        load_strategy=lambda p: _engine("strategy", "load_strategy")(p),
        lint_strategy=lambda p: _engine("lint", "lint_strategy")(p),
        lookahead_check=_lookahead,
        run_strategy=lambda *a, **k: _engine("run", "run_strategy")(*a, **k),
        make_permit=lambda **k: _engine("permit", "RunPermit")(**k),
        engine_version=lambda: str(importlib.import_module("pfb.engine").ENGINE_VERSION),
        instruments_sha256=lambda: instruments.sha256,
        cost_model_ids=cost_ids,
        fees_sha256=lambda firm: load_fees(firm, instruments=instruments).sha256,
        closed_windows_sha256=lambda: load_windows().sha256,
        data_files=data_files,
        provenance_files=lambda result: provenance_pairs(result.provenance, roots()),
        registry_config=lambda: RegistryConfig.for_repo(paths().upstream_root),
        store_roots=roots,
        event_coverage=coverage,
        day_inputs_root=lambda: store_root(paths_toml or DEFAULT_PATHS_TOML),
        lineage_last_read=lineage,
        root_costs=root_costs_of(lambda firm: load_fees(firm, instruments=instruments), cost_model),
    )
