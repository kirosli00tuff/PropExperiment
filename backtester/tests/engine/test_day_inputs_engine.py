"""DAY_INPUTS at load, the bars helpers carrying in_<column>, simulate with day rows (exact
trades), the synthetic paths (look-ahead check and runs of kind synthetic) and the lint. Synthetic bars and
hand-built frames only; no bar store and no real table is read."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from day_inputs_cases import NS_MIN, rows_frame, spec_of
from engine_cases import Bar, frame_of, market_inputs, minute_bars, strategy_of

import pfb.engine.dayinputs as dayinputs_module
from pfb.analysis.spec import SuiteSpec
from pfb.engine.dayinputs import DayInputsWiring, strategy_bars, with_synthetic_inputs
from pfb.engine.lint import lint_source
from pfb.engine.run import run_strategy, simulate
from pfb.engine.strategy import (
    Bars,
    DayInputsInvalid,
    ParamValue,
    Strategy,
    load_strategy,
    make_bars,
    owned_bars,
    parse_day_inputs,
    slice_bars,
    with_day_inputs,
)
from pfb.engine.synthetic import synthetic_bars
from pfb.runner.deps import _lookahead  # pyright: ignore[reportPrivateUsage]

REPO = Path(__file__).resolve().parents[2]
DRAFTS = [
    REPO / "tests" / "day_input_strategies" / "two_groups.py",
    REPO / "tests" / "day_input_strategies" / "one_group.py",
]
REFERENCE = REPO / "strategies" / "reference_breakout.py"
D1, D2 = date(2025, 4, 7), date(2025, 4, 8)
FLAT = [(100 + i, 101 + i, 99 + i, 100 + i) for i in range(8)]
ONE_GROUP = [{"avail": "a_ns", "columns": {"keep": [0, 1], "r": [-9, 9]}}]
GOOD = {"table": "derived/day_inputs/x.parquet", "sha256": "PENDING", "groups": ONE_GROUP}


# ------------------------------------------------------------------------- the shape ----
def _with(**changes: Any) -> dict[str, Any]:
    return {**GOOD, **changes}


@pytest.mark.parametrize(
    "raw",
    [
        None,
        ["table"],
        {k: v for k, v in GOOD.items() if k != "groups"},  # a key missing
        _with(extra=1),  # a key too many
        _with(table="/abs/x.parquet"),
        _with(table="derived/../x.parquet"),
        _with(table="derived//x.parquet"),
        _with(table="derived/x.csv"),
        _with(sha256=123),
        _with(groups=[]),
        _with(groups=[{"avail": "a_ns"}]),
        _with(groups=[{"avail": "a_ns", "columns": {}}]),
        _with(groups=[{"avail": "a_ns", "columns": {"r": [2, 1]}}]),  # lo > hi
        _with(groups=[{"avail": "a_ns", "columns": {"r": [0, 1.5]}}]),  # not an integer
        _with(groups=[{"avail": "a_ns", "columns": {"r": [False, True]}}]),  # bool is not int here
        _with(groups=[{"avail": "a_ns", "columns": {"r": [0, 2**63]}}]),
        _with(groups=[{"avail": "A", "columns": {"r": [0, 1]}}]),  # a name outside [a-z][a-z0-9_]*
        _with(groups=[{"avail": "a_ns", "columns": {"trade_date": [0, 1]}}]),
        _with(groups=[{"avail": "a_ns", "columns": {"a_ns": [0, 1]}}]),
        _with(groups=[*ONE_GROUP, {"avail": "b_ns", "columns": {"r": [0, 1]}}]),  # a column in two groups
        _with(groups=[*ONE_GROUP, {"avail": "a_ns", "columns": {"s": [0, 1]}}]),  # one avail, two groups
    ],
)
def test_a_bad_day_inputs_shape_is_refused(raw: object) -> None:
    with pytest.raises(DayInputsInvalid):
        parse_day_inputs(raw)


def test_a_pending_sha_loads_and_columns_keep_their_declared_order() -> None:
    spec = parse_day_inputs(GOOD)
    assert spec.sha256 == "PENDING" and spec.table_columns == ("trade_date", "a_ns", "keep", "r")
    assert spec.groups[0].columns["r"] == (-9, 9)


def test_load_strategy_parses_day_inputs_and_refuses_a_bad_shape(tmp_path: Path) -> None:
    for draft in DRAFTS:
        assert load_strategy(draft).day_inputs is not None
    assert load_strategy(REFERENCE).day_inputs is None  # a strategy without DAY_INPUTS: as before
    bad = tmp_path / "bad.py"
    bad.write_text(DRAFTS[0].read_text().replace('"groups": [', '"groupz": ['))
    with pytest.raises(DayInputsInvalid):
        load_strategy(bad)


# --------------------------------------------------------------------------- the lint ----
def test_the_lint_accepts_the_day_inputs_constant_and_still_forbids_io() -> None:
    for draft in DRAFTS:
        assert lint_source(draft.read_text()) == []
    base = DRAFTS[1].read_text()
    escapes = {
        "x = open('t.parquet')\n": "builtin_not_allowed",
        "import os\n": "import_not_allowed",
        "y = np.load(DAY_INPUTS['table'])\n": "module_attribute_not_allowed",
        "import polars as pl\nz = pl.read_parquet(DAY_INPUTS['table'])\n": "module_attribute_not_allowed",
    }
    for snippet, rule in escapes.items():
        assert rule in {v.rule for v in lint_source(base + snippet)}, snippet


# ---------------------------------------------------------------------- bars helpers ----
def _plain_bars() -> Bars:
    return make_bars(frame_of(minute_bars(D1, 10, 0, FLAT[:4])))


def test_slice_and_owned_bars_carry_in_arrays_read_only_and_owning() -> None:
    bars = with_day_inputs(_plain_bars(), {"in_r": np.array([1, 2, 3, 4])})
    part = slice_bars(bars, 3)
    owned = owned_bars(part)
    assert part["in_r"].tolist() == [1, 2, 3] and owned["in_r"].tolist() == [1, 2, 3]
    assert owned["in_r"].dtype == np.int64 and not owned["in_r"].flags.writeable
    assert owned["in_r"].base is None and not np.shares_memory(owned["in_r"], bars["in_r"])
    assert set(owned) == {*make_bars(frame_of(minute_bars(D1, 10, 0, FLAT[:1]))), "in_r"}


def test_bars_without_in_arrays_keep_exactly_the_eight_keys() -> None:
    bars = dict(_plain_bars()) | {"junk": np.zeros(4, dtype=np.int64)}
    assert list(slice_bars(bars, 2)) == list(_plain_bars()) == list(owned_bars(bars))


@pytest.mark.parametrize(
    "inputs",
    [{"r": np.zeros(4, dtype=np.int64)}, {"in_r": np.zeros(3, dtype=np.int64)}, {"in_r": np.zeros(4)}],
)
def test_with_day_inputs_refuses_a_bad_array(inputs: dict[str, np.ndarray]) -> None:
    with pytest.raises(ValueError):
        with_day_inputs(_plain_bars(), inputs)


# ------------------------------------------------------------------------- simulate ----
def _first_keep_generate(bars: Bars, params: Mapping[str, ParamValue]) -> dict[str, np.ndarray]:
    """Long at the first bar of a day where in_keep is 1 and in_r > 0; exit at the next bar (causal)."""
    keep, r, day = bars["in_keep"], bars["in_r"], bars["trade_day"]
    n = len(keep)
    first = (keep == 1) & (r > 0)
    if n > 1:
        before = (keep[:-1] == 1) & (day[:-1] == day[1:])
        first = first & np.concatenate((np.zeros(1, dtype=bool), ~before))
    held = np.concatenate((np.zeros(1, dtype=bool), first[:-1])) if n else first
    zeros = np.zeros(n, dtype=np.int64)
    return {"entry_long": first, "entry_short": np.zeros(n, dtype=bool), "exit": held, "stop_ticks": zeros,
            "target_ticks": zeros}  # fmt: skip


def _day_strategy() -> Strategy:
    base = strategy_of(_first_keep_generate)
    return Strategy(base.spec, base.generate, base.sha256, base.path, day_inputs=spec_of(ONE_GROUP))


def _two_days() -> list[Bar]:
    return minute_bars(D1, 10, 0, FLAT[:4]) + minute_bars(D2, 10, 0, FLAT[4:])


def test_simulate_known_answer_trades_from_masked_day_inputs() -> None:
    # Arrange: D1 available at bar 1's close (decide bar 1, fill bar 2, exit flag bar 2, fill bar 3);
    # D2 available only at its last bar's close, where an entry is ignored (session end)
    frame = frame_of(_two_days())
    ts = frame["ts_event"].to_list()
    spec = spec_of(ONE_GROUP)
    rows = rows_frame([{"trade_date": D1, "a_ns": ts[1] + NS_MIN, "keep": 1, "r": 4},
                       {"trade_date": D2, "a_ns": ts[7] + NS_MIN, "keep": 1, "r": 4}], spec)  # fmt: skip
    # Act
    out = simulate(_day_strategy(), frame, {}, market_inputs(frame), seed=7, price_limit_rule=False,
                   day_rows=rows)  # fmt: skip
    # Assert
    trades = out.trades
    assert trades["entry_bar"].to_list() == [2] and trades["exit_bar"].to_list() == [3]
    assert trades["entry_price"].to_list() == [102] and trades["exit_price"].to_list() == [103]
    assert trades["side"].to_list() == [1] and trades["exit_reason"].to_list() == ["SIGNAL"]
    assert out.counters["entry_signals_at_session_end"] == 1


def test_simulate_refuses_day_rows_missing_or_handed_to_a_plain_strategy() -> None:
    frame = frame_of(_two_days())
    rows = rows_frame([], spec_of(ONE_GROUP))
    with pytest.raises(DayInputsWiring):
        simulate(_day_strategy(), frame, {}, market_inputs(frame), seed=1, price_limit_rule=False)
    with pytest.raises(DayInputsWiring):
        strategy_bars(frame, strategy_of(_first_keep_generate), rows)


# --------------------------------------------------------------------- synthetic paths ----
def test_step_one_check_of_each_draft_sees_signals_on_synthetic_day_inputs() -> None:
    for draft in DRAFTS:
        strategy = load_strategy(draft)
        for horizon_params in _grid(strategy):
            assert _lookahead(strategy, horizon_params, 0) == ()  # no "saw no signal" warning


def _grid(strategy: Strategy) -> list[dict[str, ParamValue]]:
    names = list(strategy.spec.params)
    first = {n: strategy.spec.params[n].default for n in names}
    out = [first]
    for name in names:
        out += [first | {name: v} for v in strategy.spec.params[name].grid if v != first[name]]
    return out


def test_with_synthetic_inputs_leaves_a_plain_strategy_bars_unchanged() -> None:
    bars = synthetic_bars("NG", seed=0)
    assert with_synthetic_inputs(bars, load_strategy(REFERENCE), 0) is bars


def test_a_synthetic_run_of_a_draft_never_reads_a_table(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: any table read would ask for the ext-store root
    def no_root() -> Path:
        raise AssertionError("a synthetic run must not read the table")

    monkeypatch.setattr(dayinputs_module, "store_root", no_root)
    suite = SuiteSpec(cost_stress_ticks=(1,), baseline_draws=0, walk_forward_folds=0)
    for draft in DRAFTS:
        # Act
        result = run_strategy(draft, source="synthetic", cost_model="fixed:1", seed=0, suite=suite)
        # Assert: trades on synthetic day inputs; the suite's own generate call (sizing) got them too
        assert result.trades.height > 0
        assert result.summary["suite"]["sizing"] is not None  # type: ignore[index]
