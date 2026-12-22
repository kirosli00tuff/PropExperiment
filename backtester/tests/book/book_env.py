"""Helpers of the `pfb book` tests: synthetic run folders (equity_minute, daily, trades written the way the
engine and pfb.prop.days read them), book registration and member trials on a temporary ledger, and a tmp
firms directory whose plan has a smaller eval cap. Synthetic numbers only; no bar store is opened."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import polars as pl
from book_support import BOOK_ID, BOOK_REL, WINDOW, book_text, member_toml, write_book  # pyright: ignore
from registry_env import Env  # pyright: ignore[reportMissingImports]

from pfb.registry.api import begin, finish
from pfb.registry.bookreg import register_book

REPO = Path(__file__).resolve().parents[2]
TOPSTEP = REPO / "config" / "firms" / "topstep" / "combine_xfa_standard_50k.toml"
ACCOUNT = "topstep/combine_xfa_standard_50k"
NS_PER_MINUTE = 60_000_000_000
MINUTES_PER_DAY = 4
OPEN_MINUTE = 14 * 60  # minutes after midnight UTC of the first synthetic minute of a day
EPOCH = date(1970, 1, 1)
FILES = ("equity_minute.parquet", "daily.parquet", "trades.parquet")


@dataclass(frozen=True)
class T:
    """One synthetic round trip: entered on days[day] at minute `entry`, exited on days[exit_day or day] at
    minute `exit` (minutes 0 .. MINUTES_PER_DAY - 1), net cents booked at the exit minute."""

    day: int
    entry: int
    exit: int
    net: int
    contracts: int = 1
    exit_day: int | None = None


def weekdays(first: date, last: date) -> list[date]:
    days = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def window_days(window: Sequence[str] = WINDOW) -> list[date]:
    return weekdays(date.fromisoformat(window[0]), date.fromisoformat(window[1]))


def ts_of(day: date, minute: int) -> int:
    return ((day - EPOCH).days * 1440 + OPEN_MINUTE + minute) * NS_PER_MINUTE


def _equity(days: Sequence[date], trades: Sequence[T]) -> dict[str, list[Any]]:
    rows = [(d, m) for d in days for m in range(MINUTES_PER_DAY)]
    index = {(i, m): i * MINUTES_PER_DAY + m for i in range(len(days)) for m in range(MINUTES_PER_DAY)}
    position = [0] * len(rows)
    booked = [0] * len(rows)
    for t in trades:
        start, end = index[(t.day, t.entry)], index[(t.exit_day if t.exit_day is not None else t.day, t.exit)]
        for r in range(start, end):
            position[r] += t.contracts
        booked[end] += t.net
    closes, total = [], 0
    for value in booked:
        total += value
        closes.append(total)
    return {
        "ts_event": [ts_of(d, m) for d, m in rows],
        "trade_date": [d for d, _ in rows],
        "position": position,
        "eq_close": closes,
        "eq_low": closes,
        "eq_high": closes,
    }


def _trades(days: Sequence[date], trades: Sequence[T]) -> dict[str, list[Any]]:
    out: dict[str, list[Any]] = {
        k: []
        for k in ("contracts", "entry_ts", "exit_ts", "entry_bar", "exit_bar", "trade_date", "net_cents")
    }
    for t in sorted(trades, key=lambda x: (x.exit_day if x.exit_day is not None else x.day, x.exit)):
        exit_day = t.exit_day if t.exit_day is not None else t.day
        out["contracts"].append(t.contracts)
        out["entry_ts"].append(ts_of(days[t.day], t.entry))
        out["exit_ts"].append(ts_of(days[exit_day], t.exit))
        out["entry_bar"].append(t.day * MINUTES_PER_DAY + t.entry)
        out["exit_bar"].append(exit_day * MINUTES_PER_DAY + t.exit)
        out["trade_date"].append(days[exit_day])
        out["net_cents"].append(t.net)
    return out


def write_run(folder: Path, days: Sequence[date], trades: Sequence[T]) -> dict[str, str]:
    """The three frames of one synthetic run; returns {file name: sha256}."""
    folder.mkdir(parents=True, exist_ok=True)
    equity = _equity(days, trades)
    ints = {c: pl.Int64 for c in ("ts_event", "position", "eq_close", "eq_low", "eq_high")}
    pl.DataFrame(equity, schema={"ts_event": pl.Int64, "trade_date": pl.Date, **ints}).write_parquet(
        folder / "equity_minute.parquet"
    )
    last = [equity["eq_close"][(i + 1) * MINUTES_PER_DAY - 1] for i in range(len(days))]
    pl.DataFrame(
        {"trade_date": list(days), "eq_close": last}, schema={"trade_date": pl.Date, "eq_close": pl.Int64}
    ).write_parquet(folder / "daily.parquet")
    trade_schema = {c: pl.Int64 for c in ("contracts", "entry_ts", "exit_ts", "entry_bar", "exit_bar")}
    pl.DataFrame(
        _trades(days, trades), schema={**trade_schema, "trade_date": pl.Date, "net_cents": pl.Int64}
    ).write_parquet(folder / "trades.parquet")
    return {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in FILES}


def daily_trades(n_days: int, nets: Sequence[int], entry: int = 1, exit_: int = 2) -> list[T]:
    """One trade a day at the same minutes, net nets[i % len(nets)]."""
    return [T(day=i, entry=entry, exit=exit_, net=nets[i % len(nets)]) for i in range(n_days)]


# ------------------------------------------------------------------------------------------- ledger ----
def register(env: Env, text: str | None = None, *, k: int = 2) -> None:
    path = write_book(env, text if text is not None else book_text(env.strategy_sha))
    register_book(path, env.config, [env.facts(spec_contracts=1)] * k)
    env.checkpoint()


def es_book(env: Env) -> str:
    """Two ES members (a mini: 10 micro units a contract) over WINDOW."""
    rows = [member_toml(env.strategy_sha, a=a, root="ES") for a in (1, 2)]
    return book_text(env.strategy_sha, members=rows)


def run_member(
    env: Env,
    runs_dir: Path,
    *,
    a: int,
    trades: Sequence[T],
    root: str = "MNQ",
    window: Sequence[str] = WINDOW,
    days: Sequence[date] | None = None,
    book_id: str = BOOK_ID,
    rel: str = BOOK_REL,
    hashes: bool = True,
) -> str:
    """Begin a member trial, write its folder and finish it ok with the folder's hashes; the run id."""
    request = env.request(
        "trial",
        hypothesis_id=book_id,
        hypothesis_path=env.repo / rel,
        params={"a": a},
        root=root,
        first=window[0],
        last=window[1],
    )
    env.checkpoint()
    receipt = begin(replace(request), config=env.config)
    return finish_member(env, runs_dir, receipt, trades, days or window_days(window), hashes=hashes)


def finish_member(
    env: Env, runs_dir: Path, receipt: Any, trades: Sequence[T], days: Sequence[date], *, hashes: bool = True
) -> str:
    shas = write_run(runs_dir / receipt.run_id, days, trades)
    named = {f"runs/{receipt.run_id}/{name}": sha for name, sha in shas.items()}
    finish(
        receipt,
        "ok",
        {"sharpe_daily": 0.1},
        list(named) if hashes else [],
        config=env.config,
        artifact_sha256=named if hashes else None,
    )
    env.checkpoint()
    return receipt.run_id


def small_cap_firms(base: Path, minis: int = 1) -> Path:
    """A firms directory holding the topstep 50K plan with eval.max_contracts_minis = minis."""
    text = TOPSTEP.read_text(encoding="utf-8")
    old = 'max_contracts_minis = { v = 5, src = "R077" }'
    assert old in text
    target = base / "firms" / "topstep" / TOPSTEP.name
    target.parent.mkdir(parents=True)
    target.write_text(text.replace(old, f'max_contracts_minis = {{ v = {minis}, src = "R077" }}'), "utf-8")
    return base / "firms"
