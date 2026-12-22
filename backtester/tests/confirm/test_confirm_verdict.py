"""pfb.confirm.verdict: member_verdict known answers (R4-e, R4-t, R6(b)) on synthetic series."""

from __future__ import annotations

from datetime import date
from fractions import Fraction

import pytest
from confirm_verdict_env import LAM_DEN, TRADE_DATES, betting, confirmation

from pfb.confirm.errors import ConfirmError
from pfb.confirm.verdict import (
    FAIL,
    PASS,
    REASON_IN_SAMPLE,
    REASON_P_ABOVE_MAX,
    REASON_TRADES_BELOW_FLOOR,
    MemberSeries,
    member_verdict,
    not_read,
    series_sha256,
)
from pfb.confirm.verdict_errors import LAMBDA_MISMATCH, THRESHOLD_MISMATCH, VerdictRefused

PASS_NET = LAM_DEN * 39  # 1 + lam x = 40 exactly: K reaches the read-1 threshold 40 on that date


def series(nets: dict[int, int], n_dates: int = 20, trades: int = 20) -> MemberSeries:
    points = tuple((TRADE_DATES[i], nets.get(i, 0)) for i in range(n_dates))
    return MemberSeries(points, realized_trades=trades, net_cents=sum(n for _, n in points))


# ------------------------------------------------------------------------------------------------ R4-e
def test_r4e_passes_on_the_exact_boundary_date_and_stops_reading() -> None:
    # Arrange: K = 1 + 468000 / 12000 = 40 on the 4th date
    s = series({3: PASS_NET, 5: -5000})
    # Act
    v = member_verdict(confirmation("e"), s)
    # Assert
    assert (v.outcome, v.reason, v.status) == (PASS, "pass", "ok")
    assert v.end_date == TRADE_DATES[3].isoformat()
    assert v.dates_read == 4
    assert v.trade_dates_in_w == 20
    assert v.stat == {"max_k": 40.0, "final_k": 40.0, "lam": f"1/{LAM_DEN}", "threshold": 40}


def test_r4e_one_cent_short_of_the_boundary_reads_to_the_window_end() -> None:
    v = member_verdict(confirmation("e"), series({3: PASS_NET - 1}))
    assert (v.outcome, v.reason) == (FAIL, "window_end")
    assert v.end_date == TRADE_DATES[19].isoformat()
    assert v.dates_read == 20
    assert v.stat is not None and v.stat["max_k"] < 40.0


def test_r4e_ruin_ends_the_read_at_factor_zero() -> None:
    v = member_verdict(confirmation("e"), series({2: -LAM_DEN, 3: PASS_NET}))
    assert (v.outcome, v.reason, v.end_date, v.dates_read) == (FAIL, "ruin", TRADE_DATES[2].isoformat(), 3)
    assert v.stat is not None and v.stat["final_k"] == 0.0


def test_r4e_stored_lambda_not_recomputed_is_refused() -> None:
    conf = confirmation("e", betting=betting(lam_den=LAM_DEN + 1))
    with pytest.raises(VerdictRefused) as info:
        member_verdict(conf, series({}))
    assert info.value.code == LAMBDA_MISMATCH


def test_r4e_unreduced_stored_lambda_is_refused() -> None:
    conf = confirmation("e", betting=betting(lam_num=2, lam_den=2 * LAM_DEN))
    with pytest.raises(VerdictRefused) as info:
        member_verdict(conf, series({}))
    assert info.value.code == LAMBDA_MISMATCH


@pytest.mark.parametrize(
    "over",
    [{"pass_rule": {"threshold": 39}}, {"level": "1/41"}, {"member_level": "1/80"}],
)
def test_r4e_stored_threshold_or_level_not_recomputed_is_refused(over: dict) -> None:
    with pytest.raises(VerdictRefused) as info:
        member_verdict(confirmation("e", **over), series({3: PASS_NET}))
    assert info.value.code == THRESHOLD_MISMATCH


def test_r4e_with_k_two_uses_the_member_threshold_80() -> None:
    # K = 40 is not enough at k 2 (threshold 20 j (j + 1) k = 80)
    v = member_verdict(confirmation("e", k=2), series({3: PASS_NET}))
    assert (v.outcome, v.reason) == (FAIL, "window_end")
    assert v.stat is not None and v.stat["threshold"] == 80


# ------------------------------------------------------------------------------------------------ R4-t
def strong(n: int = 200) -> dict[int, int]:
    return {i: 1000 + (i % 7) * 50 for i in range(n)}


def test_r4t_strong_series_with_enough_trades_passes() -> None:
    v = member_verdict(confirmation("t"), series(strong(), n_dates=60, trades=150))
    assert (v.outcome, v.reason) == (PASS, "pass")
    assert v.stat is not None
    assert v.stat["p_max"] == "1/60" and v.stat["floor"] == 136
    assert Fraction(v.stat["p"]) <= Fraction(1, 60)
    assert v.end_date == TRADE_DATES[59].isoformat() and v.dates_read == 60


def test_r4t_strong_series_under_the_trade_floor_fails() -> None:
    v = member_verdict(confirmation("t"), series(strong(), n_dates=60, trades=135))
    assert (v.outcome, v.reason) == (FAIL, REASON_TRADES_BELOW_FLOOR)


def test_r4t_noise_fails_on_p() -> None:
    noise = {i: (1 if i % 2 else -1) * (500 + 37 * (i % 5)) for i in range(60)}
    v = member_verdict(confirmation("t"), series(noise, n_dates=60, trades=300))
    assert (v.outcome, v.reason) == (FAIL, REASON_P_ABOVE_MAX)


@pytest.mark.parametrize(
    "rule",
    [
        {"p_max": "1/40", "guard": "3/2", "floor_trades": 136},
        {"p_max": "1/60", "guard": "3/2", "floor_trades": 250},
    ],
)
def test_r4t_stored_rule_not_recomputed_is_refused(rule: dict) -> None:
    with pytest.raises(VerdictRefused) as info:
        member_verdict(confirmation("t", pass_rule=rule), series(strong(), n_dates=60, trades=150))
    assert info.value.code == THRESHOLD_MISMATCH


def test_r4t_degenerate_series_is_reported_and_fails() -> None:
    v = member_verdict(confirmation("t"), series({}, n_dates=30, trades=200))
    assert v.outcome == FAIL
    assert v.stat is not None and v.stat["degenerate"] is True and v.stat["p"] == 1.0


# ------------------------------------------------------------------------------------------------ R6(b), misc
@pytest.mark.parametrize("form", ["e", "t"])
def test_in_sample_replication_turns_pass_into_fail(form: str) -> None:
    s = series({3: PASS_NET}) if form == "e" else series(strong(), n_dates=60, trades=150)
    v = member_verdict(confirmation(form, in_sample=True), s)
    assert (v.outcome, v.reason) == (FAIL, REASON_IN_SAMPLE)


def test_form_comes_from_the_record_and_an_unknown_one_is_refused() -> None:
    with pytest.raises(VerdictRefused) as info:
        member_verdict({**confirmation("e"), "form": "x"}, series({}))
    assert info.value.code == THRESHOLD_MISMATCH


def test_empty_series_is_refused() -> None:
    with pytest.raises(ConfirmError):
        member_verdict(confirmation("e"), MemberSeries((), 0, 0))


def test_series_sha256_names_the_series_not_its_rows() -> None:
    a = ((date(2027, 4, 12), 5), (date(2027, 4, 13), 0))
    b = ((date(2027, 4, 12), 5), (date(2027, 4, 13), 1))
    assert series_sha256(a) != series_sha256(b)
    assert len(series_sha256(a)) == 64
    v = member_verdict(confirmation("e"), MemberSeries(a, 1, 5))
    assert v.series_sha256 == series_sha256(a)
    assert "2027-04-12" not in str(v.to_json())


def test_not_read_members_fail_with_their_status_and_the_registered_rule() -> None:
    e, t = confirmation("e"), confirmation("t")
    assert not_read("run_failed", e).to_json()["reason"] == "run_failed"
    assert not_read("run_open", e).outcome == FAIL
    assert not_read("run_open", e).stat == {
        "max_k": None,
        "final_k": None,
        "lam": f"1/{LAM_DEN}",
        "threshold": 40,
    }
    assert not_read("run_failed", t).stat == {
        "p": None, "p_psr": None, "p_unit": None, "p_max": "1/60", "floor": 136, "degenerate": None
    }  # fmt: skip
    with pytest.raises(ValueError):
        not_read("ok", e)
