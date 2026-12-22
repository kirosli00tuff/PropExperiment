"""The inputs of one book read.

load_book_inputs: bookreg.book_runs (the latest ok run of every member, in member order, and the live N;
BookIncomplete until all K have one); each run's folder must match its result record's artifact_sha256
(registry.artifacts.require_folder_matches returning True: a record without hashes is refused for a book,
ArtifactUnchecked); daily.parquet, trades.parquet and equity_minute.parquet are read ONCE per run (the
minute frame only for the trade date of each trade's entry minute). The member's size: its root's contract
type in config/instruments.toml (mini 1 contract per mini, micro 10). The cap: eval.max_contracts_minis of the
[book].account plan file (config/firms/<firm>/<plan file stem>.toml) in the version in force on the book's
first trade date, times 10 micro units. A confirmation book uses the cap its read REGISTERED
(registered_cap_units) and each member's registered units per contract (registered_units: the verdict
never opens config/instruments.toml); `pfb book` still opens today's plan (cap breaches, prop) and warns when
today's version gives another cap. Reads only; nothing is appended.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

import polars as pl

from pfb.book.cap import MemberTrades, Trade, units_per_contract
from pfb.book.errors import (
    ARTIFACT_MISMATCH,
    ARTIFACT_UNCHECKED,
    PLAN_UNAVAILABLE,
    ROOT_UNSIZED,
    SERIES_INVALID,
    BookRefused,
)
from pfb.prop.pool import CONTRACTS_PER_MINI, MICROS_PER_MINI

if TYPE_CHECKING:
    from pfb.registry.api import RegistryConfig

REPO_ROOT = Path(__file__).resolve().parents[3]
REPO_FIRMS_DIR = REPO_ROOT / "config" / "firms"
DAILY_FILE, TRADES_FILE, EQUITY_FILE = "daily.parquet", "trades.parquet", "equity_minute.parquet"
CONFIRM_READ = "confirm_read"  # registry.confirmkeys.CONFIRM_READ
CAP_UNITS_KEY = "cap_units"  # registry.confirmkeys.CAP_UNITS_KEY
UNITS_KEY = "units"  # registry.confirmkeys.UNITS_KEY
CT_ZONE = "America/Chicago"
DAILY_COLUMNS = ("trade_date", "eq_close")
TRADE_COLUMNS = ("contracts", "entry_ts", "exit_ts", "entry_bar", "trade_date", "net_cents")
EQUITY_COLUMNS = ("trade_date",)


@dataclass(frozen=True)
class MemberInputs:
    """One member run as the book reads it: its daily nets (eq_close diff, 0 before the first row) and
    trades."""

    index: int  # 0-based member index = cap priority
    run_id: str
    root: str
    contracts_per_mini: int
    daily_nets: tuple[tuple[date, int], ...]
    trades: tuple[Trade, ...]
    registered_units: int | None = None  # a confirmation book's registered units per contract

    @property
    def units_per_contract(self) -> int:
        if self.registered_units is not None:
            return self.registered_units
        return units_per_contract(self.contracts_per_mini)

    def member_trades(self) -> MemberTrades:
        return MemberTrades(units_per_contract=self.units_per_contract, trades=self.trades)


@dataclass(frozen=True)
class BookInputs:
    """Everything a book read needs: the record, the live N, the members in member order and the cap."""

    hypothesis_id: str
    record: Mapping[str, Any]
    n: int
    members: tuple[MemberInputs, ...]
    cap_units: int
    plan_path: Path | None = None
    cap_plan: Any = None  # pfb.prop.config.PlanRules of the cap (None in a pure test)
    artifact_sha256: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    warnings: tuple[str, ...] = ()

    @property
    def run_ids(self) -> tuple[str, ...]:
        return tuple(m.run_id for m in self.members)


# ------------------------------------------------------------------------------------------- frames ----
def _frame(path: Path, columns: Sequence[str], run_id: str) -> pl.DataFrame:
    """The named columns of one run artifact; SeriesInvalid when absent, unreadable, mistyped or null."""
    try:
        frame = pl.read_parquet(path)
    except (OSError, pl.exceptions.PolarsError) as exc:
        raise BookRefused(SERIES_INVALID, f"run {run_id}: {path.name} cannot be read: {exc}") from exc
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise BookRefused(SERIES_INVALID, f"run {run_id}: {path.name} lacks {missing}")
    frame = frame.select(columns)
    for name in columns:
        dtype = frame[name].dtype
        ok = dtype == pl.Date if name == "trade_date" else dtype.is_integer()
        if not ok or frame[name].null_count():
            raise BookRefused(
                SERIES_INVALID, f"run {run_id}: {path.name} column {name} is {dtype} or has nulls"
            )
    return frame


def _ints(frame: pl.DataFrame, name: str) -> list[int]:
    return [int(v) for v in frame[name].to_list()]


def daily_nets_of(run_dir: Path, run_id: str) -> tuple[tuple[date, int], ...]:
    daily = _frame(run_dir / DAILY_FILE, DAILY_COLUMNS, run_id)
    dates: list[date] = daily["trade_date"].to_list()
    if any(b <= a for a, b in zip(dates, dates[1:], strict=False)):
        raise BookRefused(SERIES_INVALID, f"run {run_id}: daily trade dates are not strictly increasing")
    closes = _ints(daily, "eq_close")
    before = [0, *closes[:-1]]
    return tuple((d, c - b) for d, c, b in zip(dates, closes, before, strict=True))


def _trades(run_dir: Path, run_id: str) -> tuple[Trade, ...]:
    trades = _frame(run_dir / TRADES_FILE, TRADE_COLUMNS, run_id)
    minute_dates: list[date] = _frame(run_dir / EQUITY_FILE, EQUITY_COLUMNS, run_id)["trade_date"].to_list()
    entry_bars = _ints(trades, "entry_bar")
    if any(not 0 <= bar < len(minute_dates) for bar in entry_bars):
        raise BookRefused(SERIES_INVALID, f"run {run_id}: an entry_bar lies outside the equity_minute rows")
    contracts = _ints(trades, "contracts")
    if any(c < 1 for c in contracts):
        raise BookRefused(SERIES_INVALID, f"run {run_id}: a trade holds fewer than one contract")
    columns = zip(
        _ints(trades, "entry_ts"),
        _ints(trades, "exit_ts"),
        contracts,
        entry_bars,
        trades["trade_date"].to_list(),
        _ints(trades, "net_cents"),
        strict=True,
    )
    return tuple(
        Trade(entry_ts=e, exit_ts=x, contracts=c, entry_date=minute_dates[bar], trade_date=d, net_cents=net)
        for e, x, c, bar, d, net in columns
    )


def trades_of(run_dir: Path, run_id: str) -> tuple[Trade, ...]:
    """One run's trades with each entry's trade date (equity_minute.parquet at entry_bar) and its exit's
    (trades.parquet trade_date); SeriesInvalid when a frame breaks its shape."""
    return _trades(run_dir, run_id)


def contracts_per_mini_of(root: str) -> int:
    """1 for a mini root, 10 for a micro root (config/instruments.toml); BookRootUnsized for any other."""
    from pfb.instruments.table import InstrumentTableError, UnknownRoot, load_instruments

    try:
        kind = load_instruments().get(root).contract_type
    except (UnknownRoot, InstrumentTableError) as exc:
        raise BookRefused(ROOT_UNSIZED, f"root {root!r}: {exc}") from exc
    if kind not in CONTRACTS_PER_MINI:
        raise BookRefused(
            ROOT_UNSIZED, f"root {root!r} has contract type {kind!r}: no stated mini equivalent"
        )
    return CONTRACTS_PER_MINI[kind]


def read_member(
    run_dir: Path, run_id: str, root: str, index: int, *, units: int | None = None
) -> MemberInputs:
    """One member run's frames, read once (the folder is checked by the caller). With registered `units`
    (a confirmation book) the size is those units and config/instruments.toml is not opened."""
    cpm = contracts_per_mini_of(root) if units is None else MICROS_PER_MINI // units
    return MemberInputs(
        index=index,
        run_id=run_id,
        root=root,
        contracts_per_mini=cpm,
        daily_nets=daily_nets_of(run_dir, run_id),
        trades=_trades(run_dir, run_id),
        registered_units=units,
    )


def checked_artifacts(run_dir: Path, run_id: str, shas: Mapping[str, str] | None) -> dict[str, str]:
    """{file name in the folder: sha256} of a run whose folder matches its result record's hashes."""
    from pfb.registry.artifacts import file_in_folder, require_folder_matches
    from pfb.registry.errors import ArtifactMismatch

    if not shas:
        raise BookRefused(ARTIFACT_UNCHECKED, f"run {run_id}: its result record carries no artifact sha256")
    try:
        checked = require_folder_matches(run_dir, run_id, {"artifact_sha256": dict(shas)})
    except ArtifactMismatch as exc:
        raise BookRefused(ARTIFACT_MISMATCH, str(exc)) from exc
    if not checked:
        raise BookRefused(ARTIFACT_UNCHECKED, f"run {run_id}: its folder could not be checked")
    return {str(file_in_folder(name, run_id)): sha for name, sha in sorted(shas.items())}


# --------------------------------------------------------------------------------------------- cap ----
def plan_file(account: str, firms_dir: Path) -> Path:
    firm, _, stem = account.partition("/")
    path = firms_dir / firm / f"{stem}.toml"
    if not firm or not stem or not path.is_file():
        raise BookRefused(
            PLAN_UNAVAILABLE, f"[book].account {account!r} names no plan file under {firms_dir}"
        )
    return path


def _yyyymmdd(d: date) -> int:
    return d.year * 10000 + d.month * 100 + d.day


def cap_of(plan_path: Path, first: date | None, last: date | None) -> tuple[Any, int, tuple[str, ...]]:
    """(plan rules in force on `first`, cap in micro units, warnings) for the plan's eval cap."""
    from pfb.prop.config import PlanConfigError, load_versions
    from pfb.prop.pool import cap_minis
    from pfb.prop.types import RuleUnknown

    try:
        versions = load_versions(plan_path)
        start = len(versions.versions) - 1 if first is None else versions.in_force(_yyyymmdd(first))
        end = start if last is None else versions.in_force(_yyyymmdd(last))
        plan = versions.versions[start]
        cap = MICROS_PER_MINI * cap_minis(plan, "eval")
        caps = {MICROS_PER_MINI * cap_minis(p, "eval") for p in versions.versions[start : end + 1]}
    except (PlanConfigError, RuleUnknown, ValueError) as exc:
        raise BookRefused(PLAN_UNAVAILABLE, f"{plan_path.name}: eval cap unavailable: {exc}") from exc
    warnings = (
        ()
        if caps <= {cap}
        else (
            f"the plan's eval cap changes inside the book's dates ({sorted(caps)} units); the cap in "
            f"force on the first trade date ({cap} units) is applied",
        )
    )
    return plan, cap, warnings


def _first_last(members: Sequence[MemberInputs]) -> tuple[date | None, date | None]:
    dates = [d for m in members for d, _ in m.daily_nets]
    return (min(dates), max(dates)) if dates else (None, None)


def with_cap(
    hypothesis_id: str,
    record: Mapping[str, Any],
    n: int,
    members: Sequence[MemberInputs],
    *,
    firms_dir: Path,
    artifact_sha256: Mapping[str, Mapping[str, str]],
    first: date | None = None,
    last: date | None = None,
) -> BookInputs:
    """BookInputs with the cap of [book].account (in force on `first`, else on the members' first date)."""
    path = plan_file(record["book"]["account"], firms_dir)
    seen_first, seen_last = _first_last(members)
    plan, cap, warnings = cap_of(path, first or seen_first, last or seen_last)
    return BookInputs(
        hypothesis_id=hypothesis_id,
        record=record,
        n=n,
        members=tuple(members),
        cap_units=cap,
        plan_path=path,
        cap_plan=plan,
        artifact_sha256=dict(artifact_sha256),
        warnings=warnings,
    )


def registered_cap_units(record: Mapping[str, Any]) -> int | None:
    """The cap (micro units) a confirmation book registered; None for a discovery book. A
    confirmation record without a positive int cap is refused (BookPlanUnavailable)."""
    if record.get("kind") != CONFIRM_READ:
        return None
    members = record["confirmation"]["members"]
    cap = members[0].get(CAP_UNITS_KEY) if len(members) == 1 and isinstance(members[0], dict) else None
    if isinstance(cap, bool) or not isinstance(cap, int) or cap <= 0:
        raise BookRefused(
            PLAN_UNAVAILABLE, f"the confirmation read registered no {CAP_UNITS_KEY} (an int > 0)"
        )
    return cap


def registered_units(record: Mapping[str, Any]) -> tuple[int, ...] | None:
    """Each book member's units per contract a confirmation book registered (member order); None for a
    discovery book. A confirmation record without one mini (10) or micro (1) size per member is refused
    (BookRootUnsized)."""
    if record.get("kind") != CONFIRM_READ:
        return None
    members = record["confirmation"]["members"]
    units = members[0].get(UNITS_KEY) if len(members) == 1 and isinstance(members[0], dict) else None
    sizes = (1, MICROS_PER_MINI)
    if (
        not isinstance(units, list)
        or len(units) != len(record["book"]["members"])  # pyright: ignore[reportUnknownArgumentType]
        or any(isinstance(u, bool) or u not in sizes for u in units)  # pyright: ignore[reportUnknownVariableType]
    ):
        raise BookRefused(
            ROOT_UNSIZED, f"the confirmation read registered no {UNITS_KEY} (1 or 10 for each book member)"
        )
    return tuple(int(u) for u in units)  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]


def with_registered_cap(
    hypothesis_id: str,
    record: Mapping[str, Any],
    n: int,
    members: Sequence[MemberInputs],
    *,
    cap_units: int,
    artifact_sha256: Mapping[str, Mapping[str, str]],
) -> BookInputs:
    """BookInputs at a registered cap: no plan file is opened."""
    return BookInputs(
        hypothesis_id=hypothesis_id,
        record=record,
        n=n,
        members=tuple(members),
        cap_units=cap_units,
        artifact_sha256=dict(artifact_sha256),
    )


def ct_today() -> date:
    from datetime import UTC, datetime
    from zoneinfo import ZoneInfo

    return datetime.now(UTC).astimezone(ZoneInfo(CT_ZONE)).date()


def _with_today_plan(inputs: BookInputs, firms_dir: Path, today: date) -> BookInputs:
    """A confirmation book's inputs at its registered cap, with today's plan for the account side and a
    warning when today's version gives another cap."""
    path = plan_file(inputs.record["book"]["account"], firms_dir)
    plan, today_cap, _ = cap_of(path, today, None)
    warnings = (
        ()
        if today_cap == inputs.cap_units
        else (
            f"the plan in force today ({today.isoformat()}) gives an eval cap of {today_cap} units; the "
            f"read registered {inputs.cap_units} units, which the tested series uses",
        )
    )
    return BookInputs(
        hypothesis_id=inputs.hypothesis_id,
        record=inputs.record,
        n=inputs.n,
        members=inputs.members,
        cap_units=inputs.cap_units,
        plan_path=path,
        cap_plan=plan,
        artifact_sha256=inputs.artifact_sha256,
        warnings=warnings,
    )


def load_book_inputs(
    config: RegistryConfig,
    hypothesis_id: str,
    runs_dir: Path,
    *,
    firms_dir: Path = REPO_FIRMS_DIR,
    today: date | None = None,
) -> BookInputs:
    """The first two steps (see the module docstring)."""
    from pfb.registry.api import read_state
    from pfb.registry.bookreg import book_runs

    runs = book_runs(config, hypothesis_id)
    state = read_state(config)
    record = state.hypotheses[hypothesis_id]
    units = registered_units(record)
    members, artifacts = [], {}
    for index, run_id in enumerate(runs.run_ids):
        run_dir = runs_dir / run_id
        artifacts[run_id] = checked_artifacts(run_dir, run_id, state.results[run_id].get("artifact_sha256"))
        size = None if units is None else units[index]
        members.append(read_member(run_dir, run_id, str(state.begun[run_id]["root"]), index, units=size))
    registered = registered_cap_units(record)
    if registered is None:
        return with_cap(
            hypothesis_id, record, runs.n, members, firms_dir=firms_dir, artifact_sha256=artifacts
        )
    inputs = with_registered_cap(
        hypothesis_id, record, runs.n, members, cap_units=registered, artifact_sha256=artifacts
    )
    return _with_today_plan(inputs, firms_dir, today or ct_today())
