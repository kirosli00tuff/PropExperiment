"""The runner's half of a confirmation read, against fake deps on a tmp ledger:
registration's window checks and context (no files_for), the dry run, the R6(c) gap, and a member trial that
begins the read in prepare(), reads its files under the grant and carries confirmation_j in its permit."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "registry"))

from confirm_env import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    AFTER_W,
    INSIDE_W,
    READ_REL,
    Clock,
    read_text,
    write_read,
)
from registry_env import STRATEGY_REL, Env  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.data.grant import ConfirmationGrant  # noqa: E402
from pfb.instruments.table import UnknownRoot  # noqa: E402
from pfb.registry.api import create_genesis, read_state  # noqa: E402
from pfb.registry.chain import read_ledger, sha256_hex  # noqa: E402
from pfb.registry.errors import (  # noqa: E402
    BeginTooEarly,
    ClosedWindowTouched,
    ConfirmationRerun,
    LineageTooClose,
    NoDataFile,
    WindowNotDesignated,
)
from pfb.runner.api import run  # noqa: E402
from pfb.runner.confirm import trade_gap  # noqa: E402
from pfb.runner.deps import RunnerDeps  # noqa: E402
from pfb.runner.register import dry_run, register  # noqa: E402

DATA = (("research/ohlcv-1m_MNQ_research.parquet", "d" * 64),)


@dataclass
class FakeTable:
    inside: bool = True
    sha256: str = "f" * 64
    windows: tuple[Any, ...] = (SimpleNamespace(id="forward_test", first_trade_date=date(2025, 6, 1)),)

    def contains(self, root: str, first: date, last: date) -> bool:
        return self.inside


@dataclass
class Fakes:
    table: FakeTable = field(default_factory=FakeTable)
    closed: Exception | None = None
    roots: frozenset[str] = frozenset({"MNQ"})
    gap: tuple[int, int] = (15, 5)
    calls: list[tuple[str, Any]] = field(default_factory=list)

    def strategy(self, path: Path) -> Any:
        params = {"a": SimpleNamespace(default=1, grid=(1, 2))}
        spec = SimpleNamespace(root="MNQ", session="globex", bar_minutes=1, params=params, contracts=1)
        return SimpleNamespace(spec=spec, sha256=sha256_hex(path.read_bytes()), generate=None, path=path)

    def data_files(self, root: str, first: date, last: date, *, grant: Any = None) -> Any:
        self.calls.append(("data_files", grant))
        return DATA

    def run_strategy(self, path: Path, **kwargs: Any) -> Any:
        self.calls.append(("run_strategy", kwargs))
        frame = pl.DataFrame({"x": [1]})
        return SimpleNamespace(trades=frame, equity_minute=frame, daily=frame, summary={"net_cents": 1},
                               provenance=DATA)  # fmt: skip

    def deps(self, env: Env) -> RunnerDeps:
        return RunnerDeps(
            load_strategy=self.strategy,
            lint_strategy=lambda p: [],
            lookahead_check=lambda strategy, params, seed: (),
            run_strategy=self.run_strategy,
            make_permit=lambda **k: SimpleNamespace(**k),
            engine_version=lambda: "pfb-engine/test",
            instruments_sha256=lambda: "1" * 64,
            cost_model_ids=lambda spec, event_costs: (spec, "2" * 64),
            fees_sha256=lambda firm: "3" * 64,
            closed_windows_sha256=lambda: "4" * 64,
            data_files=self.data_files,
            provenance_files=lambda result: result.provenance,
            registry_config=lambda: env.config,
            store_roots=lambda: {n: env.repo.parent / "stores" / n for n in ("research", "step2", "hist")},
            grid_dsr=lambda *a: {},
            prop_secondary=lambda *a: {},
            confirmation_windows=lambda: self.table,
            lineage_last_read=lambda: date(2025, 8, 1),
            today_ct=lambda: date(2026, 1, 5),
            closed_window_refusal=lambda root, first, last: self.closed,
            catalogued_roots=lambda: self.roots,
            confirmation_gap=lambda roots, lineage, first: self.gap,
        )


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


@pytest.fixture
def ready(env: Env, clock: Clock) -> Env:
    """Genesis, the pinned files a read needs (verdict script, confirmation code) and the read file."""
    create_genesis(env.config)
    env.write("scripts/confirm_verdict.py", "print('verdict')\n")
    env.write("src/pfb/confirm/__init__.py", "\n")
    write_read(env, read_text(env, grid="a = [1, 2]", budget=2))
    return env


def _kinds(env: Env) -> list[str]:
    return [line.record["kind"] for line in read_ledger(env.config.registry_path)]


def test_registration_appends_the_read_without_asking_files_for(ready: Env) -> None:
    fakes = Fakes()
    line = register(ready.repo / READ_REL, fakes.deps(ready))
    conf = line.record["confirmation"]
    assert line.record["kind"] == "confirm_read" and conf["r6"]["designated"] == {
        "id": "forward_test", "first_trade_date": "2025-06-01", "sha256": "f" * 64}  # fmt: skip
    assert conf["r6"]["lineage_last_read"] == "2025-08-01" and conf["r6"]["gap_trade_dates"] == 15
    assert conf["verdict_script_sha256"] == sha256_hex(b"print('verdict')\n")
    assert not [c for c in fakes.calls if c[0] == "data_files"]


@pytest.mark.parametrize(
    ("fakes", "refusal"),
    [
        (Fakes(closed=RuntimeError("demo_holdout_tail")), ClosedWindowTouched),
        (Fakes(table=FakeTable(inside=False)), WindowNotDesignated),
        (Fakes(roots=frozenset({"MES"})), NoDataFile),
        (Fakes(gap=(7, 8)), LineageTooClose),  # weekdays where no calendar covers: 5 + 3
    ],
    ids=["closed-window", "not-designated", "not-catalogued", "gap"],
)
def test_registration_refusals_append_nothing(ready: Env, fakes: Fakes, refusal: type) -> None:
    before = ready.config.registry_path.read_bytes()
    with pytest.raises(refusal):
        register(ready.repo / READ_REL, fakes.deps(ready))
    assert ready.config.registry_path.read_bytes() == before
    found = dry_run(ready.repo / READ_REL, fakes.deps(ready))
    assert any(isinstance(exc, refusal) for exc in found)


def test_the_dry_run_of_a_valid_read_lists_nothing(ready: Env) -> None:
    assert dry_run(ready.repo / READ_REL, Fakes().deps(ready)) == []
    assert _kinds(ready) == ["genesis"]


def _run_member(env: Env, fakes: Fakes, a: int = 1) -> Any:
    return run(env.repo / STRATEGY_REL, kind="trial", hypothesis_path=env.repo / READ_REL, params={"a": a},
               deps=fakes.deps(env), runs_dir=env.repo / "runs")  # fmt: skip


def test_a_member_trial_begins_the_read_and_reads_under_the_grant(ready: Env, clock: Clock) -> None:
    # Arrange
    fakes = Fakes()
    register(ready.repo / READ_REL, fakes.deps(ready))
    ready.checkpoint()
    n = read_state(ready.config).n
    clock.set(AFTER_W)
    # Act
    outcome = _run_member(ready, fakes)
    # Assert
    assert _kinds(ready) == ["genesis", "confirm_read", "confirm_begin", "trial", "result"]
    assert ("data_files", ConfirmationGrant(1)) in fakes.calls
    permit = next(c[1] for c in fakes.calls if c[0] == "run_strategy")["permit"]
    assert permit.confirmation_j == 1
    assert outcome.begin_record["n_after"] == n + 1
    assert outcome.begin_record["data_files"] == [{"path": DATA[0][0], "sha256": DATA[0][1]}]
    second = _run_member(ready, fakes, a=2)  # the begin exists: not appended twice
    assert _kinds(ready).count("confirm_begin") == 1 and second.begin_record["n_after"] == n + 2
    with pytest.raises(ConfirmationRerun):
        _run_member(ready, fakes, a=1)


def test_a_member_trial_before_w_ends_is_refused_and_writes_nothing(ready: Env, clock: Clock) -> None:
    fakes = Fakes()
    register(ready.repo / READ_REL, fakes.deps(ready))
    ready.checkpoint()
    before = ready.config.registry_path.read_bytes()
    clock.set(INSIDE_W)
    with pytest.raises(BeginTooEarly):
        _run_member(ready, fakes)
    assert ready.config.registry_path.read_bytes() == before
    assert not [c for c in fakes.calls if c[0] in ("data_files", "run_strategy")]


class _Calendar:
    first, last = date(2025, 1, 1), date(2025, 12, 31)

    def era_for(self, day: date) -> Any:
        holidays = {date(2025, 7, 4)}
        return SimpleNamespace(is_trade_date=lambda d: d.weekday() < 5 and d not in holidays)


def test_the_gap_counts_calendar_trade_dates_where_covered_and_weekdays_where_not() -> None:
    lineage, first = date(2025, 6, 30), date(2025, 7, 8)  # strictly between: Jul 1-7, weekdays 1,2,3,4,7
    assert trade_gap(["MNQ"], lineage, first, calendar_of=lambda root: _Calendar()) == (4, 5)

    def missing(root: str) -> Any:
        raise UnknownRoot(root)  # no calendar lists the root (the one weekday fallback)

    assert trade_gap(["MNQ"], lineage, first, calendar_of=missing) == (5, 8)
    late = (date(2025, 12, 29), date(2026, 1, 6))  # past the calendar's last date: weekdays
    assert trade_gap(["MNQ"], *late, calendar_of=lambda root: _Calendar()) == (5, 8)


def test_register_and_dry_run_forward_firms_dir_and_runs_dir_to_the_read_path(
    ready: Env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: a non-default app context's firms and runs dirs reach the confirmation path
    import pfb.runner.confirm as runner_confirm
    from pfb.runner.secondary import FIRMS_DIR

    seen: list[tuple[str, Path, Path]] = []

    def spy_register(path: Path, deps: Any, hyp: Any, facts: Any, *, firms_dir: Path, runs_dir: Path) -> str:
        seen.append(("register", firms_dir, runs_dir))
        return "line"

    def spy_dry(path: Path, deps: Any, hyp: Any, config: Any, collect: Any, *, firms_dir: Path,
                runs_dir: Path) -> list[Any]:  # fmt: skip
        seen.append(("dry_run", firms_dir, runs_dir))
        return []

    monkeypatch.setattr(runner_confirm, "register_confirmation_file", spy_register)
    monkeypatch.setattr(runner_confirm, "confirmation_dry_run", spy_dry)
    import shutil

    runs = tmp_path / "elsewhere_runs"
    firms = tmp_path / "elsewhere_firms"
    shutil.copytree(FIRMS_DIR, firms)
    # Act
    register(ready.repo / READ_REL, Fakes().deps(ready), firms, runs_dir=runs)
    dry_run(ready.repo / READ_REL, Fakes().deps(ready), firms, runs_dir=runs)
    # Assert
    assert seen == [("register", firms, runs), ("dry_run", firms, runs)]


def test_a_book_reads_units_per_contract_are_resolved_from_the_instrument_table() -> None:
    # registration stores each book member's size (micro 1, mini 10), member order
    from pfb.registry.errors import ConfirmationInvalid
    from pfb.runner.confirm import book_units

    book = SimpleNamespace(id="B", members=[SimpleNamespace(root="MNQ"), SimpleNamespace(root="ES")])
    assert book_units(book) == (1, 10)  # type: ignore[arg-type]
    unknown = SimpleNamespace(id="B", members=[SimpleNamespace(root="ZZEXAMPLE")])
    with pytest.raises(ConfirmationInvalid, match="units"):
        book_units(unknown)  # type: ignore[arg-type]


def test_a_schema_2_reads_context_carries_no_units(ready: Env) -> None:
    from pfb.registry.hypfile import load_hypothesis
    from pfb.runner.confirm import confirmation_context

    hyp = load_hypothesis(ready.repo / READ_REL)
    ctx = confirmation_context(hyp, Fakes().deps(ready), ready.config)
    assert ctx.units is None and ctx.cap_units is None


def test_w_trade_dates_count_the_calendar_where_it_covers_w_and_weekdays_where_not() -> None:
    # W's trade dates as registration counts them, the fewest over the roots
    from pfb.runner.confirm import window_trade_dates

    first, last = date(2025, 6, 30), date(2025, 7, 8)  # weekdays Jun 30 - Jul 8: 7; Jul 4 a holiday
    assert window_trade_dates(["MNQ"], first, last, calendar_of=lambda root: _Calendar()) == 6

    def missing(root: str) -> Any:
        raise UnknownRoot(root)  # no calendar lists the root (the one weekday fallback)

    assert window_trade_dates(["MNQ"], first, last, calendar_of=missing) == 7
    mixed = {"MNQ": _Calendar()}
    assert (
        window_trade_dates(["MNQ", "ES"], first, last, calendar_of=lambda r: mixed.get(r) or missing(r)) == 6
    )


def test_a_form_e_reads_context_carries_w_trade_dates_and_a_form_t_none(ready: Env) -> None:
    from pfb.registry.hypfile import load_hypothesis
    from pfb.runner.confirm import confirmation_context, window_trade_dates

    write_read(ready, read_text(ready, form="e"), rel="hypotheses/ce.toml")
    e_ctx = confirmation_context(load_hypothesis(ready.repo / "hypotheses/ce.toml"), Fakes().deps(ready),
                                 ready.config)  # fmt: skip
    t_ctx = confirmation_context(load_hypothesis(ready.repo / READ_REL), Fakes().deps(ready), ready.config)
    assert e_ctx.w_trade_dates == window_trade_dates(["MNQ"], date(2025, 9, 1), date(2025, 12, 31))
    assert e_ctx.w_trade_dates is not None and 80 <= e_ctx.w_trade_dates <= 88
    assert t_ctx.w_trade_dates is None
