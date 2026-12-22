"""A book member of a confirmation read must be flat at every trade date's end.

The pooled book series needs every member trade to enter and exit on one trade date (pfb.book.series
require_consistent: TradeSpansDates, SeriesInvalid at the verdict). Registration and the dry run of a book
with [confirmation] check it before anything is appended, with one named error, MemberHoldsOvernight:

(i)  static, from the member's SPEC, the engine in force and the calendar of W:
     - the SPEC session is "rth" or "globex" (pfb.instruments.sessions.SESSION_NAMES): both lie inside one
       trade date's window (session_window_ns);
     - the engine in force is one whose kernel closes every open position at the close of the last usable
       bar of each trade date and refuses a run whose exit is still locked there (FLAT_AT_DATE_END_ENGINES:
       pfb.engine.run.prepare_bars' session_end at every trade-date change, kernel _at_close,
       LockedExitThroughSessionEnd);
     - W's calendar for the member root's group: between each two consecutive trade dates of W, one
       must-be-flat interval starts before the earlier date's last close and lasts to the later date's first
       open (every group's flat-by rule does this on every date the calendars hold);
(ii) dynamic: the member's discovery runs named in [book.correlation] (an ok result with artifact hashes
     for daily, trades and equity_minute; the folder hash-checked): each has every trade's entry and exit
     on one trade date and each date's daily net equal to its trades' sum (require_consistent). A member
     without such a run is refused too.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from pfb.registry.bookfile import BookHypothesis
from pfb.registry.errors import MemberHoldsOvernight
from pfb.registry.records import STATUS_OK, LedgerState

FLAT_SESSIONS = frozenset({"rth", "globex"})  # = pfb.instruments.sessions.SESSION_NAMES (a test pins it)
FLAT_AT_DATE_END_ENGINES = frozenset({"pfb-engine/0.4.0"})
RUN_FILES = ("daily.parquet", "trades.parquet", "equity_minute.parquet")
IntervalsFn = Callable[[str, date, date], tuple[Any, Any, Any]]
FlatFn = Callable[[str, date, date], tuple[Any, Any]]


# ------------------------------------------------------------------------------------- (i) static ----
def date_end_gaps(root: str, first: date, last: date, directory: Path | None = None) -> list[str]:
    """The boundaries between consecutive trade dates of W that no single must-be-flat interval covers from
    before the earlier date's last close to the later date's first open ("YYYY-MM-DD/YYYY-MM-DD")."""
    from pfb.instruments.calendar import from_day_ordinal
    from pfb.instruments.sessions import must_be_flat_intervals_ns, open_intervals

    starts, ends, days = open_intervals(root, first, last, directory)
    flat_starts, flat_ends = must_be_flat_intervals_ns(root, first, last, directory)
    last_close: dict[int, int] = {}
    first_open: dict[int, int] = {}
    for lo, hi, day in zip(starts.tolist(), ends.tolist(), days.tolist(), strict=True):
        last_close[day] = max(hi, last_close.get(day, hi))
        first_open[day] = min(lo, first_open.get(day, lo))
    flats = list(zip(flat_starts.tolist(), flat_ends.tolist(), strict=True))
    ordered = sorted(last_close)
    return [
        f"{from_day_ordinal(d)}/{from_day_ordinal(n)}"
        for d, n in zip(ordered, ordered[1:], strict=False)
        if not any(a < last_close[d] and b >= first_open[n] for a, b in flats)
    ]


def static_problems(
    sessions: Sequence[str], roots: Sequence[str], engine_version: str, window: tuple[date, date],
    directory: Path | None = None,
) -> list[str]:  # fmt: skip
    """(i) for each member (SPEC session and root, member order): the reasons it is not flat by
    construction at every trade date's end of W."""
    out: list[str] = []
    if engine_version not in FLAT_AT_DATE_END_ENGINES:
        out.append(
            f"engine {engine_version!r} is not one that closes every position at each trade date's end"
        )
    gaps_of: dict[str, list[str]] = {}
    for index, (session, root) in enumerate(zip(sessions, roots, strict=True)):
        if session not in FLAT_SESSIONS:
            out.append(f"member {index + 1}: SPEC session {session!r} is not inside one trade date")
        if root not in gaps_of:
            gaps_of[root] = date_end_gaps(root, *window, directory)
        if gaps_of[root]:
            out.append(f"member {index + 1} ({root}): no must-be-flat interval spans {gaps_of[root][:3]}")
    return out


# ------------------------------------------------------------------------------------- (ii) runs ----
def _member_keys(book: BookHypothesis) -> list[dict[str, Any]]:
    return [
        {"strategy_sha256": m.strategy_sha256, "root": m.root, "params": dict(m.params)} for m in book.members
    ]


def _run_problem(run_id: str, state: LedgerState, runs_dir: Path) -> str | None:
    """Why one discovery run cannot show its member flat at each date's end, or None."""
    from pfb.book.errors import BookRefused
    from pfb.book.inputs import MemberInputs, checked_artifacts, daily_nets_of, trades_of
    from pfb.book.series import require_consistent

    result = state.results.get(run_id)
    shas = result.get("artifact_sha256") if result is not None else None
    if result is None or result.get("status") != STATUS_OK or not isinstance(shas, dict):
        return f"run {run_id} is not an ok result with artifact hashes"
    run_dir = runs_dir / run_id
    try:
        named = checked_artifacts(run_dir, run_id, shas)  # pyright: ignore[reportUnknownArgumentType]
        missing = [name for name in RUN_FILES if name not in named]
        if missing:
            return f"run {run_id}: {missing} carry no recorded sha256 (not hash-checked)"
        nets, trades = daily_nets_of(run_dir, run_id), trades_of(run_dir, run_id)
        member = MemberInputs(
            index=0, run_id=run_id, root="", contracts_per_mini=1, daily_nets=nets, trades=trades
        )
        require_consistent(member)
    except BookRefused as exc:
        return f"run {run_id}: {exc.code}: {exc.reason}"
    return None


def run_problems(book: BookHypothesis, state: LedgerState, runs_dir: Path) -> list[str]:
    """(ii) for each member: no discovery run in [book.correlation], or a run whose trades span dates."""
    from pfb.book.rho import source_member

    runs = () if book.correlation is None else book.correlation.runs
    keys = _member_keys(book)
    by_member: dict[int, list[str]] = {}
    for run_id in runs:
        begin = state.begun.get(run_id)
        index = None if begin is None else source_member(begin, keys)
        if index is not None:
            by_member.setdefault(index, []).append(run_id)
    out: list[str] = []
    for index in range(len(keys)):
        listed = by_member.get(index, [])
        if not listed:
            out.append(f"member {index + 1} has no discovery run in [book.correlation]")
        out.extend(p for p in (_run_problem(r, state, runs_dir) for r in listed) if p is not None)
    return out


def check_book_flat(
    book: BookHypothesis, sessions: Sequence[str], engine_version: str, state: LedgerState, runs_dir: Path,
    directory: Path | None = None,
) -> None:  # fmt: skip
    """MemberHoldsOvernight unless (i) and (ii) hold for every member (module docstring); nothing appended."""
    from pfb.instruments.calendar import CalendarError
    from pfb.instruments.table import UnknownRoot

    decl = book.confirmation
    if decl is None:
        return
    window = (date.fromisoformat(decl.first), date.fromisoformat(decl.last))
    try:
        problems = static_problems(
            sessions, [m.root for m in book.members], engine_version, window, directory
        )
    except (CalendarError, UnknownRoot) as exc:
        problems = [f"W's calendar cannot show the members flat at each date's end: {exc}"]
    problems += run_problems(book, state, runs_dir)
    if problems:
        raise MemberHoldsOvernight(
            f"book {book.id!r}: a member can hold over a trade-date boundary ({len(problems)} problem(s)): "
            + "; ".join(problems[:4])
        )


def sessions_of(facts: Sequence[Any]) -> list[str]:
    """Each member's SPEC session from its HypothesisFacts, member order."""
    return [str(f.spec_session) for f in facts]


__all__ = [
    "FLAT_AT_DATE_END_ENGINES", "FLAT_SESSIONS", "check_book_flat", "date_end_gaps", "run_problems",
    "sessions_of", "static_problems",
]  # fmt: skip
