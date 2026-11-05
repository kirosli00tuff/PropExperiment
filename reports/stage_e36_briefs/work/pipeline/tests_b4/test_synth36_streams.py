"""Tests of the E.36 B4 synthetic generator (synth_streams36), its hand-value oracle for labels (oracle_labels36)
and the canonical run's outcome files. Synthetic data only; calendars are read for dates and fronts only."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(PIPE), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36  # noqa: E402,F401
import data36  # noqa: E402
import synth_streams36 as ss  # noqa: E402
import synth_source36 as src  # noqa: E402
import oracle_labels36 as ol  # noqa: E402

CANON_SEED = 3602
CANON = src.OUT / str(CANON_SEED)


def _day(k_t: int, seed: int = 11) -> tuple[np.ndarray, dict]:
    day = ss.TARGETS[k_t]
    k_all = ss.ALL_DATES.index(day)
    op = src.opens(seed)[day]
    wins = ss._label_windows(day, k_t, src.limits_abs(day, op))
    ep = ss.episodes_for(day, k_all, k_t, np.random.default_rng(seed * 1000 + k_all))
    return ss.ZLDay(day, k_all, seed * 100_003 + k_all, op["ZL"], wins, ep).run()


# ------------------------------------------------------------------ dates and fronts ----
def test_dates_and_fronts_match_both_calendars() -> None:
    import cal36

    if str(IMPLB) not in sys.path:
        sys.path.insert(0, str(IMPLB))
    import labB36_cal as cb
    from datetime import date

    td = [d.isoformat() for d in cal36.trade_dates()]
    lo, hi = td.index(ss.ALL_DATES[0]), td.index(ss.ALL_DATES[-1])
    assert tuple(td[lo:hi + 1]) == ss.ALL_DATES  # consecutive real trade dates
    oof = {d.isoformat() for d in cal36.oof_dates()}
    assert set(ss.TARGETS) <= oof
    for d in ss.ALL_DATES:
        assert cal36.zl_front(d) == ss.front_of(d) == cb.zl_front(date.fromisoformat(d))
    assert cal36.excluded("2023-02-16")[0] and cal36.excluded("2023-02-17")[0]


# ------------------------------------------------------------------ record structure ----
def test_stream_order_batches_and_ts_event() -> None:
    arr, _ = _day(9)
    assert arr.dtype == data36.MBP1_SPLIT
    assert bool(np.all(np.diff(arr["ts_recv"]) >= 0))
    assert arr["flags"][-1] & ss.F_LAST
    last = (arr["flags"] & ss.F_LAST) != 0
    starts = np.concatenate([[0], np.flatnonzero(last)[:-1] + 1])
    te = arr["ts_event"]
    mixed = np.count_nonzero(np.minimum.reduceat(te, starts) != np.maximum.reduceat(te, starts))
    assert mixed == 0  # one ts_event per batch (target 9 has no planted rule-2 record)
    lo, hi = ss.ct_ns(ss.TARGETS[9], 8, 30), ss.ct_ns(ss.TARGETS[9], 13, 20)
    day_share = np.count_nonzero((arr["ts_recv"] >= lo) & (arr["ts_recv"] < hi)) / len(arr)
    assert 0.6 < day_share < 0.8  # data facts 3: 131,302 of 188,782 (0.70)


def test_action_shares_and_flags_follow_the_data_facts() -> None:
    arr, _ = _day(20)
    n = len(arr)
    share = {chr(a): np.count_nonzero(arr["action"] == a) / n for a in (ss.A_, ss.C_, ss.M_, ss.T_, ss.F_)}
    assert 0.38 < share["A"] < 0.47 and 0.34 < share["C"] < 0.44 and 0.05 < share["M"] < 0.11
    assert 0.08 < share["T"] < 0.13 and 0.0003 < share["F"] < 0.003
    assert 0.83 < np.count_nonzero(arr["flags"] & ss.F_LAST) / n < 0.95  # data facts 2: 0.90
    t = arr["action"] == ss.T_
    sides = {chr(s): np.count_nonzero(t & (arr["side"] == s)) for s in (ss.SA, ss.SB, ss.SN)}
    assert min(sides.values()) > 0
    assert 0.0005 < np.count_nonzero(arr["ts_event"] > arr["ts_recv"]) / n < 0.003  # 0.146 %
    assert 120_000 < n < 260_000  # data facts 3: median 188,782, p5-p95 129,857-273,153


def test_planted_drop_rule_records_and_batch_reformation() -> None:
    """Each P1.2 rule removes its planted records; after the drops, the front C record whose batch end was the
    other-id record (target 9) and the A record whose batch end was the rule-2 record (target 12) join the next
    batch (batches are formed on the kept stream: READING LabelCoder-1, LabelCoder2-2)."""
    arr9, _ = _day(9)
    front = ss.front_of(ss.TARGETS[9])
    kept, counts = data36.drop_records(arr9, ss.TARGETS[9], front=front)
    assert counts["rule1_snapshot"] >= 1 and counts["rule3"] >= 1
    other = np.flatnonzero(arr9["instrument_id"] == ss.OTHER_IID)
    inside = [j for j in other if j > 0 and arr9["instrument_id"][j - 1] == front
              and not arr9["flags"][j - 1] & ss.F_LAST and arr9["ts_recv"][j - 1] == arr9["ts_recv"][j]]
    assert len(inside) == 1
    arr12, _ = _day(12)
    late = np.flatnonzero(arr12["ts_recv"] - arr12["ts_event"] > 86_400 * ss.NS)
    assert len(late) == 1 and arr12["flags"][late[0]] & ss.F_LAST
    assert not arr12["flags"][late[0] - 1] & ss.F_LAST
    _, c12 = data36.drop_records(arr12, ss.TARGETS[12], front=ss.front_of(ss.TARGETS[12]))
    assert c12["rule2_delta_over_86400s"] == 1
    arr20, _ = _day(20)
    _, c20 = data36.drop_records(arr20, ss.TARGETS[20], front=ss.front_of(ss.TARGETS[20]))
    assert c20["rule2_ts_event_before_seal_end"] == 1


def test_planted_label_steps_are_the_only_price_updates_in_their_window() -> None:
    arr, info = _day(1)
    w = next(p for p in info["plants"] if p["name"] == "LP1")
    m = arr[(arr["ts_recv"] >= w["lo"]) & (arr["ts_recv"] < w["hi"]) & ((arr["flags"] & ss.F_LAST) != 0)]
    px = m["bid_px_00"] // ss.TICK["ZL"]
    changes = m["ts_recv"][np.flatnonzero(np.diff(px)) + 1]
    step_ts = {s["ts"] for s in w["steps"]}
    assert set(changes.tolist()) <= step_ts and len(step_ts) == len(w["steps"])


# ------------------------------------------------------------------ the label oracle on hand cases ----
def _p(*steps: tuple) -> ol.Path:
    return ol.Path([{"ts": ts, "bid": b, "ask": a, "bad": bad} for ts, b, a, bad in steps])


T0 = 1_000 * ol.NS * 3600  # an arbitrary instant (ns)


def test_oracle_fh_up_move_by_hand() -> None:
    path = _p((T0 - 60 * ol.NS, 100, 101, False), (T0 + 120 * ol.NS, 109, 110, False))
    r = ol.hand_row(path, "F15", T0, sigma=5.5, limits=None, session_end=T0 + 3 * 3600 * ol.NS)
    assert r["n_long"] == 109 - 101 - 0.88 and r["n_short"] == 100 - 110 - 0.88 and r["y"] == 1
    assert r["long_entry_ns"] == T0 + ol.NS and r["long_exit_ns"] == T0 + ol.NS + 15 * ol.MIN_NS
    assert r["mid_move"] == 9.0 and r["span_end_ns"] == T0 + ol.NS + 15 * ol.MIN_NS


def test_oracle_tb_barrier_and_fallback_by_hand() -> None:
    b = 5.5 * math.sqrt(15)  # 21.30 ticks
    path = _p((T0 - 60 * ol.NS, 100, 101, False), (T0 + 300 * ol.NS, 150, 151, True),
              (T0 + 301 * ol.NS, 122, 123, False))
    r = ol.hand_row(path, "T15", T0, sigma=5.5, limits=None, session_end=T0 + 3 * 3600 * ol.NS)
    assert (122 + 123) - (100 + 101) >= 2 * b and (150 + 151) - (100 + 101) >= 2 * b
    assert not r["row_ok"] and r["y"] == 0  # the bad update lies in the span: the row is removed (rule 5)
    # the side outcome ignores the bad update: the barrier is the good update at +301 s, exit at tau + L
    assert r["long_made"] and r["long_exit_ns"] == T0 + 302 * ol.NS and r["long_net"] == 122 - 101 - 0.88
    path2 = _p((T0 - 60 * ol.NS, 100, 101, False), (T0 + 500 * ol.MS, 100, None, False),
               (T0 + 2_500 * ol.MS, 100, 102, False))
    r2 = ol.hand_row(path2, "F15", T0, sigma=5.5, limits=None, session_end=T0 + 3 * 3600 * ol.NS)
    assert r2["entry_ok"] and not r2["row_ok"] and r2["long_flags"] == 1
    assert r2["long_entry_ns"] == T0 + 2_500 * ol.MS and r2["long_net"] == 100 - 102 - 0.88


def test_oracle_exit_marks_by_hand() -> None:
    end = T0 + 20 * ol.MIN_NS
    path = _p((T0 - 60 * ol.NS, 100, 101, False), (T0 + 10 * ol.MIN_NS, None, 101, False))
    r = ol.hand_row(path, "F15", T0, sigma=5.5, limits=(400, 50), session_end=end)
    assert r["long_flags"] == 6 and r["long_net"] == 50 - 101 - 0.88 and r["long_exit_ns"] == end
    r2 = ol.hand_row(path, "F15", T0, sigma=5.5, limits=None, session_end=end)
    assert r2["long_flags"] == 10 and r2["long_net"] == 100 - 101 - 0.88


def test_oracle_limit_band_exact() -> None:
    hl, ll = 6140, 5550  # 0.02 c = 0.02 x 5845 = 116.9 -> band from 6023.1
    assert ol.near_limit(2 * 6024, (hl, ll)) and not ol.near_limit(2 * 6023, (hl, ll))


# ------------------------------------------------------------------ the canonical run ----
@pytest.mark.skipif(not (CANON / "labels_summary.json").is_file(), reason="canonical synthetic run not built")
def test_canonical_run_labels_agree_and_plants_match() -> None:
    s = json.loads((CANON / "labels_summary.json").read_text())
    assert all(not v for v in s["disagreeing_cells_by_column"].values())
    assert not s["missing"] and not s["schema_differences"] and s["t_ns_grid_violations"] == 0
    p = json.loads((CANON / "plants_labels.json").read_text())
    assert sum(v["mismatches"] for w in p["windows"].values() for v in w.values()) == 0
    assert sum(v["cells_checked"] for w in p["windows"].values() for v in w.values()) > 20_000
    for d, res in p["release_dates"].items():
        assert all(v["hit_but_entry_ok"] == 0 and v["hit_but_row_ok"] == 0 for v in res.values()), d
    for d, res in p["excluded_dates"].items():
        assert all(v == 0 for v in res.values()), d
