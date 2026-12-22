"""The 100K and 150K plan files (Topstep Combine+XFA standard and consistency, LucidPro, LucidFlex).

Each file is the 50K file of the same plan with only its size-specific leaves changed. The numbers asserted
here are read off the saved pages (Topstep help centre 2026-11-16 and earlier saved pages;
Lucid's help pages and pricing widget, Wayback copies of 2026-11-06 to 2026-11-12), not taken from the files.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from _synth import FIRMS_DIR

from pfb.prop.config import Leaf, PlanRules, load_plan

TOP = FIRMS_DIR / "topstep"
LUC = FIRMS_DIR / "lucid"
INF = None  # the "none" marker of a scaling tier (no upper bound)


def case(
    path: Path, twin: str, changed: dict[str, object], alts: dict[str, tuple[object, ...]] | None = None
):
    return pytest.param(path, FIRMS_DIR / twin, changed, alts or {}, id=f"{path.parent.name}/{path.name}")


def top(
    plan: str,
    z: str,
    dll: int,
    std: bool,
    caps: int,
    caps_dll: int,
    price: int,
    price_nof: int,
    *,
    acct: int,
    target: int,
    mll: int,
    maxc: int,
    scaling: tuple,
    b2f: int,
):
    changed = {
        "eval.start_balance_cents": acct, "eval.profit_target_cents": target, "eval.drawdown_cents": mll,
        "eval.max_contracts_minis": maxc, "funded.drawdown_cents": mll, "funded.scaling": scaling,
        "funded.funded_reset_cents": b2f, "payout.caps_cents": (caps,), "fees.eval_price_cents": price,
        "fees.reset_cents": price,
    }  # fmt: skip
    alts = {
        "eval.daily_loss_cents": (dll,), "funded.daily_loss_cents": (dll,),
        "payout.caps_cents": ([caps_dll],), "fees.eval_price_cents": (price_nof,),
    }  # fmt: skip
    name = f"combine_xfa_{plan}"
    return case(TOP / f"{name}_{z}.toml", f"topstep/{name}_50k.toml", changed, alts)


TOPSTEP_CASES = [
    top(plan, "100k", 200_000, plan == "standard", 300_000 if plan == "standard" else 400_000,
        600_000 if plan == "standard" else 800_000, 9_900, 14_900, acct=10_000_000, target=600_000,
        mll=300_000,
        maxc=10, scaling=((150_000, 3), (200_000, 4), (300_000, 5), (INF, 10)), b2f=69_900)
    for plan in ("standard", "consistency")
] + [
    top(plan, "150k", 300_000, plan == "standard", 500_000 if plan == "standard" else 600_000,
        1_000_000 if plan == "standard" else 1_200_000, 19_900, 22_900, acct=15_000_000, target=900_000,
        mll=450_000, maxc=15, scaling=((150_000, 3), (200_000, 4), (300_000, 5), (450_000, 10), (INF, 15)),
        b2f=82_900)
    for plan in ("standard", "consistency")
]  # fmt: skip

LUCIDPRO_CASES = [
    case(
        LUC / "lucidpro_100k.toml",
        "lucid/lucidpro_50k.toml",
        {
            "eval.start_balance_cents": 10_000_000,
            "eval.profit_target_cents": 600_000,
            "eval.drawdown_cents": 300_000,
            "eval.daily_loss_cents": 180_000,
            "eval.max_contracts_minis": 6,
            "funded.start_balance_cents": 10_000_000,
            "funded.drawdown_cents": 300_000,
            "funded.daily_loss_cents": 180_000,
            "funded.scaling": ((INF, 6),),
            "payout.net_min_first_cents": 75_000,
            "payout.net_min_later_cents": 75_000,
            "payout.buffer_rel_cents": 310_000,
            "payout.caps_cents": (250_000, 300_000),
            "fees.eval_price_cents": 27_200,
            "fees.reset_cents": 19_000,
        },
    ),  # fmt: skip
    case(
        LUC / "lucidpro_150k.toml",
        "lucid/lucidpro_50k.toml",
        {
            "eval.start_balance_cents": 15_000_000,
            "eval.profit_target_cents": 900_000,
            "eval.drawdown_cents": 450_000,
            "eval.daily_loss_cents": 270_000,
            "eval.max_contracts_minis": 10,
            "funded.start_balance_cents": 15_000_000,
            "funded.drawdown_cents": 450_000,
            "funded.daily_loss_cents": 270_000,
            "funded.scaling": ((INF, 10),),
            "payout.net_min_first_cents": 100_000,
            "payout.net_min_later_cents": 100_000,
            "payout.buffer_rel_cents": 460_000,
            "payout.caps_cents": (300_000, 350_000),
            "fees.eval_price_cents": 36_500,
            "fees.reset_cents": 25_500,
        },
    ),  # fmt: skip
]

LUCIDFLEX_CASES = [
    case(
        LUC / "lucidflex_100k.toml",
        "lucid/lucidflex_50k.toml",
        {
            "eval.start_balance_cents": 10_000_000,
            "eval.profit_target_cents": 600_000,
            "eval.drawdown_cents": 300_000,
            "eval.daily_loss_cents": 180_000,
            "eval.max_contracts_minis": 6,
            "funded.start_balance_cents": 10_000_000,
            "funded.drawdown_cents": 300_000,
            "funded.daily_loss_cents": 180_000,
            "funded.scaling": ((100_000, 3), (200_000, 4), (300_000, 5), (INF, 6)),
            "payout.win_day_cents": 20_000,
            "payout.caps_cents": (250_000,),
            "fees.eval_price_cents": 21_500,
            "fees.reset_cents": 15_000,
        },
    ),  # fmt: skip
    case(
        LUC / "lucidflex_150k.toml",
        "lucid/lucidflex_50k.toml",
        {
            "eval.start_balance_cents": 15_000_000,
            "eval.profit_target_cents": 900_000,
            "eval.drawdown_cents": 450_000,
            "eval.daily_loss_cents": 270_000,
            "eval.max_contracts_minis": 10,
            "funded.start_balance_cents": 15_000_000,
            "funded.drawdown_cents": 450_000,
            "funded.daily_loss_cents": 270_000,
            "funded.scaling": ((100_000, 4), (200_000, 5), (300_000, 6), (450_000, 8), (INF, 10)),
            "payout.win_day_cents": 25_000,
            "payout.caps_cents": (300_000,),
            "fees.eval_price_cents": 32_300,
            "fees.reset_cents": 22_500,
        },
    ),  # fmt: skip
]

ALL_CASES = TOPSTEP_CASES + LUCIDPRO_CASES + LUCIDFLEX_CASES


def shown(leaf: Leaf) -> object:
    """A leaf's value as a run reads it: the value, or for an assumed unknown its assumed alt."""
    return (
        leaf.assumed_value
        if leaf.is_unknown and leaf.assume
        else (("unknown", leaf.unknown) if leaf.is_unknown else leaf.value)
    )


def read_value(plan: PlanRules, path: str) -> object:
    return shown(plan.leaf(path))


@pytest.mark.parametrize(("path", "twin", "changed", "alts"), ALL_CASES)
def test_size_specific_values_match_the_pages(path: Path, twin: Path, changed: dict, alts: dict) -> None:
    plan = load_plan(path)
    for leaf_path, expected in changed.items():
        assert read_value(plan, leaf_path) == expected, leaf_path
    for leaf_path, expected_alt in alts.items():
        assert plan.leaf(leaf_path).alt == expected_alt, leaf_path


@pytest.mark.parametrize(("path", "twin", "changed", "alts"), ALL_CASES)
def test_every_other_value_is_the_50k_value(path: Path, twin: Path, changed: dict, alts: dict) -> None:
    plan, base = load_plan(path), load_plan(twin)
    assert set(plan.leaves) == set(base.leaves)
    for leaf_path in plan.leaves:
        if leaf_path in changed or leaf_path in alts:
            continue
        assert read_value(plan, leaf_path) == read_value(base, leaf_path), leaf_path


@pytest.mark.parametrize(("path", "twin", "changed", "alts"), ALL_CASES)
def test_new_file_identity_and_sources(path: Path, twin: Path, changed: dict, alts: dict) -> None:
    plan, base = load_plan(path), load_plan(twin)
    z = path.stem.rsplit("_", 1)[1]
    assert (plan.firm, plan.plan, plan.size, plan.status) == (base.firm, base.plan, z, "sourced")
    assert plan.version == 1 and plan.rules_read == "2026-11-16"
    assert plan.effective_from == base.effective_from
    assert z.upper() in plan.label
    for leaf in plan.leaves.values():
        if leaf.src is None:
            continue
        src = plan.sources[leaf.src]
        assert (src.url is None) != (src.record is None)
        assert src.looked_up


def test_eight_new_files_exist() -> None:
    names = sorted(p.name for p in FIRMS_DIR.glob("*/*.toml") if p.stem.endswith(("_100k", "_150k")))
    assert len(names) == 8 and len(ALL_CASES) == 8
