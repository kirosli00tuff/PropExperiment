"""The measured member correlation of a book from its [book.correlation] runs.

Each correlation run is an ok run of exactly one book member's configuration (strategy sha256, root, params)
on discovery data; its folder is checked against its result record's artifact hashes and its daily nets
(daily.parquet) are summed per tie group (clause 7a). The measured rho is pfb.book.power.group_correlation
on the dates every group shares; pfb.book.power.rho_verdict gives its one-sided 90 % upper bound (Fisher z,
rounded up to 1e-6) and whether the stated member_correlation reaches it.

- source_groups: the per-group daily nets, one entry per tie group ({} for a group no run measures);
  `strict` refuses (BookRefused) a run that names no ok run of exactly one member, a member's second run and
  a tie group without a run; otherwise each is a warning (`pfb book`): the bad or second run
  is skipped, and the empty group makes group_correlation raise, so the report's rho is unmeasured, "ok"
  False.
- registration_rho_problem: what registration of a confirmation book checks (pfb.runner.confirm): with one
  tie group nothing (rho is not used); else the source must exist, the recomputed rho must equal the declared
  "measured" within RHO_TOLERANCE and the stated rho must reach the bound. Returns the reason, or None.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pfb.book.errors import SERIES_INVALID, BookRefused
from pfb.book.inputs import checked_artifacts, daily_nets_of
from pfb.book.power import group_correlation, group_sums, rho_verdict

if TYPE_CHECKING:
    from pfb.registry.records import LedgerState

RHO_TOLERANCE = 1e-6  # the declared measured rho and the recomputed one agree to 1e-6
STATUS_OK = "ok"  # registry.records.STATUS_OK


def source_member(begin: Mapping[str, Any], members: Sequence[Mapping[str, Any]]) -> int | None:
    """The one book member whose (strategy sha256, root, params) the run's begin names, else None."""
    found = [
        i
        for i, m in enumerate(members)
        if (m["strategy_sha256"], m["root"], dict(m["params"]))
        == (begin.get("strategy_sha256"), begin.get("root"), begin.get("params"))
    ]
    return found[0] if len(found) == 1 else None


def source_groups(
    members: Sequence[Mapping[str, Any]],
    groups: Sequence[Sequence[int]],
    state: LedgerState,
    runs_dir: Path,
    runs: Sequence[str],
    *,
    strict: bool = False,
) -> tuple[list[dict[date, int]], list[str]]:
    """The correlation runs' daily nets summed per tie group (hash-checked folders) and the warnings: one
    entry per tie group, in group order, {} for a group no run measures."""
    series: list[dict[date, int]] = []
    member_of: list[int] = []
    warnings: list[str] = []
    for run_id in runs:
        begin, result = state.begun.get(run_id), state.results.get(run_id)
        index = None if begin is None else source_member(begin, members)
        ok = result is not None and (not strict or result.get("status") == STATUS_OK)
        text = None
        if not ok or index is None:
            text = f"correlation run {run_id} names no ok run of exactly one book member"
        elif index in member_of:
            text = f"book member {index} has two correlation runs ({run_id} is the second): one run a member"
        if text is not None:
            if strict:
                raise BookRefused(SERIES_INVALID, text)
            warnings.append(text)
            continue
        assert result is not None and index is not None
        checked_artifacts(runs_dir / run_id, run_id, result.get("artifact_sha256"))
        series.append(dict(daily_nets_of(runs_dir / run_id, run_id)))
        member_of.append(index)
    for group in groups:
        if not set(group) & set(member_of):
            text = f"tie group of members {list(group)} has no correlation run: rho cannot be measured on it"
            if strict:
                raise BookRefused(SERIES_INVALID, text)
            warnings.append(text)
    return group_sums(series, member_of, groups, keep_empty=True), warnings


def registration_rho_problem(
    members: Sequence[Mapping[str, Any]],
    groups: Sequence[Sequence[int]],
    stated: float,
    source: Mapping[str, Any] | None,
    state: LedgerState,
    runs_dir: Path,
) -> str | None:
    """None when a confirmation book's stated rho is bound by its correlation runs (module docstring)."""
    if len(groups) < 2:
        return None  # one tie group: clause 7 moves it as one and rho is not used
    if source is None:
        return "two or more tie groups and no [book.correlation]: the measured rho has no source"
    try:
        nets, _ = source_groups(members, groups, state, runs_dir, source["runs"], strict=True)
        measured, shared = group_correlation(nets)
        checked = rho_verdict(stated, measured, shared)
    except BookRefused as exc:
        return f"the correlation runs cannot be read: {exc.code}: {exc.reason}"
    except ValueError as exc:
        return f"rho cannot be measured on the correlation runs: {exc}"
    declared = float(source["measured"])
    if abs(measured - declared) > RHO_TOLERANCE:
        return (
            f"the declared measured rho {declared!r} differs from the recomputed {measured!r} by more "
            "than 1e-6"
        )
    if not checked["ok"]:
        return (
            f"the stated member_correlation {stated!r} is below the one-sided 90 % upper bound "
            f"{checked['bound']!r} of the measured rho {measured!r} on {shared} shared dates"
        )
    return None
