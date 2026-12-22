"""Once a member trial of a confirmation read exists, every
later member trial runs at that first member begin's code_sha256 and instruments_sha256, at begin and in
replay; no flag lifts it (CodeChanged). Before the first member begin, and for an ordinary hypothesis,
allow_code_change works as before."""

from __future__ import annotations

import copy

import pytest
from confirm_env import (  # pyright: ignore[reportMissingImports]
    AFTER_W,
    Clock,
    begin_member,
    finish_ok,
    read_text,
    register_read,
)
from registry_env import ENGINE_REL, SHA_B, Env  # pyright: ignore[reportMissingImports]

from pfb.registry.api import create_genesis, read_state
from pfb.registry.chain import read_ledger
from pfb.registry.confirmreg import append_confirm_begin
from pfb.registry.errors import CodeChanged
from pfb.registry.records import config_id, replay

FIRST_RAN = "cannot change code after its first member ran"


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


@pytest.fixture
def begun_env(env: Env, clock: Clock) -> Env:
    """Read 1 (form t, k = 2) registered, begun after W, member 0 run to an ok result."""
    create_genesis(env.config)
    register_read(env, read_text(env, grid="a = [1, 2]", budget=2))
    clock.set(AFTER_W)
    append_confirm_begin(env.config, 1)
    finish_ok(env, begin_member(env, a=1))
    return env


def _edit_code(env: Env) -> None:
    env.write(ENGINE_REL, "v = 2  # an engine edit after member 0 read W\n")
    env.commit()
    env.checkpoint()


@pytest.mark.parametrize("allow", [False, True], ids=["no-flag", "allow_code_change"])
def test_a_later_member_after_a_code_change_is_refused_whatever_the_flag(begun_env: Env, allow: bool) -> None:
    # Arrange
    _edit_code(begun_env)
    before = begun_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(CodeChanged, match=FIRST_RAN) as caught:
        begin_member(begun_env, a=2, allow_code_change=allow)
    assert "allow_code_change" not in str(caught.value)  # the text does not invite the flag
    assert begun_env.config.registry_path.read_bytes() == before


@pytest.mark.parametrize("allow", [False, True], ids=["no-flag", "allow_code_change"])
def test_a_later_member_with_other_instruments_is_refused(begun_env: Env, allow: bool) -> None:
    before = begun_env.config.registry_path.read_bytes()
    with pytest.raises(CodeChanged, match=FIRST_RAN):
        begin_member(begun_env, a=2, instruments_sha256=SHA_B, allow_code_change=allow)
    assert begun_env.config.registry_path.read_bytes() == before


def test_a_later_member_at_the_first_members_code_begins(begun_env: Env) -> None:
    receipt = begin_member(begun_env, a=2)
    assert receipt.kind == "trial"


def test_a_code_change_before_the_first_member_begin_needs_no_flag(env: Env, clock: Clock) -> None:
    # Arrange: registration pins the verdict code only; the engine may change before any member ran
    create_genesis(env.config)
    register_read(env, read_text(env, grid="a = [1, 2]", budget=2))
    clock.set(AFTER_W)
    append_confirm_begin(env.config, 1)
    _edit_code(env)
    # Act
    first = begin_member(env, a=1)
    second = begin_member(env, a=2)
    # Assert
    assert first.record["code_sha256"] == second.record["code_sha256"]


@pytest.mark.parametrize("key", ["code_sha256", "instruments_sha256"])
def test_replay_refuses_a_later_member_begin_at_another_code_or_instruments(begun_env: Env, key: str) -> None:
    # Arrange: member 1 begun at the same code, then its begin record altered in a copy of the ledger
    begin_member(begun_env, a=2)
    records = [copy.deepcopy(dict(line.record)) for line in read_ledger(begun_env.config.registry_path)]
    index = max(i for i, r in enumerate(records) if r["kind"] == "trial")
    records[index][key] = "f" * 64
    records[index]["configurations"] = [config_id(records[index])]  # the altered run's own id
    # Act / Assert
    with pytest.raises(CodeChanged, match=FIRST_RAN):
        replay(records)


def test_an_ordinary_hypothesis_keeps_its_allow_code_change(trial_env: Env) -> None:
    trial_env.begin_trial()
    _edit_code(trial_env)
    receipt = trial_env.begin_trial(allow_code_change=True)
    assert receipt.kind == "trial"
    assert read_state(trial_env.config).n == receipt.n_after


def test_a_book_read_member_after_a_code_change_is_refused_whatever_the_flag(env: Env, clock: Clock) -> None:
    from test_confirm_replay import (  # pyright: ignore[reportMissingImports]
        BOOK_READ_ID,
        BOOK_READ_REL,
        _book_read_text,  # pyright: ignore[reportPrivateUsage]
        _discovery_trial,  # pyright: ignore[reportPrivateUsage]
        _register_book_read,  # pyright: ignore[reportPrivateUsage]
    )

    # Arrange: a book read (k = 1), its first book member run, then an engine edit
    create_genesis(env.config)
    env.write(BOOK_READ_REL, _book_read_text(env, _discovery_trial(env)))
    env.commit()
    _register_book_read(env)
    clock.set(AFTER_W)
    append_confirm_begin(env.config, 1)
    finish_ok(env, begin_member(env, a=1, rel=BOOK_READ_REL, hyp_id=BOOK_READ_ID))
    _edit_code(env)
    # Act / Assert
    with pytest.raises(CodeChanged, match=FIRST_RAN):
        begin_member(env, a=2, rel=BOOK_READ_REL, hyp_id=BOOK_READ_ID, allow_code_change=True)
