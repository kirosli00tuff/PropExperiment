"""MBP-1 records to book updates (0.3), the P1.2 drops, LT2 and LT4 for implementation B.

Synthetic MBP-1 records use E.33's MBP1_SPLIT layout (data36.load_zl_raw returns it); expected
values are worked out by hand in each test.
"""

from __future__ import annotations

import sys
from datetime import date, time
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import labB36 as lb  # noqa: E402
import labB36_book as bk  # noqa: E402
from lt2_labB36 import lt2_violations  # noqa: E402

MBP1 = np.dtype([
    ("ts_recv", "<i8"), ("ts_event", "<i8"), ("rtype", "u1"), ("publisher_id", "<u2"),
    ("instrument_id", "<u4"), ("action", "u1"), ("side", "u1"), ("depth", "u1"),
    ("price", "<i8"), ("size", "<u4"), ("flags", "u1"), ("ts_in_delta", "<i4"),
    ("sequence", "<u4"), ("bid_px_00", "<i8"), ("ask_px_00", "<i8"), ("bid_sz_00", "<u4"),
    ("ask_sz_00", "<u4"), ("bid_ct_00", "<u4"), ("ask_ct_00", "<u4")])
DAY = date(2022, 3, 25)
S = lb.NS
TICK = 10_000_000  # 0.01 cents/lb in 1e-9 units
FRONT = 4242
UNDEF = bk.UNDEF_PRICE
LAST, BAD, SNAP, BADTS = bk.F_LAST, bk.F_MAYBE_BAD_BOOK, bk.F_SNAPSHOT, bk.F_BAD_TS_RECV


def at(hh: int, mm: int, sec: float = 0.0) -> int:
    return lb.ct_ns(DAY, time(hh, mm)) + int(round(sec * S))


def recs(rows: list[dict]) -> np.ndarray:
    """rows: dicts with ts (ts_recv), bid/ask in ticks (None = missing side), flags, action,
    optional ts_event (default ts - 1000 ns), iid (default FRONT), bsz/asz."""
    out = np.zeros(len(rows), dtype=MBP1)
    for k, r in enumerate(rows):
        out[k]["ts_recv"] = r["ts"]
        out[k]["ts_event"] = r.get("ts_event", r["ts"] - 1000)
        out[k]["instrument_id"] = r.get("iid", FRONT)
        out[k]["action"] = ord(r.get("action", "A"))
        out[k]["flags"] = r.get("flags", LAST)
        b, a = r.get("bid"), r.get("ask")
        out[k]["bid_px_00"] = UNDEF if b is None else b * TICK
        out[k]["ask_px_00"] = UNDEF if a is None else a * TICK
        out[k]["bid_sz_00"] = r.get("bsz", 5 if b is not None else 0)
        out[k]["ask_sz_00"] = r.get("asz", 5 if a is not None else 0)
    return out


# ------------------------------------------------------------------ book updates ----
def test_one_update_per_f_last_record_with_its_own_state() -> None:
    rows = [dict(ts=at(8, 30), bid=100, ask=101, flags=0),  # inside a batch: not a state
            dict(ts=at(8, 30), bid=99, ask=102, flags=LAST),
            dict(ts=at(8, 31), bid=100, ask=101, flags=LAST, action="T"),  # a trade record
            dict(ts=at(8, 32), bid=None, ask=None, flags=LAST, action="R")]
    upd, c = bk.book_updates(recs(rows), TICK, DAY)
    assert upd.t.tolist() == [at(8, 30), at(8, 31), at(8, 32)]
    assert upd.bid.tolist() == [99, 100, 0] and upd.ask.tolist() == [102, 101, 0]
    assert upd.has_bid.tolist() == [True, True, False]
    assert upd.has_ask.tolist() == [True, True, False]
    assert c["updates"] == 3 and c["r_records"] == 1 and c["t_records"] == 1


def test_bad_mark_belongs_to_the_batch_of_its_record_only() -> None:
    rows = [dict(ts=at(8, 30), bid=100, ask=101, flags=0),
            dict(ts=at(8, 30), bid=100, ask=101, flags=BAD),  # bad record, no F_LAST
            dict(ts=at(8, 30, 1), bid=100, ask=101, flags=LAST),  # closes the bad batch
            dict(ts=at(8, 31), bid=100, ask=101, flags=LAST),  # next batch: good
            dict(ts=at(8, 32), bid=100, ask=101, flags=LAST | BAD),  # bad on the F_LAST record
            dict(ts=at(8, 33), bid=100, ask=101, flags=LAST)]
    upd, c = bk.book_updates(recs(rows), TICK, DAY)
    assert upd.bad.tolist() == [True, False, True, False]
    assert c["bad_flag_records"] == 2 and c["bad_updates"] == 2


def test_side_presence_undef_int64_min_and_size_zero() -> None:
    rows = [dict(ts=at(8, 30), bid=100, ask=101, bsz=0, asz=0),  # size 0 counts as present
            dict(ts=at(8, 31), bid=100, ask=101)]
    arr = recs(rows)
    arr[1]["bid_px_00"] = np.iinfo(np.int64).min  # INT64_MIN = missing (E33:F04)
    upd, c = bk.book_updates(arr, TICK, DAY)
    assert upd.has_bid.tolist() == [True, False] and upd.has_ask.tolist() == [True, True]
    assert c["session_size0_present_sides"] == 2


def test_trailing_records_without_f_last_form_no_update() -> None:
    rows = [dict(ts=at(8, 30), bid=100, ask=101), dict(ts=at(8, 31), bid=50, ask=60, flags=0)]
    upd, c = bk.book_updates(recs(rows), TICK, DAY)
    assert upd.t.tolist() == [at(8, 30)] and c["trailing_records_without_update"] == 1


def test_price_off_tick_grid_raises() -> None:
    arr = recs([dict(ts=at(8, 30), bid=100, ask=101)])
    arr[0]["bid_px_00"] += 1
    with pytest.raises(ValueError, match="tick"):
        bk.book_updates(arr, TICK, DAY)


def test_out_of_order_ts_recv_sorted_stably_and_counted() -> None:
    rows = [dict(ts=at(8, 31), bid=101, ask=102), dict(ts=at(8, 30), bid=100, ask=101)]
    upd, c = bk.book_updates(recs(rows), TICK, DAY)
    assert upd.t.tolist() == [at(8, 30), at(8, 31)] and c["ts_recv_decreases_sorted"] == 1


# ------------------------------------------------------------------ drops ----
def test_drop_rules_counted_by_rule_and_once_in_total() -> None:
    floor = bk.TS_EVENT_FLOOR_NS
    day_s = 86_400 * S
    rows = [dict(ts=at(8, 30), bid=100, ask=101),  # kept
            dict(ts=at(8, 31), bid=100, ask=101, flags=LAST | SNAP),  # rule 1
            dict(ts=at(8, 32), bid=100, ask=101, flags=LAST | BADTS),  # rule 1
            dict(ts=at(8, 33), bid=100, ask=101, ts_event=floor - 1),  # rule 2 (early)
            dict(ts=at(8, 34), bid=100, ask=101, ts_event=at(8, 34) - day_s - 1),  # rule 2 lag
            dict(ts=at(8, 35), bid=100, ask=101, ts_event=at(8, 35) - day_s),  # lag = 86400 s
            dict(ts=at(8, 36), bid=100, ask=101, ts_event=-1),  # UNDEF_TIMESTAMP as int64
            dict(ts=at(8, 37), bid=100, ask=101, iid=FRONT + 1),  # rule 3
            dict(ts=at(8, 38), bid=100, ask=101, iid=FRONT + 1, flags=LAST | SNAP),  # 1 and 3
            dict(ts=at(8, 39), bid=100, ask=101, ts_event=at(8, 39) + 5 * S)]  # ts_event later
    kept, c = bk.drop_records(recs(rows), FRONT)
    assert c["rule1_snapshot_or_bad_ts_recv"] == 3
    assert c["rule2_ts_event"] == 3 and c["rule3_not_front"] == 2
    assert c["rule1_and_rule3"] == 1 and c["rule1_and_rule2"] == 0
    assert c["dropped_total"] == 7 and c["kept"] == 3 and c["records"] == 10
    assert kept["ts_recv"].tolist() == [at(8, 30), at(8, 35), at(8, 39)]
    assert c["dropped_with_f_last"] == 7


def test_dropped_f_last_record_merges_batches_on_the_kept_stream() -> None:
    rows = [dict(ts=at(8, 30), bid=100, ask=101, flags=BAD),
            dict(ts=at(8, 30), bid=100, ask=101, flags=LAST | SNAP),  # dropped (rule 1)
            dict(ts=at(8, 31), bid=102, ask=103, flags=LAST)]
    kept, c = bk.drop_records(recs(rows), FRONT)
    upd, _ = bk.book_updates(kept, TICK, DAY)
    # the bad record now sits in the batch closed at 08:31 (READING LabelCoder2-2)
    assert upd.t.tolist() == [at(8, 31)] and upd.bad.tolist() == [True]
    assert c["dropped_with_f_last"] == 1


# ------------------------------------------------------------------ records to labels ----
def stream() -> list[dict]:
    return [dict(ts=at(8, 30), bid=100, ask=101),
            dict(ts=at(8, 35, 1.0), bid=90, ask=91, flags=0),  # mid-batch state: never used
            dict(ts=at(8, 35, 1.0), bid=102, ask=103),  # t + L of t = 08:35
            dict(ts=at(8, 50, 1.0), bid=110, ask=111),  # t + h + L
            dict(ts=at(9, 0), bid=110, ask=111, iid=FRONT + 7)]  # not the front: dropped


def test_records_to_fh_label_by_hand() -> None:
    kept, _ = bk.drop_records(recs(stream()), FRONT)
    upd, _ = bk.book_updates(kept, TICK, DAY)
    cols, _ = lb.label_table(upd, lb.DayContext(day=DAY, limits=(1000, 10)), "F15")
    k = 0
    assert cols["row_ok"][k]
    assert cols["n_long"][k] == (110 - 103) - 0.880 and cols["n_short"][k] == (102 - 111) - 0.880


def test_lt4_labels_use_ts_recv_only() -> None:
    base = recs(stream())
    kept, _ = bk.drop_records(base, FRONT)
    u0, _ = bk.book_updates(kept, TICK, DAY)
    shifted = base.copy()
    rng = np.random.default_rng(3)  # ts_event anywhere within the drop rules: before or after
    shifted["ts_event"] = shifted["ts_recv"] + rng.integers(-3_600 * S, 3_600 * S, len(base))
    kept2, c2 = bk.drop_records(shifted, FRONT)
    assert c2["rule2_ts_event"] == 0
    u1, _ = bk.book_updates(kept2, TICK, DAY)
    ctx = lb.DayContext(day=DAY, limits=(1000, 10), sigma_ticks=1.0)
    for label in lb.LABELS:
        a, _ = lb.label_table(u0, ctx, label)
        b, _ = lb.label_table(u1, ctx, label)
        for name in lb.COLUMNS:
            assert np.array_equal(a[name], b[name], equal_nan=True), (label, name)


# ------------------------------------------------------------------ LT2 ----
def random_day(seed: int) -> lb.Updates:
    """A synthetic ZL day: a random walk of touches with gaps, one-sided and bad updates."""
    rng = np.random.default_rng(seed)
    n = 6000
    t = np.sort(rng.integers(at(8, 25), at(13, 25), n))
    mid = 5000 + np.cumsum(rng.integers(-1, 2, n))
    spread = rng.choice([1, 2, 0], n, p=[0.8, 0.15, 0.05])  # locked allowed, never crossed
    bid = mid
    ask = mid + spread
    has_bid = rng.random(n) > 0.0005
    has_ask = rng.random(n) > 0.0005
    bad = rng.random(n) < 0.0002
    return lb.Updates(t.astype(np.int64), bid.astype(np.int64), ask.astype(np.int64),
                      has_bid, has_ask, bad)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_lt2_zero_violations_on_random_days(seed: int) -> None:
    u = random_day(seed)
    ctx = lb.DayContext(day=DAY, releases_ns=(at(11, 0),), limits=(6000, 4000),
                        sigma_ticks=2.0)
    for label in lb.LABELS:
        cols, ex = lb.label_table(u, ctx, label)
        assert lt2_violations(u, ctx, label, cols) == {}, label
        assert ex["rows"] > 0 and ex["entry_minutes"] >= ex["rows"]


def test_lt2_catches_an_injected_violation() -> None:
    u = random_day(1)
    ctx = lb.DayContext(day=DAY, releases_ns=(at(11, 0),), limits=(6000, 4000),
                        sigma_ticks=2.0)
    cols, _ = lb.label_table(u, ctx, "F15")
    leak = dict(cols)
    leak["row_ok"] = np.ones_like(cols["row_ok"])  # keep every minute: rules broken
    leak["y"] = np.zeros_like(cols["y"])
    leak["w"] = np.ones_like(cols["w"])
    leak["span_end_ns"] = cols["t_ns"] + lb.L_NS + 15 * lb.MIN_NS
    v = lt2_violations(u, ctx, "F15", leak)
    assert v.get("row_meets_release_window", 0) > 0


def test_lt13_minutes_on_every_trade_date_across_dst() -> None:
    import labB36_cal as cal
    for d in cal.trade_dates():
        for h in (15, 30, 60):
            i, t = lb.grid(d, h)
            assert len(t) == 278 - h
            assert t[0] == lb.ct_ns(d, time(8, 35)) and t[-1] + h * lb.MIN_NS == lb.ct_ns(
                d, time(13, 12))
