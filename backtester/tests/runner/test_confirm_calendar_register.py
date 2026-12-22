"""Registration side: a [confirmation] file registers W's calendar digest computed from the
calendars in force (a tmp copy here); a calendar that cannot give it (W not covered, a root no calendar
lists, a pin mismatch) refuses registration and the dry run with CalendarUnusable and nothing appended; the
R6(c) gap keeps its weekday count only for a root no calendar lists. Tmp ledger and tmp calendars only."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for sub in ("registry", "confirm"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

from confirm_env import READ_REL, W_FIRST, W_LAST, Clock, read_text, write_read  # noqa: E402  # pyright: ignore
from registry_env import SHA_A, SHA_B, Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from wcal_support import copied_calendars, truncated_calendars  # noqa: E402  # pyright: ignore

from pfb.confirm import calendar_digest  # noqa: E402
from pfb.confirm.calendar_digest import window_calendar  # noqa: E402
from pfb.instruments.calendar import CalendarPinMismatch  # noqa: E402
from pfb.instruments.table import UnknownRoot  # noqa: E402
from pfb.registry.api import create_genesis  # noqa: E402
from pfb.registry.errors import CalendarUnusable, RegistryError  # noqa: E402
from pfb.registry.hypfile import load_hypothesis  # noqa: E402
from pfb.runner.confirm import (  # noqa: E402
    confirmation_dry_run,
    register_confirmation_file,
    trade_gap,
    window_trade_dates,
)

W = (date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST))
E_REL = "hypotheses/ce.toml"


def _deps(env: Env) -> Any:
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
        lint_strategy=lambda path: [],
        load_strategy=_load,
        cost_model_ids=lambda model, event_costs: ("book", SHA_B),
        fees_sha256=lambda firm: SHA_A,
        closed_windows_sha256=lambda: SHA_B,
    )


def _load(path: Path) -> Any:
    params = {"a": SimpleNamespace(default=1, grid=(1, 2))}
    spec = SimpleNamespace(root="MNQ", bar_minutes=1, session="globex", params=params, contracts=1)
    return SimpleNamespace(spec=spec)


@pytest.fixture
def ready(env: Env, monkeypatch: pytest.MonkeyPatch) -> Env:
    """Genesis, the pinned files a read needs, a form t read (READ_REL) and a form e read (E_REL) on MNQ."""
    Clock(monkeypatch)
    create_genesis(env.config)
    env.write("scripts/confirm_verdict.py", "print('verdict')\n")
    env.write("src/pfb/confirm/__init__.py", "\n")
    write_read(env, read_text(env))
    write_read(env, read_text(env, form="e"), rel=E_REL)
    return env


def _register(env: Env, rel: str, calendars: Path) -> Any:
    path = env.repo / rel
    hyp = load_hypothesis(path)
    return register_confirmation_file(
        path, _deps(env), hyp, env.facts(spec_contracts=1), calendar_dir=calendars
    )


def _dry_run(env: Env, rel: str, calendars: Path) -> list[Any]:
    path = env.repo / rel

    def collect(out: list[Any], check: Any) -> object:
        try:
            return check()
        except RegistryError as exc:
            out.append(exc)
            return None

    return confirmation_dry_run(
        path, _deps(env), load_hypothesis(path), env.config, collect, calendar_dir=calendars
    )


def test_registration_records_w_calendar_digest_and_counts_w_on_it(ready: Env, tmp_path: Path) -> None:
    # Arrange
    calendars = copied_calendars(tmp_path / "calendars")
    expected = window_calendar(["MNQ"], *W, calendars)
    # Act
    line_e = _register(ready, E_REL, calendars)
    # Assert: the digest and its per-group counts (rule-derived dates of W included) are in the record
    assert line_e.record["confirmation"]["calendar"] == expected.to_json()
    assert expected.to_json()["groups"]["equity"]["roots"] == ["MNQ"]
    assert line_e.record["confirmation"]["r5"]["trade_dates"] == expected.min_trade_dates < 88  # holidays out
    assert expected.sha256 == window_calendar(["MNQ"], *W).sha256  # the copy gives the pinned files' digest


@pytest.mark.parametrize("rel", [READ_REL, E_REL])
def test_calendars_not_covering_w_refuse_registration_with_nothing_appended(
    ready: Env, tmp_path: Path, rel: str
) -> None:
    calendars = truncated_calendars(tmp_path / "cut", date(2025, 10, 31))  # W runs to 2025-12-31
    before = ready.config.registry_path.read_bytes()
    with pytest.raises(CalendarUnusable, match="CalendarCoverageError"):
        _register(ready, rel, calendars)
    assert any(isinstance(e, CalendarUnusable) for e in _dry_run(ready, rel, calendars))
    assert ready.config.registry_path.read_bytes() == before


@pytest.mark.parametrize(
    ("error", "name"), [(CalendarPinMismatch("calendar pin mismatch: example"), "CalendarPinMismatch"),
                        (UnknownRoot("no calendar lists root 'MNQ'"), "UnknownRoot")],
)  # fmt: skip
def test_a_pin_mismatch_or_a_root_without_calendar_refuses_registration(
    ready: Env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, name: str
) -> None:
    calendars = copied_calendars(tmp_path / "calendars")

    def refuse(*_a: object, **_k: object) -> Any:
        raise error

    monkeypatch.setattr(calendar_digest, "group_of", refuse)
    before = ready.config.registry_path.read_bytes()
    with pytest.raises(CalendarUnusable, match=name):
        _register(ready, E_REL, calendars)
    assert any(isinstance(e, CalendarUnusable) for e in _dry_run(ready, E_REL, calendars))
    assert ready.config.registry_path.read_bytes() == before


def test_the_gap_and_w_counts_fall_back_to_weekdays_only_for_a_root_no_calendar_lists() -> None:
    lineage, first = date(2025, 6, 30), date(2025, 7, 8)

    def unlisted(root: str) -> Any:
        raise UnknownRoot(root)

    def pin_broken(root: str) -> Any:
        raise CalendarPinMismatch("calendar pin mismatch: example")

    assert trade_gap(["MNQ"], lineage, first, calendar_of=unlisted) == (5, 8)
    with pytest.raises(CalendarUnusable, match="CalendarPinMismatch"):
        trade_gap(["MNQ"], lineage, first, calendar_of=pin_broken)
    with pytest.raises(CalendarUnusable, match="CalendarPinMismatch"):
        window_trade_dates(["MNQ"], *W, calendar_of=pin_broken)
