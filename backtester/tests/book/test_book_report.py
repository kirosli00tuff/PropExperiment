"""`pfb book` on a registered schema-3 book (pfb.book.report): every member's ok run, hash-checked, pooled
with the plan's eval cap; the discovery gate unchanged (DSR of the pooled series at the live N); clause 8;
the rho check; the cap breaches and the prop Monte Carlo under [book].account. Reads only: the ledger's bytes
and N do not move. Temporary ledger, synthetic run folders."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from book_env import (  # pyright: ignore[reportMissingImports]
    T,
    daily_trades,
    es_book,
    register,
    run_member,
    small_cap_firms,
    window_days,
)
from book_support import BOOK_ID, WINDOW  # pyright: ignore[reportMissingImports]
from registry_env import Env  # pyright: ignore[reportMissingImports]

from pfb.analysis.book_gate import book_t
from pfb.analysis.power import min_edge
from pfb.book.errors import ARTIFACT_MISMATCH, ARTIFACT_UNCHECKED, BookRefused
from pfb.book.report import REPORT_KEYS, SCHEMA, book_report
from pfb.metrics.stats import dsr_of, moments
from pfb.registry.api import read_state
from pfb.registry.errors import BookIncomplete
from pfb.registry.powercheck import book_years

DAYS = window_days()
NETS_A = [900, -300, 700, 200, -100, 600]
NETS_B = [400, 100, -200, 500, 300, -50]


@pytest.fixture
def book(genesis_env: Env, runs_dir: Path) -> Env:
    """The two-member MNQ book of tests/trials/book_support.py, both members run ok."""
    register(genesis_env)
    run_member(genesis_env, runs_dir, a=1, trades=daily_trades(len(DAYS), NETS_A))
    run_member(genesis_env, runs_dir, a=2, trades=daily_trades(len(DAYS), NETS_B))
    return genesis_env


def test_the_report_has_exactly_its_keys_and_writes_nothing(book: Env, runs_dir: Path) -> None:
    # Arrange
    before = book.config.registry_path.read_bytes()
    n_before = read_state(book.config).n
    # Act
    out = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    # Assert
    assert set(out) == set(REPORT_KEYS) and out["schema"] == SCHEMA
    assert book.config.registry_path.read_bytes() == before and read_state(book.config).n == n_before
    assert out["n"] == n_before and len(out["run_ids"]) == 2 and out["prop"] is None
    assert set(out["artifact_sha256"]) == set(out["run_ids"])
    assert out["union_days"] == 30 and out["trade_dates"] == len(DAYS)
    json.dumps(out)  # JSON-ready


def test_no_per_date_row_is_printed(book: Env, runs_dir: Path) -> None:
    text = json.dumps(book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None))
    assert all(d.isoformat() not in text for d in DAYS)


def test_the_pooled_totals_are_the_members_sums_to_the_cent(book: Env, runs_dir: Path) -> None:
    out = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    a = sum(NETS_A[i % len(NETS_A)] for i in range(len(DAYS)))
    b = sum(NETS_B[i % len(NETS_B)] for i in range(len(DAYS)))
    assert out["capped"]["net_cents"] == out["uncapped"]["net_cents"] == a + b
    assert out["capped"]["skipped_trades"] == 0 and out["capped"]["skipped_by_member"] == [0, 0]


def test_the_discovery_gate_is_the_dsr_of_the_pooled_series_at_the_live_n(book: Env, runs_dir: Path) -> None:
    # Arrange
    pooled = [NETS_A[i % 6] + NETS_B[i % 6] for i in range(len(DAYS))]
    record = read_state(book.config).hypotheses[BOOK_ID]
    n = read_state(book.config).n
    # Act
    gate = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)["gate"]
    # Assert
    power = record["power"]
    t_dsr = min_edge(
        trades_per_year=power["trades_per_year"],
        trade_sd_cents=power["trade_sd_cents"],
        years=book_years([m["window"] for m in record["book"]["members"]]),
        n_trials=n,
        trade_skew=power["trade_skew"],
        trade_kurtosis=power["trade_kurtosis"],
    ).t_dsr
    dsr, _ = dsr_of(moments(pooled), n, 1.0 / (len(pooled) - 1))
    assert gate["discovery"] == {
        "kind": "dsr",
        "t": pytest.approx(book_t(pooled)),
        "t_dsr": pytest.approx(t_dsr),
        "dsr": pytest.approx(dsr),
        "positive": book_t(pooled) >= t_dsr,
    }
    assert gate["confirmation"] is None


def test_one_tie_group_needs_no_correlation_and_clause8_is_reported(book: Env, runs_dir: Path) -> None:
    out = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    assert out["correlation"]["ok"] is True and out["correlation"]["measured"] is None
    assert set(out["clause8"]) == {"registered_min_edge_cents", "realized_min_edge_cents", "underpowered"}
    # 22 trades each over 30 days is far fewer than the 5000 a year each member states: underpowered
    assert out["clause8"]["underpowered"] is True and out["positive"] is False


def test_the_cap_applies_to_the_tested_series_in_member_order(
    genesis_env: Env, runs_dir: Path, tmp_path: Path
) -> None:
    # Arrange: two ES members (10 units a contract) under a one-mini eval cap; member 2 trades a day later
    register(genesis_env, es_book(genesis_env))
    run_member(genesis_env, runs_dir, a=1, root="ES", trades=daily_trades(len(DAYS), [100]))
    late = [T(day=i, entry=1, exit=3, net=10) for i in range(len(DAYS))]  # open while member 1 is
    run_member(genesis_env, runs_dir, a=2, root="ES", trades=late)
    firms = small_cap_firms(tmp_path)
    # Act
    out = book_report(genesis_env.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None, firms_dir=firms)
    # Assert
    assert out["cap"]["cap_units"] == 10 and out["cap"]["account"] == "topstep/combine_xfa_standard_50k"
    assert out["capped"]["net_cents"] == 100 * len(DAYS) and out["capped"]["skipped_by_member"] == [
        0,
        len(DAYS),
    ]
    assert out["uncapped"]["net_cents"] == 110 * len(DAYS)
    assert out["cap"]["eval_breach"] == {"limit": 1, "contracts": 2}


def test_the_prop_monte_carlo_runs_on_the_pooled_book_under_its_account(book: Env, runs_dir: Path) -> None:
    out = book_report(book.config, BOOK_ID, runs_dir, prop_mc=200, prop_seed=7)
    rows = out["prop"]
    assert isinstance(rows, list) and len(rows) == 1
    assert rows[0]["firm"] == "topstep" and rows[0]["plan"] == "combine_xfa_standard_50k"
    assert rows[0]["status"] == "ok" and rows[0]["n_paths"] == 200 and rows[0]["seed"] == 7
    assert 0.0 <= rows[0]["p_pass"] <= 1.0
    assert out["cap"]["eval_breach"] is None and out["cap"]["funded_breach"] is None


def test_prop_mc_without_a_seed_is_refused(book: Env, runs_dir: Path) -> None:
    with pytest.raises(BookRefused):
        book_report(book.config, BOOK_ID, runs_dir, prop_mc=100, prop_seed=None)


def test_a_book_with_a_member_missing_is_refused_as_incomplete(genesis_env: Env, runs_dir: Path) -> None:
    register(genesis_env)
    run_member(genesis_env, runs_dir, a=1, trades=daily_trades(len(DAYS), [1]))
    with pytest.raises(BookIncomplete):
        book_report(genesis_env.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)


def test_a_run_folder_that_differs_from_its_result_record_is_refused(book: Env, runs_dir: Path) -> None:
    run_id = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)["run_ids"][0]
    (runs_dir / run_id / "trades.parquet").write_bytes(b"changed")
    with pytest.raises(BookRefused) as info:
        book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    assert info.value.code == ARTIFACT_MISMATCH


def test_a_result_record_without_hashes_is_refused_for_a_book(genesis_env: Env, runs_dir: Path) -> None:
    register(genesis_env)
    run_member(genesis_env, runs_dir, a=1, trades=daily_trades(len(DAYS), [1]), hashes=False)
    run_member(genesis_env, runs_dir, a=2, trades=daily_trades(len(DAYS), [1]))
    with pytest.raises(BookRefused) as info:
        book_report(genesis_env.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    assert info.value.code == ARTIFACT_UNCHECKED


def test_the_t_of_the_report_is_finite_and_the_window_is_the_books(book: Env, runs_dir: Path) -> None:
    out = book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)
    assert math.isfinite(out["capped"]["t"]) and out["capped"]["t"] == out["gate"]["discovery"]["t"]
    assert WINDOW == ("2025-04-01", "2025-04-30")
