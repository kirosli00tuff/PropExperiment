"""confirm_begin, member trials and confirm_verdict on a tmp ledger; each replay refusal by its named class;
N moves only through the member trials' begins; the registry's views."""

from __future__ import annotations

import copy
from datetime import date

import pytest
from confirm_env import (  # pyright: ignore[reportMissingImports]
    AFTER_W,
    INSIDE_W,
    READ_ID,
    W_FIRST,
    W_LAST,
    Clock,
    begin_member,
    finish_ok,
    member_entry,
    read_text,
    register_read,
)
from registry_env import SHA_A, SHA_B, Env  # pyright: ignore[reportMissingImports]

from pfb.registry.api import create_genesis, read_state
from pfb.registry.chain import read_ledger
from pfb.registry.confirmreg import append_confirm_begin, append_confirm_verdict, read_runs
from pfb.registry.confirmview import confirmation_view, load_confirmation_view
from pfb.registry.errors import (
    AlreadyBegun,
    BadRequest,
    BeginTooEarly,
    ChainBroken,
    ConfirmationClosed,
    ConfirmationNotBegun,
    ConfirmationRerun,
    ReadNotRegistered,
    VerdictExists,
    VerdictInvalid,
)
from pfb.registry.records import replay


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


@pytest.fixture
def read_env(env: Env, clock: Clock) -> Env:
    """Genesis plus read 1 (form t, k = 2: a in 1, 2) registered and checkpointed; the clock after W."""
    create_genesis(env.config)
    register_read(env, read_text(env, grid="a = [1, 2]", budget=2))
    clock.set(AFTER_W)
    return env


def _verdict_body(env: Env, members: list[dict], passed: list[int], close_open: bool = False) -> dict:
    state = read_state(env.config)
    return {
        "j": 1, "hypothesis_id": READ_ID, "read_sha256": state.confirm_line_sha256["read:1"],
        "begin_sha256": state.confirm_line_sha256["begin:1"], "verdict_script_sha256": SHA_A,
        "confirm_code_sha256": SHA_B, "form": "t", "members": members, "passed_members": passed,
        "close_open": close_open,
    }  # fmt: skip


def _both_members_ok(env: Env) -> list[dict]:
    out = []
    for i, a in enumerate((1, 2)):
        receipt = begin_member(env, a=a)
        result = finish_ok(env, receipt)
        out.append(member_entry(i, [receipt.run_id], [result.sha256]))
    return out


def test_begin_of_an_unregistered_read_is_refused(read_env: Env) -> None:
    with pytest.raises(ReadNotRegistered):
        append_confirm_begin(read_env.config, 2)


def test_begin_before_w_last_is_refused_and_writes_nothing(read_env: Env, clock: Clock) -> None:
    before = read_env.config.registry_path.read_bytes()
    clock.set(INSIDE_W)
    with pytest.raises(BeginTooEarly):
        append_confirm_begin(read_env.config, 1)
    assert read_env.config.registry_path.read_bytes() == before


def test_begin_is_written_once_and_adds_nothing_to_n(read_env: Env) -> None:
    n = read_state(read_env.config).n
    line = append_confirm_begin(read_env.config, 1)
    assert line.record["n_after"] == line.record["n_before"] == n
    assert line.record["roots"] == ["MNQ"] and line.record["window"] == [W_FIRST, W_LAST]
    with pytest.raises(AlreadyBegun):
        append_confirm_begin(read_env.config, 1)


def test_a_member_trial_before_the_begin_is_refused(read_env: Env) -> None:
    with pytest.raises(ConfirmationNotBegun):
        begin_member(read_env)


def test_n_moves_only_through_member_trial_begins(read_env: Env) -> None:
    n0 = read_state(read_env.config).n
    append_confirm_begin(read_env.config, 1)
    assert read_state(read_env.config).n == n0
    receipt = begin_member(read_env, a=1)
    assert receipt.n_after == n0 + 1
    power = receipt.record["power"]
    r5 = read_state(read_env.config).confirm_reads[1]["confirmation"]["r5"]
    assert power == {"n_used": n0 + 2, "min_edge_cents": r5["min_edge_cents"], "target_edge_cents": 1000}
    finish_ok(read_env, receipt)
    assert read_state(read_env.config).n == n0 + 1


def test_a_second_trial_of_one_member_is_refused_as_a_rerun(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    finish_ok(read_env, begin_member(read_env, a=1))
    with pytest.raises(ConfirmationRerun):
        begin_member(read_env, a=1)
    with pytest.raises(ConfirmationRerun):  # under another config_id too (other calendars, so other id)
        begin_member(read_env, a=1, calendars_sha256="e" * 64)


def test_close_open_closes_a_never_begun_member_and_only_with_close_open(read_env: Env) -> None:
    # replay accepts FAIL never_begun for a member with no trial begin, under close_open
    append_confirm_begin(read_env.config, 1)
    receipt = begin_member(read_env, a=1)  # member 0 left open (killed before its result)
    open_entry = member_entry(0, [receipt.run_id], [None], status="run_open", reason="run_open")
    never = member_entry(1, [], [], status="never_begun", reason="never_begun")
    before = read_env.config.registry_path.read_bytes()
    with pytest.raises(VerdictInvalid):
        append_confirm_verdict(read_env.config, _verdict_body(read_env, [open_entry, never], []))
    with pytest.raises(VerdictInvalid):  # a never-begun member cannot PASS
        append_confirm_verdict(
            read_env.config,
            _verdict_body(read_env, [open_entry, {**never, "outcome": "PASS"}], [1], close_open=True),
        )
    with pytest.raises(VerdictInvalid):  # nor claim a status other than never_begun
        append_confirm_verdict(
            read_env.config,
            _verdict_body(read_env, [open_entry, {**never, "status": "run_open"}], [], close_open=True),
        )
    assert read_env.config.registry_path.read_bytes() == before
    line = append_confirm_verdict(read_env.config, _verdict_body(read_env, [open_entry, never], [], True))
    assert line.record["members"][1]["status"] == "never_begun"
    assert load_confirmation_view(read_env.config).reads[1].closed


def test_a_verdict_closes_the_read_and_is_written_once(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    members = _both_members_ok(read_env)
    line = append_confirm_verdict(read_env.config, _verdict_body(read_env, members, []))
    assert line.record["n_after"] == line.record["n_before"]
    with pytest.raises(VerdictExists):
        append_confirm_verdict(read_env.config, _verdict_body(read_env, members, []))
    state = read_state(read_env.config)
    assert state.confirm_verdicts[1]["passed_members"] == []
    assert confirmation_view(state).reads[1].closed is True


def test_a_member_trial_after_the_verdict_is_refused(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    receipt = begin_member(read_env, a=1)
    result = finish_ok(read_env, receipt)
    entry = member_entry(0, [receipt.run_id], [result.sha256])
    missing = member_entry(1, [], [])
    with pytest.raises(VerdictInvalid):  # a never-run member: no verdict
        append_confirm_verdict(read_env.config, _verdict_body(read_env, [entry, missing], []))
    # a verdict over k = 1 cannot be forged either; close the read with both members and try a third trial
    other = begin_member(read_env, a=2)
    other_result = finish_ok(read_env, other)
    entries = [entry, member_entry(1, [other.run_id], [other_result.sha256])]
    append_confirm_verdict(read_env.config, _verdict_body(read_env, entries, []))
    with pytest.raises(ConfirmationClosed):
        begin_member(read_env, a=2, calendars_sha256="e" * 64)


def test_a_verdict_before_the_begin_is_refused(read_env: Env) -> None:
    state = read_state(read_env.config)
    raw = {
        "j": 1, "hypothesis_id": READ_ID, "read_sha256": state.confirm_line_sha256["read:1"],
        "begin_sha256": SHA_A, "verdict_script_sha256": SHA_A, "confirm_code_sha256": SHA_B, "form": "t",
        "members": [], "passed_members": [], "close_open": False,
    }  # fmt: skip
    with pytest.raises(ConfirmationNotBegun):
        append_confirm_verdict(read_env.config, raw)


@pytest.mark.parametrize(
    "change",
    [
        lambda body: body.update(form="e"),
        lambda body: body.update(verdict_script_sha256=SHA_B),
        lambda body: body["members"][0].update(run_ids=["trial-x"]),
        lambda body: body["members"][0].update(result_sha256s=[SHA_A]),
        lambda body: body["members"][0].update(status="run_open"),
        lambda body: body.update(passed_members=[0]),
        lambda body: body["members"][0].update(artifact_sha256={"trial-x": {"daily.parquet": SHA_A}}),
        lambda body: body["members"][0].update(stat={"max_k": 1}),
    ],
    ids=["form", "script-pin", "run-ids", "result-shas", "status", "passed", "artifacts", "stat"],
)
def test_a_verdict_that_differs_from_the_ledger_is_refused(read_env: Env, change) -> None:
    append_confirm_begin(read_env.config, 1)
    body = _verdict_body(read_env, _both_members_ok(read_env), [])
    change(body)
    with pytest.raises(VerdictInvalid):
        append_confirm_verdict(read_env.config, body)


def test_a_verdict_names_its_runs_artifact_hashes_by_file_in_folder(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    members = _both_members_ok(read_env)
    run_id = members[0]["run_ids"][0]
    members[0]["artifact_sha256"] = {run_id: {"daily.parquet": SHA_A, "trades.parquet": SHA_A}}
    append_confirm_verdict(read_env.config, _verdict_body(read_env, members, []))


def test_a_verdict_artifact_hash_unlike_the_result_is_refused(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    members = _both_members_ok(read_env)
    run_id = members[0]["run_ids"][0]
    members[0]["artifact_sha256"] = {run_id: {"daily.parquet": SHA_B}}
    with pytest.raises(VerdictInvalid):
        append_confirm_verdict(read_env.config, _verdict_body(read_env, members, []))


def test_a_pass_verdict_lists_its_passing_members(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    members = _both_members_ok(read_env)
    members[1]["outcome"] = "PASS"
    line = append_confirm_verdict(read_env.config, _verdict_body(read_env, members, [1]))
    assert line.record["passed_members"] == [1]


def test_an_open_member_closes_only_with_close_open(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    first = begin_member(read_env, a=1)
    members = [member_entry(0, [first.run_id], [finish_ok(read_env, first).sha256])]
    open_receipt = begin_member(read_env, a=2)
    members.append(member_entry(1, [open_receipt.run_id], [None], status="run_open", reason="run_open"))
    with pytest.raises(VerdictInvalid):
        append_confirm_verdict(read_env.config, _verdict_body(read_env, members, []))
    append_confirm_verdict(read_env.config, _verdict_body(read_env, members, [], close_open=True))


def test_a_verdict_body_with_other_keys_is_refused(read_env: Env) -> None:
    with pytest.raises(BadRequest):
        append_confirm_verdict(read_env.config, {"j": 1})


def _records(env: Env) -> list[dict]:
    return [copy.deepcopy(dict(line.record)) for line in read_ledger(env.config.registry_path)]


@pytest.mark.parametrize(
    "path",
    [
        ("j",),
        ("level",),
        ("expected_trades",),
        ("r5", "min_edge_cents"),
        ("members",),
        ("in_sample_replication",),
    ],
)
def test_replay_refuses_a_confirm_read_whose_figures_were_changed(read_env: Env, path: tuple) -> None:
    records = _records(read_env)
    index = next(i for i, r in enumerate(records) if r["kind"] == "confirm_read")
    target = records[index]["confirmation"]
    for key in path[:-1]:
        target = target[key]
    value = target[path[-1]]
    target[path[-1]] = (value + 1) if isinstance(value, int) and not isinstance(value, bool) else (
        not value if isinstance(value, bool) else [] if isinstance(value, list) else "1/3")  # fmt: skip
    with pytest.raises(ChainBroken):
        replay(records)


def test_replay_refuses_a_begin_that_names_another_window(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    records = _records(read_env)
    records[-1]["window"] = [W_FIRST, "2025-12-30"]
    with pytest.raises(ChainBroken):
        replay(records)


def test_the_views_name_the_read_its_roots_and_open_runs(read_env: Env) -> None:
    append_confirm_begin(read_env.config, 1)
    receipt = begin_member(read_env, a=1)
    view = load_confirmation_view(read_env.config).reads[1]
    assert (view.j, view.hypothesis_id, view.form) == (1, READ_ID, "t")
    assert (view.first, view.last, view.roots) == (date(2025, 9, 1), date(2025, 12, 31), frozenset({"MNQ"}))
    assert view.begun and not view.closed
    assert view.open_runs == {receipt.run_id: (receipt.record_sha256, "MNQ", view.first, view.last)}
    runs = read_runs(read_state(read_env.config), 1)
    assert [len(m.runs) for m in runs.members] == [1, 0]
    ref = runs.members[0].runs[0]
    assert (ref.run_id, ref.status, ref.result_sha256, ref.begin_sha256) == (
        receipt.run_id, "begun", None, receipt.record_sha256)  # fmt: skip
    result = finish_ok(read_env, receipt)
    ref = read_runs(read_state(read_env.config), 1).members[0].runs[0]
    assert ref.status == "ok" and ref.result_sha256 == result.sha256 and ref.artifact_sha256
    assert load_confirmation_view(read_env.config).reads[1].open_runs == {}


def test_read_runs_of_an_unknown_read_is_refused(read_env: Env) -> None:
    with pytest.raises(BadRequest):
        read_runs(read_state(read_env.config), 9)


# ------------------------------------------------------------------------------- a book read (k = 1) ----
BOOK_READ_REL, BOOK_READ_ID = "hypotheses/cb.toml", "CB"


def _discovery_trial(env: Env) -> str:
    """An ok trial of the ordinary H1 (its April 2025 window) with artifact hashes: a correlation source."""
    from registry_env import HYPOTHESIS_REL  # pyright: ignore[reportMissingImports]

    from pfb.registry.api import register_hypothesis

    env.write(HYPOTHESIS_REL, env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    receipt = env.begin_trial()
    finish_ok(env, receipt)
    return receipt.run_id


def _book_read_text(env: Env, run_id: str, measured: str = "0.0") -> str:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trials"))
    from book_support import book_text, member_toml  # pyright: ignore[reportMissingImports]
    from confirm_env import confirmation_toml  # pyright: ignore[reportMissingImports]

    rows = [member_toml(env.strategy_sha, a=a, window=(W_FIRST, W_LAST)) for a in (1, 2)]
    text = book_text(env.strategy_sha, members=rows, book_id=BOOK_READ_ID)
    source = f'[book.correlation]\nruns = ["{run_id}"]\nmeasured = {measured}\n'
    return text.replace("[[book.member]]", source + "[[book.member]]", 1) + confirmation_toml("t")


@pytest.fixture
def book_env(env: Env, clock: Clock) -> Env:
    create_genesis(env.config)
    run_id = _discovery_trial(env)
    env.write(BOOK_READ_REL, _book_read_text(env, run_id))
    env.commit()
    return env


def _register_book_read(env: Env) -> dict:
    from confirm_env import context  # pyright: ignore[reportMissingImports]

    from pfb.registry.confirmreg import register_confirmation

    line = register_confirmation(env.repo / BOOK_READ_REL, env.config, [env.facts(spec_contracts=1)] * 2,
                                 context(cap_units=50, units=(1, 1)))  # fmt: skip
    env.checkpoint()
    return dict(line.record)


def test_a_book_read_is_one_member_of_every_book_root_with_its_correlation_source(book_env: Env) -> None:
    record = _register_book_read(book_env)
    conf = record["confirmation"]
    assert conf["k"] == 1 and conf["members"] == [
        {"kind": "book", "roots": ["MNQ"], "members": 2, "cap_units": 50, "units": [1, 1]}
    ]
    assert record["budget"] == 2 and set(record["book"]["correlation"]) == {"runs", "measured"}


def test_a_book_read_needs_a_valid_correlation_source(book_env: Env, clock: Clock) -> None:
    from pfb.registry.errors import CorrelationSourceInvalid

    trial = next(r for r, b in read_state(book_env.config).begun.items() if b["kind"] == "trial")
    book_env.write(BOOK_READ_REL, _book_read_text(book_env, trial, measured="0.5"))  # above the stated 0.0
    book_env.commit()
    with pytest.raises(CorrelationSourceInvalid):
        _register_book_read(book_env)
    book_env.write(BOOK_READ_REL, _book_read_text(book_env, "trial-unknown"))
    book_env.commit()
    with pytest.raises(CorrelationSourceInvalid):
        _register_book_read(book_env)
    text = _book_read_text(book_env, trial)
    start = text.index("[book.correlation]")
    book_env.write(BOOK_READ_REL, text[:start] + text[text.index("[[book.member]]") :])
    book_env.commit()
    with pytest.raises(CorrelationSourceInvalid):  # required with [confirmation]
        _register_book_read(book_env)


def test_a_book_read_runs_its_members_once_each_and_closes_with_one_member_entry(
    book_env: Env, clock: Clock
) -> None:
    _register_book_read(book_env)
    clock.set(AFTER_W)
    append_confirm_begin(book_env.config, 1)
    receipts = [begin_member(book_env, a=a, rel=BOOK_READ_REL, hyp_id=BOOK_READ_ID) for a in (1, 2)]
    with pytest.raises(ConfirmationRerun):
        begin_member(book_env, a=1, rel=BOOK_READ_REL, hyp_id=BOOK_READ_ID)
    results = [finish_ok(book_env, r).sha256 for r in receipts]
    runs = read_runs(read_state(book_env.config), 1)
    assert [m.kind for m in runs.members] == ["book"] and len(runs.members[0].runs) == 2
    state = read_state(book_env.config)
    body = {
        "j": 1, "hypothesis_id": BOOK_READ_ID, "read_sha256": state.confirm_line_sha256["read:1"],
        "begin_sha256": state.confirm_line_sha256["begin:1"], "verdict_script_sha256": SHA_A,
        "confirm_code_sha256": SHA_B, "form": "t", "close_open": False, "passed_members": [],
        "members": [member_entry(0, [r.run_id for r in receipts], results)],
    }  # fmt: skip
    append_confirm_verdict(book_env.config, body)
    assert read_state(book_env.config).confirm_verdicts[1]["members"][0]["run_ids"] == [
        r.run_id for r in receipts
    ]


def test_an_in_sample_replication_read_can_never_pass(read_env: Env, clock: Clock) -> None:
    from confirm_env import register_read as register  # pyright: ignore[reportMissingImports]

    clock.set("2025-08-15T12:00:00.000000Z")
    text = read_text(read_env, first="2026-02-02", last="2026-03-31",
                     studies='[{ source = "docs/s.md", sample_last = 2026-02-10 }]',
                     studies_none_reason='""').replace('"C1"', '"C2"')  # fmt: skip
    record = register(read_env, text, rel="hypotheses/c2.toml").record
    assert record["confirmation"]["in_sample_replication"] is True
    clock.set("2026-04-06T15:00:00.000000Z")
    append_confirm_begin(read_env.config, 2)
    receipt = begin_member(
        read_env, rel="hypotheses/c2.toml", hyp_id="C2", first="2026-02-02", last="2026-03-31"
    )
    result = finish_ok(read_env, receipt)
    state = read_state(read_env.config)
    body = {
        "j": 2, "hypothesis_id": "C2", "read_sha256": state.confirm_line_sha256["read:2"],
        "begin_sha256": state.confirm_line_sha256["begin:2"], "verdict_script_sha256": SHA_A,
        "confirm_code_sha256": SHA_B, "form": "t", "close_open": False, "passed_members": [0],
        "members": [member_entry(0, [receipt.run_id], [result.sha256], outcome="PASS")],
    }  # fmt: skip
    with pytest.raises(VerdictInvalid):
        append_confirm_verdict(read_env.config, body)
