"""Clause 8 and the rho check of a book (TRIALS.md section 8 clauses 7 and 8).

Clause 8: the book's minimum edge recomputed from each member's REALIZED trades and per-trade sd (population
sd of its trades' net cents, rounded to the cent, as analysis.inrun does) with clauses 5 and 7
(bookfile.derived_power at the STATED rho; Y_i = the member window's days / 365.25), then
- a discovery book: analysis.power.min_edge at the union years and the registered n_used;
- a confirmation book: R5 at the realized inputs (form t confirm.power.r4t_min_edge, form e r4e_min_edge
  with n_W = m * days(W) * 4 / 1461), k = 1;
realized above the registered minimum (or undetectable) -> underpowered: no positive verdict (FAIL-only).

Rho: the members' daily nets measured on DISCOVERY data only (the [book.correlation] runs), summed per
tie group (clause 7a groups, rho 1 inside), Pearson on the dates every group shares, reduced to the
equivalent rho (book_gate.equivalent_rho). Its one-sided 90 % upper bound tanh(atanh(r) + q(0.90) / sqrt(n -
3)) is rounded UP to 1e-6 and the stated member_correlation must be at or above it (book_gate.stated_rho_ok,
exact fractions).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Any

import numpy as np

from pfb.analysis.book_gate import RHO_SCALE, equivalent_rho, measured_correlation, stated_rho_ok
from pfb.registry.bookfile import PoolMember, derived_power, window_days

DAYS_PER_YEAR = Fraction(1461, 4)  # 365.25, the clause 5 year
RHO_LEVEL = 0.90  # one-sided 90 % upper bound
MIN_FISHER_DATES = 4  # sqrt(n - 3) needs n > 3
CONFIRM_READ = "confirm_read"


@dataclass(frozen=True)
class Realized:
    """One member's realized trades over its window and per-trade population sd (whole cents)."""

    trades: int
    trade_sd_cents: int


@dataclass(frozen=True)
class Clause8:
    registered_min_edge_cents: int | None
    realized_min_edge_cents: int | None
    underpowered: bool

    def to_json(self) -> dict[str, Any]:
        return {
            "registered_min_edge_cents": self.registered_min_edge_cents,
            "realized_min_edge_cents": self.realized_min_edge_cents,
            "underpowered": self.underpowered,
        }


def realized_of(nets: Sequence[int]) -> Realized:
    sd = round(float(np.asarray(nets, dtype=np.float64).std())) if len(nets) >= 2 else 0
    return Realized(trades=len(nets), trade_sd_cents=sd)


def _pool(record: Mapping[str, Any], realized: Sequence[Realized]) -> list[PoolMember]:
    members = record["book"]["members"]
    if len(members) != len(realized):
        raise ValueError(f"{len(realized)} realized members for {len(members)} book members")
    return [
        PoolMember(
            float(Fraction(r.trades) * DAYS_PER_YEAR / window_days(m["window"])),
            r.trade_sd_cents,
            (m["window"][0], m["window"][1]),
            m["root_family"],
            m["strategy_path"],
            m["strategy_sha256"],
        )
        for m, r in zip(members, realized, strict=True)
    ]


def _union_years(record: Mapping[str, Any]) -> float:
    from pfb.registry.powercheck import book_years

    return book_years([m["window"] for m in record["book"]["members"]])


def _realized_min_edge(record: Mapping[str, Any], rate: float, sd: int) -> int | None:
    from pfb.analysis.power import PowerInputError, min_edge
    from pfb.confirm.errors import ConfirmError
    from pfb.confirm.power import r4e_min_edge, r4t_min_edge

    power = record["power"]
    skew, kurtosis = float(power["trade_skew"]), float(power["trade_kurtosis"])
    try:
        if record.get("kind") != CONFIRM_READ:
            return min_edge(
                trades_per_year=rate,
                trade_sd_cents=sd,
                years=_union_years(record),
                n_trials=int(power["n_used"]),
                trade_skew=skew,
                trade_kurtosis=kurtosis,
            ).min_edge_cents
        conf = record["confirmation"]
        days = window_days(conf["window"])
        if conf["form"] == "t":
            return r4t_min_edge(
                j=conf["j"],
                k=1,
                trades_per_year=rate,
                trade_sd_cents=sd,
                years=float(Fraction(days) / DAYS_PER_YEAR),
                target_edge_cents=int(conf["r5"]["target_edge_cents"]),
                trade_skew=skew,
                trade_kurtosis=kurtosis,
            ).min_edge_cents
        bet = conf["betting"]
        n_w = Fraction(repr(rate)) * days / DAYS_PER_YEAR
        return r4e_min_edge(
            j=conf["j"],
            k=1,
            mu_cents=int(bet["mu_cents"]),
            s_cents=sd,
            l_cents=int(bet["l_cents"]),
            expected_trades=n_w,
        ).min_edge_cents
    except (PowerInputError, ConfirmError, ValueError):
        return None  # undetectable or outside R5's grid: no power can be shown


def _registered(record: Mapping[str, Any]) -> int | None:
    if record.get("kind") == CONFIRM_READ:
        return record["confirmation"]["r5"].get("min_edge_cents")
    return record["power"].get("min_edge_cents")


def clause8_of(record: Mapping[str, Any], realized: Sequence[Realized]) -> Clause8:
    """Clause 8 of the module docstring for a book record and its members' realized figures."""
    registered = _registered(record)
    pool = _pool(record, realized)
    realized_edge: int | None = None
    if sum(r.trades for r in realized) > 0:
        derived = derived_power(pool, Fraction(repr(float(record["book"]["member_correlation"]))))
        sd = math.ceil(derived.trade_sd_cents)
        if sd >= 1:
            realized_edge = _realized_min_edge(record, float(derived.trades_per_year), sd)
    under = registered is None or realized_edge is None or realized_edge > registered
    return Clause8(
        registered_min_edge_cents=registered, realized_min_edge_cents=realized_edge, underpowered=under
    )


# ------------------------------------------------------------------------------------------------- rho ----
def round_up_rho(x: float) -> Fraction:
    """x rounded UP to a multiple of 1e-6, exactly."""
    return Fraction(math.ceil(Fraction(x) * RHO_SCALE), RHO_SCALE)


def fisher_upper(rho: float, n: int) -> float:
    """The one-sided 90 % upper bound of a correlation on n shared dates (Fisher z)."""
    from pfb.metrics.stats import norm_ppf

    if n < MIN_FISHER_DATES:
        raise ValueError(f"a Fisher bound needs at least {MIN_FISHER_DATES} shared dates, got {n}")
    if rho >= 1.0:
        return 1.0
    clipped = max(rho, -1.0 + 1e-15)
    return math.tanh(math.atanh(clipped) + norm_ppf(RHO_LEVEL) / math.sqrt(n - 3))


def group_correlation(groups: Sequence[Mapping[date, int]]) -> tuple[float, int]:
    """(equivalent rho, shared dates) of tie-group daily nets on the dates every group has a row."""
    if len(groups) < 2:
        raise ValueError("a correlation needs at least two tie groups")
    empty = [i for i, g in enumerate(groups) if not g]
    if empty:
        raise ValueError(f"tie group {empty[0]} has no daily nets: rho is not measured on every tie group")
    shared = sorted(set.intersection(*(set(g) for g in groups)))
    rows = np.asarray([[g[d] for d in shared] for g in groups], dtype=np.float64)
    corr = measured_correlation(rows)
    return float(equivalent_rho(rows.std(axis=1, ddof=1).tolist(), corr)), len(shared)


def rho_verdict(stated: float, measured: float, n: int) -> dict[str, Any]:
    """measured, its 1e-6 round-up, the rounded 90 % bound, and whether the stated rho reaches it."""
    raw = fisher_upper(measured, n)
    return {
        "measured": measured,
        "measured_up": float(round_up_rho(measured)),
        "bound": float(round_up_rho(raw)),
        "ok": stated_rho_ok(stated, raw),
    }


def group_sums(
    series: Sequence[Mapping[date, int]],
    member_of: Sequence[int],
    groups: Sequence[Sequence[int]],
    *,
    keep_empty: bool = False,
) -> list[dict[date, int]]:
    """Per tie group, the summed daily nets of the series whose member lies in it (series i is
    member_of[i]). A group without a series is dropped, or kept as {} with keep_empty (the correlation
    source, where an unmeasured group must not pass unseen)."""
    out: list[dict[date, int]] = []
    for group in groups:
        summed: dict[date, int] = {}
        for nets, member in zip(series, member_of, strict=True):
            if member in group:
                for d, v in nets.items():
                    summed[d] = summed.get(d, 0) + v
        out.append(summed)
    return out if keep_empty else [g for g in out if g]
