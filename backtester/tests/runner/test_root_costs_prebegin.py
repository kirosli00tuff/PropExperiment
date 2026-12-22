"""A root with no fee row or no slippage row is refused BEFORE begin, in registration, its dry
run and the runner's prepare (RunRefused naming firm and root, nothing appended, N unchanged)."""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trials"))

from book_support import book_text, member_toml, write_book  # noqa: E402  # pyright: ignore[reportMissingImports]
from registry_env import HYPOTHESIS_REL, STRATEGY_REL, Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from trial_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    FakeTrialEngine,
    kinds,
    n_of,
    temp_paths_toml,
)

from pfb.costs.fees import UnknownFeeRoot, load_fees  # noqa: E402
from pfb.costs.model import UnknownCostRoot  # noqa: E402
from pfb.instruments.table import load_instruments  # noqa: E402
from pfb.registry.api import create_genesis, register_hypothesis  # noqa: E402
from pfb.runner.api import RunRefused, run  # noqa: E402
from pfb.runner.deps import RunnerDeps, default_deps, root_costs_of  # noqa: E402
from pfb.runner.register import dry_run, register  # noqa: E402

NO_FEE_ROOT = "6N"  # topstep.toml lists 6E, 6A, 6B, 6C and 6J, never 6N (admissible, no fee row)


class _AnyRootModel:
    """A cost model with a slippage row for every root but `missing`."""

    def __init__(self, missing: str | None = None) -> None:
        self.missing = missing

    def slippage_cents(self, root: str, contracts: int) -> object:
        if root == self.missing:
            raise UnknownCostRoot(f"cost model 'book' has no row for {root!r}")
        return ()


def _real_fees_check(missing_cost: str | None = None) -> Any:
    instruments = load_instruments()
    return root_costs_of(
        lambda firm: load_fees(firm, instruments=instruments), lambda spec, ev: _AnyRootModel(missing_cost)
    )


def _deps(env: Env, engine: FakeTrialEngine, missing_cost: str | None = None) -> RunnerDeps:
    return replace(engine.deps(env), root_costs=_real_fees_check(missing_cost))


@pytest.fixture
def genesis(env: Env) -> Env:
    create_genesis(env.config)
    env.checkpoint()
    return env


def _hypothesis_file(env: Env, roots: str) -> Path:
    path = env.write(HYPOTHESIS_REL, env.hypothesis_text(roots=roots))
    env.commit()
    return path


def test_the_dry_run_refuses_a_root_without_a_fee_row_naming_firm_and_root(genesis: Env) -> None:
    # Arrange
    path = _hypothesis_file(genesis, f'["MNQ", "{NO_FEE_ROOT}"]')
    before = genesis.config.registry_path.read_bytes()
    # Act
    found = dry_run(path, _deps(genesis, FakeTrialEngine()))
    # Assert
    refused = [e for e in found if isinstance(e, RunRefused)]
    assert len(refused) == 1
    assert "UnknownFeeRoot" in str(refused[0]) and "'topstep'" in str(refused[0])
    assert f"'{NO_FEE_ROOT}'" in str(refused[0])
    assert genesis.config.registry_path.read_bytes() == before


def test_registration_refuses_a_root_without_a_fee_row_and_n_is_unchanged(genesis: Env) -> None:
    path = _hypothesis_file(genesis, f'["MNQ", "{NO_FEE_ROOT}"]')
    n0 = n_of(genesis)
    with pytest.raises(RunRefused, match=f"firm 'topstep', root '{NO_FEE_ROOT}'"):
        register(path, _deps(genesis, FakeTrialEngine()))
    assert kinds(genesis) == ["genesis"] and n_of(genesis) == n0


def test_registration_refuses_a_root_without_a_slippage_row(genesis: Env) -> None:
    path = _hypothesis_file(genesis, '["MNQ"]')
    with pytest.raises(RunRefused, match="UnknownCostRoot: firm 'topstep', root 'MNQ'"):
        register(path, _deps(genesis, FakeTrialEngine(), missing_cost="MNQ"))
    assert kinds(genesis) == ["genesis"]


def test_a_root_with_both_rows_registers(genesis: Env) -> None:
    path = _hypothesis_file(genesis, '["MNQ"]')
    register(path, _deps(genesis, FakeTrialEngine()))
    assert kinds(genesis) == ["genesis", "hypothesis"]


def test_the_book_dry_run_checks_every_member_root(genesis: Env) -> None:
    # Arrange: two members, the second on a root the firm's fee file does not list
    sha = genesis.strategy_sha
    rows = [member_toml(sha, a=1), member_toml(sha, a=2, root=NO_FEE_ROOT)]
    path = write_book(genesis, book_text(sha, members=rows))
    before = genesis.config.registry_path.read_bytes()
    # Act
    found = dry_run(path, _deps(genesis, FakeTrialEngine()))
    # Assert
    refused = [str(e) for e in found if isinstance(e, RunRefused)]
    assert refused and all(f"root '{NO_FEE_ROOT}'" in r for r in refused)
    assert genesis.config.registry_path.read_bytes() == before


def test_the_book_registration_refuses_a_member_root_without_a_fee_row(genesis: Env) -> None:
    sha = genesis.strategy_sha
    rows = [member_toml(sha, a=1), member_toml(sha, a=2, root=NO_FEE_ROOT)]
    path = write_book(genesis, book_text(sha, members=rows))
    with pytest.raises(RunRefused, match=f"root '{NO_FEE_ROOT}'"):
        register(path, _deps(genesis, FakeTrialEngine()))
    assert kinds(genesis) == ["genesis"]


def test_the_runner_refuses_a_trial_before_begin_when_the_root_has_no_fee_row(genesis: Env) -> None:
    # Arrange: H1 registered on MNQ; then the firm's fee file is taken to list no MNQ
    genesis.write(HYPOTHESIS_REL, genesis.hypothesis_text())
    genesis.commit()
    register_hypothesis(genesis.repo / HYPOTHESIS_REL, genesis.config, genesis.facts())
    genesis.checkpoint()
    engine = FakeTrialEngine()
    calls: list[tuple[str, ...]] = []

    def no_mnq(firm: str, model: str, event_costs: str, root: str, contracts: int) -> None:
        calls.append((firm, model, event_costs, root, str(contracts)))
        raise UnknownFeeRoot(f"firm {firm!r} lists no commission for {root!r}")

    deps = replace(engine.deps(genesis), root_costs=no_mnq)
    n0, before = n_of(genesis), genesis.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(RunRefused, match="UnknownFeeRoot: firm 'topstep', root 'MNQ'"):
        run(genesis.repo / STRATEGY_REL, kind="trial", hypothesis_path=Path(HYPOTHESIS_REL), deps=deps,
            runs_dir=genesis.repo / "runs")  # fmt: skip
    assert calls == [("topstep", "book", "off", "MNQ", "1")]
    assert genesis.config.registry_path.read_bytes() == before and n_of(genesis) == n0
    assert not engine.called("run_strategy")


def test_default_deps_wires_the_real_fee_and_slippage_lookups(tmp_path: Path) -> None:
    check = default_deps(temp_paths_toml(tmp_path)).root_costs
    check("topstep", "fixed:1", "off", "6E", 1)  # both rows exist: no refusal
    with pytest.raises(UnknownFeeRoot, match=NO_FEE_ROOT):
        check("topstep", "fixed:1", "off", NO_FEE_ROOT, 1)
