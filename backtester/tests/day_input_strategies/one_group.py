"""A strategy with one day-input group. A test fixture, not a trading rule: at a fixed clock it goes with the
sign of a made-up daily number."""

from __future__ import annotations

import numpy as np

SPEC = {
    "hypothesis_id": "one_group",
    "root": "MNQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {
        "column": {"default": "x", "grid": ["x", "y"]},
    },
}

DAY_INPUTS = {
    "table": "derived/day_inputs/one_group.parquet",
    "sha256": "PENDING",
    "groups": [
        {
            "avail": "avail_ns",
            "columns": {
                "keep": [0, 1],
                "s_x": [-2000000, 2000000],
                "s_y": [-2000000, 2000000],
            },
        },
    ],
}

DECISION_CT = 10 * 60  # 10:00 CT
HOLD_MINUTES = 30


def generate(bars, params):
    """The five signal arrays from the clock and the day inputs (bars 0..i decide bar i)."""
    minute = bars["ct_minute"].astype(np.int64)
    n = len(minute)
    signal = bars["in_s_" + params["column"]]
    decide = (minute == DECISION_CT) & (bars["in_keep"] == 1)
    return {
        "entry_long": decide & (signal > 0),
        "entry_short": decide & (signal < 0),
        "exit": (minute >= DECISION_CT + HOLD_MINUTES) & (minute < 17 * 60),
        "stop_ticks": np.zeros(n, dtype=np.int64),
        "target_ticks": np.zeros(n, dtype=np.int64),
    }
