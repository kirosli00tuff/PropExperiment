"""E.36 implementation B: the P1.2 record drops and the ZL MBP-1 book of protocol 0.3, written
independently of pipeline A (only data36's raw loaders are imported elsewhere; the drops are ours).

0.3 (ZL protocol v1.1): "A book update is the state after a record carrying F_LAST, of any action
(F and R records included ...), timed at that record's ts_recv; its batch is the records after the
previous F_LAST record up to and including its own. ... an update is bad iff any record of its
batch carries F_MAYBE_BAD_BOOK. The mark belongs to that update only". bid_1 / ask_1 are the
record's bid_px_00 / ask_px_00 (the top of book after the event). A side is missing when its price
is UNDEF_PRICE or INT64_MIN; a defined price with size 0 counts as present (READING E33:F04).

P1.2 drops, applied on load before any book state: (1) F_SNAPSHOT or F_BAD_TS_RECV; (2) ts_event
before 2020-11-30T22:00:00Z or ts_recv - ts_event above 86,400 s; (3) instrument_id not D's ZL
front. Counted by rule (a record under every rule it meets) and once in the total.
"""

from __future__ import annotations

from datetime import date, time

import numpy as np

from labB36 import NS, Updates, ct_ns

F_LAST, F_TOB, F_SNAPSHOT, F_MBP = 1 << 7, 1 << 6, 1 << 5, 1 << 4
F_BAD_TS_RECV, F_MAYBE_BAD_BOOK = 1 << 3, 1 << 2
UNDEF_PRICE = int(np.iinfo(np.int64).max)
NULL_PRICE_MIN = int(np.iinfo(np.int64).min)
TS_EVENT_FLOOR_NS = 1_606_773_600 * NS  # 2020-11-30T22:00:00Z (P1.2 drop 2)
MAX_RECV_LAG_NS = 86_400 * NS  # P1.2 drop 2: ts_recv - ts_event above 86,400 s
ACTION_R, ACTION_T = ord("R"), ord("T")
SESSION = (time(8, 30), time(13, 20))  # day session (counts only)
MBP1_FIELDS = ("ts_recv", "ts_event", "instrument_id", "action", "flags", "bid_px_00",
               "ask_px_00", "bid_sz_00", "ask_sz_00")


def _require_fields(rec: np.ndarray, names: tuple[str, ...]) -> None:
    missing = [f for f in names if f not in (rec.dtype.names or ())]
    if missing:
        raise ValueError(f"MBP-1 records lack fields {missing}")


def drop_records(rec: np.ndarray, front_iid: int) -> tuple[np.ndarray, dict[str, int]]:
    """P1.2 record drops. Returns the kept records (input order) and the counts: each rule, the
    pairwise and triple overlaps, the total dropped and kept, and how many dropped records
    carried F_LAST or F_MAYBE_BAD_BOOK (batches are formed on the kept stream afterwards:
    READING LabelCoder2-2)."""
    _require_fields(rec, ("ts_recv", "ts_event", "instrument_id", "flags"))
    flags = rec["flags"].astype(np.int64)
    ts_recv = rec["ts_recv"].astype(np.int64)
    ts_event = rec["ts_event"].astype(np.int64)
    r1 = (flags & (F_SNAPSHOT | F_BAD_TS_RECV)) != 0
    early = ts_event < TS_EVENT_FLOOR_NS  # includes UNDEF_TIMESTAMP read as int64 -1
    # the lag is computed only where ts_event >= the floor, so int64 cannot overflow
    lag = np.where(early, 0, ts_recv - np.maximum(ts_event, TS_EVENT_FLOOR_NS))
    r2 = early | (lag > MAX_RECV_LAG_NS)
    r3 = rec["instrument_id"].astype(np.int64) != int(front_iid)
    drop = r1 | r2 | r3

    def c(mask: np.ndarray) -> int:
        return int(np.count_nonzero(mask))

    counts = {
        "records": int(len(rec)), "rule1_snapshot_or_bad_ts_recv": c(r1),
        "rule2_ts_event": c(r2), "rule3_not_front": c(r3), "rule1_and_rule2": c(r1 & r2),
        "rule1_and_rule3": c(r1 & r3), "rule2_and_rule3": c(r2 & r3),
        "all_three_rules": c(r1 & r2 & r3), "dropped_total": c(drop), "kept": c(~drop),
        "dropped_with_f_last": c(drop & ((flags & F_LAST) != 0)),
        "dropped_with_maybe_bad_book": c(drop & ((flags & F_MAYBE_BAD_BOOK) != 0)),
    }
    return rec[~drop], counts


def _side_present(px: np.ndarray) -> np.ndarray:
    """READING E33:F04: missing iff UNDEF_PRICE or INT64_MIN; size 0 does not matter."""
    return (px != UNDEF_PRICE) & (px != NULL_PRICE_MIN)


def book_updates(kept: np.ndarray, tick: int, day: date | None = None
                 ) -> tuple[Updates, dict[str, int]]:
    """0.3 book updates of the kept front records (one per F_LAST record), prices in ZL ticks.
    Records must be in ts_recv order; if they are not, a stable ts_recv sort is applied and the
    decreases are counted (LT4: ordering by ts_recv only, ts_event never reorders). Records after
    the last F_LAST record form no update (their batch is incomplete). ``day`` adds day-session
    counts (book states only)."""
    _require_fields(kept, MBP1_FIELDS)
    counts: dict[str, int] = {"records_in": int(len(kept))}
    ts = kept["ts_recv"].astype(np.int64)
    dec = int(np.count_nonzero(np.diff(ts) < 0)) if len(ts) > 1 else 0
    counts["ts_recv_decreases_sorted"] = dec
    if dec:
        kept = kept[np.argsort(ts, kind="stable")]
        ts = kept["ts_recv"].astype(np.int64)
    flags = kept["flags"].astype(np.int64)
    is_last = (flags & F_LAST) != 0
    idx_last = np.flatnonzero(is_last)
    n_upd = len(idx_last)
    # batch k = records (idx_last[k-1], idx_last[k]]; bad iff any record of it has the flag
    bad_rec = ((flags & F_MAYBE_BAD_BOOK) != 0).astype(np.int64)
    cum = np.concatenate(([0], np.cumsum(bad_rec)))
    starts = np.concatenate(([0], idx_last[:-1] + 1)) if n_upd else np.zeros(0, dtype=np.int64)
    bad = (cum[idx_last + 1] - cum[starts]) > 0
    bid_raw = kept["bid_px_00"].astype(np.int64)[idx_last]
    ask_raw = kept["ask_px_00"].astype(np.int64)[idx_last]
    has_bid = _side_present(bid_raw)
    has_ask = _side_present(ask_raw)
    tick = int(tick)
    if bool(np.any(bid_raw[has_bid] % tick)) or bool(np.any(ask_raw[has_ask] % tick)):
        raise ValueError("a touch price is not a multiple of the ZL tick")
    upd = Updates(t=ts[idx_last], bid=np.where(has_bid, bid_raw // tick, 0),
                  ask=np.where(has_ask, ask_raw // tick, 0), has_bid=has_bid, has_ask=has_ask,
                  bad=bad)
    action = kept["action"].astype(np.int64)
    trailing = int(len(kept) - (int(idx_last[-1]) + 1)) if n_upd else int(len(kept))
    counts.update({
        "updates": n_upd, "trailing_records_without_update": trailing,
        "bad_flag_records": int(bad_rec.sum()), "bad_updates": int(np.count_nonzero(bad)),
        "r_records": int(np.count_nonzero(action == ACTION_R)),
        "t_records": int(np.count_nonzero(action == ACTION_T)),
        "nonpositive_defined_prices": int(np.count_nonzero(has_bid & (bid_raw <= 0))
                                          + np.count_nonzero(has_ask & (ask_raw <= 0))),
    })
    if day is not None:
        lo, hi = ct_ns(day, SESSION[0]), ct_ns(day, SESSION[1])
        s = (upd.t >= lo) & (upd.t < hi)
        bsz = kept["bid_sz_00"].astype(np.int64)[idx_last]
        asz = kept["ask_sz_00"].astype(np.int64)[idx_last]
        crossed = has_bid & has_ask & (upd.bid >= upd.ask)
        counts.update({
            "session_updates": int(np.count_nonzero(s)),
            "session_bad_updates": int(np.count_nonzero(s & bad)),
            "session_one_sided_or_empty": int(np.count_nonzero(s & ~(has_bid & has_ask))),
            "session_crossed_or_locked": int(np.count_nonzero(s & crossed & ~bad)),
            "session_size0_present_sides": int(np.count_nonzero(s & has_bid & (bsz == 0))
                                               + np.count_nonzero(s & has_ask & (asz == 0))),
        })
    return upd, counts
