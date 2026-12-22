"""Registry side: a book's confirmation read registers its cap in integer micro units
("cap_units" in the record's book member entry); registration refuses a book read without it (and a schema-2
read with one), and replay refuses a record whose book member entry lacks it or holds a non-positive or
non-int value. Tmp ledgers only."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest
from confirm_env import (  # pyright: ignore[reportMissingImports]
    W_FIRST,
    W_LAST,
    Clock,
    confirmation_toml,
    context,
    finish_ok,
    read_text,
    register_read,
)
from registry_env import HYPOTHESIS_REL, Env  # pyright: ignore[reportMissingImports]

from pfb.registry.api import create_genesis, read_state, register_hypothesis
from pfb.registry.chain import read_ledger
from pfb.registry.confirmkeys import MEMBER_BOOK_KEYS
from pfb.registry.confirmreg import register_confirmation
from pfb.registry.errors import ChainBroken, ConfirmationInvalid
from pfb.registry.records import replay

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trials"))
from book_support import book_text, member_toml  # noqa: E402  # pyright: ignore[reportMissingImports]

BOOK_READ_REL, BOOK_READ_ID = "hypotheses/cbcap.toml", "CBCAP"
CAP = 50
UNITS = (1, 1)  # both book members on MNQ, a micro root (1 micro unit a contract)


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


def _book_text(env: Env, run_id: str) -> str:
    rows = [member_toml(env.strategy_sha, a=a, window=(W_FIRST, W_LAST)) for a in (1, 2)]
    text = book_text(env.strategy_sha, members=rows, book_id=BOOK_READ_ID)
    source = f'[book.correlation]\nruns = ["{run_id}"]\nmeasured = 0.0\n'
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


@pytest.fixture
def book_env(env: Env, clock: Clock) -> Env:
    """Genesis, an ok discovery trial of H1 (the correlation source) and the committed book read file."""
    create_genesis(env.config)
    env.write(HYPOTHESIS_REL, env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    finish_ok(env, env.begin_trial())
    env.write(BOOK_READ_REL, _book_text(env, next(iter(read_state(env.config).results))))
    env.commit()
    return env


def _register(env: Env, **ctx: object) -> dict:
    ctx.setdefault("units", UNITS)  # a book read registers its units per contract beside its cap
    facts = [env.facts(spec_contracts=1)] * 2
    line = register_confirmation(env.repo / BOOK_READ_REL, env.config, facts, context(**ctx))
    env.checkpoint()
    return dict(line.record)


def _records(env: Env) -> list[dict]:
    return [copy.deepcopy(dict(line.record)) for line in read_ledger(env.config.registry_path)]


def test_a_book_read_registers_its_cap_in_the_book_member_entry(book_env: Env) -> None:
    # Act
    record = _register(book_env, cap_units=CAP)
    # Assert
    member = record["confirmation"]["members"][0]
    assert member == {"kind": "book", "roots": ["MNQ"], "members": 2, "cap_units": CAP, "units": [1, 1]}
    assert set(member) == MEMBER_BOOK_KEYS
    replay(_records(book_env))  # replays clean


@pytest.mark.parametrize("cap", [None, 0, -10, True])
def test_a_book_read_without_a_positive_int_cap_is_refused_and_writes_nothing(
    book_env: Env, cap: object
) -> None:
    # Arrange
    before = book_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(ConfirmationInvalid, match="cap_units"):
        _register(book_env, cap_units=cap)
    assert book_env.config.registry_path.read_bytes() == before


def test_a_schema_2_read_with_a_cap_is_refused(env: Env, clock: Clock) -> None:
    # Arrange
    create_genesis(env.config)
    before = env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(ConfirmationInvalid, match="cap_units"):
        register_read(env, read_text(env), cap_units=CAP)
    assert env.config.registry_path.read_bytes() == before


def test_a_schema_2_read_without_a_cap_registers_unchanged(env: Env, clock: Clock) -> None:
    create_genesis(env.config)
    line = register_read(env, read_text(env))
    assert "cap_units" not in line.record["confirmation"]["members"][0]


@pytest.mark.parametrize("value", ["<drop>", 0, -1, True, "50", 50.0])
def test_replay_refuses_a_book_member_entry_without_a_positive_int_cap(book_env: Env, value: object) -> None:
    # Arrange
    _register(book_env, cap_units=CAP)
    records = _records(book_env)
    member = next(r for r in records if r["kind"] == "confirm_read")["confirmation"]["members"][0]
    if value == "<drop>":
        del member["cap_units"]
    else:
        member["cap_units"] = value
    # Act / Assert
    with pytest.raises(ChainBroken, match="cap_units"):
        replay(records)


# ------------------------------------------------------------------ units per contract registered ----
@pytest.mark.parametrize("units", [None, (1,), (1, 1, 1), (0, 1), (1, -10), (True, 1), [1, 1.0]])
def test_a_book_read_without_valid_units_per_member_is_refused_and_writes_nothing(
    book_env: Env, units: object
) -> None:
    # Arrange
    before = book_env.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(ConfirmationInvalid, match="units"):
        _register(book_env, cap_units=CAP, units=units)
    assert book_env.config.registry_path.read_bytes() == before


def test_a_schema_2_read_with_units_is_refused(env: Env, clock: Clock) -> None:
    create_genesis(env.config)
    with pytest.raises(ConfirmationInvalid, match="units"):
        register_read(env, read_text(env), units=UNITS)


@pytest.mark.parametrize("value", ["<drop>", [1], [1, 1, 1], [0, 1], [1, True], [1, 1.0], "1,1", None])
def test_replay_refuses_a_book_member_entry_without_valid_units(book_env: Env, value: object) -> None:
    # Arrange
    _register(book_env, cap_units=CAP)
    records = _records(book_env)
    member = next(r for r in records if r["kind"] == "confirm_read")["confirmation"]["members"][0]
    if value == "<drop>":
        del member["units"]
    else:
        member["units"] = value
    # Act / Assert
    with pytest.raises(ChainBroken, match="units"):
        replay(records)
