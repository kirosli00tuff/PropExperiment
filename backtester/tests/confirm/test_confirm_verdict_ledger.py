"""The verdict end to end on a REAL tmp ledger (the registry's registration, begin, member trial, replay of
the verdict): compute_verdict -> append_confirm_verdict replays clean, the script appends and checkpoints, and
recheck_verdicts recomputes it. Synthetic run folders only; the registry's registry test helpers build the
ledger."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

import polars as pl
import pytest

REGISTRY_TESTS = Path(__file__).resolve().parents[1] / "registry"
sys.path.insert(0, str(REGISTRY_TESTS))
from confirm_env import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    AFTER_W,
    W_FIRST,
    W_LAST,
    Clock,
    begin_member,
    fake_calendar,
    read_text,
    register_read,
)
from registry_env import SHA_A, SHA_B, Env  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.confirm import verdict_io  # noqa: E402
from pfb.confirm.recheck import recheck_verdicts  # noqa: E402
from pfb.confirm.verdict_errors import VERDICT_EXISTS, VerdictRefused  # noqa: E402
from pfb.registry.api import create_genesis, finish, read_state  # noqa: E402
from pfb.registry.confirmreg import append_confirm_begin, append_confirm_verdict  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "confirm_verdict.py"
_spec = importlib.util.spec_from_file_location("confirm_verdict_ledger_under_test", SCRIPT)
assert _spec is not None and _spec.loader is not None
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)


def weekdays(_root: str, first: date, last: date) -> tuple[date, ...]:
    return tuple(
        date.fromordinal(o)
        for o in range(first.toordinal(), last.toordinal() + 1)
        if date.fromordinal(o).weekday() < 5
    )


@pytest.fixture
def ledger(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Env, Path]:
    """Read 1 (form t, k 1) registered, begun after W, its member trial finished ok (real folder hashes)."""
    monkeypatch.setattr(
        verdict_io, "current_pins", lambda _repo: (SHA_A, SHA_B)
    )  # the helpers' pinned stand-ins
    env = Env(tmp_path)
    clock = Clock(monkeypatch)
    create_genesis(env.config)
    register_read(env, read_text(env, grid="a = [1]", budget=1))
    clock.set(AFTER_W)
    append_confirm_begin(env.config, 1)
    env.checkpoint()
    receipt = begin_member(env, a=1)
    runs = tmp_path / "runs"
    folder = runs / receipt.run_id
    folder.mkdir(parents=True)
    days = weekdays("", date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST))
    nets = [1000 + (i % 7) * 50 for i in range(len(days))]
    closes = [sum(nets[: i + 1]) for i in range(len(nets))]
    pl.DataFrame(
        {"trade_date": list(days), "eq_close": closes}, schema={"trade_date": pl.Date, "eq_close": pl.Int64}
    ).write_parquet(folder / "daily.parquet")
    trade_days = [days[i % len(days)] for i in range(150)]
    trade_nets = [0] * 149 + [sum(nets)]
    pl.DataFrame(
        {"trade_date": trade_days, "net_cents": trade_nets},
        schema={"trade_date": pl.Date, "net_cents": pl.Int64},
    ).write_parquet(folder / "trades.parquet")
    shas = {
        f"runs/{receipt.run_id}/{n}": hashlib.sha256((folder / n).read_bytes()).hexdigest()
        for n in ("daily.parquet", "trades.parquet")
    }
    finish(receipt, "ok", {"net_cents": sum(nets)}, list(shas), config=env.config, artifact_sha256=shas)
    env.checkpoint()
    return env, runs


def test_computed_verdict_replays_clean_on_the_real_ledger_and_rechecks(ledger: tuple[Env, Path]) -> None:
    # Arrange
    env, runs = ledger
    # Act
    body = verdict_io.compute_verdict(
        env.config, 1, runs_dir=runs, close_open=False, trade_dates_of=weekdays, calendar_of=fake_calendar
    )
    line = append_confirm_verdict(env.config, body)
    # Assert
    assert line.record["n_after"] == line.record["n_before"]
    assert body["passed_members"] == [0] and body["members"][0]["realized_trades"] == 150
    state = read_state(env.config)
    assert state.confirm_verdicts[1]["members"][0]["outcome"] == "PASS"
    report = recheck_verdicts(state, runs, env.repo, trade_dates_of=weekdays, calendar_of=fake_calendar)
    assert report.checked == (1,) and report.ok
    with pytest.raises(VerdictRefused) as info:
        verdict_io.compute_verdict(
            env.config, 1, runs_dir=runs, close_open=False, trade_dates_of=weekdays, calendar_of=fake_calendar
        )
    assert info.value.code == VERDICT_EXISTS


def test_script_appends_and_checkpoints_on_the_real_ledger(
    ledger: tuple[Env, Path], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    env, runs = ledger
    real = verdict_io.compute_verdict

    def with_weekdays(config, j, *, runs_dir, close_open):  # type: ignore[no-untyped-def]
        return real(
            config,
            j,
            runs_dir=runs_dir,
            close_open=close_open,
            trade_dates_of=weekdays,
            calendar_of=fake_calendar,
        )

    monkeypatch.setattr(script, "compute_verdict", with_weekdays)
    code = script.main(["--read", "1", "--runs-dir", str(runs)], config=env.config)
    out = json.loads(capsys.readouterr().out)
    assert code == 0 and out["status"] == "ok" and out["checkpoint"]["commit"]
    assert read_state(env.config).confirm_verdicts[1]["passed_members"] == [0]
    code = script.main(["--read", "1", "--runs-dir", str(runs)], config=env.config)
    out = json.loads(capsys.readouterr().out)
    assert code == 2 and out["error"]["code"] == "VerdictExists"
