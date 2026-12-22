"""pfb.confirm.betting (rule R4-e): lam from integers, the exact K path."""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from fractions import Fraction

import pytest

from pfb.confirm.betting import (
    BRANCH_CAP,
    BRANCH_EDGE,
    FAIL,
    PASS,
    REASON_PASS,
    REASON_RUIN,
    REASON_WINDOW_END,
    LossBoundDerivation,
    betting_lambda,
    betting_read,
    check_loss_bound,
    finish,
    register_betting,
    start_read,
    step,
    verify_lambda,
)
from pfb.confirm.errors import (
    BAD_INTEGER,
    BAD_NUMBER,
    BAD_SERIES,
    LAMBDA_MISMATCH,
    LOSS_BOUND_BELOW_COMPONENTS,
    LOSS_BOUND_BELOW_SIX_SD,
    LOSS_COMPONENTS_INCOMPLETE,
    READ_ENDED,
    ConfirmError,
)

D0 = date(2027, 3, 4)


def _dates(n: int) -> list[date]:
    return [D0 + timedelta(days=i) for i in range(n)]


def _series(nets: list[int]) -> list[tuple[date, int]]:
    return list(zip(_dates(len(nets)), nets, strict=True))


# ------------------------------------------------------------------------------------------------ lam
def test_lambda_cap_branch_when_one_over_two_l_is_smaller() -> None:
    # Arrange: mu / s^2 = 50 / 10000 = 1/200 against 1 / (2 * 600) = 1/1200
    # Act
    lam = betting_lambda(50, 100, 600)
    # Assert
    assert lam.lam == Fraction(1, 1200)
    assert lam.branch == BRANCH_CAP
    assert (lam.lam_num, lam.lam_den) == (1, 1200)


def test_lambda_edge_branch_when_mu_over_s_squared_is_smaller() -> None:
    # mu / s^2 = 50 / 1_440_000 = 1/28800 against 1 / 14400
    lam = betting_lambda(50, 1200, 7200)
    assert lam.lam == Fraction(1, 28800)
    assert lam.branch == BRANCH_EDGE


def test_lambda_is_stored_reduced() -> None:
    lam = betting_lambda(20, 1000, 1_000_000)  # 20 / 1e6 = 1/50000 against 1/2e6
    assert lam.lam == Fraction(1, 2_000_000)
    lam_edge = betting_lambda(30, 6000, 36_000)  # 30 / 36e6 = 1/1.2e6 against 1/72000
    assert (lam_edge.lam_num, lam_edge.lam_den) == (1, 1_200_000)


@pytest.mark.parametrize("args", [(0, 100, 600), (-5, 100, 600), (5, 0, 600), (5, 100, 0), (5.0, 100, 600)])
def test_lambda_refuses_non_positive_or_non_int_inputs(args: tuple[object, object, object]) -> None:
    with pytest.raises(ConfirmError) as info:
        betting_lambda(*args)  # type: ignore[arg-type]
    assert info.value.code == BAD_INTEGER


def test_verify_lambda_accepts_the_recomputed_reduced_pair() -> None:
    assert verify_lambda(1, 1200, 50, 100, 600) == Fraction(1, 1200)


@pytest.mark.parametrize("pair", [(1, 1199), (2, 2400), (1, 28800)])
def test_verify_lambda_refuses_a_mismatch_or_an_unreduced_pair(pair: tuple[int, int]) -> None:
    with pytest.raises(ConfirmError) as info:
        verify_lambda(pair[0], pair[1], 50, 100, 600)
    assert info.value.code == LAMBDA_MISMATCH


# ------------------------------------------------------------------------------------------ L checks
def test_loss_bound_at_exactly_six_sd_passes() -> None:
    check_loss_bound(600, 100, LossBoundDerivation(note="6 sd example"))


def test_loss_bound_below_six_sd_is_refused() -> None:
    with pytest.raises(ConfirmError) as info:
        check_loss_bound(599, 100, LossBoundDerivation(note="example"))
    assert info.value.code == LOSS_BOUND_BELOW_SIX_SD


def test_loss_bound_below_declared_components_is_refused() -> None:
    # 3 * (150 + 20) + 100 = 610 > 600
    derivation = LossBoundDerivation(
        note="example",
        stop_loss_cents=150,
        max_trades_per_day=3,
        gap_allowance_cents=100,
        stressed_cost_cents=20,
    )
    with pytest.raises(ConfirmError) as info:
        check_loss_bound(600, 100, derivation)
    assert info.value.code == LOSS_BOUND_BELOW_COMPONENTS
    check_loss_bound(610, 100, derivation)


def test_loss_bound_with_some_components_missing_is_refused() -> None:
    derivation = LossBoundDerivation(note="example", stop_loss_cents=150, max_trades_per_day=3)
    with pytest.raises(ConfirmError) as info:
        check_loss_bound(6000, 100, derivation)
    assert info.value.code == LOSS_COMPONENTS_INCOMPLETE


def test_register_betting_checks_then_returns_lambda() -> None:
    lam = register_betting(50, 100, 600, LossBoundDerivation(note="example"))
    assert lam.lam == Fraction(1, 1200)
    with pytest.raises(ConfirmError) as info:
        register_betting(50, 100, 599, LossBoundDerivation(note="example"))
    assert info.value.code == LOSS_BOUND_BELOW_SIX_SD


# -------------------------------------------------------------------------------------------- K path
def test_k_path_passes_on_the_exact_boundary_date() -> None:
    # Arrange: lam 1/2, threshold 40 (j 1, k 1); factors 2, 2, 2, 5 give K = 40 exactly on date 4
    series = _series([2, 2, 2, 8, -2, 50])
    # Act
    result = betting_read(series, Fraction(1, 2), 40)
    # Assert
    assert result.outcome == PASS
    assert result.reason == REASON_PASS
    assert result.end_date == series[3][0]
    assert result.final_k == Fraction(40)
    assert result.max_k == Fraction(40)
    assert result.max_k_float == 40.0
    assert result.dates_used == 4


def test_k_path_just_short_of_the_boundary_runs_to_window_end() -> None:
    series = _series([2, 2, 2, 7, 0])  # K = 8 * 4.5 = 36 < 40, then flat
    result = betting_read(series, Fraction(1, 2), 40)
    assert result.outcome == FAIL
    assert result.reason == REASON_WINDOW_END
    assert result.end_date == series[-1][0]
    assert result.max_k == Fraction(36)
    assert result.dates_used == 5


def test_k_path_ruin_at_exactly_zero_factor() -> None:
    series = _series([2, 4, -2, 100])  # factors 2, 3, 0
    result = betting_read(series, Fraction(1, 2), 40)
    assert result.outcome == FAIL
    assert result.reason == REASON_RUIN
    assert result.end_date == series[2][0]
    assert result.final_k == 0
    assert result.max_k == Fraction(6)
    assert result.dates_used == 3


def test_k_path_ruin_on_a_negative_factor_keeps_k_at_zero() -> None:
    series = _series([-3])
    result = betting_read(series, Fraction(1, 2), 40)
    assert result.reason == REASON_RUIN
    assert result.final_k == 0
    assert result.max_k == 1


def test_k_path_that_never_crosses_fails_at_window_end_with_exact_fractions() -> None:
    series = _series([2, -1, 2, -1, 1])  # K: 2, 1, 2, 1, 3/2
    result = betting_read(series, Fraction(1, 2), 40)
    assert result.outcome == FAIL
    assert result.reason == REASON_WINDOW_END
    assert result.final_k == Fraction(3, 2)
    assert result.max_k == Fraction(2)


def test_k_path_with_a_realistic_small_lambda_stays_exact() -> None:
    lam = Fraction(1, 1200)
    series = _series([300, -150, 600])
    expected = Fraction(1500, 1200) * Fraction(1050, 1200) * Fraction(1800, 1200)
    result = betting_read(series, lam, 40)
    assert result.final_k == expected
    assert result.max_k == expected


def test_date_by_date_read_equals_whole_series_on_random_integer_series() -> None:
    rng = random.Random(20261100)
    for _ in range(300):
        lam = Fraction(1, rng.choice([2, 3, 5, 10, 40]))
        threshold = rng.choice([4, 6, 40])
        nets = [rng.randint(-12, 14) for _ in range(rng.randint(1, 40))]
        series = _series(nets)
        whole = betting_read(series, lam, threshold)
        state = start_read(lam, threshold)
        for trade_date, net in series:
            state = step(state, trade_date, net)
            if state.outcome is not None:
                break
        assert finish(state) == whole


def test_step_does_not_mutate_the_previous_state() -> None:
    state0 = start_read(Fraction(1, 2), 40)
    state1 = step(state0, D0, 2)
    assert state0.k_value == 1
    assert state0.dates_used == 0
    assert state1.k_value == 2


def test_step_after_the_read_ended_is_refused() -> None:
    state = step(start_read(Fraction(1, 2), 4), D0, 6)  # factor 4: PASS
    assert state.outcome == PASS
    with pytest.raises(ConfirmError) as info:
        step(state, D0 + timedelta(days=1), 1)
    assert info.value.code == READ_ENDED


def test_series_dates_must_be_strictly_increasing() -> None:
    with pytest.raises(ConfirmError) as info:
        betting_read([(D0, 1), (D0, 1)], Fraction(1, 2), 40)
    assert info.value.code == BAD_SERIES
    state = step(start_read(Fraction(1, 2), 40), D0, 1)
    with pytest.raises(ConfirmError) as info_step:
        step(state, D0 - timedelta(days=1), 1)
    assert info_step.value.code == BAD_SERIES


def test_dates_after_a_pass_are_still_validated() -> None:
    with pytest.raises(ConfirmError) as info:
        betting_read([(D0, 6), (D0, 1)], Fraction(1, 2), 4)
    assert info.value.code == BAD_SERIES


@pytest.mark.parametrize("net", [1.0, True, "1", None])
def test_series_nets_must_be_ints(net: object) -> None:
    with pytest.raises(ConfirmError) as info:
        betting_read([(D0, net)], Fraction(1, 2), 40)  # type: ignore[list-item]
    assert info.value.code == BAD_SERIES


def test_series_dates_must_be_dates_not_datetimes() -> None:
    with pytest.raises(ConfirmError) as info:
        betting_read([(datetime(2027, 3, 4), 1)], Fraction(1, 2), 40)
    assert info.value.code == BAD_SERIES


def test_empty_series_and_bad_constants_are_refused() -> None:
    with pytest.raises(ConfirmError) as info:
        betting_read([], Fraction(1, 2), 40)
    assert info.value.code == BAD_SERIES
    with pytest.raises(ConfirmError) as info_lam:
        start_read(Fraction(0), 40)
    assert info_lam.value.code == BAD_NUMBER
    with pytest.raises(ConfirmError) as info_thr:
        start_read(Fraction(1, 2), 0)
    assert info_thr.value.code == BAD_INTEGER
    with pytest.raises(ConfirmError) as info_open:
        finish(start_read(Fraction(1, 2), 40))
    assert info_open.value.code == BAD_SERIES
