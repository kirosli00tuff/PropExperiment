"""Helpers for the verdict tests: a synthetic LedgerState holding one confirmation read and its member runs,
synthetic run folders (daily.parquet, trades.parquet) and an injected weekday calendar. No real data."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import polars as pl

from pfb.confirm.calendar_digest import GroupFacts, WindowCalendar
from pfb.registry.records import LedgerState

SCRIPT_SHA = "5" * 64  # stand-ins for the pinned hashes (current_pins is monkeypatched to return them)
CODE_SHA = "c" * 64
READ_SHA, BEGIN_SHA = "a" * 64, "b" * 64
HYP_ID = "h-confirm-example"
STRATEGY_SHA = "d" * 64
ROOT = "ES"
FIRST, LAST = date(2027, 4, 12), date(2027, 7, 7)  # synthetic W (fictional future dates)
LAM_DEN = 12000  # s 1000, L 6000: lam = min(200 / 1000^2, 1 / 12000) = 1 / 12000 (cap)


def weekdays(_root: str, first: date, last: date) -> tuple[date, ...]:
    """The injected calendar: every weekday of [first, last]."""
    days = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return tuple(d for d in days if d.weekday() < 5)


TRADE_DATES = weekdays(ROOT, FIRST, LAST)
CALENDAR_SHA = "e" * 64  # the stand-in W calendar digest of the synthetic reads


def fake_calendar(roots: Iterable[str], first: date, last: date) -> WindowCalendar:
    """The injected W calendar digest (calendar_of): always CALENDAR_SHA, one group of weekdays."""
    dates = len(weekdays(ROOT, first, last))
    return WindowCalendar(CALENDAR_SHA, {"equity": GroupFacts(tuple(sorted(roots)), dates, 0)})


def calendar_block() -> dict[str, Any]:
    return fake_calendar((ROOT,), FIRST, LAST).to_json()


def betting(**over: Any) -> dict[str, Any]:
    base = {
        "mu_cents": 200,
        "s_cents": 1000,
        "l_cents": 6000,
        "l_note": "example",
        "stop_loss_cents": None,
        "max_trades_per_day": None,
        "gap_allowance_cents": None,
        "stressed_cost_cents": None,
        "lam_num": 1,
        "lam_den": LAM_DEN,
        "lam_branch": "cap",
        "s_runs": [],
        "s_reason": "example",
    }
    return {**base, **over}


def member(index: int) -> dict[str, Any]:
    return {
        "kind": "single",
        "strategy_path": "strategies/example.py",
        "strategy_sha256": STRATEGY_SHA,
        "root": ROOT,
        "params": {"p": index},
        "contracts": 1,
    }


def confirmation(form: str = "e", *, k: int = 1, in_sample: bool = False, **over: Any) -> dict[str, Any]:
    """A read-1 confirmation object of form e (threshold 40) or t (p_max 1/60, floor 136)."""
    levels = {1: ("1/40", "1/40"), 2: ("1/40", "1/80"), 3: ("1/40", "1/120")}[k]
    rule = (
        {"threshold": 40 * k}
        if form == "e"
        else {"p_max": f"1/{60 * k}", "guard": "3/2", "floor_trades": 136 if k == 1 else 250}
    )
    base = {
        "j": 1,
        "form": form,
        "k": k,
        "window": [FIRST.isoformat(), LAST.isoformat()],
        "members": [member(i) for i in range(k)],
        "level": levels[0],
        "member_level": levels[1],
        "expected_trades": "250/1",
        "pass_rule": rule,
        "betting": betting() if form == "e" else None,
        "r5": {},
        "studies": [],
        "studies_none_reason": "example",
        "in_sample_replication": in_sample,
        "conditions": [],
        "r6": {},
        "verdict_script_sha256": SCRIPT_SHA,
        "confirm_code_sha256": CODE_SHA,
        "calendar": calendar_block(),
    }
    return {**base, **over}


@dataclass
class Run:
    """One member trial: status ok / failed / begun (open), its folder rows and the recorded hashes."""

    index: int
    status: str = "ok"
    daily: Sequence[tuple[date, int]] = ()  # (trade_date, eq_close)
    trades: Sequence[tuple[date, int]] = ()  # (trade_date, net_cents)
    record_shas: bool = True
    run_id: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def write_folder(runs_dir: Path, run: Run) -> dict[str, str]:
    """Write the run's two parquet files; return the artifact_sha256 a result record would carry."""
    folder = runs_dir / run.run_id
    folder.mkdir(parents=True, exist_ok=True)
    daily = pl.DataFrame(
        {"trade_date": [d for d, _ in run.daily], "eq_close": [v for _, v in run.daily]},
        schema={"trade_date": pl.Date, "eq_close": pl.Int64},
    )
    trades = pl.DataFrame(
        {"trade_date": [d for d, _ in run.trades], "net_cents": [v for _, v in run.trades]},
        schema={"trade_date": pl.Date, "net_cents": pl.Int64},
    )
    daily.write_parquet(folder / "daily.parquet")
    trades.write_parquet(folder / "trades.parquet")
    return {
        f"runs/{run.run_id}/{name}": hashlib.sha256((folder / name).read_bytes()).hexdigest()
        for name in ("daily.parquet", "trades.parquet")
    }


def state_with(
    conf: dict[str, Any],
    runs: Sequence[Run],
    runs_dir: Path,
    *,
    begun: bool = True,
    verdict: dict[str, Any] | None = None,
) -> LedgerState:
    """A replayed-looking LedgerState: read 1 registered (and begun), its member trials and results."""
    record = {"kind": "confirm_read", "hypothesis_id": HYP_ID, "confirmation": conf}
    begins: dict[str, dict[str, Any]] = {}
    results: dict[str, dict[str, Any]] = {}
    begin_sha: dict[str, str] = {}
    result_sha: dict[str, str] = {}
    for n, run in enumerate(runs):
        run.run_id = run.run_id or f"run-{n:02d}"
        spec = conf["members"][run.index]
        if spec["kind"] == "book":  # a book trial: any member strategy of the book, matched by hypothesis id
            spec = {"strategy_sha256": STRATEGY_SHA, "root": spec["roots"][0], "params": {"book": n}}
        begins[run.run_id] = {
            "kind": "trial",
            "hypothesis_id": HYP_ID,
            "strategy_sha256": spec["strategy_sha256"],
            "root": spec["root"],
            "params": spec["params"],
            "first": conf["window"][0],
            "last": conf["window"][1],
        }
        begin_sha[run.run_id] = f"{n:064x}"
        if run.status == "begun":
            continue
        shas = write_folder(runs_dir, run)
        result: dict[str, Any] = {"status": run.status}
        if run.record_shas:
            result["artifact_sha256"] = shas
        results[run.run_id] = result
        result_sha[run.run_id] = f"{n + 100:064x}"
    lines = {"read:1": READ_SHA}
    if begun:
        lines["begin:1"] = BEGIN_SHA
    return LedgerState(
        n=0,
        n_pe=0,
        records=0,
        pe_sha256={},
        pe_lines={},
        hypotheses={HYP_ID: record},
        configurations={},
        begun=begins,
        finished=frozenset(results),
        results=results,
        begin_sha256=begin_sha,
        confirm_reads={1: record},
        confirm_begins={1: {"j": 1}} if begun else {},
        confirm_verdicts={1: verdict} if verdict is not None else {},
        confirm_line_sha256=lines,
        result_sha256=result_sha,
    )


def closes(nets_by_date: Sequence[tuple[date, int]]) -> list[tuple[date, int]]:
    """Daily (trade_date, eq_close) rows from per-date nets (eq_close is cumulative)."""
    total, out = 0, []
    for d, net in nets_by_date:
        total += net
        out.append((d, total))
    return out


def ok_run(index: int, nets: Sequence[tuple[date, int]], trade_count: int | None = None) -> Run:
    """An ok run: daily rows carry nets; its trades (one a date, or trade_count of them) sum to them."""
    daily = closes(nets)
    if trade_count is None:
        trades = list(nets)
    else:
        total = sum(n for _, n in nets)
        trades = [(nets[i % len(nets)][0], 0) for i in range(trade_count - 1)] + [(nets[-1][0], total)]
    return Run(index=index, daily=daily, trades=trades)
