"""A DAY_INPUTS strategy's table is checked before any begin (trial, engine_check) and at
registration (with and without dry_run): PENDING pin, missing table, sha mismatch and bad schema are refused
by name with the ledger untouched and N unchanged; a synthetic run never reads the table. Fake engine,
temporary repositories, ledgers and ext-store roots only."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import polars as pl
import pytest
from registry_env import HYPOTHESIS_REL, STRATEGY_REL, Env  # pyright: ignore[reportMissingImports]
from trial_support import FakeTrialEngine, kinds  # pyright: ignore[reportMissingImports]

from pfb.engine.dayinputs import (
    DayInputsSchemaInvalid,
    DayInputsShaMismatch,
    DayInputsShaNotPinned,
    DayInputsTableMissing,
)
from pfb.engine.lint import lint_strategy
from pfb.engine.strategy import (
    DayInputsError,
    DayInputsInvalid,
    DayInputsSpec,
    load_strategy,
    parse_day_inputs,
)
from pfb.runner.api import run
from pfb.runner.deps import RunnerDeps
from pfb.runner.register import dry_run, register

TABLE = "derived/day_inputs/h1.parquet"
GROUPS = [{"avail": "avail_ns", "columns": {"keep": [0, 1], "r": [-9, 9]}}]
GOOD = pl.DataFrame(
    {"trade_date": pl.Series([date(2025, 4, 7)], dtype=pl.Date), "avail_ns": [1], "keep": [1], "r": [2]},
    schema={"trade_date": pl.Date, "avail_ns": pl.Int64, "keep": pl.Int64, "r": pl.Int64},
)
CASES = ["pending", "missing", "mismatch", "schema"]
REFUSAL = {"pending": DayInputsShaNotPinned, "missing": DayInputsTableMissing,
           "mismatch": DayInputsShaMismatch, "schema": DayInputsSchemaInvalid}  # fmt: skip


@dataclass
class DayEngine(FakeTrialEngine):
    """The trial fake whose strategy declares DAY_INPUTS; day_inputs_root counts its calls."""

    day_spec: DayInputsSpec | None = None
    ext_root: Path | None = None
    root_calls: int = 0

    def strategy(self, path: Path) -> Any:
        return SimpleNamespace(**vars(super().strategy(path)), day_inputs=self.day_spec)

    def root(self) -> Path:
        self.root_calls += 1
        assert self.ext_root is not None
        return self.ext_root

    def day_deps(self, env: Env) -> RunnerDeps:
        return replace(self.deps(env), day_inputs_root=self.root)


def _write(ext_root: Path, frame: pl.DataFrame) -> str:
    buffer = io.BytesIO()
    frame.write_parquet(buffer)
    target = ext_root / TABLE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(buffer.getvalue())
    return hashlib.sha256(buffer.getvalue()).hexdigest()


def _engine(tmp_path: Path, case: str) -> DayEngine:
    """A strategy whose table is in state `case` ("good" passes every check)."""
    ext_root = tmp_path / "ext"
    ext_root.mkdir()
    sha = "PENDING: not built"
    if case in ("good", "mismatch"):
        sha = _write(ext_root, GOOD)
    if case == "mismatch":
        _write(ext_root, GOOD.with_columns(pl.lit(3, dtype=pl.Int64).alias("r")))
    if case == "schema":
        sha = _write(ext_root, GOOD.drop("r"))
    if case == "missing":
        sha = "c" * 64
    spec = parse_day_inputs({"table": TABLE, "sha256": sha, "groups": GROUPS})
    return DayEngine(day_spec=spec, ext_root=ext_root)


def _trial(env: Env, engine: DayEngine) -> Any:
    return run(env.repo / STRATEGY_REL, kind="trial", hypothesis_path=Path(HYPOTHESIS_REL),
               deps=engine.day_deps(env), runs_dir=env.repo / "runs")  # fmt: skip


# ------------------------------------------------------------------------------ before begin ----
@pytest.mark.parametrize("case", CASES)
def test_a_trial_with_a_bad_table_is_refused_before_begin(trial_env: Env, tmp_path: Path, case: str) -> None:
    # Arrange
    engine = _engine(tmp_path, case)
    before = trial_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(REFUSAL[case]):
        _trial(trial_env, engine)
    assert trial_env.config.registry_path.read_bytes() == before
    assert kinds(trial_env) == ["genesis", "hypothesis"] and not engine.called("run_strategy")


@pytest.mark.parametrize("case", CASES)
def test_an_engine_check_with_a_bad_table_is_refused_before_begin(
    genesis_env: Env, tmp_path: Path, case: str
) -> None:
    genesis_env.write("config/engine_checks.toml", genesis_env.engine_checks_text())
    genesis_env.commit()
    engine = _engine(tmp_path, case)
    before = genesis_env.config.registry_path.read_bytes()
    with pytest.raises(REFUSAL[case]):
        run(genesis_env.repo / STRATEGY_REL, kind="engine_check", check_id="E3",
            deps=engine.day_deps(genesis_env), runs_dir=genesis_env.repo / "runs")  # fmt: skip
    assert genesis_env.config.registry_path.read_bytes() == before


def test_a_trial_with_a_good_table_begins_and_reads_the_root_once(trial_env: Env, tmp_path: Path) -> None:
    engine = _engine(tmp_path, "good")
    outcome = _trial(trial_env, engine)
    assert outcome.result_record["status"] == "ok" and engine.root_calls == 1
    assert kinds(trial_env) == ["genesis", "hypothesis", "trial", "result"]


def test_a_pending_pin_is_refused_without_asking_for_the_root(trial_env: Env, tmp_path: Path) -> None:
    engine = _engine(tmp_path, "pending")
    with pytest.raises(DayInputsShaNotPinned):
        _trial(trial_env, engine)
    assert engine.root_calls == 0


def test_a_synthetic_run_never_reads_the_table(genesis_env: Env, tmp_path: Path) -> None:
    # Arrange: a PENDING pin and no table; the synthetic kind is run all the same
    engine = _engine(tmp_path, "pending")
    # Act
    outcome = run(genesis_env.repo / STRATEGY_REL, kind="synthetic", deps=engine.day_deps(genesis_env),
                  runs_dir=genesis_env.repo / "runs")  # fmt: skip
    # Assert
    assert outcome.result_record["status"] == "ok" and engine.root_calls == 0
    assert engine.called("run_strategy")[0]["source"] == "synthetic"


# ------------------------------------------------------------------------------ registration ----
@pytest.mark.parametrize("case", CASES)
def test_registration_refuses_a_bad_table_with_and_without_dry_run(
    genesis_env: Env, tmp_path: Path, case: str
) -> None:
    # Arrange
    genesis_env.write(HYPOTHESIS_REL, genesis_env.hypothesis_text())
    genesis_env.commit()
    engine = _engine(tmp_path, case)
    before = genesis_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(REFUSAL[case]):
        register(genesis_env.repo / HYPOTHESIS_REL, engine.day_deps(genesis_env))
    found = dry_run(genesis_env.repo / HYPOTHESIS_REL, engine.day_deps(genesis_env))
    assert [type(e) for e in found if isinstance(e, DayInputsError)] == [REFUSAL[case]]
    assert genesis_env.config.registry_path.read_bytes() == before


def test_registration_with_a_good_table_appends_the_hypothesis(genesis_env: Env, tmp_path: Path) -> None:
    genesis_env.write(HYPOTHESIS_REL, genesis_env.hypothesis_text())
    genesis_env.commit()
    engine = _engine(tmp_path, "good")
    assert dry_run(genesis_env.repo / HYPOTHESIS_REL, engine.day_deps(genesis_env)) == []
    register(genesis_env.repo / HYPOTHESIS_REL, engine.day_deps(genesis_env))
    assert kinds(genesis_env) == ["genesis", "hypothesis"]


# ------------------------------------------------------------------------------- bad shape ----
BAD_SHAPE = """SPEC = {"hypothesis_id": "H1", "root": "MNQ", "bar_minutes": 1, "session": "globex",
        "contracts": 1, "params": {"a": {"default": 1, "grid": [1, 2, 3]}}}
DAY_INPUTS = {"table": "derived/day_inputs/h1.parquet", "sha256": "PENDING", "groups": []}


def generate(bars, params):
    return {}
"""


def _real_loader(engine: DayEngine, env: Env) -> RunnerDeps:
    return replace(engine.day_deps(env), load_strategy=load_strategy, lint_strategy=lint_strategy)


def test_a_bad_day_inputs_shape_is_refused_at_load_before_begin(trial_env: Env, tmp_path: Path) -> None:
    # Arrange: the real lint and loader read a strategy whose DAY_INPUTS has no group
    path = tmp_path / "bad_shape.py"
    path.write_text(BAD_SHAPE)
    engine = _engine(tmp_path, "good")
    before = trial_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(DayInputsInvalid):
        run(path, kind="trial", hypothesis_path=Path(HYPOTHESIS_REL), deps=_real_loader(engine, trial_env),
            runs_dir=trial_env.repo / "runs")  # fmt: skip
    assert trial_env.config.registry_path.read_bytes() == before and engine.root_calls == 0


def test_registration_refuses_a_bad_day_inputs_shape(genesis_env: Env, tmp_path: Path) -> None:
    genesis_env.write(STRATEGY_REL, BAD_SHAPE)
    genesis_env.write(HYPOTHESIS_REL, genesis_env.hypothesis_text())
    genesis_env.commit()
    deps = _real_loader(_engine(tmp_path, "good"), genesis_env)
    before = genesis_env.config.registry_path.read_bytes()
    with pytest.raises(DayInputsInvalid):
        register(genesis_env.repo / HYPOTHESIS_REL, deps)
    found = dry_run(genesis_env.repo / HYPOTHESIS_REL, deps)
    assert [type(e) for e in found if isinstance(e, DayInputsError)] == [DayInputsInvalid]
    assert genesis_env.config.registry_path.read_bytes() == before
