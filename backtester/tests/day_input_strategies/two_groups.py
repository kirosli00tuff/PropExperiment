"""A strategy with two day-input groups. A test fixture, not a trading rule: at a fixed clock it goes with the
sign of a made-up daily number."""

from __future__ import annotations

import numpy as np

SPEC = {
    "hypothesis_id": "two_groups",
    "root": "MNQ",
    "bar_minutes": 1,
    "session": "globex",
    "contracts": 1,
    "params": {
        "source": {"default": "a", "grid": ["a", "b"]},
        "column": {"default": "x", "grid": ["x", "y"]},
    },
}

DAY_INPUTS = {
    "table": "derived/day_inputs/two_groups.parquet",
    "sha256": "PENDING",
    "groups": [
        {
            "avail": "avail_a_ns",
            "columns": {
                "keep_a": [0, 1],
                "r_a_x": [-20000, 20000],
                "r_a_y": [-20000, 20000],
            },
        },
        {
            "avail": "avail_b_ns",
            "columns": {
                "keep_b": [0, 1],
                "r_b_x": [-20000, 20000],
                "r_b_y": [-20000, 20000],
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
    signal = bars["in_r_" + params["source"] + "_" + params["column"]]
    decide = (minute == DECISION_CT) & (bars["in_keep_" + params["source"]] == 1)
    return {
        "entry_long": decide & (signal > 0),
        "entry_short": decide & (signal < 0),
        "exit": (minute >= DECISION_CT + HOLD_MINUTES) & (minute < 17 * 60),
        "stop_ticks": np.zeros(n, dtype=np.int64),
        "target_ticks": np.zeros(n, dtype=np.int64),
    }
