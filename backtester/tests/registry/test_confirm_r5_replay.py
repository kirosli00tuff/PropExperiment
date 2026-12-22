"""A confirm_read's R5 floats replay within a relative 1e-9; every integer and
exact field is compared exactly; the integer decision is re-derived from the RECORDED floats; a recomputed
min edge that differs is accepted only when the target reaches both; an f table regenerated after
registration leaves the read replaying on its own recorded f. Tmp ledgers only."""

from __future__ import annotations

import copy
from typing import Any

import pytest
from confirm_env import Clock, read_text, register_read  # pyright: ignore[reportMissingImports]
from registry_env import Env  # pyright: ignore[reportMissingImports]

from pfb.confirm import power as confirm_power
from pfb.registry import confirmr5
from pfb.registry.api import create_genesis, read_state
from pfb.registry.confirmr5 import check_r5, within_tolerance
from pfb.registry.errors import ChainBroken, R5ReplayMismatch

NOISE_OK, NOISE_BAD = 1e-12, 1e-6


def _registered(env: Env, monkeypatch: pytest.MonkeyPatch, form: str) -> dict[str, Any]:
    Clock(monkeypatch)
    create_genesis(env.config)
    line = register_read(env, read_text(env, form=form))
    return dict(line.record)


@pytest.fixture
def read_e(env: Env, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    return _registered(env, monkeypatch, "e")


@pytest.fixture
def read_t(env: Env, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    return _registered(env, monkeypatch, "t")


def _check(record: dict[str, Any], recorded: dict[str, Any], derived: dict[str, Any]) -> dict[str, Any]:
    conf, power = record["confirmation"], record["power"]
    return check_r5(recorded, derived, form=conf["form"], s_cents=int(power["trade_sd_cents"]), power=power,
                    where="test")  # fmt: skip


def _moved(r5: dict[str, Any], key: str, rel: float) -> dict[str, Any]:
    out = copy.deepcopy(r5)
    out[key] = out[key] * (1.0 + rel)
    return out


# ------------------------------------------------------------------------------- the comparator ----
@pytest.mark.parametrize("form", ["e", "t"])
def test_a_recomputed_float_moved_by_1e_12_is_accepted_and_by_1e_6_refused(
    env: Env, monkeypatch: pytest.MonkeyPatch, form: str
) -> None:
    # Arrange
    record = _registered(env, monkeypatch, form)
    r5 = record["confirmation"]["r5"]
    floats = {"e": ("t_e", "required_ratio"), "t": ("t_conf", "z_conf", "k_a")}[form]
    for key in floats:
        # Act / Assert: the recorded block comes back for noise, a refusal for a real move
        assert _check(record, r5, _moved(r5, key, NOISE_OK)) == r5
        with pytest.raises(R5ReplayMismatch, match=key):
            _check(record, r5, _moved(r5, key, NOISE_BAD))


@pytest.mark.parametrize("form", ["e", "t"])
def test_a_recorded_float_moved_by_1e_6_is_refused_and_by_1e_12_accepted(
    env: Env, monkeypatch: pytest.MonkeyPatch, form: str
) -> None:
    record = _registered(env, monkeypatch, form)
    r5 = record["confirmation"]["r5"]
    key = "t_e" if form == "e" else "z_conf"  # a float the decision does not read
    assert _check(record, _moved(r5, key, NOISE_OK), r5)[key] == r5[key] * (1.0 + NOISE_OK)
    with pytest.raises(R5ReplayMismatch, match=key):
        _check(record, _moved(r5, key, NOISE_BAD), r5)


@pytest.mark.parametrize(
    ("form", "key", "value"),
    [("e", "trade_dates", 1), ("e", "target_edge_cents", 1), ("e", "f", "3/2"), ("e", "loss_ratio", "7/1"),
     ("e", "f_table_sha256", "0" * 64), ("t", "days", 1), ("t", "target_edge_cents", 1)],
)  # fmt: skip
def test_a_moved_integer_or_exact_field_is_refused(
    env: Env, monkeypatch: pytest.MonkeyPatch, form: str, key: str, value: object
) -> None:
    record = _registered(env, monkeypatch, form)
    r5 = record["confirmation"]["r5"]
    moved = {**r5, key: r5[key] + value if isinstance(value, int) else value}
    with pytest.raises(R5ReplayMismatch, match=key):
        _check(record, moved, r5)  # the recorded field moved
    with pytest.raises(R5ReplayMismatch, match=key):
        _check(record, r5, moved)  # the recomputed one moved


@pytest.mark.parametrize("form", ["e", "t"])
def test_a_moved_min_edge_or_a_flipped_decision_is_refused(
    env: Env, monkeypatch: pytest.MonkeyPatch, form: str
) -> None:
    record = _registered(env, monkeypatch, form)
    r5 = record["confirmation"]["r5"]
    edge, target = r5["min_edge_cents"], r5["target_edge_cents"]
    for bad in (
        {**r5, "min_edge_cents": edge + 1},  # no longer follows from the recorded floats
        {**r5, "min_edge_cents": edge - 1},
        {**r5, "passed": False},  # a flipped decision
        {**r5, "min_edge_cents": target + 1, "passed": True},  # target under the min edge, still "passed"
    ):
        with pytest.raises(R5ReplayMismatch, match="min_edge_cents|passed"):
            _check(record, bad, r5)


def test_a_differing_recomputed_min_edge_needs_the_target_to_reach_both(read_e: dict[str, Any]) -> None:
    r5 = read_e["confirmation"]["r5"]
    edge, target = r5["min_edge_cents"], r5["target_edge_cents"]
    assert edge < target  # the env's read has room under its target
    assert _check(read_e, r5, {**r5, "min_edge_cents": edge + 1}) == r5  # (iv): the target reaches both
    tight = {**r5, "target_edge_cents": edge}
    with pytest.raises(R5ReplayMismatch, match="does not reach both"):
        _check(read_e, tight, {**tight, "min_edge_cents": edge + 1})
    with pytest.raises(R5ReplayMismatch, match="does not reach both"):
        _check(read_e, tight, {**tight, "min_edge_cents": None})


def test_the_tolerance_is_relative_exact_and_refuses_non_floats() -> None:
    assert within_tolerance(1.0, 1.0 + 1e-10) and not within_tolerance(1.0, 1.0 + 2e-9)
    assert within_tolerance(1e-300, 1e-300 * (1 + 1e-10))
    assert not within_tolerance(1, 1.0) and not within_tolerance(float("nan"), float("nan"))
    assert not within_tolerance(True, 1.0) and not within_tolerance(float("inf"), float("inf"))


def test_an_r5_block_with_other_keys_is_refused(read_t: dict[str, Any]) -> None:
    r5 = read_t["confirmation"]["r5"]
    with pytest.raises(ChainBroken):
        _check(read_t, {k: v for k, v in r5.items() if k != "k_a"}, r5)


# ----------------------------------------------------------------------- the ledger under noise ----
def _noisy(monkeypatch: pytest.MonkeyPatch, rel: float) -> None:
    """A maths-library change: every t_e and every K factor moves by a relative rel."""
    real_te, real_k = confirm_power.t_e, confirm_power._sd_factor  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setattr(confirm_power, "t_e", lambda level: real_te(level) * (1.0 + rel))
    monkeypatch.setattr(confirm_power, "_sd_factor", lambda *a: real_k(*a) * (1.0 + rel))


@pytest.mark.parametrize("form", ["e", "t"])
def test_the_ledger_replays_under_1e_12_float_noise_and_refuses_1e_6(
    env: Env, monkeypatch: pytest.MonkeyPatch, form: str
) -> None:
    # Arrange
    _registered(env, monkeypatch, form)
    with monkeypatch.context() as mp:
        # Act / Assert: noise replays, the read is still there
        _noisy(mp, NOISE_OK)
        assert 1 in read_state(env.config).confirm_reads
    with monkeypatch.context() as mp:
        _noisy(mp, NOISE_BAD)
        with pytest.raises(R5ReplayMismatch):
            read_state(env.config)
    assert 1 in read_state(env.config).confirm_reads


def test_a_regenerated_f_table_leaves_the_read_on_its_recorded_f(
    env: Env, monkeypatch: pytest.MonkeyPatch, read_e: dict[str, Any]
) -> None:
    # Arrange: the table in force now gives another f and has another sha256
    other = "1" * 64
    monkeypatch.setattr(confirm_power, "lookup_f", lambda *a: confirm_power.Fraction(199, 100))
    # Act / Assert: under the SAME sha the lookup is redone and the moved f is refused ...
    with pytest.raises(R5ReplayMismatch, match="r5.f "):
        read_state(env.config)
    # ... under another sha the read replays on its recorded f, needing nothing of the live table
    monkeypatch.setattr(confirmr5, "live_f_table_sha256", lambda: other)
    assert read_state(env.config).confirm_reads[1]["confirmation"]["r5"] == read_e["confirmation"]["r5"]
    assert read_e["confirmation"]["r5"]["f_table_sha256"] == confirm_power.live_f_table_sha256()
