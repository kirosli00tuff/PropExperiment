"""Run_mc's payout_count (mean payouts taken per purchase, with its SE), a new descriptive output.

It reads the funded batch's n_payouts and must move no other output: a fake engine with and without the field
gives the same result apart from payout_count, and the kernel agrees with the scalar reference (rules.py).
Synthetic day paths and the repository's plan files only."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest

from pfb.prop.config import load_plan
from pfb.prop.days import from_day_nets
from pfb.prop.matrix import compact_result
from pfb.prop.mc import Engine, default_engine, run_mc, scalar_engine
from pfb.prop.types import END_BREACH, END_PASS, END_TIMEOUT, RuleUnknown

FIRMS = Path(__file__).resolve().parents[2] / "config" / "firms"
TOPSTEP_STD = FIRMS / "topstep" / "combine_xfa_standard_50k.toml"
N_DAYS, K_PASS, SEED = 10, 4, 20261120
DAYS = from_day_nets(list(range(N_DAYS)))


@dataclass(frozen=True)
class FakePlan:
    sha256: str = "e" * 64
    eval: dict = field(default_factory=lambda: {"time_limit_calendar_days": None})
    fees: dict = field(default_factory=lambda: {"activation_cents": 15_000})


def _fake(log: list[np.ndarray], *, with_counts: bool = True, funded_unknown: bool = False) -> Engine:
    """log gets, per chunk, each path's payout count (0 where the attempt failed), built from the seqs."""

    def eval_many(plan: Any, days: Any, seqs: np.ndarray, **_: Any) -> SimpleNamespace:
        first = seqs[:, 0]
        passed = first < K_PASS
        log.append(np.where(passed, -1, 0))  # -1: filled by funded_many
        return SimpleNamespace(end=np.where(passed, END_PASS, END_BREACH), days=np.where(passed, 3, 7))

    def funded_many(plan: Any, days: Any, seqs: np.ndarray, **_: Any) -> SimpleNamespace:
        if funded_unknown:
            raise RuleUnknown("payout.consistency_bps: page does not say")
        first = seqs[:, 0]
        log[-1][log[-1] == -1] = first % 3
        extra = {"n_payouts": first % 3} if with_counts else {}
        return SimpleNamespace(end=np.where(first % 2 == 0, END_BREACH, END_TIMEOUT), days=4 + first,
                               payouts_trader_cents=first * 100, first_payout_day=np.where(first % 3, 1, -1),
                               **extra)  # fmt: skip

    def attempt_fee(plan: Any, d: int, cal: int, *, first: bool) -> int:
        return 10_000

    def funded_fee(plan: Any, d: int, cal: int) -> int:
        return 500

    return Engine(eval_many=eval_many, funded_many=funded_many, attempt_fee=attempt_fee,
                  funded_fee=funded_fee)  # fmt: skip


def _run_fake(**kw: Any) -> tuple[Any, list[np.ndarray]]:
    log: list[np.ndarray] = []
    res = run_mc(FakePlan(), DAYS, n_paths=3000, seed=SEED, kind="synthetic", engine=_fake(log, **kw),
                 chunk_paths=1000)  # fmt: skip
    return res, log


def test_payout_count_is_the_mean_per_purchase_with_its_se() -> None:
    res, log = _run_fake()
    per_path = np.concatenate(log)
    assert per_path.shape == (3000,) and bool((per_path >= 0).all())
    est = res.payout_count
    assert est is not None and est.n == 3000
    assert est.value == pytest.approx(per_path.mean())
    assert est.se == pytest.approx(per_path.std(ddof=1) / math.sqrt(3000))
    assert 0.0 < est.value < 2.0


def test_payout_count_matches_a_hand_count_on_a_one_day_pool() -> None:
    # one day only: every path passes (index 0 < K) and every funded life starts on day 0, n_payouts = 0 % 3
    one = from_day_nets([0])
    res = run_mc(FakePlan(), one, n_paths=50, seed=SEED, kind="synthetic", engine=_fake([]))
    assert res.payout_count is not None and (res.payout_count.value, res.payout_count.se) == (0.0, 0.0)


def test_payout_count_moves_no_other_output() -> None:
    with_counts, _ = _run_fake()
    without, _ = _run_fake(with_counts=False)
    a, b = asdict(with_counts), asdict(without)
    assert a.pop("payout_count")["value"] is not None
    assert b.pop("payout_count")["value"] is None
    assert a == b


def test_an_engine_without_n_payouts_leaves_it_not_computed() -> None:
    res, _ = _run_fake(with_counts=False)
    assert res.payout_count is not None and res.payout_count.value is None and res.payout_count.se is None
    assert "not computed" in res.payout_count.note and "n_payouts" in res.payout_count.note


def test_an_unknown_funded_rule_leaves_it_not_computed() -> None:
    res, _ = _run_fake(funded_unknown=True)
    assert res.payout_count is not None and res.payout_count.value is None
    assert "funded phase" in res.payout_count.note


def test_kernel_and_scalar_reference_agree_on_payout_count() -> None:
    plan = load_plan(TOPSTEP_STD)
    rng = np.random.default_rng(SEED)
    days = from_day_nets(rng.integers(-90_000, 150_000, size=60).tolist())
    kw: dict[str, Any] = {"n_paths": 120, "seed": SEED, "horizon_eval": 40, "horizon_funded": 80,
                          "kind": "synthetic"}  # fmt: skip
    kernel = run_mc(plan, days, engine=default_engine(), **kw)
    scalar = run_mc(plan, days, engine=scalar_engine(), **kw)
    assert kernel.payout_count == scalar.payout_count
    assert kernel.payout_count is not None and kernel.payout_count.value is not None
    assert kernel.payout_count.value > 0  # the pool pays: the check is not vacuous


def test_always_winning_payout_count_is_exact() -> None:
    plan = load_plan(TOPSTEP_STD)
    from pfb.prop import rules

    days = from_day_nets([60_000])
    res = run_mc(plan, days, n_paths=50, seed=SEED, horizon_funded=60, kind="synthetic")
    expected = len(rules.simulate_funded(plan, days, np.zeros(60, dtype=np.int64)).payouts_gross_cents)
    assert expected >= 1
    assert res.payout_count is not None
    assert (res.payout_count.value, res.payout_count.se, res.payout_count.n) == (float(expected), 0.0, 50)


def test_the_compact_record_carries_payout_count_beside_the_outputs() -> None:
    plan = load_plan(TOPSTEP_STD)
    res = run_mc(plan, from_day_nets([60_000]), n_paths=20, seed=SEED, horizon_funded=30, kind="synthetic")
    record = compact_result(res, plan, "config/firms/topstep/combine_xfa_standard_50k.toml", [])
    assert "payout_count" not in record["outputs"]
    assert set(record["payout_count"]) >= {"value", "se", "n"}
    assert res.payout_count is not None
    assert record["payout_count"]["value"] == pytest.approx(res.payout_count.value)
    assert math.isfinite(record["payout_count"]["se"])
