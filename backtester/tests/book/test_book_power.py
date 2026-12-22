"""Clause 8 (the book's minimum edge at the members' REALIZED trades and per-trade sd, at the stated rho) and
the rho check (the stated member_correlation at or above the one-sided 90 % upper bound of the measured
one, Fisher z on the shared dates, rounded up to 1e-6), pfb.book.power. Pure functions on synthetic
figures."""

from __future__ import annotations

import math
from datetime import date, timedelta
from fractions import Fraction

import numpy as np
import pytest

from pfb.analysis.book_gate import equivalent_rho, measured_correlation
from pfb.analysis.power import min_edge
from pfb.book.power import (
    Realized,
    clause8_of,
    fisher_upper,
    group_correlation,
    rho_verdict,
    round_up_rho,
)
from pfb.confirm.power import r4t_min_edge
from pfb.metrics.stats import norm_ppf
from pfb.registry.bookfile import PoolMember, derived_power
from pfb.registry.powercheck import book_years

WINDOW = ["2025-04-01", "2025-04-30"]  # 30 days


def _member(path: str = "strategies/s.py", family: str = "nasdaq100") -> dict:
    return {
        "window": WINDOW,
        "root_family": family,
        "strategy_path": path,
        "strategy_sha256": "a" * 64,
        "trades_per_year": 5000.0,
        "trade_sd_cents": 1000,
    }


def _record(registered: int = 300, n_used: int = 475, rho: float = 0.0) -> dict:
    power = {
        "trades_per_year": 10000.0,
        "trade_sd_cents": 1415,
        "trade_skew": 0.0,
        "trade_kurtosis": 3.0,
        "target_edge_cents": 1000,
        "n_used": n_used,
        "min_edge_cents": registered,
    }
    return {
        "kind": "hypothesis",
        "power": power,
        "confirmation": None,
        "book": {"members": [_member(), _member()], "member_correlation": rho},
    }


def _direct(realized: list[Realized], record: dict) -> int | None:
    days = 30
    pool = [
        PoolMember(
            r.trades * 365.25 / days,
            r.trade_sd_cents,
            (WINDOW[0], WINDOW[1]),
            "nasdaq100",
            "strategies/s.py",
            "a" * 64,
        )
        for r in realized
    ]
    derived = derived_power(pool, Fraction(record["book"]["member_correlation"]))
    return min_edge(
        trades_per_year=float(derived.trades_per_year),
        trade_sd_cents=math.ceil(derived.trade_sd_cents),
        years=book_years([WINDOW]),
        n_trials=record["power"]["n_used"],
    ).min_edge_cents


def test_clause8_recomputes_the_minimum_edge_from_the_realized_members() -> None:
    # Arrange
    realized = [Realized(trades=400, trade_sd_cents=900), Realized(trades=420, trade_sd_cents=1100)]
    record = _record(registered=10**6)
    # Act
    out = clause8_of(record, realized)
    # Assert
    assert out.realized_min_edge_cents == _direct(realized, record)
    assert out.registered_min_edge_cents == 10**6 and out.underpowered is False


def test_a_realized_minimum_above_the_registered_one_marks_the_book_underpowered() -> None:
    realized = [Realized(trades=40, trade_sd_cents=3000), Realized(trades=40, trade_sd_cents=3000)]
    record = _record(registered=300)
    out = clause8_of(record, realized)
    assert out.realized_min_edge_cents is None or out.realized_min_edge_cents > 300
    assert out.underpowered is True


def test_a_book_whose_members_never_traded_is_underpowered() -> None:
    out = clause8_of(_record(), [Realized(0, 0), Realized(0, 0)])
    assert out.realized_min_edge_cents is None and out.underpowered is True


def test_clause8_of_a_confirmation_book_is_r5_at_the_realized_inputs() -> None:
    # Arrange: a form-t read 1 over W of 122 days, its R5 registered at 50 cents
    w = ["2025-09-01", "2025-12-31"]
    record = _record()
    record["kind"] = "confirm_read"
    record["book"]["members"] = [{**_member(), "window": w}, {**_member(), "window": w}]
    record["confirmation"] = {
        "j": 1,
        "k": 1,
        "form": "t",
        "window": w,
        "betting": None,
        "r5": {"min_edge_cents": 50, "target_edge_cents": 1000},
    }
    realized = [Realized(trades=3000, trade_sd_cents=1000), Realized(trades=3000, trade_sd_cents=1000)]
    # Act
    out = clause8_of(record, realized)
    # Assert
    pool = [PoolMember(3000 * 365.25 / 122, 1000, (w[0], w[1]), "nasdaq100", "strategies/s.py", "a" * 64)] * 2
    derived = derived_power(pool, Fraction(0))
    expected = r4t_min_edge(
        j=1,
        k=1,
        trades_per_year=float(derived.trades_per_year),
        trade_sd_cents=math.ceil(derived.trade_sd_cents),
        years=122 / 365.25,
        target_edge_cents=1000,
    ).min_edge_cents
    assert out.registered_min_edge_cents == 50 and out.realized_min_edge_cents == expected
    assert out.underpowered is (expected is None or expected > 50)


def test_the_fisher_bound_is_tanh_of_z_plus_q90_over_root_n_minus_three() -> None:
    assert fisher_upper(0.2, 103) == pytest.approx(math.tanh(math.atanh(0.2) + norm_ppf(0.90) / 10.0))
    assert fisher_upper(0.2, 103) > 0.2
    with pytest.raises(ValueError):
        fisher_upper(0.2, 3)


def test_the_measured_figure_is_rounded_up_to_a_millionth_exactly() -> None:
    assert round_up_rho(0.1234561) == Fraction(123457, 10**6)
    assert round_up_rho(0.25) == Fraction(1, 4)
    assert round_up_rho(-0.0000004) == Fraction(0)


def test_the_stated_rho_must_reach_the_rounded_upper_bound() -> None:
    # Arrange
    bound = round_up_rho(fisher_upper(0.30, 253))
    # Act
    at = rho_verdict(float(bound), 0.30, 253)
    below = rho_verdict(float(bound - Fraction(1, 10**6)), 0.30, 253)
    # Assert
    assert at["ok"] is True and below["ok"] is False
    assert at["bound"] == float(bound) and at["measured_up"] == 0.3


def test_group_correlation_is_the_equivalent_rho_on_the_dates_the_groups_share() -> None:
    # Arrange: three groups' daily nets, the third missing two dates the others have
    rng = np.random.default_rng(20261100)
    days = [date(2024, 1, 1) + timedelta(days=i) for i in range(60)]
    common = rng.normal(0, 100, 60)
    a = {d: int(round(common[i] + rng.normal(0, 100))) for i, d in enumerate(days)}
    b = {d: int(round(2 * common[i] + rng.normal(0, 300))) for i, d in enumerate(days)}
    c = {d: int(round(rng.normal(0, 50))) for d in days[2:]}
    # Act
    rho, shared = group_correlation([a, b, c])
    # Assert
    rows = np.asarray([[g[d] for d in days[2:]] for g in (a, b, c)], dtype=np.float64)
    expected = equivalent_rho(rows.std(axis=1, ddof=1).tolist(), measured_correlation(rows))
    assert shared == 58 and rho == pytest.approx(expected, abs=1e-12)


def test_group_correlation_needs_two_groups() -> None:
    with pytest.raises(ValueError):
        group_correlation([{date(2024, 1, 1): 1}])
