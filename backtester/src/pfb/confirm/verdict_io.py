"""A confirmation verdict from the ledger and the hash-checked run folders.

compute_verdict(config, j, ...) builds the body of read j's confirm_verdict record (without the
common keys) from the registered record and the registry's read_runs only:
1. the read exists (ReadUnknown); the verdict script and the pinned code hash equal the record's
   (ScriptHashMismatch, CodeHashMismatch: checked before anything is read); W's calendar digest
   from the calendars in force equals the record's confirmation.calendar.sha256
   (CalendarNotCovering when the calendars cannot give it, CalendarDigestMismatch when it differs);
2. it has begun (ReadNotBegun) and has no verdict yet (VerdictExists, R9);
3. per member, in member order: never run (a book: any book member) -> MemberNotRun, or FAIL "never_begun"
   with close_open (every begun read can reach its verdict, so its grant ends); a single member
   with two trials -> MemberRerun (R9); an open run -> MemberRunOpen, or FAIL "run_open" with close_open;
   a failed run -> FAIL "run_failed"; else every run folder must match its result record's hashes
   (ArtifactUnchecked / ArtifactMismatch) and the series is read: daily.parquet net_t = eq_close_t -
   eq_close_(t-1) (0 before the first row), summing to trades.parquet net_cents (DailyTradesMismatch); every
   daily date inside W (DateOutsideWindow) and a trade date (DateNotTradeDate); the series covers EVERY trade
   date of W (0 where no row); realized trades = trades rows dated in W. A book member's series comes from
   book_series (the capped pooled series at the REGISTERED cap_units); when its statistic says PASS, clause 8
   at the realized inputs of its accepted trades (pfb.book.power.clause8_of) can only turn it into FAIL
"book_underpowered" (underpowered, undetectable or outside R5's grid). The form is the record's; nothing is
written here (the script appends with pfb.registry.confirmreg.append_confirm_verdict).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

import polars as pl

from pfb.confirm.calendar_digest import WindowCalendarError, WindowCalendarFn, window_calendar
from pfb.confirm.trade_dates import TradeDatesFn, calendar_trade_dates
from pfb.confirm.verdict import (
    PASS,
    REASON_BOOK_UNDERPOWERED,
    STATUS_NEVER_BEGUN,
    STATUS_RUN_FAILED,
    STATUS_RUN_OPEN,
    MemberSeries,
    MemberVerdict,
    member_verdict,
    not_read,
)
from pfb.confirm.verdict_errors import (
    ARTIFACT_MISMATCH,
    ARTIFACT_UNCHECKED,
    BOOK_SERIES_UNAVAILABLE,
    CALENDAR_DIGEST_MISMATCH,
    CALENDAR_NOT_COVERING,
    CODE_HASH_MISMATCH,
    DAILY_TRADES_MISMATCH,
    DATE_NOT_TRADE_DATE,
    DATE_OUTSIDE_WINDOW,
    MEMBER_NOT_RUN,
    MEMBER_RERUN,
    MEMBER_RUN_OPEN,
    READ_NOT_BEGUN,
    READ_UNKNOWN,
    SCRIPT_HASH_MISMATCH,
    SERIES_INVALID,
    VERDICT_EXISTS,
    VerdictRefused,
)
from pfb.registry.artifacts import file_in_folder, require_folder_matches
from pfb.registry.confirmkeys import (
    CONFIRMATION_KEY,
    MEMBER_BOOK,
    VERDICT_ARTIFACTS,
    begin_line_key,
    read_line_key,
)
from pfb.registry.confirmview import MemberRuns, RunRef, read_roots, read_runs
from pfb.registry.errors import ArtifactMismatch, BadRequest

if TYPE_CHECKING:
    from pfb.registry.api import RegistryConfig
    from pfb.registry.records import LedgerState

DAILY_FILE, TRADES_FILE = VERDICT_ARTIFACTS
RUN_BEGUN, RUN_OK, RUN_FAILED = "begun", "ok", "failed"  # RunRef.status (records.STATUS_*)
BookSeriesFn = Callable[[Sequence[RunRef], Mapping[str, Any], Path, tuple[date, date]], MemberSeries]


# ------------------------------------------------------------------------------------------------ pins
def current_pins(repo_root: Path) -> tuple[str, str]:
    """(verdict_script_sha256, confirm_code_sha256) of the code on disk now (the registry's seam
    functions)."""
    from pfb.registry.confirmreg import confirm_code_sha256, verdict_script_sha256

    return verdict_script_sha256(repo_root), confirm_code_sha256()


def require_pins(confirmation: Mapping[str, Any], repo_root: Path) -> tuple[str, str]:
    script, code = current_pins(repo_root)
    if script != confirmation["verdict_script_sha256"]:
        raise VerdictRefused(
            SCRIPT_HASH_MISMATCH,
            f"scripts/confirm_verdict.py hashes {script}, the read registered "
            f"{confirmation['verdict_script_sha256']}: no verdict is written",
        )
    if code != confirmation["confirm_code_sha256"]:
        raise VerdictRefused(
            CODE_HASH_MISMATCH,
            f"the pinned confirmation code hashes {code}, the read registered "
            f"{confirmation['confirm_code_sha256']}: no verdict is written",
        )
    return script, code


def require_calendar(record: Mapping[str, Any], calendar_of: WindowCalendarFn) -> str:
    """W's digest recomputed from the calendars in force equals the registered one; the
    sha256. CalendarNotCovering when the calendars cannot give it, CalendarDigestMismatch when it differs."""
    confirmation = record[CONFIRMATION_KEY]
    first, last = (date.fromisoformat(text) for text in confirmation["window"])
    recorded = confirmation.get("calendar")
    sha = recorded.get("sha256") if isinstance(recorded, dict) else None
    try:
        now = calendar_of(sorted(read_roots(record)), first, last)
    except WindowCalendarError as exc:
        raise VerdictRefused(CALENDAR_NOT_COVERING, f"W's calendar digest cannot be computed: {exc}") from exc
    if now.sha256 != sha:
        raise VerdictRefused(
            CALENDAR_DIGEST_MISMATCH,
            f"W's calendar digest from the calendars in force is {now.sha256}, the read registered {sha}: "
            "a trade date, session or must-be-flat interval inside W changed; no verdict is written",
        )
    return now.sha256


# ------------------------------------------------------------------------------------------------ folders
def verified_artifacts(ref: RunRef, runs_dir: Path) -> dict[str, str]:
    """{daily.parquet: sha, trades.parquet: sha} (file names in the run folder) of an ok run
    whose folder matches its result record."""
    shas = ref.artifact_sha256
    named = {file_in_folder(name, ref.run_id): sha for name, sha in (shas or {}).items()}
    missing = [name for name in VERDICT_ARTIFACTS if name not in named]
    if shas is None or missing:
        raise VerdictRefused(
            ARTIFACT_UNCHECKED,
            f"run {ref.run_id}: its result record carries no sha256 for {missing or list(VERDICT_ARTIFACTS)}",
        )
    try:
        checked = require_folder_matches(runs_dir / ref.run_id, ref.run_id, {"artifact_sha256": dict(shas)})
    except ArtifactMismatch as exc:
        raise VerdictRefused(ARTIFACT_MISMATCH, str(exc)) from exc
    if not checked:
        raise VerdictRefused(ARTIFACT_UNCHECKED, f"run {ref.run_id}: its folder could not be checked")
    return {name: named[name] for name in VERDICT_ARTIFACTS}


def _frame(path: Path, columns: Sequence[str], run_id: str) -> pl.DataFrame:
    try:
        frame = pl.read_parquet(path)
    except (OSError, pl.exceptions.PolarsError) as exc:
        raise VerdictRefused(SERIES_INVALID, f"run {run_id}: {path.name} cannot be read: {exc}") from exc
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise VerdictRefused(SERIES_INVALID, f"run {run_id}: {path.name} lacks {missing}")
    frame = frame.select(columns)
    if frame["trade_date"].dtype != pl.Date or any(frame[c].null_count() for c in columns):
        raise VerdictRefused(SERIES_INVALID, f"run {run_id}: {path.name} needs Date trade_date and no null")
    return frame


def _ints(frame: pl.DataFrame, column: str, run_id: str) -> list[int]:
    if not frame[column].dtype.is_integer():
        raise VerdictRefused(SERIES_INVALID, f"run {run_id}: {column} is not an integer column")
    return [int(v) for v in frame[column].to_list()]


def _daily_nets(run_dir: Path, run_id: str) -> list[tuple[date, int]]:
    daily = _frame(run_dir / DAILY_FILE, ("trade_date", "eq_close"), run_id)
    dates: list[date] = daily["trade_date"].to_list()
    closes = _ints(daily, "eq_close", run_id)
    if any(b <= a for a, b in zip(dates, dates[1:], strict=False)):
        raise VerdictRefused(SERIES_INVALID, f"run {run_id}: daily trade dates are not strictly increasing")
    previous = [0, *closes[:-1]]
    return [(d, close - before) for d, close, before in zip(dates, closes, previous, strict=True)]


def member_series(
    ref: RunRef, runs_dir: Path, window: tuple[date, date], trade_dates_of: TradeDatesFn
) -> MemberSeries:
    """The series of one single-member run over every trade date of W (see the module docstring)."""
    first, last = window
    run_dir = runs_dir / ref.run_id
    nets = _daily_nets(run_dir, ref.run_id)
    trades = _frame(run_dir / TRADES_FILE, ("trade_date", "net_cents"), ref.run_id)
    trade_net = sum(_ints(trades, "net_cents", ref.run_id))
    daily_net = sum(net for _, net in nets)
    if daily_net != trade_net:
        raise VerdictRefused(
            DAILY_TRADES_MISMATCH,
            f"run {ref.run_id}: daily nets sum to {daily_net} cents, trades.parquet to {trade_net}",
        )
    outside = [d for d, _ in nets if not first <= d <= last]
    if outside:
        raise VerdictRefused(
            DATE_OUTSIDE_WINDOW, f"run {ref.run_id}: a daily row dated outside W ({len(outside)})"
        )
    calendar = trade_dates_of(ref.root, first, last)
    known = set(calendar)
    strange = [d for d, _ in nets if d not in known]
    if strange:
        raise VerdictRefused(
            DATE_NOT_TRADE_DATE, f"run {ref.run_id}: {len(strange)} daily row(s) on no trade date of W"
        )
    by_date = dict(nets)
    realized = sum(1 for d in trades["trade_date"].to_list() if first <= d <= last)
    return MemberSeries(
        dates_nets=tuple((d, by_date.get(d, 0)) for d in calendar),
        realized_trades=realized,
        net_cents=daily_net,
    )


# ------------------------------------------------------------------------------------------------ members
def book_clause8_reason(record: Mapping[str, Any], series: MemberSeries) -> str | None:
    """"book_underpowered" when clause 8 at the book's realized inputs (its accepted trades, member
    by member) shows no power; None when it holds. A series without those figures is refused."""
    from pfb.book.power import Realized, clause8_of

    realized = series.book_realized
    if realized is None:
        raise VerdictRefused(
            BOOK_SERIES_UNAVAILABLE, "the book series carries no realized member figures for clause 8"
        )
    try:
        clause8 = clause8_of(record, [Realized(trades=t, trade_sd_cents=sd) for t, sd in realized])
    except (KeyError, ValueError) as exc:
        raise VerdictRefused(BOOK_SERIES_UNAVAILABLE, f"clause 8 cannot be computed: {exc}") from exc
    return REASON_BOOK_UNDERPOWERED if clause8.underpowered else None


def _status_of(member: MemberRuns, record_member: Mapping[str, Any], close_open: bool) -> str | None:
    """None when every run is ok; else never_begun, run_open or run_failed (MemberNotRun / MemberRunOpen
    without close_open)."""
    runs = member.runs
    needed = int(record_member["members"]) if member.kind == MEMBER_BOOK else 1
    if len(runs) < needed:
        if close_open:
            return STATUS_NEVER_BEGUN
        what = f"book member: {len(runs)} of {needed} member trials run" if member.kind == MEMBER_BOOK else (
            f"member {member.index} has no trial begin")  # fmt: skip
        raise VerdictRefused(MEMBER_NOT_RUN, f"{what} (pass --close-open to close it FAIL never_begun)")
    if member.kind != MEMBER_BOOK and len(runs) > 1:
        raise VerdictRefused(MEMBER_RERUN, f"member {member.index} holds {len(runs)} trials (R9: no re-run)")
    statuses = {ref.status for ref in runs}
    if RUN_BEGUN in statuses:
        if not close_open:
            raise VerdictRefused(
                MEMBER_RUN_OPEN, f"member {member.index} has an open run (pass --close-open to close it FAIL)"
            )
        return STATUS_RUN_OPEN
    if statuses != {RUN_OK}:
        return STATUS_RUN_FAILED
    return None


def _member_verdict(
    confirmation: Mapping[str, Any],
    record: Mapping[str, Any],
    member: MemberRuns,
    *,
    runs_dir: Path,
    close_open: bool,
    trade_dates_of: TradeDatesFn,
    book_series: BookSeriesFn | None,
) -> dict[str, Any]:
    record_member = confirmation["members"][member.index]
    status = _status_of(member, record_member, close_open)
    first, last = (date.fromisoformat(text) for text in confirmation["window"])
    artifacts: dict[str, dict[str, str]] = {}
    if status is not None:
        verdict: MemberVerdict = not_read(status, confirmation)
    else:
        artifacts = {ref.run_id: verified_artifacts(ref, runs_dir) for ref in member.runs}
        if member.kind == MEMBER_BOOK:
            if book_series is None:
                raise VerdictRefused(
                    BOOK_SERIES_UNAVAILABLE, "a book member needs the book series (pfb book)"
                )
            book = book_series(member.runs, record, runs_dir, (first, last))
            verdict = member_verdict(
                confirmation, book, fail_condition=lambda: book_clause8_reason(record, book)
            )
        else:
            series = member_series(member.runs[0], runs_dir, (first, last), trade_dates_of)
            verdict = member_verdict(confirmation, series)
    return {
        "index": member.index,
        "run_ids": [ref.run_id for ref in member.runs],
        "result_sha256s": [ref.result_sha256 for ref in member.runs],  # None: an open run
        "artifact_sha256": artifacts,
        **verdict.to_json(),
    }


# ------------------------------------------------------------------------------------------------ verdict
def verdict_body(
    state: LedgerState,
    j: int,
    *,
    runs_dir: Path,
    repo_root: Path,
    close_open: bool,
    trade_dates_of: TradeDatesFn = calendar_trade_dates,
    book_series: BookSeriesFn | None = None,
    recheck: bool = False,
    calendar_of: WindowCalendarFn = window_calendar,
) -> dict[str, Any]:
    """The confirm_verdict body of read j on a replayed state (recheck: an existing verdict is allowed).
    calendar_of gives W's calendar digest; a test binds it and trade_dates_of to one tmp folder."""
    try:
        runs = read_runs(state, j)
    except BadRequest as exc:
        raise VerdictRefused(READ_UNKNOWN, f"confirmation read {j} is not registered") from exc
    record = runs.record
    confirmation = record[CONFIRMATION_KEY]
    script, code = require_pins(confirmation, repo_root)
    require_calendar(record, calendar_of)
    if runs.begin is None:
        raise VerdictRefused(READ_NOT_BEGUN, f"confirmation read {j} has not begun")
    if runs.verdict is not None and not recheck:
        raise VerdictRefused(VERDICT_EXISTS, f"confirmation read {j} already has its verdict (R9)")
    if book_series is None:  # the default is pfb.book's capped pooled series (begins from this state)
        from pfb.book.series import book_series_for

        book_series = book_series_for(state, trade_dates_of)
    members = [
        _member_verdict(
            confirmation,
            record,
            member,
            runs_dir=runs_dir,
            close_open=close_open,
            trade_dates_of=trade_dates_of,
            book_series=book_series,
        )
        for member in runs.members
    ]
    return {
        "j": j,
        "hypothesis_id": record["hypothesis_id"],
        "read_sha256": state.confirm_line_sha256[read_line_key(j)],
        "begin_sha256": state.confirm_line_sha256[begin_line_key(j)],
        "verdict_script_sha256": script,
        "confirm_code_sha256": code,
        "form": confirmation["form"],
        "members": members,
        "passed_members": [m["index"] for m in members if m["outcome"] == PASS],
        "close_open": bool(close_open),
    }


def compute_verdict(
    config: RegistryConfig,
    j: int,
    *,
    runs_dir: Path,
    close_open: bool,
    trade_dates_of: Callable[[str, date, date], tuple[date, ...]] = calendar_trade_dates,
    book_series: BookSeriesFn | None = None,
    calendar_of: WindowCalendarFn = window_calendar,
) -> dict[str, Any]:
    """Read j's verdict body from the anchored, chain-checked, replayed ledger."""
    from pfb.registry.api import read_state

    return verdict_body(
        read_state(config),
        j,
        runs_dir=runs_dir,
        repo_root=config.repo_root,
        close_open=close_open,
        trade_dates_of=trade_dates_of,
        book_series=book_series,
        calendar_of=calendar_of,
    )
