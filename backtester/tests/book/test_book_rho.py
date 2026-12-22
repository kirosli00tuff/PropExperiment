"""The measured rho of a book's [book.correlation] runs
measures EVERY tie group, each member once. Strict mode (registration) refuses a tie group without a
correlation run and a member with two runs; the non-strict path (`pfb book`'s report) keeps reporting, but
its "ok" is False while a tie group is unmeasured, and it never counts a member's second run. Synthetic run
folders and a fake ledger state only (source_groups reads state.begun and state.results)."""

from __future__ import annotations

import random
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from book_env import T, weekdays, write_run  # pyright: ignore[reportMissingImports]

from pfb.book.errors import SERIES_INVALID, BookRefused
from pfb.book.power import group_correlation, group_sums, rho_verdict
from pfb.book.report import correlation_block
from pfb.book.rho import registration_rho_problem, source_groups

DAYS = weekdays(date(2025, 1, 1), date(2025, 10, 31))  # ~217 weekdays of discovery data
MEMBERS: list[dict[str, Any]] = [
    {"strategy_sha256": "a" * 64, "root": "MNQ", "params": {"a": 1}},
    {"strategy_sha256": "b" * 64, "root": "MES", "params": {"a": 1}},
    {"strategy_sha256": "c" * 64, "root": "M2K", "params": {"a": 1}},
]
GROUPS = [[0], [1], [2]]  # three tie groups


def _nets(seed: int) -> list[int]:
    rng = random.Random(seed)
    return [rng.randint(-100, 100) for _ in DAYS]


def _state_and_runs(runs_dir: Path, plan: dict[str, tuple[int, int]]) -> Any:
    """One ok run folder per run id (member index, nets seed), its begin naming that member's config."""
    begun, results = {}, {}
    for run_id, (member, seed) in plan.items():
        trades = [T(day=i, entry=1, exit=2, net=n) for i, n in enumerate(_nets(seed))]
        shas = write_run(runs_dir / run_id, DAYS, trades)
        begun[run_id] = dict(MEMBERS[member])
        results[run_id] = {
            "status": "ok",
            "artifact_sha256": {f"runs/{run_id}/{name}": sha for name, sha in shas.items()},
        }
    return SimpleNamespace(begun=begun, results=results)


@pytest.fixture
def three(runs_dir: Path) -> Any:
    """Runs r0, r1, r2 of members 0, 1, 2 and r0b, a second run of member 0 (other nets)."""
    plan = {"r0": (0, 1), "r1": (1, 2), "r2": (2, 3), "r0b": (0, 4)}
    return _state_and_runs(runs_dir, plan)


def _measured(nets: list[dict[date, int]]) -> float:
    return group_correlation(nets)[0]


# ------------------------------------------------------------------------------- strict (registration) ----
def test_strict_refuses_a_tie_group_without_a_correlation_run(three: Any, runs_dir: Path) -> None:
    # Arrange: runs for groups 1 and 2 only (members 0 and 1); group 3 (member 2) is never measured
    runs = ["r0", "r1"]
    # Act / Assert
    with pytest.raises(BookRefused, match=r"tie group .*\[2\].* has no correlation run") as caught:
        source_groups(MEMBERS, GROUPS, three, runs_dir, runs, strict=True)
    assert caught.value.code == SERIES_INVALID


def test_registration_refuses_a_three_group_input(three: Any, runs_dir: Path) -> None:
    # Arrange: the two measured groups alone would pass (stated 1.0 reaches any bound)
    nets, _ = source_groups(MEMBERS, GROUPS[:2], three, runs_dir, ["r0", "r1"], strict=True)
    measured = _measured(nets)
    source = {"runs": ["r0", "r1"], "measured": measured}
    # Act
    problem = registration_rho_problem(MEMBERS, GROUPS, 1.0, source, three, runs_dir)
    # Assert
    assert problem is not None and "has no correlation run" in problem and "cannot be measured" in problem


def test_strict_refuses_two_runs_of_one_member(three: Any, runs_dir: Path) -> None:
    with pytest.raises(BookRefused, match="two correlation runs") as caught:
        source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2", "r0b"], strict=True)
    assert caught.value.code == SERIES_INVALID


def test_strict_refuses_one_run_listed_twice(three: Any, runs_dir: Path) -> None:
    with pytest.raises(BookRefused, match="two correlation runs"):
        source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2", "r0"], strict=True)


def test_registration_refuses_two_runs_of_one_member(three: Any, runs_dir: Path) -> None:
    source = {"runs": ["r0", "r1", "r2", "r0b"], "measured": 0.0}
    problem = registration_rho_problem(MEMBERS, GROUPS, 1.0, source, three, runs_dir)
    assert problem is not None and "two correlation runs" in problem


def test_every_group_measured_once_registers(three: Any, runs_dir: Path) -> None:
    # Arrange
    nets, warnings = source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2"], strict=True)
    measured, shared = group_correlation(nets)
    source = {"runs": ["r0", "r1", "r2"], "measured": measured}
    # Act
    problem = registration_rho_problem(MEMBERS, GROUPS, 1.0, source, three, runs_dir)
    # Assert
    assert problem is None and warnings == [] and len(nets) == 3 and shared == len(DAYS)


# --------------------------------------------------------------------------- non-strict (`pfb book`) ----
def _record(runs: list[str], measured: float) -> dict[str, Any]:
    return {
        "book": {
            "member_correlation": 1.0,
            "correlation": {"runs": runs, "measured": measured},
            "derived": {"groups": GROUPS},
            "members": MEMBERS,
        }
    }


def test_report_is_not_ok_while_a_tie_group_is_unmeasured(three: Any, runs_dir: Path) -> None:
    # Arrange: before the fix the two measured groups gave ok True and group 3 went unnoticed
    inputs = SimpleNamespace(record=_record(["r0", "r1"], 0.0), members=[])
    # Act
    out, warnings = correlation_block(inputs, three, runs_dir)  # type: ignore[arg-type]
    # Assert
    assert out["ok"] is False and out["measured"] is None and out["bound"] is None
    assert any("has no correlation run" in w for w in warnings)


def test_report_counts_a_members_second_run_never(three: Any, runs_dir: Path) -> None:
    # Arrange
    once, _ = source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2"])
    expected = _measured(once)
    inputs = SimpleNamespace(record=_record(["r0", "r1", "r2", "r0b"], expected), members=[])
    # Act
    nets, warnings = source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2", "r0b"])
    out, block_warnings = correlation_block(inputs, three, runs_dir)  # type: ignore[arg-type]
    # Assert
    assert nets == once and any("two correlation runs" in w for w in warnings)
    assert out["measured"] == expected and out["ok"] is True
    assert any("two correlation runs" in w for w in block_warnings)


def test_report_of_every_group_measured_is_unchanged(three: Any, runs_dir: Path) -> None:
    once, _ = source_groups(MEMBERS, GROUPS, three, runs_dir, ["r0", "r1", "r2"])
    measured, shared = group_correlation(once)
    inputs = SimpleNamespace(record=_record(["r0", "r1", "r2"], measured), members=[])
    out, warnings = correlation_block(inputs, three, runs_dir)  # type: ignore[arg-type]
    assert out["ok"] is True and warnings == []
    assert out["bound"] == rho_verdict(1.0, measured, shared)["bound"]


# ------------------------------------------------------------------------------------- power helpers ----
def test_group_correlation_refuses_an_empty_tie_group() -> None:
    a = {d: i for i, d in enumerate(DAYS)}
    with pytest.raises(ValueError, match="tie group 2 has no daily nets"):
        group_correlation([a, dict(a), {}])


def test_group_sums_keeps_empty_groups_only_when_asked() -> None:
    a = {DAYS[0]: 5}
    assert group_sums([a], [0], GROUPS) == [{DAYS[0]: 5}]
    assert group_sums([a], [0], GROUPS, keep_empty=True) == [{DAYS[0]: 5}, {}, {}]
