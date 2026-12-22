"""A book member of a confirmation read that can hold over a trade-date boundary is refused
(MemberHoldsOvernight) by registration and its dry run, with nothing appended: (i) the static check of the
SPEC session, the engine in force and W's calendar, (ii) the member's hash-checked discovery run in
[book.correlation] (every trade enters and exits on one trade date), a member without one refused too. Tmp
ledger, synthetic run folders, tmp calendars and fake deps only."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for sub in ("registry", "trials", "book", "confirm"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

from book_env import T, weekdays, write_run  # noqa: E402  # pyright: ignore[reportMissingImports]
from book_support import book_text, member_toml  # noqa: E402  # pyright: ignore[reportMissingImports]
from confirm_env import W_FIRST, W_LAST, Clock, confirmation_toml  # noqa: E402  # pyright: ignore
from registry_env import SHA_A, SHA_B, Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from wcal_support import copied_calendars  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.engine import ENGINE_VERSION  # noqa: E402
from pfb.engine.strategy import SESSIONS  # noqa: E402
from pfb.instruments.calendar import GROUPS, load_calendar  # noqa: E402
from pfb.instruments.sessions import SESSION_NAMES  # noqa: E402
from pfb.registry.api import begin, create_genesis, finish, register_hypothesis  # noqa: E402
from pfb.registry.bookfile import BookHypothesis  # noqa: E402
from pfb.registry.errors import MemberHoldsOvernight, RegistryError  # noqa: E402
from pfb.registry.hypfile import load_hypothesis  # noqa: E402
from pfb.runner.confirm import confirmation_dry_run, register_confirmation_file  # noqa: E402
from pfb.runner.confirm_flat import (  # noqa: E402
    FLAT_AT_DATE_END_ENGINES,
    FLAT_SESSIONS,
    date_end_gaps,
    static_problems,
)

READ_REL, READ_ID = "hypotheses/cflat.toml", "CFLAT"
APRIL = weekdays(date(2025, 4, 1), date(2025, 4, 30))
W = (date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST))
NETS = [10, -5, 7, 3, -8, 12, -2, 4, -6, 9, 1, -3, 5, -7, 8, 2, -4, 6, -1, 3, -9, 11]


# ------------------------------------------------------------------------------------- (i) static ----
def test_the_flat_sessions_and_engines_are_the_ones_in_force() -> None:
    assert FLAT_SESSIONS == set(SESSION_NAMES) == set(SESSIONS)
    assert ENGINE_VERSION in FLAT_AT_DATE_END_ENGINES


@pytest.mark.parametrize("group", [g for g in GROUPS if g != "crypto"])
def test_every_group_is_flat_at_every_trade_date_end_through_2028(group: str) -> None:
    root = load_calendar(group).roots[0]
    assert date_end_gaps(root, date(2027, 3, 4), date(2028, 12, 31)) == []


def test_a_session_an_engine_or_a_calendar_that_lets_a_position_cross_is_named(tmp_path: Path) -> None:
    # Arrange: a tmp equity calendar whose flat-by starts after the 16:00 CT close
    late = copied_calendars(tmp_path / "late")
    payload = json.loads((late / "equity.json").read_text())
    payload["flat_by"]["regular_flatten_ct"] = "16:30"
    payload["flat_by"]["topstep_close_by"] = []
    payload["flat_by"]["topstep_rule_derived"] = []
    payload["flat_by"]["topstep_lead_min_by_year"] = {}
    payload["flat_by"]["early_close_lead_min"] = 0
    (late / "equity.json").write_text(json.dumps(payload))
    # Act / Assert
    assert static_problems(["globex", "rth"], ["MNQ", "MES"], ENGINE_VERSION, W) == []
    assert "SPEC session" in static_problems(["overnight"], ["MNQ"], ENGINE_VERSION, W)[0]
    assert "engine" in static_problems(["globex"], ["MNQ"], "pfb-engine/9.9.9", W)[0]
    gaps = date_end_gaps("MNQ", *W, late)
    assert gaps and gaps[0].startswith("2025-09-0")
    assert "no must-be-flat interval" in static_problems(["globex"], ["MNQ"], ENGINE_VERSION, W, late)[0]


# -------------------------------------------------------------------------------- registration ----
def _load(path: Path) -> Any:
    params = {"a": SimpleNamespace(default=1, grid=(1, 2, 3))}
    return SimpleNamespace(spec=SimpleNamespace(root="MNQ", bar_minutes=1, session="globex", params=params,
                                                contracts=1))  # fmt: skip


def _deps(env: Env, engine: str = ENGINE_VERSION) -> Any:
    table = SimpleNamespace(
        contains=lambda root, first, last: True,
        sha256="f" * 64,
        windows=(SimpleNamespace(id="forward_test", first_trade_date=date(2025, 6, 1)),),
    )
    return SimpleNamespace(
        registry_config=lambda: env.config,
        closed_window_refusal=lambda root, first, last: None,
        confirmation_windows=lambda: table,
        catalogued_roots=lambda: frozenset({"MNQ"}),
        lineage_last_read=lambda: date(2025, 8, 1),
        confirmation_gap=lambda roots, lineage, first: (15, 5),
        today_ct=lambda: date(2025, 8, 15),
        lint_strategy=lambda path: [],
        load_strategy=_load,
        cost_model_ids=lambda model, event_costs: ("book", SHA_B),
        fees_sha256=lambda firm: SHA_A,
        closed_windows_sha256=lambda: SHA_B,
        engine_version=lambda: engine,
    )


def _discovery_run(env: Env, runs_dir: Path, a: int, trades: list[T], *, hash_minutes: bool = True) -> str:
    """An ok trial of hypothesis H1 (grid a in 1..3) at a = `a` over April 2025, folder hashes recorded."""
    request = env.request("trial", params={"a": a})
    receipt = begin(request, config=env.config)
    shas = write_run(runs_dir / receipt.run_id, APRIL, trades)
    named = {f"runs/{receipt.run_id}/{n}": v for n, v in shas.items() if hash_minutes or "minute" not in n}
    finish(receipt, "ok", {"sharpe_daily": 0.1}, list(named), config=env.config, artifact_sha256=named)
    env.checkpoint()
    return receipt.run_id


def _same_day(nets: list[int]) -> list[T]:
    return [T(day=i, entry=1, exit=2, net=n) for i, n in enumerate(nets)]


@pytest.fixture
def ready(env: Env, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> SimpleNamespace:
    """Genesis, the pinned files, H1 registered, and a same-day discovery run of each member (a = 1, 2)."""
    Clock(monkeypatch)
    create_genesis(env.config)
    env.write("scripts/confirm_verdict.py", "print('verdict')\n")
    env.write("src/pfb/confirm/__init__.py", "\n")
    env.write("hypotheses/h1.toml", env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / "hypotheses/h1.toml", env.config, env.facts())
    env.checkpoint()
    runs_dir = tmp_path / "runs"
    r1 = _discovery_run(env, runs_dir, 1, _same_day(NETS))
    r2 = _discovery_run(env, runs_dir, 2, _same_day(NETS[::-1]))
    return SimpleNamespace(env=env, runs_dir=runs_dir, runs=[r1, r2])


def _text(env: Env, runs: list[str]) -> str:
    rows = [member_toml(env.strategy_sha, a=a, window=(W_FIRST, W_LAST)) for a in (1, 2)]  # one tie group
    text = book_text(env.strategy_sha, members=rows, book_id=READ_ID, power__member_correlation="0.0")
    listed = ", ".join(f'"{r}"' for r in runs)
    source = f"[book.correlation]\nruns = [{listed}]\nmeasured = 0.0\n"
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


def _book(env: Env, runs: list[str]) -> tuple[Path, BookHypothesis]:
    path = env.write(READ_REL, _text(env, runs))
    env.commit()
    book = load_hypothesis(path)
    assert isinstance(book, BookHypothesis)
    return path, book


def _register(ready: SimpleNamespace, runs: list[str], engine: str = ENGINE_VERSION) -> Any:
    env = ready.env
    path, book = _book(env, runs)
    facts = [env.facts(spec_contracts=1)] * 2
    return register_confirmation_file(path, _deps(env, engine), book, facts, runs_dir=ready.runs_dir)


def _dry_run(ready: SimpleNamespace, runs: list[str], engine: str = ENGINE_VERSION) -> list[Any]:
    env = ready.env
    path, book = _book(env, runs)

    def collect(out: list[Any], check: Any) -> object:
        try:
            return check()
        except RegistryError as exc:
            out.append(exc)
            return None

    return confirmation_dry_run(path, _deps(env, engine), book, env.config, collect, runs_dir=ready.runs_dir)


def _refused(ready: SimpleNamespace, runs: list[str], match: str, engine: str = ENGINE_VERSION) -> None:
    before = ready.env.config.registry_path.read_bytes()
    with pytest.raises(MemberHoldsOvernight, match=match):
        _register(ready, runs, engine)
    assert [type(e) for e in _dry_run(ready, runs, engine)] == [MemberHoldsOvernight]
    assert ready.env.config.registry_path.read_bytes() == before


def test_a_book_whose_members_close_each_date_registers(ready: SimpleNamespace) -> None:
    assert _dry_run(ready, ready.runs) == []
    line = _register(ready, ready.runs)
    assert line.record["kind"] == "confirm_read"


def test_a_discovery_trade_exiting_on_the_next_date_is_refused(ready: SimpleNamespace) -> None:
    crossing = [*_same_day(NETS[:-2]), T(day=20, entry=2, exit=1, net=5, exit_day=21)]
    held = _discovery_run(ready.env, ready.runs_dir, 2, crossing)
    _refused(ready, [ready.runs[0], held], "TradeSpansDates")


def test_a_member_without_a_discovery_run_is_refused(ready: SimpleNamespace) -> None:
    _refused(ready, ready.runs[:1], "member 2 has no discovery run")


def test_a_run_whose_minute_file_is_not_hash_checked_is_refused(ready: SimpleNamespace) -> None:
    unhashed = _discovery_run(ready.env, ready.runs_dir, 2, _same_day(NETS), hash_minutes=False)
    _refused(ready, [ready.runs[0], unhashed], "not hash-checked")


def test_an_engine_not_known_to_close_each_date_is_refused(ready: SimpleNamespace) -> None:
    _refused(ready, ready.runs, "engine 'pfb-engine/9.9.9'", engine="pfb-engine/9.9.9")
