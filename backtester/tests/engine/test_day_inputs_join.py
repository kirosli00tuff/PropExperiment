"""The day-input join, the table checks and the window and closed-window cut
(pfb.engine.dayinputs). Hand-built tables under a temporary day-store root; no bar store, no real table."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from day_inputs_cases import NS_MIN, day_int, parquet_bytes, rows_frame, spec_of, write_table

from pfb.data.windows import ClosedWindow, WindowTable, datetime_to_ns
from pfb.engine.dayinputs import (
    DayInputsSchemaInvalid,
    DayInputsShaMismatch,
    DayInputsShaNotPinned,
    DayInputsTableMissing,
    check_strategy_table,
    join_day_inputs,
    load_day_rows,
    read_table,
    synthetic_rows,
)
from pfb.engine.strategy import DayInputsSpec

D1, D2, D3 = date(2025, 4, 7), date(2025, 4, 8), date(2025, 4, 9)
T0 = 1_744_000_000 * 1_000_000_000  # an arbitrary UTC instant (ns), a whole minute
SPEC = spec_of()


def _bars(days: list[date], per_day: int = 4) -> tuple[np.ndarray, np.ndarray]:
    """trade_day (int32) and ts_event (ns): per_day one-minute bars per day, days one day apart."""
    trade_day = np.repeat(np.array([day_int(d) for d in days], dtype=np.int32), per_day)
    ts = np.array(
        [T0 + (i // per_day) * 1440 * NS_MIN + (i % per_day) * NS_MIN for i in range(len(trade_day))]
    )
    return trade_day, ts.astype(np.int64)


def _close(ts: np.ndarray, i: int) -> int:
    return int(ts[i]) + NS_MIN


def _known_rows(ts: np.ndarray) -> pl.DataFrame:
    return rows_frame(
        [
            # D1: group a available at bar 1's close; group b's availability null (s never served)
            {"trade_date": D1, "a_ns": _close(ts, 1), "keep": 1, "r": 5, "b_ns": None, "s": 3},
            # D2: group a 1 ns after bar 6's close (masked there, seen at bar 7); r null; b at the first open
            {"trade_date": D2, "a_ns": _close(ts, 6) + 1, "keep": 1, "r": None, "b_ns": int(ts[4]), "s": 4},
        ],
        SPEC,
    )  # D3 has no row


# ------------------------------------------------------------------------------- join ----
def test_known_answer_join_gives_exact_in_arrays() -> None:
    # Arrange
    trade_day, ts = _bars([D1, D2, D3])
    # Act
    out = join_day_inputs(_known_rows(ts), SPEC, trade_day, ts, NS_MIN)
    # Assert
    assert sorted(out) == ["in_keep", "in_r", "in_s"]
    assert out["in_keep"].tolist() == [0, 1, 1, 1] + [0, 0, 0, 1] + [0, 0, 0, 0]
    assert out["in_r"].tolist() == [0, 5, 5, 5] + [0, 0, 0, 0] + [0, 0, 0, 0]
    assert out["in_s"].tolist() == [0, 0, 0, 0] + [4, 4, 4, 4] + [0, 0, 0, 0]
    assert all(a.dtype == np.int64 for a in out.values())


def test_availability_after_the_decision_bar_close_is_masked_there_and_seen_later() -> None:
    # Arrange: availability exactly at bar 2's close is seen at bar 2; one ns later only at bar 3
    trade_day, ts = _bars([D1])
    at_close = rows_frame([{"trade_date": D1, "a_ns": _close(ts, 2), "keep": 1, "r": 7}], SPEC)
    after = rows_frame([{"trade_date": D1, "a_ns": _close(ts, 2) + 1, "keep": 1, "r": 7}], SPEC)
    # Act
    seen = join_day_inputs(at_close, SPEC, trade_day, ts, NS_MIN)["in_r"].tolist()
    late = join_day_inputs(after, SPEC, trade_day, ts, NS_MIN)["in_r"].tolist()
    # Assert
    assert seen == [0, 0, 7, 7]
    assert late == [0, 0, 0, 7]


def test_a_missing_day_is_zero_never_the_previous_day_value() -> None:
    trade_day, ts = _bars([D1, D2])
    rows = rows_frame([{"trade_date": D1, "a_ns": int(ts[0]), "keep": 1, "r": -3}], SPEC)
    out = join_day_inputs(rows, SPEC, trade_day, ts, NS_MIN)
    assert out["in_r"].tolist() == [-3, -3, -3, -3, 0, 0, 0, 0]
    assert out["in_keep"].tolist() == [1, 1, 1, 1, 0, 0, 0, 0]


def test_null_value_and_null_availability_are_zero() -> None:
    trade_day, ts = _bars([D1, D2])
    rows = rows_frame(
        [
            {"trade_date": D1, "a_ns": int(ts[0]), "keep": None, "r": 2, "b_ns": int(ts[0]), "s": None},
            {"trade_date": D2, "a_ns": None, "keep": 1, "r": 2, "b_ns": int(ts[4]), "s": 1},
        ],
        SPEC,
    )
    out = join_day_inputs(rows, SPEC, trade_day, ts, NS_MIN)
    assert out["in_keep"].tolist() == [0] * 8
    assert out["in_r"].tolist() == [2, 2, 2, 2, 0, 0, 0, 0]
    assert out["in_s"].tolist() == [0, 0, 0, 0, 1, 1, 1, 1]


def test_join_of_no_rows_is_all_zero_and_refuses_unsorted_rows() -> None:
    trade_day, ts = _bars([D1])
    empty = rows_frame([], SPEC)
    assert all(not a.any() for a in join_day_inputs(empty, SPEC, trade_day, ts, NS_MIN).values())
    unsorted = rows_frame([{"trade_date": D2}, {"trade_date": D1}], SPEC)
    with pytest.raises(DayInputsSchemaInvalid):
        join_day_inputs(unsorted, SPEC, trade_day, ts, NS_MIN)
    with pytest.raises(DayInputsSchemaInvalid):
        join_day_inputs(rows_frame([{"trade_date": None}], SPEC), SPEC, trade_day, ts, NS_MIN)


def test_the_join_of_a_prefix_is_the_prefix_of_the_join() -> None:
    trade_day, ts = _bars([D1, D2, D3])
    rows = _known_rows(ts)
    full = join_day_inputs(rows, SPEC, trade_day, ts, NS_MIN)
    for k in range(1, len(ts)):
        part = join_day_inputs(rows, SPEC, trade_day[:k], ts[:k], NS_MIN)
        assert all(np.array_equal(part[c], full[c][:k]) for c in full)


# ------------------------------------------------------------------------- the table ----
def _pinned(ext_root: Path, frame: pl.DataFrame | bytes) -> DayInputsSpec:
    return spec_of(sha=write_table(ext_root, frame))


def _good_frame() -> pl.DataFrame:
    return rows_frame([{"trade_date": D1, "a_ns": 1, "keep": 1, "r": 1, "b_ns": 2, "s": 0}], SPEC)


def test_a_matching_table_reads_back_in_declared_column_order(tmp_path: Path) -> None:
    frame = _good_frame().select("s", "b_ns", "r", "keep", "a_ns", "trade_date")  # any stored order
    spec = _pinned(tmp_path, frame)
    assert read_table(spec, tmp_path).columns == list(SPEC.table_columns)
    assert check_strategy_table(type("S", (), {"day_inputs": spec})(), lambda: tmp_path) == spec.sha256


def test_a_pending_pin_is_refused_before_the_root_is_asked(tmp_path: Path) -> None:
    def no_root() -> Path:
        raise AssertionError("the root must not be asked for")

    strategy = type("S", (), {"day_inputs": spec_of(sha="PENDING: not built")})()
    with pytest.raises(DayInputsShaNotPinned):
        check_strategy_table(strategy, no_root)


def test_missing_table_and_unavailable_root_are_table_missing(tmp_path: Path) -> None:
    with pytest.raises(DayInputsTableMissing):
        read_table(spec_of(sha="a" * 64), tmp_path)

    def broken() -> Path:
        from pfb.data.daystore import DayStoreError

        raise DayStoreError("no [day_store] root")

    with pytest.raises(DayInputsTableMissing, match="day-store root"):
        check_strategy_table(type("S", (), {"day_inputs": spec_of(sha="a" * 64)})(), broken)


def test_a_sha_mismatch_is_refused(tmp_path: Path) -> None:
    spec = _pinned(tmp_path, _good_frame())
    write_table(tmp_path, _good_frame().with_columns(pl.lit(9, dtype=pl.Int64).alias("r")))
    with pytest.raises(DayInputsShaMismatch):
        read_table(spec, tmp_path)


@pytest.mark.parametrize(
    "frame",
    [
        _good_frame().with_columns(pl.lit(1, dtype=pl.Int64).alias("extra")),  # an undeclared column
        _good_frame().drop("s"),  # a declared column missing
        _good_frame().with_columns(pl.col("r").cast(pl.Int32)),  # a value column not Int64
        _good_frame().with_columns(pl.col("a_ns").cast(pl.Float64)),  # an availability column not Int64
        _good_frame().with_columns(pl.col("trade_date").cast(pl.Datetime("ns"))),  # trade_date not Date
        pl.concat([_good_frame(), _good_frame()]),  # trade_date repeated
        b"not a parquet file",
    ],
)
def test_a_bad_schema_is_refused(tmp_path: Path, frame: pl.DataFrame | bytes) -> None:
    spec = _pinned(tmp_path, frame)
    with pytest.raises(DayInputsSchemaInvalid):
        read_table(spec, tmp_path)


def test_a_table_path_escaping_the_root_through_a_link_is_refused(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    sha = write_table(outside, _good_frame())
    root = tmp_path / "root"
    (root / "derived").mkdir(parents=True)
    (root / "derived" / "day_inputs").symlink_to(outside / "derived" / "day_inputs")
    with pytest.raises(DayInputsTableMissing, match="ext store"):
        read_table(spec_of(sha=sha), root)


# ---------------------------------------------------------- window and closed windows ----
def _windows() -> WindowTable:
    start = datetime_to_ns(datetime(2025, 4, 9, 22, 0, tzinfo=UTC))
    closed = (
        ClosedWindow("by_label", ("NG",), D2, D2, 1, 2, "sealed holdout"),
        ClosedWindow("by_time", ("NG",), date(2030, 1, 1), date(2030, 1, 2), start, start + 3600 * 10**9,
                     "embargo"),
        ClosedWindow("other_root", ("ZS",), D1, date(2025, 4, 30), 1, 2, "sealed test window"),
    )  # fmt: skip
    return WindowTable(windows=closed, sha256="0" * 64)


def test_rows_outside_the_window_and_closed_rows_never_reach_the_arrays(tmp_path: Path) -> None:
    # Arrange: D1 open; D2 closed by its label; D3's group-b availability lies in a closed UTC range; one row
    # before and one after the run's window; each closed or outside row carries a value seen nowhere else
    in_closed_time = datetime_to_ns(datetime(2025, 4, 9, 22, 30, tzinfo=UTC))
    frame = rows_frame(
        [
            {"trade_date": date(2025, 4, 4), "a_ns": 0, "keep": 1, "r": 901, "b_ns": 0, "s": 901},
            {"trade_date": D1, "a_ns": 0, "keep": 1, "r": 1, "b_ns": None, "s": 1},
            {"trade_date": D2, "a_ns": 0, "keep": 1, "r": 902, "b_ns": 0, "s": 902},
            {"trade_date": D3, "a_ns": None, "keep": 1, "r": 903, "b_ns": in_closed_time, "s": 903},
            {"trade_date": date(2025, 4, 10), "a_ns": 0, "keep": 1, "r": 904, "b_ns": 0, "s": 904},
        ],
        SPEC,
    )
    spec = _pinned(tmp_path, frame)
    # Act
    rows = load_day_rows(spec, ext_root=tmp_path, root="NG", first=D1, last=D3, windows=_windows())
    trade_day, ts = _bars([date(2025, 4, 4), D1, D2, D3, date(2025, 4, 10)])
    joined = join_day_inputs(rows, spec, trade_day, ts, NS_MIN)
    # Assert
    assert rows["trade_date"].to_list() == [D1]
    assert set(rows["r"].to_list()) == {1}
    assert all(not np.isin(a, [901, 902, 903, 904]).any() for a in joined.values())
    other = load_day_rows(spec, ext_root=tmp_path, root="ZS", first=D1, last=D3, windows=_windows())
    assert other.height == 0  # the ZS window's labels close every row of its root


# ----------------------------------------------------------------------- synthetic rows ----
def test_synthetic_rows_are_seeded_inside_the_day_and_the_ranges() -> None:
    trade_day, ts = _bars([D1, D2, D3], per_day=30)
    spec = spec_of([{"avail": "a_ns", "columns": {"keep": [0, 1], "r": [-9, 9]}}])
    a = synthetic_rows(spec, trade_day, ts, NS_MIN, seed=3)
    assert a.equals(synthetic_rows(spec, trade_day, ts, NS_MIN, seed=3))
    assert not a.equals(synthetic_rows(spec, trade_day, ts, NS_MIN, seed=4))
    assert a.columns == list(spec.table_columns) and a["trade_date"].to_list() == [D1, D2, D3]
    for i, avail in enumerate(a["a_ns"].to_list()):
        lo, hi = int(ts[i * 30]), int(ts[i * 30 + 29]) + NS_MIN
        assert avail is None or lo <= avail <= hi
    assert set(a["keep"].to_list()) <= {0, 1} and all(-9 <= v <= 9 for v in a["r"].to_list())


def test_synthetic_availability_is_null_about_one_day_in_ten() -> None:
    trade_day, ts = _bars([date(2025, 1, 1) + timedelta(days=i) for i in range(2000)], 2)
    rows = synthetic_rows(spec_of(), trade_day, ts, NS_MIN, seed=0)
    for column in ("a_ns", "b_ns"):
        assert 140 <= rows[column].null_count() <= 260
    assert parquet_bytes(rows)  # a writable table of the declared schema
