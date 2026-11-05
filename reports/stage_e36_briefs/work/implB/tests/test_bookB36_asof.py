"""Hand cases for P0.3's book: updates, bad batches (FA-4), as-of states and mids (implementation B)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookB36 as bk  # noqa: E402
from synthB36 import TICK, rec  # noqa: E402

S = 1_000_000_000


def test_asof_mid_uses_last_update_per_ts_and_per_batch_bad_mark() -> None:
    r = rec([
        dict(ts=10 * S, bid=100, ask=101, bq=5, aq=6),                     # update 0: valid, mid 100.5
        dict(ts=20 * S, bid=100, ask=102, bq=5, aq=6, last=False, bad=True),  # batch 1 record (bad flag)
        dict(ts=20 * S, bid=101, ask=102, bq=5, aq=6),                     # update 1: bad (flag in batch)
        dict(ts=30 * S, bid=101, ask=101, bq=5, aq=6),                     # update 2: locked -> no mid
        dict(ts=40 * S, bid=None, ask=103, aq=6),                          # update 3: one-sided -> no mid
        dict(ts=50 * S, bid=102, ask=103, bq=1, aq=1),                     # update 4 (same ts as 5)
        dict(ts=50 * S, bid=99, ask=104, bq=1, aq=1),                      # update 5: the as-of state at 50 s
    ])
    st = bk.build_stream(r)
    assert st.counts["updates"] == 6 and st.counts["bad_updates"] == 1
    s = bk.AsOfStates.of(st)
    u = np.array([5, 10, 15, 20, 25, 30, 40, 50, 60], np.int64) * S
    m2, ok = s.mid2(u, front=1)
    assert ok.tolist() == [False, True, True, False, False, False, False, True, True]
    assert m2[1] == 201 * TICK and m2[2] == 201 * TICK  # (100 + 101) in 1e-9 units
    assert m2[7] == (99 + 104) * TICK  # the last update at ts 50 s, not the first
    _, ok_other = s.mid2(u, front=2)  # a state of another instrument_id is not D's book
    assert not ok_other.any()


def test_bad_mark_clears_at_next_f_last() -> None:
    r = rec([
        dict(ts=1 * S, bid=100, ask=101, bq=1, aq=1, bad=True),  # bad update
        dict(ts=2 * S, bid=100, ask=101, bq=1, aq=1),            # next batch: good again (per update)
    ])
    s = bk.AsOfStates.of(bk.build_stream(r))
    _, ok = s.mid2(np.array([1 * S, 2 * S]), front=1)
    assert ok.tolist() == [False, True]
