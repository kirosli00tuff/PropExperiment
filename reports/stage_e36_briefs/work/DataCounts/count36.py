"""E.36 DataCounts DC1, DC2, DC4, DC5: counts only (no price change, return, label or P&L is
computed, printed or saved; touch comparisons are booleans, and only their counts are kept).

One small JSON per trade date under per_date/<date>.json; a date with a JSON is skipped on rerun.
Run: nice -n 10 uv run python count36.py [--budget-seconds 540]

READINGS (mine, for the lead; none decided):
 R1 batch = the records of the post-drop sequence after the previous F_LAST record up to and
    including the next F_LAST record. Records after the day's last F_LAST record form no complete
    batch: they are counted (dc2.trailing_records) and take no part in DC2. The first batch of a
    day has no record before it, so it is excluded from DC2 (dc2.first_batch_trades).
 R2 DC2 "at the touch": T with side A and price == bid_px_00 of the record before the batch, or
    side B and price == ask_px_00 of that record. Side N trades are never at the touch.
 R3 DC2 first event: the first record k in the batch, searched from the T record itself, whose
    touch after k has price != p or size < pre-batch size at p. A same-batch event BEFORE the T
    record (k < T) is outside the brief's four categories: counted as category e (pre_T).
 R4 "(b) a later C or M record" means action C or M; "(c)" is every other later record of the
    batch (A, T, F, R, N). The "touch price leaves that price" test is literal (price != p, up or
    down); first_dev_better counts events where the price moved to a better price for that side.
 R5 DC5 compares each record's bid_px_00 (ask_px_00) with the previous record's in the post-drop
    sequence (the previous record may lie before 08:30); a pair with an undefined or non-positive
    price on either side is skipped and counted (dc5.skipped_pairs).
"""
# ruff: noqa: I001
from __future__ import annotations

import argparse
import json
import os
import sys
import time as _time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent / "pipeline"
sys.path.insert(0, str(PIPE))

import numpy as np  # noqa: E402

import cal36  # noqa: E402
import data36  # noqa: E402

OUT = HERE / "per_date"
F_LAST = 128
ACT_T, ACT_C, ACT_M = ord("T"), ord("C"), ord("M")
SIDE_A, SIDE_B, SIDE_N = ord("A"), ord("B"), ord("N")
UNDEF = np.iinfo(np.int64).max
SESSION_SECONDS = 17_400  # 08:30:00 to 13:20:00 CT
EARLY_BEGIN, EARLY_END = "08:30:00", "08:30:05"
SEARCH_CHUNK = 2_000


def dc1(arr: np.ndarray, lo: int, hi: int) -> dict[str, int]:
    ts = arr["ts_recv"]
    in_s = (ts >= lo) & (ts < hi)
    is_t = arr["action"] == ACT_T
    return {
        "records": int(len(arr)),
        "records_session": int(np.count_nonzero(in_s)),
        "t_records": int(np.count_nonzero(is_t)),
        "t_records_session": int(np.count_nonzero(in_s & is_t)),
    }


def dc4(arr: np.ndarray, d) -> dict[str, int]:
    lo, hi = cal36.ct_ns(d, EARLY_BEGIN), cal36.ct_ns(d, EARLY_END)
    ts = arr["ts_recv"]
    sel = (ts >= lo) & (ts < hi) & (arr["action"] == ACT_T)
    return {
        "t_records": int(np.count_nonzero(sel)),
        "t_side_N": int(np.count_nonzero(sel & (arr["side"] == SIDE_N))),
    }


def _second_flags(arr: np.ndarray, lo: int, hi: int, col: str, falling: bool) -> tuple[int, int]:
    """(seconds with at least one touch move in the given direction, skipped pairs)."""
    px = arr[col].astype(np.int64)
    ts = arr["ts_recv"]
    valid = (px[1:] != UNDEF) & (px[:-1] != UNDEF) & (px[1:] > 0) & (px[:-1] > 0)
    move = (px[1:] < px[:-1]) if falling else (px[1:] > px[:-1])
    hit = move & valid & (ts[1:] >= lo) & (ts[1:] < hi)
    skipped = (ts[1:] >= lo) & (ts[1:] < hi) & ~valid
    sec = (ts[1:][hit] - lo) // 1_000_000_000
    return int(len(np.unique(sec))), int(np.count_nonzero(skipped))


def dc5(arr: np.ndarray, lo: int, hi: int) -> dict[str, int]:
    bid_s, bid_skip = _second_flags(arr, lo, hi, "bid_px_00", True)
    ask_s, ask_skip = _second_flags(arr, lo, hi, "ask_px_00", False)
    return {
        "session_seconds": SESSION_SECONDS,
        "bid_fall_seconds": bid_s,
        "ask_rise_seconds": ask_s,
        "skipped_pairs": bid_skip + ask_skip,
        "skipped_pairs_bid": bid_skip,
        "skipped_pairs_ask": ask_skip,
    }


def _first_event_later(arr: np.ndarray, start: int, is_bid: bool, p: int, pre_sz: int) -> bool:
    """[quote removed: 19 words]"""
    px_col, sz_col = ("bid_px_00", "bid_sz_00") if is_bid else ("ask_px_00", "ask_sz_00")
    n = len(arr)
    while start < n:
        stop = min(n, start + SEARCH_CHUNK)
        px, sz = arr[px_col][start:stop], arr[sz_col][start:stop]
        if np.any((px != p) | (sz < pre_sz)):
            return True
        start = stop
    return False


def dc2(arr: np.ndarray) -> dict[str, int]:
    flags = arr["flags"]
    last = np.flatnonzero((flags & F_LAST) != 0)
    n = len(arr)
    out = {
        "records": n,
        "batches": int(len(last)),
        "trailing_records": int(n - (last[-1] + 1)) if len(last) else n,
        "first_batch_trades": 0,
        "t_records_in_complete_batches": 0,
        "t_at_touch": 0,
        "batches_with_t_at_touch": 0,
        "cat_a_on_T": 0,
        "cat_b_later_CM": 0,
        "cat_c_later_other": 0,
        "cat_d_later_batch": 0,
        "cat_d_of_which_never_in_day": 0,
        "cat_e_pre_T": 0,
        "first_dev_better": 0,
    }
    if len(last) == 0:
        return out
    t_idx = np.flatnonzero(arr["action"] == ACT_T)
    t_batch = np.searchsorted(last, t_idx, side="left")
    complete = t_batch < len(last)
    out["first_batch_trades"] = int(np.count_nonzero(complete & (t_batch == 0)))
    use = complete & (t_batch >= 1)
    out["t_records_in_complete_batches"] = int(np.count_nonzero(use))
    t_idx, t_batch = t_idx[use], t_batch[use]
    pre = last[t_batch - 1]
    side = arr["side"][t_idx]
    price = arr["price"][t_idx].astype(np.int64)
    pre_bid_px, pre_ask_px = arr["bid_px_00"][pre].astype(np.int64), arr["ask_px_00"][pre].astype(np.int64)
    at_bid = (side == SIDE_A) & (price == pre_bid_px)
    at_ask = (side == SIDE_B) & (price == pre_ask_px)
    sel = np.flatnonzero(at_bid | at_ask)
    out["t_at_touch"] = int(len(sel))
    out["batches_with_t_at_touch"] = int(len(np.unique(t_batch[sel])))
    action = arr["action"]
    bpx, bsz = arr["bid_px_00"], arr["bid_sz_00"]
    apx, asz = arr["ask_px_00"], arr["ask_sz_00"]
    for j in sel:
        i, b = int(t_idx[j]), int(t_batch[j])
        s, e = int(last[b - 1]) + 1, int(last[b])
        is_bid = bool(at_bid[j])
        p = int(price[j])
        if is_bid:
            pre_sz = int(bsz[pre[j]])
            px_s, sz_s = bpx[s : e + 1], bsz[s : e + 1]
        else:
            pre_sz = int(asz[pre[j]])
            px_s, sz_s = apx[s : e + 1], asz[s : e + 1]
        dev = (px_s != p) | (sz_s < pre_sz)
        if not dev.any():
            out["cat_d_later_batch"] += 1
            if not _first_event_later(arr, e + 1, is_bid, p, pre_sz):
                out["cat_d_of_which_never_in_day"] += 1
            continue
        k = s + int(np.argmax(dev))
        better = (px_s[k - s] > p) if is_bid else (px_s[k - s] < p)
        out["first_dev_better"] += int(better)
        if k < i:
            out["cat_e_pre_T"] += 1
        elif k == i:
            out["cat_a_on_T"] += 1
        elif action[k] in (ACT_C, ACT_M):
            out["cat_b_later_CM"] += 1
        else:
            out["cat_c_later_other"] += 1
    return out


def count_date(d) -> dict:
    arr, drops = data36.load_zl(d)
    lo, hi = cal36.ct_ns(d, "08:30:00"), cal36.ct_ns(d, "13:20:00")
    return {
        "date": d.isoformat(),
        "kept_after_drops": int(len(arr)),
        "dc1": dc1(arr, lo, hi),
        "dc2": dc2(arr),
        "dc4": dc4(arr, d),
        "dc5": dc5(arr, lo, hi),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-seconds", type=float, default=540.0)
    args = ap.parse_args()
    os.nice(10)
    OUT.mkdir(parents=True, exist_ok=True)
    dates = cal36.trade_dates()
    start = _time.time()
    done = skipped = 0
    for d in dates:
        path = OUT / f"{d.isoformat()}.json"
        if path.exists():
            skipped += 1
            continue
        if _time.time() - start > args.budget_seconds:
            break
        res = count_date(d)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res), encoding="utf-8")
        tmp.replace(path)
        done += 1
    remaining = sum(1 for d in dates if not (OUT / f"{d.isoformat()}.json").exists())
    print(f"done_now={done} already={skipped} remaining={remaining} secs={_time.time() - start:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
