"""Helpers for the confirmation-read tests: a [confirmation] file on the registry test repository, a
fixed clock, the context registration resolves, and member trial begins and results on a tmp ledger."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from typing import Any

import pytest
from registry_env import SHA_A, SHA_B, Env  # pyright: ignore[reportMissingImports]

import pfb.registry.api as registry_api
from pfb.confirm.calendar_digest import GroupFacts, WindowCalendar
from pfb.registry.api import Receipt, begin, finish
from pfb.registry.chain import LedgerLine
from pfb.registry.confirmreg import ConfirmationContext, register_confirmation

READ_REL = "hypotheses/c1.toml"
READ_ID = "C1"
W_FIRST, W_LAST = "2025-09-01", "2025-12-31"
REGISTERED_AT = "2025-08-15T12:00:00.000000Z"  # a CT date before W
AFTER_W = "2026-01-05T15:00:00.000000Z"  # a CT date after W's last
INSIDE_W = "2025-10-01T15:00:00.000000Z"
DESIGNATED_FIRST = "2025-06-01"
LINEAGE = "2025-08-01"
GAP = 15  # <= the 21 weekdays strictly between 2025-08-01 and 2025-09-01
# the weekdays of W (2025-09-01..12-31), as registration counts them without a calendar
W_TRADE_DATES = 88
# a form e read expects at most 250/63 trades a trade date of W: 1000 a year gives n_W 334 over 88 dates
E_TRADES_PER_YEAR = "1000.0"


class Clock:
    """Sets pfb.registry.api.now_utc (every record's time_utc) for the test."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.monkeypatch = monkeypatch
        self.set(REGISTERED_AT)

    def set(self, time_utc: str) -> None:
        self.monkeypatch.setattr(registry_api, "now_utc", lambda: time_utc)

    @contextmanager
    def at(self, time_utc: str) -> Iterator[None]:
        self.set(time_utc)
        yield


# the W calendar digest registration stores (a stand-in: the registry never opens calendars)
CALENDAR_SHA = "e" * 64


def calendar_block(trade_dates: int = W_TRADE_DATES, roots: Sequence[str] = ("MNQ",)) -> dict[str, Any]:
    return {
        "encoding": "pfb.wcalendar/1",
        "sha256": CALENDAR_SHA,
        "groups": {"equity": {"roots": sorted(roots), "trade_dates": trade_dates, "rule_derived": 0}},
    }


def fake_calendar(roots: Sequence[str], first: date, last: date) -> WindowCalendar:
    """The verdict's injected W calendar digest: CALENDAR_SHA, as context() registers it."""
    del first, last
    return WindowCalendar(CALENDAR_SHA, {"equity": GroupFacts(tuple(sorted(roots)), W_TRADE_DATES, 0)})


def context(**override: Any) -> ConfirmationContext:
    base = ConfirmationContext(
        designated_id="forward_test",
        designated_first=DESIGNATED_FIRST,
        designated_sha256=SHA_A,
        lineage_last_read=LINEAGE,
        gap_trade_dates=GAP,
        verdict_script_sha256=SHA_A,
        confirm_code_sha256=SHA_B,
        w_trade_dates=W_TRADE_DATES,
        calendar=calendar_block(),
    )
    return replace(base, **override)


def confirmation_toml(
    form: str = "t",
    *,
    first: str = W_FIRST,
    last: str = W_LAST,
    studies: str = "[]",
    studies_none_reason: str = '"no earlier study of this lineage"',
    betting: str | None = None,
) -> str:
    text = (
        f'[confirmation]\nform = "{form}"\nwindow = {{ first = {first}, last = {last} }}\n'
        f"studies = {studies}\nstudies_none_reason = {studies_none_reason}\nconditions = []\n"
    )
    if form == "e" and betting is None:
        betting = 'l_cents = 6000\nl_note = "6 s"\ns_runs = []\ns_reason = "R8 track: no discovery run"\n'
    if betting is not None:
        text += "[confirmation.betting]\n" + betting
    return text


def read_text(env: Env, *, grid: str = "a = [1]", budget: int = 1, form: str = "t", **kw: Any) -> str:
    """A schema-2 read on strategies/s.py over W (purpose research; budget = k = grid points)."""
    first, last = kw.pop("first", W_FIRST), kw.pop("last", W_LAST)
    if form == "e":  # the registry env's 5000 a year is denser than the f table was simulated at
        kw.setdefault("power__trades_per_year", E_TRADES_PER_YEAR)
    windows = f"[[window]]\nfirst = {first}\nlast = {last}\n"
    power = {k: v for k, v in kw.items() if k.startswith("power__")}
    rest = {k: v for k, v in kw.items() if not k.startswith("power__")}
    base = env.hypothesis_text(
        budget=budget, hyp_id=READ_ID, grid=grid, windows=windows, purpose='"research"', **power
    )
    return base + confirmation_toml(form, first=first, last=last, **rest)


def write_read(env: Env, text: str, rel: str = READ_REL) -> None:
    env.write(rel, text)
    env.commit()


def register_read(env: Env, text: str | None = None, rel: str = READ_REL, **ctx: Any) -> LedgerLine:
    write_read(env, text if text is not None else read_text(env), rel)
    line = register_confirmation(env.repo / rel, env.config, env.facts(spec_contracts=1), context(**ctx))
    env.checkpoint()
    return line


def begin_member(
    env: Env, *, a: int = 1, rel: str = READ_REL, hyp_id: str = READ_ID, **override: Any
) -> Receipt:
    request = env.request(
        "trial", hypothesis_id=hyp_id, hypothesis_path=env.repo / rel, params={"a": a}, first=W_FIRST,
        last=W_LAST,
    )  # fmt: skip
    env.checkpoint()
    return begin(replace(request, **override), config=env.config)


def finish_ok(env: Env, receipt: Receipt) -> LedgerLine:
    names = [f"runs/{receipt.run_id}/daily.parquet", f"runs/{receipt.run_id}/trades.parquet"]
    line = finish(
        receipt, "ok", {"net_cents": 1}, names, config=env.config, artifact_sha256=dict.fromkeys(names, SHA_A)
    )
    env.checkpoint()
    return line


def member_entry(
    index: int, run_ids: list[str], result_shas: Sequence[str | None], **override: Any
) -> dict[str, Any]:
    entry = {
        "index": index, "run_ids": run_ids, "result_sha256s": list(result_shas), "artifact_sha256": {},
        "status": "ok", "outcome": "FAIL", "reason": "window_end", "end_date": W_LAST, "dates_read": 87,
        "trade_dates_in_w": 87, "realized_trades": 10, "net_cents": 5, "series_sha256": SHA_A,
        "stat": {"p": 0.5, "p_psr": 0.5, "p_unit": 0.4, "p_max": "1/60", "floor": 250, "degenerate": False},
    }  # fmt: skip
    return {**entry, **override}


__all__ = ["SHA_A", "SHA_B"]
