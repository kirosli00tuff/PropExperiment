"""Builders for the day-input tests: DAY_INPUTS specs, hand-built tables written under a
temporary ext-store root, and strategies that read in_<column> arrays. Every value is synthetic."""

from __future__ import annotations

import hashlib
import io
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

import polars as pl

from pfb.engine.strategy import DayInputsSpec, parse_day_inputs

TABLE_REL = "derived/day_inputs/test_table.parquet"
NS_MIN = 60_000_000_000
TWO_GROUPS: list[dict[str, Any]] = [
    {"avail": "a_ns", "columns": {"keep": [0, 1], "r": [-9, 9]}},
    {"avail": "b_ns", "columns": {"s": [0, 5]}},
]


def spec_of(groups: Sequence[Mapping[str, Any]] = TWO_GROUPS, sha: str = "0" * 64,
            table: str = TABLE_REL) -> DayInputsSpec:  # fmt: skip
    return parse_day_inputs({"table": table, "sha256": sha, "groups": [dict(g) for g in groups]})


def rows_frame(rows: Sequence[Mapping[str, Any]], spec: DayInputsSpec) -> pl.DataFrame:
    """A table of the spec's columns: trade_date (Date) and Int64 columns; a key left out is null."""
    data: dict[str, pl.Series] = {
        "trade_date": pl.Series("trade_date", [r["trade_date"] for r in rows], dtype=pl.Date)
    }
    for column in spec.table_columns[1:]:
        data[column] = pl.Series(column, [r.get(column) for r in rows], dtype=pl.Int64)
    return pl.DataFrame(list(data.values()))


def parquet_bytes(frame: pl.DataFrame) -> bytes:
    buffer = io.BytesIO()
    frame.write_parquet(buffer)
    return buffer.getvalue()


def write_table(ext_root: Path, frame: pl.DataFrame | bytes, rel: str = TABLE_REL) -> str:
    """Write the table (a frame as parquet, or raw bytes) under ext_root; returns the sha256 of its bytes."""
    data = frame if isinstance(frame, bytes) else parquet_bytes(frame)
    target = ext_root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def day_int(day: date) -> int:
    return (day - date(1970, 1, 1)).days
