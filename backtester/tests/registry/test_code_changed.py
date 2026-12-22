"""A trial of a hypothesis whose earlier trials all began at another code_sha256 is refused
before begin (CodeChanged), since its configurations would count again; an explicit override
(allow_code_change) begins it with a warning in the begin record. The N rules are unchanged."""

from __future__ import annotations

import pytest
from registry_env import ENGINE_REL, Env

from pfb.registry.api import CODE_CHANGED_WARNING, code_change, read_state
from pfb.registry.chain import read_ledger
from pfb.registry.errors import CodeChanged


def _lines(env: Env) -> int:
    return len(read_ledger(env.config.registry_path))


def test_the_first_trial_of_a_hypothesis_is_not_refused(trial_env: Env) -> None:
    assert trial_env.begin_trial().n_after == 303


def test_a_rerun_at_the_same_code_is_not_refused(trial_env: Env) -> None:
    trial_env.begin_trial()
    assert trial_env.begin_trial().n_after == 303


def test_a_trial_after_a_code_edit_is_refused_before_begin(trial_env: Env) -> None:
    # Arrange: one trial of H1 at the first code, then an edit under src/pfb
    first = trial_env.begin_trial()
    trial_env.write(ENGINE_REL, "v = 2  # any edit under src/pfb\n")
    trial_env.commit()
    before = _lines(trial_env)
    # Act / Assert: refused, nothing appended, N unchanged
    with pytest.raises(CodeChanged, match="allow_code_change"):
        trial_env.begin_trial()
    assert _lines(trial_env) == before
    assert read_state(trial_env.config).n == first.n_after


def test_the_override_begins_the_trial_and_records_a_warning(trial_env: Env) -> None:
    first = trial_env.begin_trial()
    trial_env.write(ENGINE_REL, "v = 2\n")
    trial_env.commit()
    second = trial_env.begin_trial(allow_code_change=True)
    assert second.n_after == first.n_after + 1  # N rules unchanged: a new configuration counts
    assert any(w.startswith(CODE_CHANGED_WARNING) for w in second.record["warnings"])
    assert not any(w.startswith(CODE_CHANGED_WARNING) for w in first.record["warnings"])


def test_once_a_trial_began_at_the_new_code_no_override_is_needed(trial_env: Env) -> None:
    trial_env.begin_trial()
    trial_env.write(ENGINE_REL, "v = 2\n")
    trial_env.commit()
    trial_env.begin_trial(allow_code_change=True)
    assert trial_env.begin_trial().n_after == 304


def test_code_change_names_the_earlier_codes_only_when_none_is_the_current(trial_env: Env) -> None:
    state = read_state(trial_env.config)
    assert code_change(state, "H1", "c" * 64) == ()  # no earlier begin
    receipt = trial_env.begin_trial()
    state = read_state(trial_env.config)
    code = receipt.record["code_sha256"]
    assert code_change(state, "H1", code) == ()
    assert code_change(state, "H1", "c" * 64) == (code,)
    assert code_change(state, "H2", "c" * 64) == ()


def test_other_kinds_are_never_refused(trial_env: Env) -> None:
    trial_env.begin_trial()
    trial_env.write(ENGINE_REL, "v = 2\n")
    trial_env.commit()
    trial_env.checkpoint()
    from pfb.registry.api import begin

    assert begin(trial_env.request("synthetic"), config=trial_env.config).kind == "synthetic"


def test_a_planned_set_is_refused_as_code_changed_before_the_budget(trial_env: Env) -> None:
    from dataclasses import replace

    from pfb.registry.api import plan_configurations

    trial_env.begin_trial()
    trial_env.write(ENGINE_REL, "v = 2\n")
    trial_env.commit()
    trial_env.checkpoint()
    requests = [trial_env.request("trial", params={"a": a}) for a in (1, 2, 3)]  # 3 new > budget 2
    with pytest.raises(CodeChanged):
        plan_configurations(requests, config=trial_env.config)
    allowed = [replace(r, allow_code_change=True) for r in requests]
    from pfb.registry.errors import BudgetExceeded

    with pytest.raises(BudgetExceeded):  # the override passes the code check; the budget still holds
        plan_configurations(allowed, config=trial_env.config)
    assert plan_configurations(allowed[:1], config=trial_env.config) == 1
