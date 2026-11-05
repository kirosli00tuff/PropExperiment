"""Synthetic MBP-1 records and bars for implementation B's tests (no market data)."""

from __future__ import annotations

import numpy as np

REC_DTYPE = np.dtype([("ts_recv", "u8"), ("ts_event", "u8"), ("instrument_id", "u4"), ("action", "u1"),
                      ("side", "u1"), ("price", "i8"), ("size", "u4"), ("flags", "u1"),
                      ("bid_px_00", "i8"), ("ask_px_00", "i8"), ("bid_sz_00", "u4"), ("ask_sz_00", "u4")])
BAR_DTYPE = np.dtype([("ts_event", "u8"), ("instrument_id", "u4"), ("open", "i8"), ("high", "i8"),
                      ("low", "i8"), ("close", "i8"), ("volume", "u8")])
UNDEF = np.iinfo(np.int64).max
F_LAST, F_BAD = 128, 4
TICK = 10_000_000


def rec(rows: list[dict], iid: int = 1) -> np.ndarray:
    """Rows: ts, act ('A','C','M','T','F','R'), side ('A','B','N'), px, sz, last (bool), bad (bool),
    bid, ask, bq, aq (prices in ticks or None for an empty side), te (ts_event; default ts)."""
    out = np.zeros(len(rows), REC_DTYPE)
    for k, r in enumerate(rows):
        out[k]["ts_recv"] = r["ts"]
        out[k]["ts_event"] = r.get("te", r["ts"])
        out[k]["instrument_id"] = r.get("iid", iid)
        out[k]["action"] = ord(r.get("act", "A"))
        out[k]["side"] = ord(r.get("side", "N"))
        out[k]["price"] = int(r.get("px", 0)) * TICK
        out[k]["size"] = r.get("sz", 0)
        out[k]["flags"] = (F_LAST if r.get("last", True) else 0) | (F_BAD if r.get("bad", False) else 0) | \
            r.get("extra_flags", 0)
        bid, ask = r.get("bid"), r.get("ask")
        out[k]["bid_px_00"] = UNDEF if bid is None else int(round(bid * TICK))
        out[k]["ask_px_00"] = UNDEF if ask is None else int(round(ask * TICK))
        out[k]["bid_sz_00"] = 0 if bid is None else r.get("bq", 0)
        out[k]["ask_sz_00"] = 0 if ask is None else r.get("aq", 0)
    return out


def bars(rows: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Rows (ts_event, instrument_id, close in 1e-9 units, volume)."""
    out = np.zeros(len(rows), BAR_DTYPE)
    for k, (ts, iid, close, vol) in enumerate(rows):
        out[k]["ts_event"], out[k]["instrument_id"] = ts, iid
        out[k]["open"] = out[k]["high"] = out[k]["low"] = out[k]["close"] = close
        out[k]["volume"] = vol
    return out


def ct(d, hhmmss: str, extra_ns: int = 0) -> int:  # noqa: ANN001
    import calB36 as cal  # noqa: PLC0415

    return cal.ct_ns(d, hhmmss) + extra_ns


def day_inputs(d, r: np.ndarray, bar_map: dict | None = None, front: int = 1, rel: tuple = (),  # noqa: ANN001
               expiration: int = -1, prev=None):  # noqa: ANN001, ANN201
    """[quote removed: 18 words]"""
    import calB36 as cal  # noqa: PLC0415
    import dayB36 as day  # noqa: PLC0415

    p = cal.previous_trade_date(d)
    axis = cal.Axis.for_dates([p, d] if p is not None else [d])
    cover = cal.day_bounds(prev if prev is not None else d)[0]
    bar_map = bar_map or {}
    empty = bars([])
    b = {root: bar_map.get(root, empty) for root in ("ZL", "ZS", "ZM")}
    ids = {root: sorted({int(x) for x in b[root]["instrument_id"]}) for root in b}
    return day.DayInputs(d=d, axis=axis, rec=r, bars=b, front=front, cover_ns=int(cover), rel=tuple(rel),
                         expiration=int(expiration), bar_ids=ids, counts={})
