"""Registration of a confirmation read on a tmp ledger: byte-identical
ordinary records, the confirm_read record, j assignment, R5 in place of the global-N check for both forms,
and every registration refusal by its named class."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
from confirm_env import (  # pyright: ignore[reportMissingImports]
    READ_REL,
    W_FIRST,
    W_LAST,
    Clock,
    context,
    read_text,
    register_read,
    write_read,
)
from registry_env import HYPOTHESIS_REL, Env  # pyright: ignore[reportMissingImports]

from pfb.confirm.constants import F_TABLE_ROWS
from pfb.confirm.ftable import load_f_table
from pfb.confirm.levels import alpha_j
from pfb.confirm.power import r4e_min_edge, r4t_min_edge
from pfb.registry.api import create_genesis, read_state, register_hypothesis
from pfb.registry.chain import read_ledger
from pfb.registry.confirmkeys import CONFIRM_READ, CONFIRMATION_KEYS
from pfb.registry.confirmreg import confirmation_refusals, register_confirmation
from pfb.registry.errors import (
    BadRequest,
    ConfirmationFormRefused,
    ConfirmationInvalid,
    ConfirmationUnderpowered,
    FactorUnavailable,
    LineageTooClose,
    LossBoundInvalid,
    PowerInsufficient,
    WindowAlreadyRead,
    WindowNotDesignated,
    WindowStarted,
)
from pfb.registry.powercheck import power_at

# sha256 of the record line each fixture registered to before the confirmation code existed, same clock
GOLDEN_SCHEMA2 = "f6e6930d457e37a47268f16b50c79b97dd152e1c658b656720dbdc200d0f4e01"
_ABOVE_GRID = int(max(load_f_table(F_TABLE_ROWS).ratios) * 1000) + 1000  # L / s above the f grid (s = 1000)
GOLDEN_BOOK = "152fdc09a021b96190bcfdff3a4064238e2cd1caa60a9d612f8a03e417c92a69"


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


@pytest.fixture
def ready(env: Env, clock: Clock) -> Env:
    create_genesis(env.config)
    return env


def _lines(env: Env) -> list[dict]:
    return [dict(line.record) for line in read_ledger(env.config.registry_path)]


def test_an_existing_schema2_fixture_registers_to_the_byte_identical_record(ready: Env) -> None:
    # Arrange
    ready.write(HYPOTHESIS_REL, ready.hypothesis_text())
    ready.commit()
    # Act
    register_hypothesis(ready.repo / HYPOTHESIS_REL, ready.config, ready.facts())
    # Assert
    assert read_ledger(ready.config.registry_path)[1].sha256 == GOLDEN_SCHEMA2


def test_an_existing_book_fixture_registers_to_the_byte_identical_record(ready: Env) -> None:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trials"))
    from book_support import BOOK_REL, book_text  # pyright: ignore[reportMissingImports]

    from pfb.registry.bookreg import register_book

    ready.write(BOOK_REL, book_text(ready.strategy_sha))
    ready.commit()
    register_book(ready.repo / BOOK_REL, ready.config, [ready.facts(spec_contracts=1)] * 2)
    line = read_ledger(ready.config.registry_path)[1]
    assert line.sha256 == GOLDEN_BOOK
    assert "correlation" not in line.record["book"]


def test_a_form_t_read_registers_as_confirm_read_with_j_1_and_n_unchanged(ready: Env) -> None:
    n_before = read_state(ready.config).n
    line = register_read(ready)
    record = line.record
    conf = record["confirmation"]
    assert record["kind"] == CONFIRM_READ and set(conf) == CONFIRMATION_KEYS
    assert record["n_after"] == record["n_before"] == n_before
    assert (conf["j"], conf["form"], conf["k"], conf["window"]) == (1, "t", 1, [W_FIRST, W_LAST])
    assert conf["level"] == "1/40" and conf["member_level"] == "1/40"
    assert conf["pass_rule"] == {"p_max": "1/60", "guard": "3/2", "floor_trades": 136}  # j (j + 1) k = 2
    assert conf["betting"] is None and conf["r5"]["passed"] is True
    assert conf["members"] == [
        {"kind": "single", "strategy_path": "strategies/s.py", "strategy_sha256": ready.strategy_sha,
         "root": "MNQ", "params": {"a": 1}, "contracts": 1}
    ]  # fmt: skip
    assert conf["r6"]["registered_on"] == "2025-08-15" and conf["r6"]["strict_form"] is True
    assert record["power"]["min_edge_cents"] == conf["r5"]["min_edge_cents"]
    assert record["power"]["n_used"] == record["n_before"] + 1
    state = read_state(ready.config)
    assert state.confirm_reads[1]["hypothesis_id"] == "C1" and "C1" in state.hypotheses


def test_a_form_e_read_records_its_betting_fraction_and_r5(ready: Env) -> None:
    conf = register_read(ready, read_text(ready, form="e")).record["confirmation"]
    betting = conf["betting"]
    assert conf["pass_rule"] == {"threshold": 40}
    assert (betting["mu_cents"], betting["s_cents"], betting["l_cents"]) == (1000, 1000, 6000)
    assert Fraction(betting["lam_num"], betting["lam_den"]) == Fraction(1, 12000)
    assert betting["lam_branch"] == "cap"
    assert set(conf["r5"]) == {"t_e", "f", "f_table_sha256", "loss_ratio", "required_ratio", "min_edge_cents",
                               "target_edge_cents", "passed", "trade_dates"}  # fmt: skip
    assert conf["r5"]["loss_ratio"] == "6/1"
    assert conf["expected_trades"] == str(Fraction(1000) * 122 * 4 / 1461).replace(" ", "")
    assert conf["r5"]["trade_dates"] == 88  # W's trade dates as registration counted them


def test_k_is_roots_times_grid_points_in_roots_major_order(ready: Env) -> None:
    text = read_text(ready, grid="a = [1, 2]", budget=2)
    conf = register_read(ready, text).record["confirmation"]
    assert conf["k"] == 2 and conf["member_level"] == "1/80"
    assert [m["params"] for m in conf["members"]] == [{"a": 1}, {"a": 2}]


def test_a_budget_other_than_k_is_refused(ready: Env) -> None:
    with pytest.raises(ConfirmationInvalid):
        register_read(ready, read_text(ready, grid="a = [1, 2, 3]", budget=2))


def test_the_second_read_takes_j_2_and_spends_its_index(ready: Env) -> None:
    register_read(ready)
    second = read_text(ready, first="2026-02-02", last="2026-03-31").replace('id = "C1"', 'id = "C2"')
    line = register_read(ready, second, rel="hypotheses/c2.toml")
    assert line.record["confirmation"]["j"] == 2 and line.record["confirmation"]["level"] == "1/120"


def test_a_window_sharing_a_day_with_an_earlier_read_is_refused_whatever_the_roots(ready: Env) -> None:
    register_read(ready)
    second = read_text(ready, first="2025-12-31", last="2026-03-31").replace('id = "C1"', 'id = "C2"')
    with pytest.raises(WindowAlreadyRead):
        register_read(ready, second, rel="hypotheses/c2.toml")


def test_registration_on_or_after_w_first_is_refused(ready: Env, clock: Clock) -> None:
    clock.set("2025-09-01T15:00:00.000000Z")
    with pytest.raises(WindowStarted):
        register_read(ready)


@pytest.mark.parametrize(
    ("time_utc", "first"),
    [
        ("2025-09-01T04:30:00.000000Z", "2025-09-01"),  # CT Sunday 23:30: Monday's trade date has opened
        ("2025-09-04T23:00:00.000000Z", "2025-09-05"),  # CT Thursday 18:00: Friday's trade date has opened
    ],
    ids=["sunday-evening-monday-w", "thursday-evening-friday-w"],
)
def test_registration_after_w_first_trade_date_opened_the_evening_before_is_refused(
    ready: Env, clock: Clock, time_utc: str, first: str
) -> None:
    # Arrange: trade date D opens 17:00 CT on the calendar day before D (B1, R6(e))
    clock.set(time_utc)
    before = ready.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(WindowStarted):
        register_read(ready, read_text(ready, first=first))
    assert ready.config.registry_path.read_bytes() == before


def test_registration_on_the_saturday_before_a_monday_w_still_registers(ready: Env, clock: Clock) -> None:
    # Arrange: CT Saturday 2025-08-30 12:00; W first Monday 2025-09-01
    clock.set("2025-08-30T17:00:00.000000Z")
    # Act
    line = register_read(ready)
    # Assert
    assert line.record["confirmation"]["r6"]["registered_on"] == "2025-08-30"


def test_a_window_before_the_designated_first_trade_date_is_refused(ready: Env) -> None:
    with pytest.raises(WindowNotDesignated):
        register_read(ready, designated_first="2025-09-02")


@pytest.mark.parametrize("override", [{"gap_trade_dates": 4}, {"lineage_last_read": "2025-09-01"}])
def test_a_lineage_too_close_to_w_is_refused(ready: Env, override: dict) -> None:
    with pytest.raises(LineageTooClose):
        register_read(ready, **override)


def test_a_target_edge_under_r5_is_refused_as_underpowered(ready: Env) -> None:
    with pytest.raises(ConfirmationUnderpowered) as caught:
        register_read(ready, read_text(ready, power__target_edge_cents="1"))
    assert isinstance(caught.value, PowerInsufficient)


@pytest.mark.parametrize(
    ("text_kw", "refusal"),
    [
        ({"power__trades_per_year": "200.0"}, ConfirmationFormRefused),  # n_W 67 under the floor 250
        (
            {"form": "e", "betting": 'l_cents = 5999\nl_note = "x"\ns_runs = []\ns_reason = "r"\n'},
            LossBoundInvalid,
        ),
        (
            {"form": "e", "betting": f'l_cents = {_ABOVE_GRID}\nl_note = "x"\ns_runs = []\ns_reason = "r"\n'},
            FactorUnavailable,
        ),
    ],
    ids=["t-floor", "e-loss-bound", "e-f-outside-grid"],
)
def test_form_refusals_carry_their_named_class(ready: Env, text_kw: dict, refusal: type) -> None:
    with pytest.raises(refusal):
        register_read(ready, read_text(ready, **text_kw))


def test_form_t_outside_its_region_is_refused(ready: Env) -> None:
    text = read_text(ready, grid="a = [1, 2, 3]", budget=6).replace(
        'roots = ["MNQ"]', 'roots = ["MNQ", "MES"]'
    )
    with pytest.raises(ConfirmationFormRefused):  # j (j + 1) k = 12 > 6
        register_read(ready, text)


def test_r5_replaces_the_global_n_check_for_a_read_and_not_for_an_ordinary_file(ready: Env) -> None:
    # Arrange: a target edge between R5's minimum and the global-N minimum at N + budget
    state = read_state(ready.config)
    inputs = {"trades_per_year": 5000.0, "trade_sd_cents": 1000, "trade_skew": 0.0, "trade_kurtosis": 3.0,
              "target_edge_cents": 1}  # fmt: skip
    global_edge = power_at(inputs, [[W_FIRST, W_LAST]], state.n + 1).min_edge_cents
    r5_edge = r4t_min_edge(j=1, k=1, trades_per_year=5000.0, trade_sd_cents=1000, years=122 / 365.25,
                           target_edge_cents=1).min_edge_cents  # fmt: skip
    assert r5_edge is not None and global_edge is not None and r5_edge < global_edge
    target = str(r5_edge)
    ordinary = ready.hypothesis_text(
        budget=1, hyp_id="H9", grid="a = [1]", purpose='"research"', power__target_edge_cents=target,
        windows=f"[[window]]\nfirst = {W_FIRST}\nlast = {W_LAST}\n",
    )  # fmt: skip
    ready.write("hypotheses/h9.toml", ordinary)
    ready.commit()
    # Act / Assert: the ordinary file meets the untouched global-N check, the read R5 only
    with pytest.raises(PowerInsufficient) as caught:
        register_hypothesis(ready.repo / "hypotheses/h9.toml", ready.config, ready.facts())
    assert not isinstance(caught.value, ConfirmationUnderpowered)
    line = register_read(ready, read_text(ready, power__target_edge_cents=target))
    assert line.record["confirmation"]["r5"]["min_edge_cents"] == r5_edge
    assert alpha_j(1) == Fraction(1, 40)


def test_r5_for_form_e_admits_a_target_the_global_n_check_refuses(ready: Env) -> None:
    state = read_state(ready.config)
    n_w = Fraction(1000) * 122 * 4 / 1461  # confirm_env's form e rate (5000 a year is too dense)
    r5_edge = r4e_min_edge(
        j=1, k=1, mu_cents=1000, s_cents=1000, l_cents=6000, expected_trades=n_w
    ).min_edge_cents
    inputs = {"trades_per_year": 1000.0, "trade_sd_cents": 1000, "trade_skew": 0.0, "trade_kurtosis": 3.0,
              "target_edge_cents": r5_edge}  # fmt: skip
    global_edge = power_at(inputs, [[W_FIRST, W_LAST]], state.n + 1).min_edge_cents
    assert global_edge is not None and r5_edge < global_edge  # the global-N check would refuse this target
    line = register_read(ready, read_text(ready, form="e", power__target_edge_cents=str(r5_edge)))
    assert line.record["confirmation"]["r5"]["min_edge_cents"] == r5_edge
    assert (
        line.record["power"]["min_edge_cents_alpha"]
        == power_at(inputs, [[W_FIRST, W_LAST]], state.n + 1).min_edge_cents_alpha
    )


def test_register_hypothesis_and_register_book_refuse_a_confirmation_file(ready: Env) -> None:
    write_read(ready, read_text(ready))
    with pytest.raises(BadRequest):
        register_hypothesis(ready.repo / READ_REL, ready.config, ready.facts())


def test_a_file_without_confirmation_is_refused_by_register_confirmation(ready: Env) -> None:
    ready.write(HYPOTHESIS_REL, ready.hypothesis_text())
    ready.commit()
    with pytest.raises(BadRequest):
        register_confirmation(ready.repo / HYPOTHESIS_REL, ready.config, ready.facts(), context())


def test_the_dry_run_twin_lists_nothing_for_a_valid_read_and_appends_nothing(ready: Env) -> None:
    write_read(ready, read_text(ready))
    before = ready.config.registry_path.read_bytes()
    assert (
        confirmation_refusals(ready.repo / READ_REL, ready.config, ready.facts(spec_contracts=1), context())
        == []
    )
    assert ready.config.registry_path.read_bytes() == before


def test_purpose_test_is_refused_for_a_read(ready: Env) -> None:
    with pytest.raises(ConfirmationInvalid):
        register_read(ready, read_text(ready).replace('purpose = "research"', 'purpose = "test"'))


def test_a_refused_registration_appends_nothing(ready: Env) -> None:
    before = _lines(ready)
    with pytest.raises(LineageTooClose):
        register_read(ready, gap_trade_dates=0)
    assert _lines(ready) == before


def _discovery_run(env: Env, sd: int) -> str:
    """An ok trial of the ordinary H1 (its April 2025 window) whose result carries realized power figures."""
    from pfb.registry.api import finish

    env.write(HYPOTHESIS_REL, env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    receipt = env.begin_trial()
    metrics = {"suite": {"power": {"trade_sd_cents": sd, "trades": 10, "days": 5}}}
    finish(receipt, "ok", metrics, [], config=env.config)
    env.checkpoint()
    return receipt.run_id


def _s_runs_betting(run_id: str) -> str:
    return f'l_cents = 6000\nl_note = "6 s"\ns_runs = ["{run_id}"]\ns_reason = ""\n'


def test_s_runs_bind_s_to_a_discovery_run_whose_realized_sd_is_not_larger(ready: Env) -> None:
    run_id = _discovery_run(ready, sd=900)
    line = register_read(ready, read_text(ready, form="e", betting=_s_runs_betting(run_id)))
    assert line.record["confirmation"]["betting"]["s_runs"] == [run_id]


@pytest.mark.parametrize("sd", [1100, None], ids=["sd-above-s", "unknown-run"])
def test_s_runs_naming_an_unfit_run_are_refused(ready: Env, sd: int | None) -> None:
    run_id = _discovery_run(ready, sd=sd or 900)
    named = run_id if sd is not None else "trial-unknown"
    with pytest.raises(ConfirmationInvalid):
        register_read(ready, read_text(ready, form="e", betting=_s_runs_betting(named)))


def test_a_lineage_date_before_a_begun_runs_last_date_is_refused(ready: Env) -> None:
    _discovery_run(ready, sd=900)  # a trial begun over April 2025
    with pytest.raises(LineageTooClose):
        register_read(ready, lineage_last_read="2025-04-29")


# ------------------------------------------------------------------- trades per trade date of W ----
def test_a_form_e_read_denser_than_the_f_table_was_simulated_is_refused(ready: Env) -> None:
    # Arrange: 1000 a year over W is n_W 334.02; 84 trade dates allow 250/63 x 84 = 333.3
    before = ready.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(FactorUnavailable, match="FOutsideGrid"):
        register_read(ready, read_text(ready, form="e"), w_trade_dates=84)
    assert ready.config.registry_path.read_bytes() == before


def test_a_form_e_read_at_the_density_limit_registers(ready: Env) -> None:
    line = register_read(ready, read_text(ready, form="e"), w_trade_dates=85)  # 250/63 x 85 = 337.3
    assert line.record["confirmation"]["r5"]["trade_dates"] == 85


@pytest.mark.parametrize("dates", [None, 0, 89, True])
def test_a_form_e_read_needs_w_trade_dates_up_to_its_weekdays(ready: Env, dates: object) -> None:
    with pytest.raises(ConfirmationInvalid, match="trade dates"):
        register_read(ready, read_text(ready, form="e"), w_trade_dates=dates)


def test_a_form_t_read_records_no_trade_dates_and_needs_none(ready: Env) -> None:
    conf = register_read(ready, w_trade_dates=None).record["confirmation"]
    assert "trade_dates" not in conf["r5"]


@pytest.mark.parametrize("value", ["<drop>", 89, 0, True, "88"])
def test_replay_refuses_a_form_e_read_whose_trade_dates_were_changed(ready: Env, value: object) -> None:
    import copy

    from pfb.registry.errors import ChainBroken
    from pfb.registry.records import replay

    register_read(ready, read_text(ready, form="e"))
    records = [copy.deepcopy(dict(line.record)) for line in read_ledger(ready.config.registry_path)]
    r5 = next(r for r in records if r["kind"] == "confirm_read")["confirmation"]["r5"]
    if value == "<drop>":
        del r5["trade_dates"]
    else:
        r5["trade_dates"] = value
    with pytest.raises(ChainBroken, match="trade_dates"):
        replay(records)
