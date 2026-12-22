"""GET /runs/{id}/bars. A synthetic run's bars are regenerated from its seed and
aggregated with OHLC kept right; a real-data run is checked against the window table before any bar reader is
called (closed: 403 WindowClosed; not open on disk: 403 WindowUnknown), and an open one goes through the bar
reader (a fake here: no store is opened in tests)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

import polars as pl
import pytest
from api_env import CLOSED_INSIDE, OPEN_INSIDE, ROOT, ApiEnv, make_client  # pyright: ignore[reportMissingImports]

from pfb.api import bars
from pfb.api.common import KnownRun
from pfb.engine.synthetic import DEFAULT_SYNTHETIC_FIRST, DEFAULT_SYNTHETIC_LAST, synthetic_frame
from pfb.registry.api import read_state

NS_PER_MINUTE = 60_000_000_000


def _expected(frame: pl.DataFrame, minutes: int) -> list[dict[str, int]]:
    step = minutes * NS_PER_MINUTE
    rows: dict[int, dict[str, int]] = {}
    for ts, o, h, low, c in (
        frame.select("ts_event", "open", "high", "low", "close").sort("ts_event").iter_rows()
    ):
        key = (ts // step) * step // 1_000_000_000
        if key not in rows:
            rows[key] = {"t": key, "o": o, "h": h, "l": low, "c": c}
        else:
            row = rows[key]
            row["h"], row["l"], row["c"] = max(row["h"], h), min(row["l"], low), c
    return list(rows.values())


def test_aggregate_keeps_open_high_low_close() -> None:
    # Arrange: four one-minute bars in two 2-minute buckets, out of order on input
    base = 1_700_000_000 * 1_000_000_000 - (1_700_000_000 * 1_000_000_000) % (2 * NS_PER_MINUTE)
    frame = pl.DataFrame(
        {
            "ts_event": [base + NS_PER_MINUTE, base, base + 2 * NS_PER_MINUTE, base + 3 * NS_PER_MINUTE],
            "open": [12, 10, 20, 22],
            "high": [15, 11, 25, 23],
            "low": [9, 8, 19, 18],
            "close": [13, 12, 21, 20],
        }
    )
    # Act
    minutes, out = bars.aggregate(frame, max_bars=2)
    # Assert
    assert minutes == 2
    assert out.to_dicts() == [
        {"t": base // 1_000_000_000, "o": 10, "h": 15, "l": 8, "c": 13},
        {"t": (base + 2 * NS_PER_MINUTE) // 1_000_000_000, "o": 20, "h": 25, "l": 18, "c": 20},
    ]


def test_synthetic_bars_are_the_regenerated_frame_aggregated(client: Any, api_env: ApiEnv) -> None:
    # Arrange
    seed = int(read_state(api_env.env.config).begun[api_env.run_id]["seed"])
    frame = synthetic_frame(ROOT, DEFAULT_SYNTHETIC_FIRST, DEFAULT_SYNTHETIC_LAST, seed=seed)
    # Act
    small = client.get(f"/api/v1/runs/{api_env.run_id}/bars", params={"max_bars": 300}).json()
    full = client.get(f"/api/v1/runs/{api_env.run_id}/bars", params={"max_bars": 5000}).json()
    # Assert
    assert small["root"] == ROOT and small["source_bar_minutes"] == 1
    assert len(small["bars"]) <= 300 < frame.height
    assert small["bars"] == _expected(frame, small["bar_minutes"])
    assert full["bars"] == _expected(frame, full["bar_minutes"])
    assert all(isinstance(b["o"], int) for b in small["bars"])
    assert small["first"] == DEFAULT_SYNTHETIC_FIRST.isoformat()
    assert len(small["fills"]) == 2 * api_env.cli_json["trades"]
    assert {f["kind"] for f in small["fills"]} <= {"entry", "exit"}
    assert all((f["net_cents"] is None) == (f["kind"] == "entry") for f in small["fills"])


def test_a_time_range_narrows_bars_and_fills(client: Any, api_env: ApiEnv) -> None:
    # Arrange
    start, end = "2025-04-07T13:30:00Z", "2025-04-07T20:00:00Z"
    # Act
    body = client.get(f"/api/v1/runs/{api_env.run_id}/bars", params={"start": start, "end": end}).json()
    reversed_range = client.get(f"/api/v1/runs/{api_env.run_id}/bars", params={"start": end, "end": start})
    # Assert
    lo, hi = (int(datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp()) for t in (start, end))
    assert body["bars"] and all(lo <= b["t"] <= hi for b in body["bars"])
    assert all(lo <= f["t"] <= hi for f in body["fills"])
    assert reversed_range.status_code == 422


def _real_run(api_env: ApiEnv, first: date, last: date) -> Any:
    def fake(_state: Any, run_id: str) -> KnownRun:
        begin = {"kind": "trial", "root": ROOT, "first": first.isoformat(), "last": last.isoformat()}
        return KnownRun(run_id, begin, api_env.config.runs_dir / run_id, None)  # type: ignore[arg-type]

    return fake


@pytest.mark.parametrize(
    ("span", "code"),
    [(CLOSED_INSIDE, "WindowClosed"), ((date(2010, 7, 1), date(2010, 7, 9)), "WindowUnknown")],
)
def test_a_real_run_outside_an_open_window_is_403_before_any_read(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch, span: tuple[date, date], code: str
) -> None:
    # Arrange
    calls: list[Any] = []
    monkeypatch.setattr(bars, "known_run", _real_run(api_env, *span))
    # Act
    with make_client(api_env, gateway_fn=lambda *a: calls.append(a)) as test_client:
        response = test_client.get("/api/v1/runs/trial-crafted/bars")
    # Assert
    assert response.status_code == 403
    assert response.json()["error"]["code"] == code
    assert calls == []


def test_a_real_run_inside_an_open_window_reads_through_the_bar_reader(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    calls: list[tuple[str, date, date]] = []

    def reader(root: str, first: date, last: date) -> pl.DataFrame:
        calls.append((root, first, last))
        return synthetic_frame(root, DEFAULT_SYNTHETIC_FIRST, DEFAULT_SYNTHETIC_LAST, seed=3)

    monkeypatch.setattr(bars, "known_run", _real_run(api_env, *OPEN_INSIDE))
    # Act
    with make_client(api_env, gateway_fn=reader) as test_client:
        response = test_client.get("/api/v1/runs/trial-crafted/bars")
    # Assert
    assert response.status_code == 200
    assert calls == [(ROOT, *OPEN_INSIDE)]
    assert response.json()["first"] == OPEN_INSIDE[0].isoformat()
