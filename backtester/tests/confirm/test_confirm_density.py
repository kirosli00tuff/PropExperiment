"""R5's f for R4-e was simulated at one density per expected
trade count, at most the pre-check's largest Poisson mean of trades a date; R5 refuses (FOutsideGrid) a read
whose expected trades per trade date of W exceed it, compared in integers."""

from __future__ import annotations

from fractions import Fraction

import pytest

from pfb.confirm import constants
from pfb.confirm.errors import F_OUTSIDE_GRID, ConfirmError
from pfb.confirm.power import r4e_min_edge

TRADE_DAYS = 252  # the simulation: Poisson(m / 252) trades a date over round(252 Y) dates
DENSEST_TRADES_PER_YEAR = 1000  # its largest expected trades a year


def _read(n_w: int | Fraction, dates: int | None) -> object:
    return r4e_min_edge(j=1, k=1, mu_cents=1000, s_cents=1000, l_cents=6000, expected_trades=n_w,
                        trade_dates=dates)  # fmt: skip


def test_the_density_limit_is_precheck_largest_simulated_trades_a_date() -> None:
    densest = Fraction(DENSEST_TRADES_PER_YEAR, TRADE_DAYS)
    # 1000 a year over 252 dates: 250/63, about 3.968 a date
    assert constants.MAX_TRADES_PER_TRADE_DATE == densest == Fraction(250, 63)


def test_a_read_at_the_density_limit_passes_its_lookup() -> None:
    assert _read(1000, 252) is not None  # 1000 x 63 == 250 x 252: on the limit


@pytest.mark.parametrize(("n_w", "dates"), [(1000, 251), (2475, 252), (Fraction(10001, 10), 252)])
def test_a_read_denser_than_precheck_simulated_is_refused_outside_the_grid(
    n_w: int | Fraction, dates: int
) -> None:
    with pytest.raises(ConfirmError) as caught:
        _read(n_w, dates)
    assert caught.value.code == F_OUTSIDE_GRID


def test_without_trade_dates_the_density_is_not_asked() -> None:
    assert _read(2475, None) is not None  # existing callers (clause 8 at realized inputs) are unchanged


@pytest.mark.parametrize("dates", [0, -1, True, 2.5])
def test_trade_dates_must_be_a_positive_int(dates: object) -> None:
    with pytest.raises(ConfirmError):
        _read(1000, dates)  # type: ignore[arg-type]
