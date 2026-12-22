"""A book as the ONE member (k = 1) of a confirmation read: compute_verdict reads the
capped pooled series through pfb.book.series (the default book_series) at the cap the read REGISTERED, clause
8 at the realized inputs of the accepted trades can only turn a PASS into FAIL "book_underpowered", the
verdict replays clean on the tmp ledger and rechecks, and `pfb book` reports it under gate.confirmation with
the same clause 8 figures. Synthetic member folders; the registry's registry helpers build the ledger; the
pinned hashes are the helpers' stand-ins."""

from __future__ import annotations

import copy
from datetime import date
from pathlib import Path

import pytest
from book_env import (  # pyright: ignore[reportMissingImports]
    T,
    finish_member,
    small_cap_firms,
    weekdays,
    write_run,
)
from book_support import book_text, member_toml  # pyright: ignore[reportMissingImports]
from confirm_env import (  # pyright: ignore[reportMissingImports]
    AFTER_W,
    W_FIRST,
    W_LAST,
    Clock,
    begin_member,
    confirmation_toml,
    context,
    fake_calendar,
)
from registry_env import HYPOTHESIS_REL, SHA_A, SHA_B, Env  # pyright: ignore[reportMissingImports]

import pfb.book.inputs as book_inputs
from pfb.book.power import Realized, clause8_of
from pfb.book.report import book_report
from pfb.book.series import book_member_series
from pfb.confirm import verdict_io
from pfb.confirm.recheck import recheck_verdicts
from pfb.confirm.verdict import series_sha256
from pfb.confirm.verdict_errors import BOOK_SERIES_UNAVAILABLE, VerdictRefused
from pfb.registry.api import create_genesis, finish, read_state, register_hypothesis
from pfb.registry.confirmreg import append_confirm_begin, append_confirm_verdict, register_confirmation
from pfb.registry.confirmview import read_runs

READ_REL, READ_ID = "hypotheses/cb.toml", "CB"
W_DAYS = weekdays(date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST))  # 88 weekdays
WINDOW = (date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST))
CAP = 50  # the topstep 50K plan's eval cap: 5 minis = 50 micro units
MNQ_UNITS = (1, 1)  # both members on MNQ, a micro root: 1 micro unit a contract
DENSE = 19  # trades a member a day: 19 x 88 = 1672 a member over W, about the 5000 a year each states
NETS = [900, -300, 700, 200, -100, 600]


def trade_dates(_root: str, first: date, last: date) -> tuple[date, ...]:
    return tuple(weekdays(first, last))


def _discovery_run(env: Env, runs_dir: Path) -> str:
    """An ok trial of the ordinary H1 over 2025-04 with real folder hashes: the correlation source."""
    env.write(HYPOTHESIS_REL, env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    receipt = env.begin_trial()
    days = weekdays(date(2025, 4, 2), date(2025, 4, 30))
    return finish_member(
        env, runs_dir, receipt, [T(day=i, entry=1, exit=2, net=10) for i in range(len(days))], days
    )


def _read_text(env: Env, run_id: str) -> str:
    rows = [member_toml(env.strategy_sha, a=a, window=(W_FIRST, W_LAST)) for a in (1, 2)]
    text = book_text(env.strategy_sha, members=rows, book_id=READ_ID)
    source = f'[book.correlation]\nruns = ["{run_id}"]\nmeasured = 0.0\n'
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


def _open_read(env: Env, runs_dir: Path, monkeypatch: pytest.MonkeyPatch, cap_units: int) -> Env:
    """Read 1 (form t, a book of two MNQ members over W, cap_units registered) registered and begun."""
    clock = Clock(monkeypatch)
    create_genesis(env.config)
    run_id = _discovery_run(env, runs_dir)
    env.write(READ_REL, _read_text(env, run_id))
    env.commit()
    facts = [env.facts(spec_contracts=1)] * 2
    register_confirmation(
        env.repo / READ_REL, env.config, facts, context(cap_units=cap_units, units=MNQ_UNITS)
    )
    env.checkpoint()
    clock.set(AFTER_W)
    append_confirm_begin(env.config, 1)
    env.checkpoint()
    monkeypatch.setattr(verdict_io, "current_pins", lambda _repo: (SHA_A, SHA_B))
    return env


@pytest.fixture
def read(env: Env, runs_dir: Path, monkeypatch: pytest.MonkeyPatch) -> Env:
    return _open_read(env, runs_dir, monkeypatch, CAP)


def _members(env: Env, runs_dir: Path, nets: list[int], per_day: int = 1) -> list[str]:
    out = []
    for a in (2, 1):  # ledger order differs from member order on purpose
        receipt = begin_member(env, a=a, rel=READ_REL, hyp_id=READ_ID)
        trades = [
            T(day=i, entry=1, exit=2, net=nets[i % len(nets)])
            for i in range(len(W_DAYS))
            for _ in range(per_day)
        ]
        out.append(finish_member(env, runs_dir, receipt, trades, W_DAYS))
    return out


def _verdict(env: Env, runs_dir: Path) -> dict:
    return verdict_io.compute_verdict(
        env.config, 1, runs_dir=runs_dir, close_open=False, trade_dates_of=trade_dates,
        calendar_of=fake_calendar,
    )  # fmt: skip


def _seam(env: Env, runs_dir: Path, record: dict | None = None):  # type: ignore[no-untyped-def]
    state = read_state(env.config)
    runs = read_runs(state, 1)
    return book_member_series(
        runs.members[0].runs,
        runs.record if record is None else record,
        runs_dir,
        WINDOW,
        begins=state.begun,
        trade_dates_of=trade_dates,
    )


def test_a_book_passes_as_one_member_through_compute_verdict(read: Env, runs_dir: Path) -> None:
    # Arrange: DENSE trades a member a day, so the realized inputs carry the stated power (clause 8 holds)
    _members(read, runs_dir, NETS, per_day=DENSE)
    # Act
    body = _verdict(read, runs_dir)
    # Assert
    member = body["members"][0]
    assert len(body["members"]) == 1 and member["outcome"] == "PASS" and body["passed_members"] == [0]
    assert member["reason"] == "pass"
    assert member["trade_dates_in_w"] == len(W_DAYS) and member["realized_trades"] == 2 * DENSE * len(W_DAYS)
    assert member["net_cents"] == 2 * DENSE * sum(NETS[i % len(NETS)] for i in range(len(W_DAYS)))
    line = append_confirm_verdict(read.config, body)  # the registry's replay accepts it
    assert line.record["n_after"] == line.record["n_before"]
    report = recheck_verdicts(
        read_state(read.config), runs_dir, read.repo, trade_dates_of=trade_dates, calendar_of=fake_calendar
    )
    assert report.checked == (1,)


def test_a_pass_statistic_without_power_at_the_realized_inputs_fails_book_underpowered(
    read: Env, runs_dir: Path
) -> None:
    # Arrange: one trade a member a day (88 each against 5000 a year stated): the statistic passes
    _members(read, runs_dir, NETS)
    # Act
    body = _verdict(read, runs_dir)
    # Assert
    member = body["members"][0]
    assert member["outcome"] == "FAIL" and member["reason"] == "book_underpowered"
    assert body["passed_members"] == []
    assert member["stat"]["p"] <= 1 / 60 and member["realized_trades"] == 2 * len(W_DAYS)  # R4-t said PASS
    assert set(member["stat"]) == {"p", "p_psr", "p_unit", "p_max", "floor", "degenerate"}
    append_confirm_verdict(read.config, body)  # the registry's replay accepts it
    report = recheck_verdicts(
        read_state(read.config), runs_dir, read.repo, trade_dates_of=trade_dates, calendar_of=fake_calendar
    )
    assert report.checked == (1,) and not report.mismatched  # verify reproduces the FAIL


def test_pfb_book_reports_the_verdict_and_its_clause8_figures(read: Env, runs_dir: Path) -> None:
    # Arrange
    _members(read, runs_dir, NETS)
    append_confirm_verdict(read.config, _verdict(read, runs_dir))
    series = _seam(read, runs_dir)
    record = read_runs(read_state(read.config), 1).record
    assert series.book_realized is not None
    expected = clause8_of(record, [Realized(trades=t, trade_sd_cents=sd) for t, sd in series.book_realized])
    # Act
    out = book_report(read.config, READ_ID, runs_dir, prop_mc=None, prop_seed=None)
    # Assert
    assert out["gate"]["confirmation"] == {"kind": "confirmation", "j": 1, "verdict": "FAIL"}
    assert out["clause8"] == expected.to_json() and out["clause8"]["underpowered"] is True
    assert out["cap"]["cap_units"] == CAP
    assert out["positive"] is False


def test_a_flat_book_fails_its_read(read: Env, runs_dir: Path) -> None:
    _members(read, runs_dir, [100, -100])
    body = _verdict(read, runs_dir)
    assert body["members"][0]["outcome"] == "FAIL" and body["passed_members"] == []
    assert body["members"][0]["net_cents"] == 0


def test_the_seam_without_begin_records_is_refused_by_name(read: Env, runs_dir: Path) -> None:
    _members(read, runs_dir, [1])
    runs = read_runs(read_state(read.config), 1)
    with pytest.raises(VerdictRefused) as info:
        book_member_series(
            runs.members[0].runs,
            runs.record,
            runs_dir,
            (date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST)),
        )
    assert info.value.code == BOOK_SERIES_UNAVAILABLE


def test_the_seam_series_is_the_capped_pool_on_every_trade_date_of_w(read: Env, runs_dir: Path) -> None:
    # Arrange: member trials whose folders hold rows on every other weekday only
    for a, net in ((1, 5), (2, 7)):
        receipt = begin_member(read, a=a, rel=READ_REL, hyp_id=READ_ID)
        days = W_DAYS[::2]
        folder = runs_dir / receipt.run_id
        shas = write_run(folder, days, [T(day=i, entry=1, exit=2, net=net) for i in range(len(days))])
        named = {f"runs/{receipt.run_id}/{n}": s for n, s in shas.items()}
        finish(receipt, "ok", {"sharpe_daily": 0.1}, list(named), config=read.config, artifact_sha256=named)
        read.checkpoint()
    state = read_state(read.config)
    runs = read_runs(state, 1)
    # Act
    series = book_member_series(
        runs.members[0].runs,
        runs.record,
        runs_dir,
        (date.fromisoformat(W_FIRST), date.fromisoformat(W_LAST)),
        begins=state.begun,
        trade_dates_of=trade_dates,
    )
    # Assert
    assert [d for d, _ in series.dates_nets] == W_DAYS
    assert [n for _, n in series.dates_nets] == [12 if i % 2 == 0 else 0 for i in range(len(W_DAYS))]
    assert series.realized_trades == 2 * len(W_DAYS[::2]) and series.net_cents == 12 * len(W_DAYS[::2])


# --------------------------------------------------------------------------- the registered cap ----
def test_a_registered_cap_survives_a_changed_plan_file(
    env: Env, runs_dir: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Arrange: cap 1 micro unit registered; both MNQ members trade at the same minutes, so member 2 is skipped
    read = _open_read(env, runs_dir, monkeypatch, cap_units=1)
    _members(read, runs_dir, NETS)
    before = _verdict(read, runs_dir)
    sha_before = before["members"][0]["series_sha256"]

    def plan_opened(*_a: object, **_k: object) -> None:
        raise AssertionError("the verdict opened the plan file")

    # Act: the plan file can no longer be opened (and a changed plan would give 10 units)
    monkeypatch.setattr(book_inputs, "plan_file", plan_opened)
    monkeypatch.setattr(book_inputs, "cap_of", plan_opened)
    after = _verdict(read, runs_dir)
    refs, record_of_read = _seam_args(read)
    other_plan = book_member_series(
        refs,
        record_of_read,
        runs_dir,
        WINDOW,
        begins=read_state(read.config).begun,
        trade_dates_of=trade_dates,
        firms_dir=small_cap_firms(tmp_path / "changed", minis=1),
    )
    # Assert
    assert after == before and after["members"][0]["series_sha256"] == sha_before
    assert series_sha256(other_plan.dates_nets) == sha_before
    assert before["members"][0]["realized_trades"] == len(W_DAYS)  # half the trades skipped at 1 unit
    record = copy.deepcopy(dict(read_runs(read_state(read.config), 1).record))
    record["confirmation"]["members"][0]["cap_units"] = CAP
    assert series_sha256(_seam(read, runs_dir, record).dates_nets) != sha_before  # the cap is what binds


def _seam_args(env: Env) -> tuple:
    runs = read_runs(read_state(env.config), 1)
    return runs.members[0].runs, runs.record


@pytest.mark.parametrize("value", ["<drop>", 0, True])
def test_a_book_record_without_a_registered_cap_has_no_series(
    read: Env, runs_dir: Path, value: object
) -> None:
    _members(read, runs_dir, NETS)
    record = copy.deepcopy(dict(read_runs(read_state(read.config), 1).record))
    member = record["confirmation"]["members"][0]
    if value == "<drop>":
        del member["cap_units"]
    else:
        member["cap_units"] = value
    with pytest.raises(VerdictRefused) as info:
        _seam(read, runs_dir, record)
    assert info.value.code == BOOK_SERIES_UNAVAILABLE


def test_pfb_book_uses_the_registered_cap_and_warns_on_another_plan(
    read: Env, runs_dir: Path, tmp_path: Path
) -> None:
    # Arrange
    _members(read, runs_dir, NETS)
    firms = small_cap_firms(tmp_path / "today", minis=1)  # today's plan: 10 units
    # Act
    out = book_report(read.config, READ_ID, runs_dir, prop_mc=None, prop_seed=None, firms_dir=firms)
    # Assert
    assert out["cap"]["cap_units"] == CAP
    assert any("10 units" in w and f"registered {CAP} units" in w for w in out["warnings"])
    plain = book_report(read.config, READ_ID, runs_dir, prop_mc=None, prop_seed=None)
    assert not any("registered" in w for w in plain["warnings"])
    assert out["capped"] == plain["capped"]  # the tested series is the registered cap's


# --------------------------------------------------------------- the registered units per contract ----
def test_the_verdict_uses_the_registered_units_and_never_opens_instruments_toml(
    env: Env, runs_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: cap 1 registered at 1 unit a contract (member 2 skipped at shared minutes)
    read = _open_read(env, runs_dir, monkeypatch, cap_units=1)
    _members(read, runs_dir, NETS)
    before = _verdict(read, runs_dir)

    def instruments_opened(*_a: object, **_k: object) -> None:
        raise AssertionError("the verdict opened config/instruments.toml")

    # Act: the instrument table can no longer be read
    monkeypatch.setattr(book_inputs, "contracts_per_mini_of", instruments_opened)
    after = _verdict(read, runs_dir)
    # Assert
    assert after == before
    assert before["members"][0]["realized_trades"] == len(W_DAYS)
    record = copy.deepcopy(dict(read_runs(read_state(read.config), 1).record))
    record["confirmation"]["members"][0]["units"] = [10, 10]  # a mini's size: no trade fits a 1-unit cap
    other = _seam(read, runs_dir, record)
    assert (
        other.realized_trades == 0
        and series_sha256(other.dates_nets) != before["members"][0]["series_sha256"]
    )


@pytest.mark.parametrize("value", ["<drop>", [1], [0, 1], [1, True], None])
def test_a_book_record_without_valid_registered_units_has_no_series(
    read: Env, runs_dir: Path, value: object
) -> None:
    _members(read, runs_dir, NETS)
    record = copy.deepcopy(dict(read_runs(read_state(read.config), 1).record))
    member = record["confirmation"]["members"][0]
    if value == "<drop>":
        del member["units"]
    else:
        member["units"] = value
    with pytest.raises(VerdictRefused) as info:
        _seam(read, runs_dir, record)
    assert info.value.code == BOOK_SERIES_UNAVAILABLE


def test_pfb_book_on_a_confirmation_book_uses_the_registered_units(
    read: Env, runs_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    _members(read, runs_dir, NETS)
    plain = book_report(read.config, READ_ID, runs_dir, prop_mc=None, prop_seed=None)

    def instruments_opened(*_a: object, **_k: object) -> None:
        raise AssertionError("pfb book sized a confirmation book from config/instruments.toml")

    # Act
    monkeypatch.setattr(book_inputs, "contracts_per_mini_of", instruments_opened)
    out = book_report(read.config, READ_ID, runs_dir, prop_mc=None, prop_seed=None)
    # Assert
    assert out["capped"] == plain["capped"] and out["clause8"] == plain["clause8"]
