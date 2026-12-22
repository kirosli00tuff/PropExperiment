"""A confirmation read end to end, and every closed door, on a tmp ledger and synthetic stores.

Real pieces: the registry (tmp git repository, hash-chained ledger, replay), pfb.runner (register, run,
prepare's begin, permit), the DataGateway over synthetic stores with the PINNED designated window table and
the tmp ledger's own confirmation view, the engine's bar loader (pfb.engine.run._load_bars: permit -> grant),
scripts/confirm_verdict.py with the pinned code copied into the tmp repository, and `pfb registry verify` /
`status`. Injected: the clock (registry now_utc and the gateway's CT today), the lineage's catalog date, the
verdict's trade dates (weekdays, injected: the test does not depend on the real calendars) and the simulation
itself (a
fake engine that loads its bars through the real loader and returns a controlled daily net per trade date).
Nothing real is read; nothing is written outside tmp_path.
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import shutil
import sys
from collections.abc import Iterator
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any
from zoneinfo import ZoneInfo

import polars as pl
import pytest

TESTS = Path(__file__).resolve().parents[1]
for _sub in ("registry", "data"):
    sys.path.insert(0, str(TESTS / _sub))

from confirm_env import confirmation_toml  # noqa: E402  # pyright: ignore[reportMissingImports]
from gateway_synth import research_name, session_rows, write_store  # noqa: E402  # pyright: ignore[reportMissingImports]
from holdout_lift_support import HOLDOUT_TOML  # noqa: E402  # pyright: ignore[reportMissingImports]
from registry_env import STRATEGY_REL, Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner  # noqa: E402
from window_guard_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    FACTORS,
    FAR_WINDOWS_TOML,
    LATE_CLOSED_TOML,
    TICKS,
)

import pfb.engine.run as engine_run  # noqa: E402
import pfb.registry.api as registry_api  # noqa: E402
from pfb import app  # noqa: E402
from pfb.confirm import trade_dates  # noqa: E402
from pfb.data.catalog import Catalog, build_catalog  # noqa: E402
from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused, GrantRefused  # noqa: E402
from pfb.data.gateway import DataGateway  # noqa: E402
from pfb.data.grant import ConfirmationGrant  # noqa: E402
from pfb.data.paths import StorePaths  # noqa: E402
from pfb.data.windows import WindowTable, load_windows  # noqa: E402
from pfb.engine.permit import RunPermit  # noqa: E402
from pfb.registry import confirmreg  # noqa: E402
from pfb.registry.api import create_genesis, read_state  # noqa: E402
from pfb.registry.chain import read_ledger, sha256_hex  # noqa: E402
from pfb.registry.confirmreg import CONFIRM_CODE_PATHS, CONFIRM_CODE_ROOT, append_confirm_begin  # noqa: E402
from pfb.registry.errors import (  # noqa: E402
    AlreadyBegun,
    BeginTooEarly,
    ClosedWindowTouched,
    ConfirmationRerun,
    StrategyChanged,
    UndeclaredConfiguration,
    WindowAlreadyRead,
    WindowNotDesignated,
    WindowStarted,
)
from pfb.runner.api import RunRefused, run  # noqa: E402
from pfb.runner.confirm import lineage_last_read  # noqa: E402
from pfb.runner.deps import RunnerDeps, provenance_pairs  # noqa: E402
from pfb.runner.register import register  # noqa: E402

REPO = TESTS.parent
CT = ZoneInfo("America/Chicago")
STORE_FIRST, STORE_LAST = date(2027, 2, 8), date(2027, 9, 10)
CATALOG_LAST = date(2027, 2, 12)  # the lineage's catalog date (injected: the stores reach past it)
# a form e read expects at most 250/63 trades a trade date of W and n_W >= 100 (the f grid), so
# W1 holds 45 weekdays: 1000 a year gives n_W 167.0 (limit 178.6)
W1 = (date(2027, 3, 8), date(2027, 5, 7))  # read 1, form e, two members
W2 = (date(2027, 5, 17), date(2027, 9, 3))  # read 2, form t, one member
REGISTER_AT = datetime(2027, 3, 5, 15, 0, tzinfo=UTC)  # CT 2027-03-05: before both W's first
INSIDE_W1 = datetime(2027, 3, 10, 15, 0, tzinfo=UTC)
AFTER_W1 = datetime(2027, 5, 10, 15, 0, tzinfo=UTC)
E_TPY = "1000.0"  # under the density limit of the f table
AFTER_W2 = datetime(2027, 9, 7, 15, 0, tzinfo=UTC)
TRADES_PER_DATE = 4
E_FILE, E_ID = "hypotheses/confirm_e.toml", "CE2E-E"
T_FILE, T_ID = "hypotheses/confirm_t.toml", "CE2E-T"
NQ_STRATEGY = "strategies/s_nq.py"
SCRIPT_REL = "scripts/confirm_verdict.py"
BETTING = 'l_cents = 6000\nl_note = "6 s"\ns_runs = []\ns_reason = "R8 track: no discovery run"\n'


# ------------------------------------------------------------------------------ the synthetic world ----
def _iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%S.000000Z")


def _window_text(first: date, last: date) -> str:
    return f"[[window]]\nfirst = {first.isoformat()}\nlast = {last.isoformat()}\n"


def _table(base: Path, name: str, text: str) -> WindowTable:
    path = base / name
    path.write_text(text, encoding="utf-8")
    return load_windows(path, hashlib.sha256(path.read_bytes()).hexdigest())


def _weekdays(first: date, last: date) -> tuple[date, ...]:
    days = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return tuple(d for d in days if d.weekday() < 5)


class WeekdayCalendar:
    """The verdict's injected calendar: every weekday is a trade date (the synthetic stores' calendar)."""

    def check_coverage(self, first: date, last: date) -> None:
        return None

    def books(self, day: date) -> bool:
        return day.weekday() < 5


def _net_rule(first: date, a: int, index: int) -> int:
    """The controlled daily net (cents) of a member: read 1 a=1 wins big (R4-e PASS), a=2 loses (FAIL);
    read 2 a=1 wins steadily with spread (R4-t PASS)."""
    if first == W1[0]:
        return 20_000 if a == 1 else -500
    return 3_000 + (index % 5) * 400


@dataclass
class World:
    """Tmp repository + ledger, synthetic stores, a gateway bound to the pinned designated table and the
    tmp ledger's view, the runner deps, and one clock for the registry and the gateway's CT today."""

    tmp: Path
    monkeypatch: pytest.MonkeyPatch
    closed_toml: str = FAR_WINDOWS_TOML  # HOLDOUT_TOML puts a synthetic demo_holdout_tail over every W
    env: Env = field(init=False)
    paths: StorePaths = field(init=False)
    windows: WindowTable = field(init=False)
    late_closed: WindowTable = field(init=False)
    today: date = field(init=False)
    bars_calls: list[tuple[str, date, date, Any]] = field(default_factory=list)
    gateway: DataGateway = field(init=False)

    def __post_init__(self) -> None:
        self.set_time(REGISTER_AT - timedelta(days=7))
        self.env = Env(self.tmp)
        self._stores()
        self._pinned_code()
        self.gateway = self.make_gateway()
        self.monkeypatch.setattr(trade_dates, "calendar_of", lambda root, directory=None: WeekdayCalendar())
        self.monkeypatch.setattr(engine_run, "DataGateway", lambda *a, **k: self.spy_gateway())
        self.monkeypatch.setattr(engine_run, "load_paths", lambda *a, **k: self.paths)
        self.monkeypatch.setattr(engine_run, "load_windows", lambda *a, **k: self.windows)
        self.monkeypatch.setattr(engine_run, "load_catalog", lambda *a, **k: self.catalog(self.windows))
        create_genesis(self.env.config)
        self.env.checkpoint()

    # -- clock
    def set_time(self, moment: datetime) -> None:
        self.monkeypatch.setattr(registry_api, "now_utc", lambda: _iso(moment))
        self.today = moment.astimezone(CT).date()

    # -- stores, catalog, gateway
    def _stores(self) -> None:
        base = self.tmp / "stores"
        pe = base / "pe"
        self.paths = StorePaths(research=base / "research", step2=base / "step2", hist=base / "hist",
                                upstream_root=pe)  # fmt: skip
        for root in self.paths.store_roots().values():
            root.mkdir(parents=True, exist_ok=True)
        self.windows = _table(base, "closed_windows.toml", self.closed_toml)
        self.late_closed = _table(base, "late_closed.toml", LATE_CLOSED_TOML)
        for root in ("MNQ", "NQ"):
            path = self.paths.research / root / research_name(root)
            write_store(
                path, session_rows(STORE_FIRST, STORE_LAST), TICKS[root], TICKS[root] // FACTORS[root]
            )

    def catalog(self, windows: WindowTable) -> Catalog:
        return build_catalog(self.paths, windows.sha256, "2027-02-26T00:00:00Z", pins={})

    def make_gateway(self, windows: WindowTable | None = None) -> DataGateway:
        table = self.windows if windows is None else windows
        return DataGateway.for_synthetic_stores(self.paths, table, self.catalog(table), TICKS.__getitem__,
                                                FACTORS.__getitem__, registry=self.env.config,
                                                today=lambda: self.today)  # fmt: skip

    def spy_gateway(self) -> Any:
        """The engine's gateway: the real one, every bars() call recorded with its grant."""
        world = self

        class Spy:
            def bars(self, root: str, first: date, last: date, *args: Any, grant: Any = None) -> pl.DataFrame:
                world.bars_calls.append((root, first, last, grant))
                return world.gateway.bars(root, first, last, *args, grant=grant)

            def __getattr__(self, name: str) -> Any:
                return getattr(world.gateway, name)

        return Spy()

    # -- pinned code: the real verdict script and confirmation code, copied so the read's pins are real
    def _pinned_code(self) -> None:
        for rel in CONFIRM_CODE_PATHS:
            source = CONFIRM_CODE_ROOT / rel
            files = sorted(source.rglob("*.py")) if source.is_dir() else [source]
            for path in (p for p in files if p.is_file()):
                target = self.env.config.code_root / path.relative_to(CONFIRM_CODE_ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        target = self.env.repo / SCRIPT_REL
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / SCRIPT_REL, target)
        self.env.write(NQ_STRATEGY, "x = 2\n")
        self.env.commit()

    # -- strategy and engine fakes (the simulation only)
    def strategy(self, path: Path) -> Any:
        root = "NQ" if path.name == Path(NQ_STRATEGY).name else "MNQ"
        params = {"a": SimpleNamespace(default=1, grid=(1, 2, 3))}
        spec = SimpleNamespace(root=root, session="globex", bar_minutes=1, params=params, contracts=1)
        return SimpleNamespace(spec=spec, sha256=sha256_hex(path.read_bytes()), generate=None, path=path)

    def data_files(self, root: str, first: date, last: date, *, grant: Any = None) -> Any:
        entries = self.gateway.files_for(root, first, last, grant=grant)
        return provenance_pairs([{"path": e.path, "sha256": e.sha256} for e in entries],
                                self.paths.store_roots())  # fmt: skip

    def run_strategy(self, path: Path, *, permit: Any, params: Any, **kwargs: Any) -> Any:
        """Bars through the engine's real loader (permit -> grant -> gateway), then a controlled series."""
        req = SimpleNamespace(root=permit.root, first=permit.first, last=permit.last)
        stub = SimpleNamespace(tick_fixed_of=TICKS.__getitem__, price_factor_of=FACTORS.__getitem__)
        frame, files, _ = engine_run._load_bars(req, "real", 0, stub, permit)  # pyright: ignore[reportPrivateUsage,reportArgumentType]
        dates = sorted({date.fromisoformat(str(d)) for d in frame["trade_date"].to_list()})
        assert dates and dates[0] >= permit.first and dates[-1] <= permit.last
        nets = [_net_rule(permit.first, params["a"], i) for i in range(len(dates))]
        trades_dates = [d for d in dates for _ in range(TRADES_PER_DATE)]
        trades_nets = [n // TRADES_PER_DATE for n in nets for _ in range(TRADES_PER_DATE)]
        trades = pl.DataFrame({"trade_date": trades_dates, "net_cents": trades_nets},
                              schema={"trade_date": pl.Date, "net_cents": pl.Int64})  # fmt: skip
        closes = [
            sum(n // TRADES_PER_DATE * TRADES_PER_DATE for n in nets[: i + 1]) for i in range(len(nets))
        ]
        daily = pl.DataFrame({"trade_date": dates, "eq_close": closes},
                             schema={"trade_date": pl.Date, "eq_close": pl.Int64})  # fmt: skip
        summary = {"net_cents": closes[-1], "sharpe_annual": 1.0, "sharpe_daily": 0.06, "warnings": []}
        return SimpleNamespace(trades=trades, equity_minute=pl.DataFrame({"x": [1]}), daily=daily,
                               summary=summary, provenance=files, extras={})  # fmt: skip

    def deps(self) -> RunnerDeps:
        config = self.env.config
        return RunnerDeps(
            load_strategy=self.strategy,
            lint_strategy=lambda p: [],
            lookahead_check=lambda strategy, params, seed: (),
            run_strategy=self.run_strategy,
            make_permit=lambda **k: RunPermit(**k),
            engine_version=lambda: "pfb-engine/test",
            instruments_sha256=lambda: "1" * 64,
            cost_model_ids=lambda spec, event_costs: (spec, "2" * 64),
            fees_sha256=lambda firm: "3" * 64,
            closed_windows_sha256=lambda: self.windows.sha256,
            data_files=self.data_files,
            provenance_files=lambda result: provenance_pairs(result.provenance, self.paths.store_roots()),
            registry_config=lambda: config,
            store_roots=self.paths.store_roots,
            grid_dsr=lambda *a: {},
            prop_secondary=lambda *a: {},
            lineage_last_read=lambda: lineage_last_read(CATALOG_LAST, config),
            closed_window_refusal=lambda root, first, last: self.windows.request_refusal(root, first, last),
            catalogued_roots=lambda: self.catalog(self.windows).roots(),
        )

    # -- hypothesis files
    def read_file(self, rel: str, hyp_id: str, form: str, window: tuple[date, date], *, grid: str,
                  budget: int, tpy: str, target: str, strategy: str = STRATEGY_REL,
                  root: str = "MNQ") -> Path:  # fmt: skip
        first, last = window
        strategy_sha = sha256_hex((self.env.repo / strategy).read_bytes())
        text = self.env.hypothesis_text(
            budget=budget, hyp_id=hyp_id, grid=grid, windows=_window_text(first, last), purpose='"research"',
            strategy=f'"{strategy}"', strategy_sha256=f'"{strategy_sha}"',
            roots=f'["{root}"]', power__trades_per_year=tpy, power__target_edge_cents=target,
        )  # fmt: skip
        text += confirmation_toml(form, first=first.isoformat(), last=last.isoformat(),
                                  betting=BETTING if form == "e" else None)  # fmt: skip
        path = self.env.write(rel, text)
        self.env.commit()
        return path

    def register_reads(self) -> None:
        self.set_time(REGISTER_AT)
        e_path = self.read_file(E_FILE, E_ID, "e", W1, grid="a = [1, 2]", budget=2, tpy=E_TPY,
                                target="800")  # fmt: skip
        t_path = self.read_file(T_FILE, T_ID, "t", W2, grid="a = [1]", budget=1, tpy="1000.0", target="500")
        register(e_path, self.deps())
        self.env.checkpoint()
        register(t_path, self.deps())
        self.env.checkpoint()

    # -- runs and the ledger
    def member(self, rel: str, a: int) -> Any:
        return run(self.env.repo / STRATEGY_REL, kind="trial", hypothesis_path=self.env.repo / rel,
                   params={"a": a}, deps=self.deps(), runs_dir=self.runs)  # fmt: skip

    @property
    def runs(self) -> Path:
        return self.env.repo / "runs"

    def ledger(self) -> bytes:
        return self.env.config.registry_path.read_bytes()

    def kinds(self) -> list[str]:
        return [line.record["kind"] for line in read_ledger(self.env.config.registry_path)]


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("confirm_verdict_e2e_under_test", REPO / SCRIPT_REL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _verdict(world: World, j: int, *extra: str) -> tuple[int, dict[str, Any]]:
    """scripts/confirm_verdict.py --read j on the tmp ledger: (exit code, its one JSON object)."""
    script = _script()
    out = io.StringIO()
    with redirect_stdout(out):
        code = script.main(["--read", str(j), "--runs-dir", str(world.runs), *extra], config=world.env.config)
    return code, json.loads(out.getvalue().strip().splitlines()[-1])


def _registry_cli(world: World, *args: str) -> tuple[int, dict[str, Any]]:
    from pfb.cli import registry_cmd
    from pfb.cli.registry_cmd import registry_app

    world.monkeypatch.setattr(registry_cmd, "registry_config", lambda paths_toml: world.env.config)
    result = CliRunner().invoke(registry_app, list(args))
    return result.exit_code, json.loads(result.stdout.strip().splitlines()[-1])


# -------------------------------------------------------------------------------------- fixtures ----
@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    """Genesis and both reads registered (read 1 form e k=2 on W1, read 2 form t k=1 on W2)."""
    built = World(tmp_path, monkeypatch)
    built.register_reads()
    return built


@pytest.fixture
def begun(world: World) -> Iterator[World]:
    """Read 1 begun after W1 and both its members run to a result."""
    world.set_time(AFTER_W1)
    world.member(E_FILE, 1)
    world.member(E_FILE, 2)
    yield world


# ------------------------------------------------------------------------------- the happy path ----
def test_two_reads_register_begin_run_and_get_their_verdicts_end_to_end(world: World) -> None:
    # Arrange: both reads registered; N untouched by the registrations
    state = read_state(world.env.config)
    n0 = state.n
    assert world.kinds() == ["genesis", "confirm_read", "confirm_read"]
    assert sorted(state.confirm_reads) == [1, 2]
    read1 = state.confirm_reads[1]["confirmation"]
    assert read1["form"] == "e" and read1["k"] == 2 and read1["pass_rule"] == {"threshold": 80}
    assert state.confirm_reads[2]["confirmation"]["form"] == "t"
    # Act 1: a member trial while W1 is still running -> BeginTooEarly, nothing appended, no bar read
    world.set_time(INSIDE_W1)
    before = world.ledger()
    with pytest.raises(BeginTooEarly):
        world.member(E_FILE, 1)
    assert world.ledger() == before and world.bars_calls == []
    # Act 2: after W1: the first member begins the read; bars come ONLY through the grant, inside W1
    world.set_time(AFTER_W1)
    first = world.member(E_FILE, 1)
    second = world.member(E_FILE, 2)
    assert world.kinds()[3:] == ["confirm_begin", "trial", "result", "trial", "result"]
    grants = [call[3] for call in world.bars_calls]
    assert grants == [
        ConfirmationGrant(1, first.begin_record["run_id"], first.begin_sha256),
        ConfirmationGrant(1, second.begin_record["run_id"], second.begin_sha256),
    ]
    assert all(call[1:3] == W1 for call in world.bars_calls)
    # Act 3: the verdict script on read 1 (one PASS member, one FAIL member)
    code, out = _verdict(world, 1)
    assert code == 0 and out["status"] == "ok"
    members = out["verdict"]["members"]
    assert [m["outcome"] for m in members] == ["PASS", "FAIL"]
    assert members[0]["reason"] == "pass" and members[1]["reason"] in ("window_end", "ruin")
    assert out["verdict"]["passed_members"] == [0]
    # Act 4: read 2 (form t) after W2
    world.set_time(AFTER_W2)
    third = world.member(T_FILE, 1)
    assert world.bars_calls[-1] == (
        "MNQ",
        *W2,
        ConfirmationGrant(2, third.begin_record["run_id"], third.begin_sha256),
    )
    code, out = _verdict(world, 2)
    assert code == 0 and out["verdict"]["passed_members"] == [0]
    assert out["verdict"]["members"][0]["realized_trades"] >= 250
    # Assert: verify (replay + folders + verdict recheck) and status (counts apart from N)
    code, verified = _registry_cli(world, "verify", "--runs-dir", str(world.runs))
    assert code == 0 and verified["confirmation"]["checked"] == [1, 2] and verified["confirmation"]["ok"]
    code, status = _registry_cli(world, "status")
    assert code == 0
    assert status["confirmation"] == {"reads": 2, "begun": 2, "verdicts": 2, "passes": 2, "next_j": 3,
                                      "spent": "1/30"}  # fmt: skip
    final = read_state(world.env.config)
    assert final.n == n0 + 3  # the three member trials, nothing else
    assert status["n"] == final.n


# ----------------------------------------------------------------------- doors: registration ----
@pytest.mark.parametrize(
    ("strategy", "root"), [(STRATEGY_REL, "MNQ"), (NQ_STRATEGY, "NQ")], ids=["same-root", "other-root"]
)
def test_a_second_read_on_an_overlapping_window_is_refused(world: World, strategy: str, root: str) -> None:
    path = world.read_file("hypotheses/overlap.toml", "CE2E-O", "e", (date(2027, 3, 10), date(2027, 6, 4)),
                           grid="a = [1]", budget=1, tpy=E_TPY, target="800", strategy=strategy,
                           root=root)  # fmt: skip  # 63 weekdays, n_W 238.2 (was 8 dates at 10000 a year)
    before = world.ledger()
    with pytest.raises(WindowAlreadyRead):
        register(path, world.deps())
    assert world.ledger() == before


@pytest.mark.parametrize(
    ("window", "refusal"),
    [
        # long enough for R5's density limit (registration derives R5 before the window rules)
        ((date(2027, 3, 4), date(2027, 6, 4)), WindowStarted),  # W began on or before registration
        ((date(2027, 3, 1), date(2027, 6, 4)), WindowNotDesignated),  # before the designated window
    ],
    ids=["past-window", "not-designated"],
)
def test_a_read_on_a_past_or_undesignated_window_is_refused(
    world: World, window: tuple[date, date], refusal: type[Exception]
) -> None:
    path = world.read_file("hypotheses/past.toml", "CE2E-P", "e", window, grid="a = [1]", budget=1,
                           tpy=E_TPY, target="900")  # fmt: skip  # was 100000 a year over 2 or 3 dates
    before = world.ledger()
    with pytest.raises(refusal):
        register(path, world.deps())
    assert world.ledger() == before


def test_an_ordinary_file_on_the_designated_window_is_refused_at_registration(world: World) -> None:
    text = world.env.hypothesis_text(hyp_id="CE2E-ORD", windows=_window_text(*W1))
    path = world.env.write("hypotheses/ordinary.toml", text)
    world.env.commit()
    before = world.ledger()
    with pytest.raises(ClosedWindowTouched) as caught:
        register(path, world.deps())
    assert isinstance(caught.value.__cause__, ConfirmationWindowRefused)
    assert world.ledger() == before


# -------------------------------------------------------------------- doors: begin and members ----
def test_a_rerun_second_begin_and_changed_member_are_refused_with_nothing_appended(begun: World) -> None:
    world = begun
    before = world.ledger()
    with pytest.raises(ConfirmationRerun):  # re-run of member a=1
        world.member(E_FILE, 1)
    with pytest.raises(AlreadyBegun):  # a second begin
        append_confirm_begin(world.env.config, 1)
    with pytest.raises(UndeclaredConfiguration):  # a changed member: params outside the read's members
        world.member(E_FILE, 3)
    assert world.ledger() == before
    world.env.write(STRATEGY_REL, "x = 99\n")  # a changed member: strategy sha differs from the record
    world.env.commit()
    with pytest.raises(StrategyChanged):
        world.member(E_FILE, 1)
    assert world.ledger() == before


# ---------------------------------------------------------------------------- doors: gateway ----
def test_the_grant_reads_only_member_roots_inside_w_while_open_and_closed_windows_stay_binding(
    begun: World,
) -> None:
    world = begun
    gw = world.gateway
    before = world.ledger()
    with pytest.raises(ConfirmationWindowRefused) as no_grant:
        gw.bars("MNQ", *W1)
    assert not isinstance(no_grant.value, GrantRefused)
    cases = [
        (lambda: gw.files_for("NQ", *W1, grant=ConfirmationGrant(1)), "root_not_member"),
        (
            lambda: gw.files_for("MNQ", date(2027, 3, 4), W1[1], grant=ConfirmationGrant(1)),
            "outside_window",
        ),
        (lambda: gw.files_for("MNQ", W1[0], date(2027, 5, 10), grant=ConfirmationGrant(1)), "outside_window"),
        (lambda: gw.bars("MNQ", *W1, grant=ConfirmationGrant(1, "run-example", "b" * 64)), "run_not_open"),
        (lambda: gw.files_for("MNQ", *W2, grant=ConfirmationGrant(2)), "read_not_begun"),
        (lambda: gw.files_for("MNQ", *W1, grant=ConfirmationGrant(3)), "read_unknown"),
    ]
    for call, code in cases:
        with pytest.raises(GrantRefused) as caught:
            call()
        assert caught.value.code == code
    closed = world.make_gateway(world.late_closed)  # a closed window (2027-03-10) inside W1
    with pytest.raises(ClosedWindowRefused) as shut:
        closed.files_for("MNQ", *W1, grant=ConfirmationGrant(1))
    assert not isinstance(shut.value, ConfirmationWindowRefused)
    assert world.ledger() == before


def test_after_the_verdict_the_read_is_closed_to_every_path(begun: World) -> None:
    world = begun
    code, _ = _verdict(world, 1)
    assert code == 0
    before = world.ledger()
    with pytest.raises(GrantRefused) as caught:
        world.gateway.files_for("MNQ", *W1, grant=ConfirmationGrant(1))
    assert caught.value.code == "read_closed"
    with pytest.raises(RunRefused, match="GrantRefused"):
        world.member(E_FILE, 2)
    code, out = _verdict(world, 1)
    assert code == 2 and out["error"]["code"] == "VerdictExists"
    assert world.ledger() == before


def test_a_stuck_read_closes_with_close_open_and_its_copied_grant_dies(world: World) -> None:
    # Arrange: member 0 killed after reading W (no result), member 1 never begun
    world.set_time(AFTER_W1)
    real = world.run_strategy

    def crash(path: Any, *, permit: Any, params: Any, **kwargs: Any) -> Any:
        real(path, permit=permit, params=params, **kwargs)
        raise KeyboardInterrupt  # a killed process: no result record is written

    world.run_strategy = crash  # type: ignore[method-assign]
    with pytest.raises(KeyboardInterrupt):
        world.member(E_FILE, 1)
    world.run_strategy = real  # type: ignore[method-assign]
    state = read_state(world.env.config)
    run_id = next(r for r, b in state.begun.items() if b["kind"] == "trial")
    grant = ConfirmationGrant(1, run_id, state.begin_sha256[run_id])
    assert world.gateway.bars("MNQ", *W1, grant=grant).height > 0  # the copied grant reads W while open
    code, out = _verdict(world, 1)
    assert code == 2 and out["error"]["code"] == "MemberRunOpen"
    # Act
    code, out = _verdict(world, 1, "--close-open")
    # Assert
    assert code == 0
    members = out["verdict"]["members"]
    assert [(m["status"], m["outcome"], m["reason"]) for m in members] == [
        ("run_open", "FAIL", "run_open"), ("never_begun", "FAIL", "never_begun")]  # fmt: skip
    with pytest.raises(GrantRefused) as caught:
        world.gateway.bars("MNQ", *W1, grant=grant)
    assert caught.value.code == "read_closed"


# ---------------------------------------------------------------------------- doors: verdict ----
def test_a_changed_verdict_script_or_confirm_code_refuses_the_verdict(
    begun: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    world = begun
    before = world.ledger()
    script = world.env.repo / SCRIPT_REL
    original = script.read_bytes()
    script.write_bytes(original + b"# edited\n")
    code, out = _verdict(world, 1)
    assert code == 2 and out["error"]["code"] == "ScriptHashMismatch"
    script.write_bytes(original)
    changed = tmp_path / "changed_code" / "pfb"
    shutil.copytree(world.env.config.code_root, changed)
    (changed / "confirm" / "levels.py").write_text(
        (changed / "confirm" / "levels.py").read_text() + "# edited\n"
    )
    real = confirmreg.confirm_code_sha256
    monkeypatch.setattr(confirmreg, "confirm_code_sha256", lambda code_root=CONFIRM_CODE_ROOT: real(changed))
    code, out = _verdict(world, 1)
    assert code == 2 and out["error"]["code"] == "CodeHashMismatch"
    assert world.ledger() == before


# --------------------------------------------------------------- doors: ordinary runs, app calls ----
def test_an_engine_check_and_an_app_call_on_the_designated_window_are_refused(world: World) -> None:
    env = world.env
    env.write("config/engine_checks.toml",
              env.engine_checks_text(first=W1[0].isoformat(), last=W1[1].isoformat()))  # fmt: skip
    env.commit()
    world.set_time(AFTER_W1)
    before = world.ledger()
    with pytest.raises(RunRefused, match="ConfirmationWindowRefused"):
        run(
            env.repo / STRATEGY_REL,
            kind="engine_check",
            check_id="E3",
            deps=world.deps(),
            runs_dir=world.runs,
        )
    with app.using(deps=world.deps(), runs_dir=world.runs), pytest.raises(app.Refused) as caught:
        app.run_backtest(str(env.repo / STRATEGY_REL), kind="engine_check", check_id="E3")
    assert caught.value.code == "RunRefused" and "ConfirmationWindowRefused" in caught.value.reason
    assert world.ledger() == before


# --------------------------------------------------------- under demo_holdout_tail ----
@pytest.fixture
def holdout_world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    """Both reads registered while a synthetic demo_holdout_tail (from trade date 2026-05-18, every root)
    closes every store row: registration lifts it because each W lies inside the designated window."""
    built = World(tmp_path, monkeypatch, closed_toml=HOLDOUT_TOML)
    built.register_reads()
    return built


def test_a_read_under_demo_holdout_tail_registers_begins_reads_its_bars_and_gets_its_verdict(
    holdout_world: World,
) -> None:
    # Arrange
    world = holdout_world
    assert world.windows.request_refusal("MNQ", *W1) is not None  # demo_holdout_tail covers W1 and W2
    assert world.kinds() == ["genesis", "confirm_read", "confirm_read"]
    # Act: both members after W1, their bars through the grant only
    world.set_time(AFTER_W1)
    first = world.member(E_FILE, 1)
    second = world.member(E_FILE, 2)
    code, out = _verdict(world, 1)
    # Assert
    assert world.kinds()[3:] == ["confirm_begin", "trial", "result", "trial", "result", "confirm_verdict"]
    assert [call[3] for call in world.bars_calls] == [
        ConfirmationGrant(1, first.begin_record["run_id"], first.begin_sha256),
        ConfirmationGrant(1, second.begin_record["run_id"], second.begin_sha256),
    ]
    assert all(call[1:3] == W1 for call in world.bars_calls)
    assert code == 0 and out["status"] == "ok"
    assert [m["outcome"] for m in out["verdict"]["members"]] == ["PASS", "FAIL"]


def _holdout_refusal(call: Any) -> ClosedWindowRefused:
    with pytest.raises(ClosedWindowRefused) as caught:
        call()
    assert type(caught.value) is ClosedWindowRefused and caught.value.window_id == "demo_holdout_tail"
    return caught.value


def test_under_demo_holdout_tail_every_other_reader_is_still_refused_by_it(holdout_world: World) -> None:
    # Arrange: read 1 begun, member 0 run; its grant is the strongest a caller can copy
    world = holdout_world
    world.set_time(AFTER_W1)
    first = world.member(E_FILE, 1)
    grant = ConfirmationGrant(1, first.begin_record["run_id"], first.begin_sha256)
    env, before = world.env, world.ledger()
    # Act / Assert: a script's read (no grant) and a second root under the grant
    _holdout_refusal(lambda: world.gateway.bars("MNQ", *W1))
    _holdout_refusal(lambda: world.gateway.bars("NQ", *W1, grant=grant))
    # a plain trial's file on W1 (schema 2, no [confirmation]) is refused at registration
    env.write("hypotheses/plain.toml", env.hypothesis_text(hyp_id="CE2E-PLAIN", windows=_window_text(*W1)))
    env.commit()
    with pytest.raises(ClosedWindowTouched) as caught:
        register(env.repo / "hypotheses/plain.toml", world.deps())
    assert type(caught.value.__cause__) is ClosedWindowRefused
    # an engine check on W1
    env.write("config/engine_checks.toml",
              env.engine_checks_text(first=W1[0].isoformat(), last=W1[1].isoformat()))  # fmt: skip
    env.commit()
    with pytest.raises(RunRefused, match="demo_holdout_tail"):
        run(
            env.repo / STRATEGY_REL,
            kind="engine_check",
            check_id="E3",
            deps=world.deps(),
            runs_dir=world.runs,
        )
    assert world.ledger() == before
