"""The runner's half of a confirmation read.

Registration (`register_confirmation_file`, called by pfb.runner.register for a file carrying [confirmation])
replaces the ordinary data check for that file only: per member root, config/closed_windows.toml stays binding
(ClosedWindowTouched), except a refusal naming only pfb.data.lift.LIFTABLE_CLOSED_WINDOWS (demo_holdout_tail)
when W lies wholly inside a designated window; W must lie inside the designated never-read window
(WindowNotDesignated) and the root must be catalogued (NoDataFile); files_for is never asked (it would refuse
the designated window). The
context (designated window, the lineage's last read date, the R6(c) gap, the two pins) is resolved here and
pfb.registry.confirmreg appends the confirm_read record. A book: its cap is resolved here (10 x
eval.max_contracts_minis of [book].account in the plan version in force on the registration date, integer
micro units) and registered as the book member's cap_units; its stated member_correlation is checked against
the rho recomputed from the [book.correlation] runs (hash-checked folders; pfb.book.rho) before anything is
appended (CorrelationSourceInvalid), and every book member must be flat at each trade date's end
(pfb.runner.confirm_flat, MemberHoldsOvernight). W's calendar digest
(pfb.confirm.calendar_digest) is computed here and registered; the calendars must cover W for every member
root (CalendarUnusable: no calendar for the root, W outside the coverage, a pin mismatch), and a form e
read's W trade dates are the digest's fewest over the groups. The dry run does the same.

A member trial: `plan_confirmation_member` plans it like any trial but with no data file and the read index
j; prepare() then calls `open_confirmation`, which appends the read's confirm_begin when none exists
(`open_read`; BeginTooEarly writes nothing) and asks the gateway for the files under ConfirmationGrant(j).
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from pfb.confirm.calendar_digest import WindowCalendar, WindowCalendarError, window_calendar
from pfb.data.lift import registration_lifted
from pfb.registry.api import HypothesisFacts, RegistryConfig, read_state
from pfb.registry.bookfile import BookHypothesis
from pfb.registry.chain import LedgerLine
from pfb.registry.confirmkeys import CONFIRMATION_KEY, FORM_E, MIN_GAP_TRADE_DATES, MIN_GAP_WEEKDAYS
from pfb.registry.confirmreg import (
    ConfirmationContext,
    append_confirm_begin,
    confirm_code_sha256,
    confirmation_refusals,
    register_confirmation,
    verdict_script_sha256,
)
from pfb.registry.errors import (
    CalendarUnusable,
    ClosedWindowTouched,
    ConfirmationInvalid,
    CorrelationSourceInvalid,
    HypothesisNotRegistered,
    LineageTooClose,
    NoDataFile,
    RegistryError,
    WindowNotDesignated,
)
from pfb.registry.hypfile import Hypothesis
from pfb.registry.records import ENGINE_CHECK, TRIAL, LedgerState
from pfb.runner.api import DEFAULT_RUNS_DIR, Plan
from pfb.runner.confirm_flat import check_book_flat, sessions_of
from pfb.runner.deps import RunnerDeps
from pfb.runner.secondary import FIRMS_DIR

WEEKDAYS = 5  # Monday..Friday are weekday() 0..4


def _roots(hyp: Hypothesis | BookHypothesis) -> tuple[str, ...]:
    return tuple(hyp.roots)


def _window(hyp: Hypothesis | BookHypothesis) -> tuple[date, date]:
    decl = hyp.confirmation
    if decl is None:
        raise ValueError(f"{hyp.id!r} declares no [confirmation]")
    return date.fromisoformat(decl.first), date.fromisoformat(decl.last)


# ---------------------------------------------------------------------------------- registration ----
def check_root(root: str, first: date, last: date, deps: RunnerDeps) -> None:
    """One member root: closed windows binding (but a liftable one when W lies inside a designated window,
    pfb.data.lift.registration_lifted), W inside the designated window, the root catalogued."""
    closed = deps.closed_window_refusal(root, first, last)
    designated = deps.confirmation_windows()
    if closed is not None and not registration_lifted(closed, designated, root, first, last):
        raise ClosedWindowTouched(f"{root} {first}..{last} touches a closed window: {closed}")
    if not designated.contains(root, first, last):
        raise WindowNotDesignated(f"{root} {first}..{last} is not inside the designated never-read window")
    if root not in deps.catalogued_roots():
        raise NoDataFile(f"the catalog names no data file for root {root}")


def check_confirmation_data(hyp: Hypothesis | BookHypothesis, deps: RunnerDeps) -> None:
    first, last = _window(hyp)
    for root in _roots(hyp):
        check_root(root, first, last, deps)


def lineage_last_read(catalog_last: date | None, config: RegistryConfig) -> date:
    """R6(c): the latest of the catalog's last trade date over every file of every root and of every trial
    and engine_check begin's last date in the ledger."""
    state = read_state(config)
    lasts = [
        date.fromisoformat(b["last"])
        for b in state.begun.values()
        if b["kind"] in (TRIAL, ENGINE_CHECK) and b.get("last")
    ]
    if catalog_last is not None:
        lasts.append(catalog_last)
    if not lasts:
        raise LineageTooClose("no catalog file and no begun run: the lineage's last read date is unknown")
    return max(lasts)


def _days_between(a: date, b: date) -> list[date]:
    return [a + timedelta(days=i) for i in range(1, (b - a).days)]


def trade_gap(
    roots: Sequence[str], lineage: date, first: date, calendar_of: Callable[[str], Any] | None = None
) -> tuple[int, int]:
    """(count, required): the trade dates strictly between lineage and W's first by each root's calendar
    where it covers the whole gap (required 5), else weekdays (required 5 + 3); the smallest count over
    the roots, with the larger requirement."""
    days = _days_between(lineage, first)
    counts = [_trade_date_count(root, days, calendar_of) for root in roots]
    return (
        min(c for c, _ in counts),
        max(MIN_GAP_TRADE_DATES if covered else MIN_GAP_WEEKDAYS for _, covered in counts),
    )


def _trade_date_count(
    root: str, days: Sequence[date], calendar_of: Callable[[str], Any] | None
) -> tuple[int, bool]:
    """(count, covered): the root's calendar trade dates among `days` when its calendar covers them all,
    else the weekdays among them. Only a root no calendar lists falls back to weekdays without its
    calendar; any other calendar error (a pin mismatch, an unreadable file) is CalendarUnusable."""
    from pfb.instruments.calendar import CalendarError
    from pfb.instruments.table import UnknownRoot

    if calendar_of is None:
        from pfb.instruments.sessions import calendar_of as real_calendar_of

        calendar_of = real_calendar_of
    try:
        cal = calendar_of(root)
        covered = bool(days) and cal.first <= days[0] and days[-1] <= cal.last
    except UnknownRoot:  # no calendar lists the root: weekdays
        cal, covered = None, False
    except CalendarError as exc:
        raise CalendarUnusable(f"{root}: the calendar cannot be read: {type(exc).__name__}: {exc}") from exc
    if covered and cal is not None:
        return sum(1 for d in days if cal.era_for(d).is_trade_date(d)), True
    return sum(1 for d in days if d.weekday() < WEEKDAYS), False


def window_trade_dates(
    roots: Sequence[str], first: date, last: date, calendar_of: Callable[[str], Any] | None = None
) -> int:
    """W's trade dates as registration counts them (each root's calendar where it covers W, else
    weekdays), the fewest over the roots (the densest reading of n_W)."""
    days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    return min(_trade_date_count(root, days, calendar_of)[0] for root in roots)


def book_cap_units(book: BookHypothesis, on: date, firms_dir: Path = FIRMS_DIR) -> int:
    """10 x eval.max_contracts_minis of [book].account in the plan version in force on `on`
    (integer micro units; pfb.book.inputs.cap_of). ConfirmationInvalid when the plan or its cap is unknown."""
    from pfb.book.errors import BookRefused
    from pfb.book.inputs import cap_of, plan_file

    try:
        _, cap, _ = cap_of(plan_file(book.account, firms_dir), on, None)
    except BookRefused as exc:
        raise ConfirmationInvalid(f"book {book.id!r}: its cap cannot be resolved: {exc.reason}") from exc
    if cap <= 0:
        raise ConfirmationInvalid(f"book {book.id!r}: [book].account's eval cap is {cap} units")
    return cap


def book_units(book: BookHypothesis) -> tuple[int, ...]:
    """each book member's micro units per contract (mini 10, micro 1), member order, from
    config/instruments.toml (pfb.book.inputs.contracts_per_mini_of); ConfirmationInvalid when a root is
    unsized."""
    from pfb.book.cap import units_per_contract
    from pfb.book.errors import BookRefused
    from pfb.book.inputs import contracts_per_mini_of

    try:
        return tuple(units_per_contract(contracts_per_mini_of(m.root)) for m in book.members)
    except BookRefused as exc:
        raise ConfirmationInvalid(f"book {book.id!r}: its units cannot be resolved: {exc.reason}") from exc


def check_book_rho(book: BookHypothesis, config: RegistryConfig, runs_dir: Path = DEFAULT_RUNS_DIR) -> None:
    """The declared measured rho equals the one recomputed from the [book.correlation] runs
    (within 1e-6) and the stated member_correlation reaches its one-sided 90 % upper bound; one tie group
    passes. CorrelationSourceInvalid otherwise, before anything is appended."""
    from pfb.book.rho import registration_rho_problem
    from pfb.registry.bookfile import member_groups, pool_members

    members = [
        {"strategy_sha256": m.strategy_sha256, "root": m.root, "params": dict(m.params)} for m in book.members
    ]
    source = None if book.correlation is None else book.correlation.to_json()
    problem = registration_rho_problem(
        members,
        member_groups(pool_members(book.members)),
        book.member_correlation,
        source,
        read_state(config),
        runs_dir,
    )
    if problem is not None:
        raise CorrelationSourceInvalid(f"book {book.id!r}: {problem}")


def read_calendar(hyp: Hypothesis | BookHypothesis, calendar_dir: Path | None = None) -> WindowCalendar:
    """W's calendar digest over every member root's group; CalendarUnusable when the calendars
    cannot give it (no calendar lists a root, W outside the coverage, a pin mismatch)."""
    first, last = _window(hyp)
    try:
        return window_calendar(_roots(hyp), first, last, calendar_dir)
    except WindowCalendarError as exc:
        raise CalendarUnusable(
            f"{hyp.id!r}: the calendars do not give W {first}..{last} for every member root: {exc}"
        ) from exc


def confirmation_context(
    hyp: Hypothesis | BookHypothesis,
    deps: RunnerDeps,
    config: RegistryConfig,
    *,
    firms_dir: Path = FIRMS_DIR,
    calendar_dir: Path | None = None,
) -> ConfirmationContext:
    table = deps.confirmation_windows()
    if not table.windows:
        raise WindowNotDesignated("the designated window table holds no window")
    designated = table.windows[0]
    first, _ = _window(hyp)
    calendar = read_calendar(hyp, calendar_dir)
    lineage = deps.lineage_last_read()
    gap, required = deps.confirmation_gap(_roots(hyp), lineage, first)
    if gap < required:
        raise LineageTooClose(
            f"{gap} trade dates lie between the lineage's last read {lineage} and W's first {first}; R6(c) "
            f"needs {required}"
        )
    return ConfirmationContext(
        designated_id=designated.id,
        designated_first=designated.first_trade_date.isoformat(),
        designated_sha256=table.sha256,
        lineage_last_read=lineage.isoformat(),
        gap_trade_dates=gap,
        verdict_script_sha256=verdict_script_sha256(config.repo_root),
        confirm_code_sha256=confirm_code_sha256(config.code_root),
        cap_units=_cap_units(hyp, deps, firms_dir),
        units=book_units(hyp) if isinstance(hyp, BookHypothesis) else None,
        w_trade_dates=_w_trade_dates(hyp, calendar),
        calendar=calendar.to_json(),
    )


def _w_trade_dates(hyp: Hypothesis | BookHypothesis, calendar: WindowCalendar) -> int | None:
    """a form e read's trade dates of W, the calendars' fewest over the groups (None for form t)."""
    decl = hyp.confirmation
    if decl is None or decl.form != FORM_E:
        return None
    return calendar.min_trade_dates


def _cap_units(hyp: Hypothesis | BookHypothesis, deps: RunnerDeps, firms_dir: Path) -> int | None:
    """A book's cap on the registration date; None for a schema-2 read."""
    return book_cap_units(hyp, deps.today_ct(), firms_dir) if isinstance(hyp, BookHypothesis) else None


def register_confirmation_file(
    path: Path,
    deps: RunnerDeps,
    hyp: Hypothesis | BookHypothesis,
    facts: HypothesisFacts | Sequence[HypothesisFacts],
    *,
    firms_dir: Path = FIRMS_DIR,
    runs_dir: Path = DEFAULT_RUNS_DIR,
    calendar_dir: Path | None = None,
) -> LedgerLine:
    """The read's data checks (a book: its rho check and its members flat at each date's end) and context,
    then the confirm_read record (N unchanged)."""
    config = deps.registry_config()
    check_confirmation_data(hyp, deps)
    if isinstance(hyp, BookHypothesis):
        check_book_rho(hyp, config, runs_dir)
        check_flat(hyp, facts, deps, config, runs_dir, calendar_dir)
    context = confirmation_context(hyp, deps, config, firms_dir=firms_dir, calendar_dir=calendar_dir)
    return register_confirmation(path, config, facts, context)


def check_flat(
    book: BookHypothesis, facts: object, deps: RunnerDeps, config: RegistryConfig, runs_dir: Path,
    calendar_dir: Path | None = None,
) -> None:  # fmt: skip
    """Every book member flat at each trade date's end (pfb.runner.confirm_flat)."""
    listed = [facts] if isinstance(facts, HypothesisFacts) else list(facts)  # type: ignore[call-overload]
    check_book_flat(
        book, sessions_of(listed), deps.engine_version(), read_state(config), runs_dir, calendar_dir
    )


def confirmation_dry_run(
    path: Path,
    deps: RunnerDeps,
    hyp: Hypothesis | BookHypothesis,
    config: RegistryConfig,
    collect: Callable[[list[Any], Callable[[], object]], object],
    *,
    firms_dir: Path = FIRMS_DIR,
    runs_dir: Path = DEFAULT_RUNS_DIR,
    calendar_dir: Path | None = None,
) -> list[Any]:
    """Every check of register_confirmation_file with nothing appended; the refusals found."""
    from pfb.runner.register import member_facts, resolve_facts

    out: list[Any] = []
    first, last = _window(hyp)
    for root in _roots(hyp):
        collect(out, lambda r=root: check_root(r, first, last, deps))
    if isinstance(hyp, BookHypothesis):
        book = hyp
        facts: object = collect(out, lambda: member_facts(book, deps, config.repo_root))
        collect(out, lambda: check_book_rho(book, config, runs_dir))
        if facts is not None:
            collect(out, lambda: check_flat(book, facts, deps, config, runs_dir, calendar_dir))
    else:
        facts = collect(out, lambda: resolve_facts(hyp, deps, config.repo_root))
    context = collect(
        out, lambda: confirmation_context(hyp, deps, config, firms_dir=firms_dir, calendar_dir=calendar_dir)
    )
    if facts is not None and isinstance(context, ConfirmationContext):
        out.extend(confirmation_refusals(path, config, facts, context))  # type: ignore[arg-type]
    return out


# ---------------------------------------------------------------------------------- member trials ----
def read_index(state: LedgerState, hypothesis_id: str) -> int:
    """The index j of the confirm_read registered for this hypothesis id."""
    for j, record in state.confirm_reads.items():
        if record["hypothesis_id"] == hypothesis_id:
            return j
    raise HypothesisNotRegistered(f"no confirmation read is registered for {hypothesis_id!r}")


def _no_files(*_: object, **__: object) -> tuple[tuple[str, str], ...]:
    return ()


def plan_confirmation_member(
    hyp: Hypothesis | BookHypothesis, hyp_path: Path, strategy: Any, resolved: dict[str, Any],
    args: Any, deps: RunnerDeps, config: RegistryConfig,
) -> Plan:  # fmt: skip
    """A member trial's Plan: as any trial of the file, with no data file yet and the read's j."""
    from pfb.runner.trial import plan_loaded

    j = read_index(read_state(config), hyp.id)
    quiet = dataclasses.replace(deps, data_files=_no_files)
    plan = plan_loaded(hyp, hyp_path, strategy, resolved, args, quiet, config)
    return dataclasses.replace(plan, data_files=(), confirmation_j=j)


def open_read(config: RegistryConfig, j: int, deps: RunnerDeps) -> None:
    """Append read j's confirm_begin unless it exists (the begin refusals first; BeginTooEarly writes
    nothing). Replay refuses a member trial of a read with a verdict (ConfirmationClosed)."""
    del deps  # the begin record's own CT date decides BeginTooEarly (replay); nothing else is needed
    if j in read_state(config).confirm_begins:
        return
    append_confirm_begin(config, j)


def open_confirmation(plan: Plan, config: RegistryConfig, deps: RunnerDeps) -> Plan:
    """prepare()'s step for a member trial: begin the read, then the files under ConfirmationGrant(j)."""
    from pfb.data.grant import ConfirmationGrant

    j = plan.confirmation_j
    if j is None or plan.first is None or plan.last is None:
        raise ValueError("open_confirmation needs a member plan with its read index and window")
    open_read(config, j, deps)
    files = deps.data_files(plan.root, plan.first, plan.last, grant=ConfirmationGrant(j))
    return dataclasses.replace(plan, data_files=tuple(files))


__all__ = [
    "CONFIRMATION_KEY", "RegistryError", "book_cap_units", "check_book_rho", "check_confirmation_data",
    "check_flat", "check_root", "confirmation_context", "read_calendar",
    "confirmation_dry_run", "lineage_last_read", "open_confirmation", "open_read", "plan_confirmation_member",
    "read_index", "register_confirmation_file", "trade_gap",
]  # fmt: skip
