"""A release-calendar fault under event_costs "on" while the cost model is identified
(deps.cost_model_ids raises ReleaseCalendarError, a CostModelError) is a refusal of register and dry_run,
not a traceback; nothing is appended to the ledger."""

from __future__ import annotations

from dataclasses import replace

import pytest
from registry_env import HYPOTHESIS_REL, Env  # pyright: ignore[reportMissingImports]
from trial_support import FakeTrialEngine  # pyright: ignore[reportMissingImports]

from pfb.costs.events import ReleaseCalendarError
from pfb.runner.api import RunRefused
from pfb.runner.deps import RunnerDeps
from pfb.runner.register import dry_run, register

ON = {"cost__event_costs": '"on"'}


def _bad_calendar(spec: str, event_costs: str) -> tuple[str, str]:
    raise ReleaseCalendarError("calendar sha256 does not match its pin")


def _deps(env: Env) -> RunnerDeps:
    return replace(FakeTrialEngine().deps(env), cost_model_ids=_bad_calendar)


def test_a_calendar_fault_identifying_the_cost_model_is_a_refusal_and_appends_nothing(
    genesis_env: Env,
) -> None:
    # Arrange
    genesis_env.write(HYPOTHESIS_REL, genesis_env.hypothesis_text(**ON))
    genesis_env.commit()
    before = genesis_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(RunRefused, match="ReleaseCalendarError"):
        register(genesis_env.repo / HYPOTHESIS_REL, _deps(genesis_env))
    found = dry_run(genesis_env.repo / HYPOTHESIS_REL, _deps(genesis_env))
    assert any(isinstance(e, RunRefused) and "ReleaseCalendarError" in str(e) for e in found)
    assert genesis_env.config.registry_path.read_bytes() == before
