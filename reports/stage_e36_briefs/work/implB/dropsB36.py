"""Implementation B: the three P1.2 record drops (L.d), written from the protocol text.

P1.2: "Record drops (L.d), applied on load, before any feature or label, counted by rule and reported (a
record that meets several rules is counted under each and once in the total, so the overlap of rules 1 and 2
is visible; MathReview N5): (1) records flagged F_SNAPSHOT or F_BAD_TS_RECV; (2) records with ts_event
before 2020-11-30T22:00:00Z or with ts_recv - ts_event above 86,400 s; (3) records whose instrument_id is
not D's ZL front (0.3 ...). Dropping reads ts_event."
"""

from __future__ import annotations

from datetime import UTC, datetime

import numpy as np

F_LAST, F_TOB, F_SNAPSHOT, F_MBP = 1 << 7, 1 << 6, 1 << 5, 1 << 4
F_BAD_TS_RECV, F_MAYBE_BAD_BOOK = 1 << 3, 1 << 2
NS = 1_000_000_000
TS_EVENT_FLOOR_NS = int(datetime(2020, 11, 30, 22, 0, tzinfo=UTC).timestamp()) * NS  # rule (2)
MAX_LAG_NS = 86_400 * NS  # rule (2): "above 86,400 s" (strictly greater)


def drop_masks(arr: np.ndarray, front: int | None) -> dict[str, np.ndarray]:
    """Boolean masks of the three rules (True = the record meets the rule)."""
    flags = arr["flags"].astype(np.int64)
    ts_recv = arr["ts_recv"].astype(np.int64)
    ts_event = arr["ts_event"].astype(np.int64)  # uint64 undefined (2^64-1) reads -1: before the floor
    r1 = (flags & (F_SNAPSHOT | F_BAD_TS_RECV)) != 0
    r2 = (ts_event < TS_EVENT_FLOOR_NS) | ((ts_recv - ts_event) > MAX_LAG_NS)
    if front is None:  # no front known for D: every record fails rule (3)
        r3 = np.ones(len(arr), bool)
    else:
        r3 = arr["instrument_id"].astype(np.int64) != int(front)
    return {"rule1": r1, "rule2": r2, "rule3": r3}


def drop_records(arr: np.ndarray, front: int | None) -> tuple[np.ndarray, dict[str, int]]:
    """Apply P1.2's drops to one trade date's raw records (ts_recv order kept). Counts: each rule, the
    pairwise overlaps, the total dropped (a record once) and the kept count."""
    m = drop_masks(arr, front)
    drop = m["rule1"] | m["rule2"] | m["rule3"]
    counts = {"records": int(len(arr)), "rule1": int(m["rule1"].sum()), "rule2": int(m["rule2"].sum()),
              "rule3": int(m["rule3"].sum()), "rule1_and_2": int((m["rule1"] & m["rule2"]).sum()),
              "rule1_and_3": int((m["rule1"] & m["rule3"]).sum()),
              "rule2_and_3": int((m["rule2"] & m["rule3"]).sum()),
              "total_dropped": int(drop.sum()), "kept": int((~drop).sum())}
    return arr[~drop], counts
