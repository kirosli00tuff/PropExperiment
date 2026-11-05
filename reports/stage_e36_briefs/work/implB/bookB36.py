"""Implementation B: the ZL MBP-1 stream as arrays (no event loop).

Protocol v1.1 P0.3 (book), P4 F10 preamble and F10.7-F10.11. Input: the kept records (after P1.2's drops) of
one stream (D, or the previous trade date then D), in ts_recv order.

- A book update is the state after a record carrying F_LAST, of any action (F and R included), timed at that
  record's ts_recv; its batch is the records after the previous F_LAST record up to and including its own.
  An update is bad iff any record of its batch carries F_MAYBE_BAD_BOOK (READING E33:F04 = FA-4).
- Every MBP-1 record carries the top of book after it (bid_px_00, ask_px_00, bid_sz_00, ask_sz_00); a side is
  missing when its price is UNDEF_PRICE or INT64_MIN (READING E33:F04); a defined price with size 0 counts as
  present.
- Trades are action-T records only (F and R records are neither trades nor removals: P4 F10 preamble).
Clock: ts_recv only; ts_event is read only as the key that groups the T records of a trade set (F10.10).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

F_LAST, F_MAYBE_BAD_BOOK = 1 << 7, 1 << 2
UNDEF_PRICE = int(np.iinfo(np.int64).max)
INT64_MIN = int(np.iinfo(np.int64).min)
A_ADD, A_CANCEL, A_MODIFY, A_TRADE, A_FILL, A_CLEAR = (ord(c) for c in "ACMTFR")
S_ASK, S_BID, S_NONE = ord("A"), ord("B"), ord("N")
NS = 1_000_000_000
SEASON_NS = NS  # F10.7: seasoning 1.000 s
REFILL_NS = 100_000_000  # F10.11: refill window 100 ms


@dataclass
class ZLStream:
    """Arrays of one stream. Record-level (r_*), update-level (u_*), collapsed as-of states (s_*)."""

    r_ts: np.ndarray
    r_ts_event: np.ndarray  # read only as the F10.10 trade-set key (P1.2)
    r_iid: np.ndarray
    r_act: np.ndarray
    r_side: np.ndarray
    r_px: np.ndarray
    r_sz: np.ndarray
    r_last: np.ndarray
    r_batch: np.ndarray  # batch index of each record (number of F_LAST records strictly before it)
    r_bid: np.ndarray
    r_ask: np.ndarray
    r_bq: np.ndarray
    r_aq: np.ndarray
    r_hasb: np.ndarray
    r_hasa: np.ndarray
    batch_bad: np.ndarray  # per complete batch (= per update)
    u_idx: np.ndarray  # record index of each update (its F_LAST record)
    next_last: np.ndarray  # per record: index of the F_LAST record at or after it, -1 if none
    counts: dict = field(default_factory=dict)

    # update-level views ------------------------------------------------------------------------
    @property
    def u_ts(self) -> np.ndarray:
        return self.r_ts[self.u_idx]

    @property
    def u_iid(self) -> np.ndarray:
        return self.r_iid[self.u_idx]

    @property
    def u_two_sided(self) -> np.ndarray:
        return self.r_hasb[self.u_idx] & self.r_hasa[self.u_idx]

    @property
    def u_good(self) -> np.ndarray:
        return ~self.batch_bad

    @property
    def u_valid(self) -> np.ndarray:
        """P0.3 mid defined: both sides, bid_1 < ask_1, update not bad."""
        i = self.u_idx
        return self.u_two_sided & (self.r_bid[i] < self.r_ask[i]) & self.u_good

    @property
    def u_mid2(self) -> np.ndarray:
        """[quote removed: 17 words]"""
        i = self.u_idx
        ok = self.u_valid
        out = np.zeros(len(i), np.int64)
        out[ok] = self.r_bid[i][ok] + self.r_ask[i][ok]
        return out


def _has(px: np.ndarray) -> np.ndarray:
    return (px != UNDEF_PRICE) & (px != INT64_MIN)


def build_stream(rec: np.ndarray) -> ZLStream:
    """One pass of numpy over the kept records of a stream."""
    n = len(rec)
    flags = rec["flags"].astype(np.int64)
    last = (flags & F_LAST) != 0
    batch = (np.cumsum(last) - last).astype(np.int64)
    u_idx = np.flatnonzero(last)
    n_upd = len(u_idx)
    badrec = (flags & F_MAYBE_BAD_BOOK) != 0
    bad_count = np.bincount(batch[badrec], minlength=n_upd + 1)[:n_upd] if n else np.zeros(0, np.int64)
    nxt = np.full(n, -1, np.int64)
    if n_upd:
        pos = np.searchsorted(u_idx, np.arange(n), side="left")
        has_next = pos < n_upd
        nxt[has_next] = u_idx[pos[has_next]]
    bid = rec["bid_px_00"].astype(np.int64)
    ask = rec["ask_px_00"].astype(np.int64)
    act = rec["action"].astype(np.uint8)
    st = ZLStream(
        r_ts=rec["ts_recv"].astype(np.int64), r_ts_event=rec["ts_event"].astype(np.int64), r_iid=rec["instrument_id"].astype(np.int64), r_act=act,
        r_side=rec["side"].astype(np.uint8), r_px=rec["price"].astype(np.int64),
        r_sz=rec["size"].astype(np.int64), r_last=last, r_batch=batch, r_bid=bid, r_ask=ask,
        r_bq=rec["bid_sz_00"].astype(np.int64), r_aq=rec["ask_sz_00"].astype(np.int64),
        r_hasb=_has(bid), r_hasa=_has(ask), batch_bad=bad_count > 0, u_idx=u_idx, next_last=nxt)
    st.counts = {
        "records": int(n), "updates": int(n_upd), "bad_updates": int((bad_count > 0).sum()),
        "bad_flag_records": int(badrec.sum()), "trailing_records_no_last": int(n - (u_idx[-1] + 1))
        if n_upd else int(n),
        "T": int((act == A_TRADE).sum()), "F": int((act == A_FILL).sum()), "R": int((act == A_CLEAR).sum()),
        "T_side_N": int(((act == A_TRADE) & (st.r_side == S_NONE)).sum())}
    return st


# ------------------------------------------------------------------ OFI (F10.1-F10.3) ----
def ofi_terms(st: ZLStream) -> tuple[np.ndarray, np.ndarray]:
    """e_n of each update n against update n-1 (Cont, Kukanov and Stoikov 2014, as F10.1):
    e_n = 1{bid_n >= bid_{n-1}} qb_n - 1{bid_n <= bid_{n-1}} qb_{n-1} - 1{ask_n <= ask_{n-1}} qa_n
          + 1{ask_n >= ask_{n-1}} qa_{n-1}.
    Returns (e, pair_ok): pair_ok = both states two-sided and good (crossed or locked allowed). A pair that
    is not ok contributes 0 (P4 F10.1: "a pair with a one-sided or bad state contributes 0 and is counted").
    Update 0 has no predecessor (pair_ok False; it is never a term: see the first-update rule)."""
    i = st.u_idx
    n = len(i)
    e = np.zeros(n, np.int64)
    ok = np.zeros(n, bool)
    if n < 2:
        return e, ok
    b, a, qb, qa = st.r_bid[i], st.r_ask[i], st.r_bq[i], st.r_aq[i]
    have = st.u_two_sided & st.u_good
    ok[1:] = have[1:] & have[:-1]
    b0, b1, a0, a1 = b[:-1], b[1:], a[:-1], a[1:]
    e1 = ((b1 >= b0) * qb[1:] - (b1 <= b0) * qb[:-1] - (a1 <= a0) * qa[1:] + (a1 >= a0) * qa[:-1])
    e[1:] = np.where(ok[1:], e1, 0)
    return e, ok


# ------------------------------------------------------------------ F10.9 removals ----
def batch_removals(st: ZLStream, rec_interval: np.ndarray | None = None,
                   with_nc: bool = False) -> tuple:
    """F10.9 per complete batch b: Cb_b = sum over bid touch prices p of max(0, D_b(p) - T_b(p)), Ca_b
    symmetric. D_b(p) sums the touch decrease at p over every consecutive pair of records from the state
    before b to b's F_LAST record, any action (same price and lower size: the decrease; touch price moved
    away from p (bid fell, ask rose): the whole previous size at p). T_b(p) = contracts of b's T records
    printed at p with side A or N (bid) / B or N (ask). A pair with a one-sided state, or inside a bad batch,
    contributes 0 and is counted; the pair whose earlier state is a bad update's state also contributes 0
    (READING FeatureCoder2-9). With ``rec_interval`` (open interval index of each record, -1 in closed
    time), a pair whose two records are not in one open interval contributes 0 and is counted (READING
    FeatureCoder2-13, after E33:R-B3-FD3a: the state before the first batch after a pause is skipped time).
    READING R-B3-F3 (overrules FeatureCoder2-9's "contributes 0"): a pair of one open interval with a
    one-sided state, inside a bad batch, or starting from a bad update's state is not computable: counted,
    and (with ``with_nc``) its batch is flagged so that every window holding the batch is invalid.
    Returns (cb, ca) per batch (int64) and counts, plus the per-batch flag when ``with_nc``."""
    n = len(st.r_ts)
    n_b = len(st.u_idx)
    cb = np.zeros(n_b, np.int64)
    ca = np.zeros(n_b, np.int64)
    counts = {"pairs": 0, "pairs_zero_one_sided": 0, "pairs_zero_bad": 0, "pairs_zero_skip": 0}
    nc_b = np.zeros(n_b, bool)
    if n < 2 or n_b == 0:
        return (cb, ca, counts, nc_b) if with_nc else (cb, ca, counts)
    j = np.arange(1, n)  # pair (j-1, j) belongs to batch r_batch[j]
    bj = st.r_batch[j]
    in_complete = bj < n_b
    two = st.r_hasb[j - 1] & st.r_hasa[j - 1] & st.r_hasb[j] & st.r_hasa[j]
    bad_full = np.concatenate([st.batch_bad, [False]])  # the incomplete tail batch: not bad, not counted
    bad = bad_full[bj] | bad_full[st.r_batch[j - 1]]
    if rec_interval is None:
        same = np.ones(len(j), bool)
    else:
        ki = np.asarray(rec_interval, np.int64)
        same = (ki[j - 1] == ki[j]) & (ki[j] >= 0)
    use = in_complete & two & ~bad & same
    counts["pairs"] = int(in_complete.sum())
    counts["pairs_zero_one_sided"] = int((in_complete & ~two).sum())
    counts["pairs_zero_bad"] = int((in_complete & two & bad).sum())
    counts["pairs_zero_skip"] = int((in_complete & two & ~bad & ~same).sum())
    nc_pair = in_complete & same & (~two | bad)  # READING R-B3-F3
    if nc_pair.any():
        nc_b[np.unique(bj[nc_pair])] = True
    counts["batches_not_computable"] = int(nc_b.sum())
    b0, b1, q0, q1 = st.r_bid[j - 1], st.r_bid[j], st.r_bq[j - 1], st.r_bq[j]
    a0, a1, p0, p1 = st.r_ask[j - 1], st.r_ask[j], st.r_aq[j - 1], st.r_aq[j]
    dec_b = np.where(b1 == b0, np.maximum(q0 - q1, 0), np.where(b1 < b0, q0, 0))
    dec_a = np.where(a1 == a0, np.maximum(p0 - p1, 0), np.where(a1 > a0, p0, 0))
    dec_b = np.where(use, dec_b, 0)
    dec_a = np.where(use, dec_a, 0)
    is_t = (st.r_act == A_TRADE) & (st.r_batch < n_b)
    t_bid = is_t & ((st.r_side == S_ASK) | (st.r_side == S_NONE))
    t_ask = is_t & ((st.r_side == S_BID) | (st.r_side == S_NONE))
    for out, dec, p_prev, t_mask in ((cb, dec_b, b0, t_bid), (ca, dec_a, a0, t_ask)):
        keep = dec > 0
        kb = np.concatenate([bj[keep], st.r_batch[t_mask]])
        kp = np.concatenate([p_prev[keep], st.r_px[t_mask]])
        vd = np.concatenate([dec[keep], np.zeros(int(t_mask.sum()), np.int64)])
        vt = np.concatenate([np.zeros(int(keep.sum()), np.int64), st.r_sz[t_mask]])
        if not len(kb):
            continue
        order = np.lexsort((kp, kb))
        kb, kp, vd, vt = kb[order], kp[order], vd[order], vt[order]
        start = np.flatnonzero(np.r_[True, (kb[1:] != kb[:-1]) | (kp[1:] != kp[:-1])])
        rem = np.maximum(np.add.reduceat(vd, start) - np.add.reduceat(vt, start), 0)
        np.add.at(out, kb[start], rem)
    return (cb, ca, counts, nc_b) if with_nc else (cb, ca, counts)


# ------------------------------------------------------------------ F10.10 sweeps ----
@dataclass
class Sweeps:
    end_idx: np.ndarray  # record index of the set's batch end (F_LAST)
    buy: np.ndarray  # bool: buy sweep (ask touch emptied)
    sell: np.ndarray  # bool: sell sweep (bid touch emptied)
    ask_p: np.ndarray  # the emptied ask level (ask_1 before the set's first T)
    bid_p: np.ndarray
    counts: dict
    nc: np.ndarray = field(default_factory=lambda: np.zeros(0, bool))  # READING R-B3-F4
    # READING R-S5-A3 (ii): the count time c_S = max(ts_recv of the test point, ts_recv of the closing record)
    count_ts: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    # READING R-S5-A3 (v), FixCoderB2-1: test points of the sets with no closing record in their open
    # interval (not counted; a refill test that depends on one is never counted)
    open_end_idx: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))


def _ceil_min(ts: np.ndarray) -> np.ndarray:
    """[quote removed: 21 words]"""
    m = np.int64(60 * NS)
    return -(-np.asarray(ts, np.int64) // m) * m


def sweeps(st: ZLStream, rec_interval: np.ndarray | None = None) -> Sweeps:
    """F10.10: a trade set = T records sharing one ts_event (any side), read as the T records of a maximal
    run of consecutive records sharing one ts_event (READING E33:F10 = FA-10, "a maximal run"). Buy sweep
    if at the set's batch end ask_1 > the ask_1 as of the record before the set's first T, or the ask side
    is empty; sell sweep symmetric on the bid. The batch end is the F_LAST record at or after the set's
    last T (READING FeatureCoder2-10); a set needs the touch level on that side before it (READING
    FeatureCoder2-11); a set whose batch-end update or whose before-state update is bad is not evaluated
    and is counted (READING FeatureCoder2-12). With ``rec_interval``, a set whose before-record and batch
    end are not in one open interval (the opening set after a pause, compared with a pre-open state) is
    not evaluated and is counted (READING FeatureCoder2-13).
    READING R-B3-F4 (overrules FeatureCoder2-11 and -12): a test that needs a bad state (before the set or
    at the batch end) or a side whose pre-trade touch is undefined is not computable: the set stays in the
    arrays with nc = True (buy = sell = False), is counted, and every window holding it is invalid.
    READING R-S5-A3 (corrects R-S3-E11's timing): the set is complete when its closing record arrives (the
    first record after the maximal run of its ts_event, in the set's open interval); its results and its
    not-computable flag are counted at c_S = max(ts_recv of the test point, ts_recv of the closing record)
    (``count_ts``). A set with no closing record in its open interval (the interval or the stream ends
    first) is not counted and invalidates no window; its test point is kept in ``open_end_idx`` only so
    that a refill test depending on it is never counted (READING FixCoderB2-1).
    READING R-S5-A1: a bad batch anywhere from the state before the set's first T to its test point makes
    the test not computable."""
    t_idx = np.flatnonzero(st.r_act == A_TRADE)
    empty = Sweeps(np.zeros(0, np.int64), np.zeros(0, bool), np.zeros(0, bool), np.zeros(0, np.int64),
                   np.zeros(0, np.int64), {"sets": 0, "sets_no_closing": 0, "sets_tested": 0,
                                           "sets_late_mark": 0}, np.zeros(0, bool))
    if not len(t_idx):
        return empty
    n = len(st.r_ts)
    te = st.r_ts_event
    brk = np.r_[True, te[1:] != te[:-1]]
    run_id = np.cumsum(brk) - 1  # maximal runs of equal ts_event
    run_last = np.r_[np.flatnonzero(brk)[1:] - 1, n - 1]  # last record of each run
    rid = run_id[t_idx]
    start = np.flatnonzero(np.r_[True, rid[1:] != rid[:-1]])
    first = t_idx[start]
    lastt = np.r_[t_idx[start[1:] - 1], t_idx[-1]]
    end = st.next_last[lastt]
    # READING R-S5-A3 (i): the closing record ends the maximal run of the set's ts_event (E33:FA-10)
    close = run_last[rid[start]] + 1
    close = np.where(close < n, close, -1)
    counts = {"sets": int(len(start)), "sets_incomplete": int((end < 0).sum()),
              "sets_multi_batch": int((st.r_batch[first] != st.r_batch[lastt]).sum()),
              "sets_first_record": int((first == 0).sum())}
    ok = (end >= 0) & (first >= 1)
    first, end, close = first[ok], end[ok], close[ok]
    prev = first - 1
    # READING R-S5-A1: every batch from the one holding the record before the first T to the test point's
    bad_c = np.concatenate([[0], np.cumsum(st.batch_bad.astype(np.int64))])
    bad = (bad_c[st.r_batch[end] + 1] - bad_c[st.r_batch[prev]]) > 0
    keep = np.ones(len(end), bool)
    has_close = close >= 0
    if rec_interval is not None:
        ki = np.asarray(rec_interval, np.int64)
        skip = (ki[prev] != ki[end]) | (ki[end] < 0)
        counts["sets_not_evaluated_skip"] = int(skip.sum())
        keep &= ~skip
        has_close &= ki[np.clip(close, 0, None)] == ki[end]  # READING R-S5-A3 (i): in S's open interval
    # READING R-S5-A3 (v): no closing record in the set's open interval -> not counted, invalidates nothing
    no_close = keep & ~has_close
    counts["sets_no_closing"] = int(no_close.sum())
    open_end = end[no_close]
    keep &= has_close
    first, end, prev, bad, close = first[keep], end[keep], prev[keep], bad[keep], close[keep]
    count_ts = np.maximum(st.r_ts[end], st.r_ts[close])  # READING R-S5-A3 (ii)
    counts["sets_tested"] = int(len(end))
    counts["sets_late_mark"] = int((_ceil_min(count_ts) > _ceil_min(st.r_ts[end])).sum())
    hasa0, hasa1 = st.r_hasa[prev], st.r_hasa[end]
    hasb0, hasb1 = st.r_hasb[prev], st.r_hasb[end]
    nc = bad | ~hasa0 | ~hasb0  # READING R-B3-F4
    counts["sets_not_computable"] = int(nc.sum())
    counts["sets_not_computable_bad"] = int(bad.sum())
    buy = ~nc & (~hasa1 | (st.r_ask[end] > st.r_ask[prev]))
    sell = ~nc & (~hasb1 | (st.r_bid[end] < st.r_bid[prev]))
    counts["buy"], counts["sell"] = int(buy.sum()), int(sell.sum())
    return Sweeps(end, buy, sell, st.r_ask[prev], st.r_bid[prev], counts, nc, count_ts, open_end)


# ------------------------------------------------------------------ F10.11 refills ----
def _latest_before(e_sorted: np.ndarray, i: np.ndarray, ts: np.ndarray) -> np.ndarray:
    """For each record index i: whether some e in e_sorted (record indices, ascending) has e < i and
    ts[i] - ts[e] <= REFILL_NS (ts is non-decreasing in the index, so the latest such e decides)."""
    if not len(e_sorted) or not len(i):
        return np.zeros(len(i), bool)
    k = np.searchsorted(e_sorted, i, side="left") - 1
    kk = np.clip(k, 0, None)
    return (k >= 0) & ((ts[i] - ts[e_sorted[kk]]) <= REFILL_NS)


NEVER = np.int64(np.iinfo(np.int64).max)  # the count time of a result that never becomes known


def _dependency_times(st: ZLStream, sw: Sweeps, i: np.ndarray) -> np.ndarray:
    """READING R-S5-A3 (iii): for each record index i, the latest c_S over every set whose test point e
    lies within the 100 ms before it (e < i in stream order, ts_recv(i) - ts_recv(e) <= 100 ms), whatever
    its side, price or result; NEVER when one of them has no closing record in its open interval (READING
    FixCoderB2-1); INT64_MIN when there is none."""
    out = np.full(len(i), np.int64(INT64_MIN), np.int64)
    e = np.concatenate([sw.end_idx, sw.open_end_idx]).astype(np.int64)
    c = np.concatenate([sw.count_ts, np.full(len(sw.open_end_idx), NEVER, np.int64)]).astype(np.int64)
    if not len(e) or not len(i):
        return out
    order = np.argsort(e, kind="stable")
    e, c = e[order], c[order]
    ts_e = st.r_ts[e]  # non-decreasing, as e is
    hi = np.searchsorted(e, i, side="left") - 1  # last set with e < i
    lo = np.searchsorted(ts_e, st.r_ts[i] - REFILL_NS, side="left")  # first with ts_recv >= ts(i) - 100 ms
    has = (hi >= 0) & (lo <= hi)
    if has.any():
        neg = RangeMin(-c)
        out[has] = -neg.query(lo[has], hi[has])
    return out


def refills(st: ZLStream, sw: Sweeps, with_nc: bool = False) -> tuple:
    """F10.11: a refill on side X = an A record at price p, side X, ts_recv within 100 ms after the batch end
    of a trade set that emptied touch level p on side X (F10.10 rule), that makes p the touch again (p is
    the touch after the record and was not just before it). Counted once its own batch's F_LAST exists
    (G1). Returns (time, side) of each refill: time = ts_recv of the A record's batch end, side 0 bid / 1
    ask. READING R-B3-F4 (refills follow F10.10's rule; overrules FeatureCoder2-12's "not counted"): an A
    record's refill test is not computable when it would need a bad state (the record's batch, or the state
    before it, is bad) and a computable sweep at p or a not-computable set lies within the 100 ms before it,
    or when it makes p the touch again, matches no computable sweep at p, and a not-computable set lies
    within the 100 ms before it. With ``with_nc`` the count times of those tests are returned too; every
    window holding one is invalid.
    READING R-S5-A3 (iii): a refill and a not-computable refill test are counted at max(ts_recv of the A
    record's own batch end, c_S of every set whose test point lies within the 100 ms before it); one that
    depends on a set with no closing record is never counted (READING FixCoderB2-1). Only counted sets
    (``sw``'s arrays) can be matched or open a not-computable span (R-S5-A3 (v))."""
    n = len(st.r_ts)
    times, sides, nc_times = [], [], []
    counts = {"refill_candidates": 0, "refills_bid": 0, "refills_ask": 0, "refills_bad_batch": 0,
              "refill_tests_not_computable": 0, "refills_late_mark": 0, "refill_tests_nc_late_mark": 0,
              "refills_never_counted": 0, "refill_tests_nc_never_counted": 0}
    empty = (np.zeros(0, np.int64), np.zeros(0, np.int8), counts)
    if n < 2:
        return (*empty, np.zeros(0, np.int64)) if with_nc else empty
    bad_full = np.concatenate([st.batch_bad, [False]])
    nc_ends = np.sort(sw.end_idx[sw.nc]) if len(sw.nc) else np.zeros(0, np.int64)
    for side_code, side_out, sw_mask, sw_p, touch, has in (
            (S_BID, 0, sw.sell, sw.bid_p, st.r_bid, st.r_hasb),
            (S_ASK, 1, sw.buy, sw.ask_p, st.r_ask, st.r_hasa)):
        i = np.flatnonzero((st.r_act == A_ADD) & (st.r_side == side_code))
        i = i[i >= 1]
        p = st.r_px[i]
        makes = has[i] & (touch[i] == p) & ~(has[i - 1] & (touch[i - 1] == p))
        counts["refill_candidates"] += int(makes.sum())
        match = np.zeros(len(i), bool)
        e_sw, p_sw = sw.end_idx[sw_mask], sw_p[sw_mask]  # computable sweeps on side X only
        if len(i) and len(e_sw):
            prices = np.unique(p_sw)
            r_sw = np.searchsorted(prices, p_sw)
            r_c = np.searchsorted(prices, p)
            known = (r_c < len(prices)) & (prices[np.clip(r_c, 0, len(prices) - 1)] == p)
            big = np.int64(n + 1)
            comp_sw = r_sw.astype(np.int64) * big + e_sw
            order = np.argsort(comp_sw, kind="stable")
            comp_sw, e_sorted = comp_sw[order], e_sw[order]
            r_sorted = r_sw[order]
            comp_c = r_c.astype(np.int64) * big + i
            k = np.searchsorted(comp_sw, comp_c, side="left") - 1
            kk = np.clip(k, 0, None)
            match = known & (k >= 0) & (r_sorted[kk] == r_c) & (e_sorted[kk] < i)
            match &= (st.r_ts[i] - st.r_ts[e_sorted[kk]]) <= REFILL_NS
        end = st.next_last[i]
        bad = bad_full[st.r_batch[i]] | bad_full[st.r_batch[i - 1]]
        near_nc = _latest_before(nc_ends, i, st.r_ts)
        counts["refills_bad_batch"] += int((match & bad & makes).sum())
        good = match & makes & ~bad & (end >= 0)
        nc = ((bad & (match | near_nc)) | (~bad & makes & ~match & near_nc)) & (end >= 0)  # R-B3-F4
        # READING R-S5-A3 (iii): count time = max(own batch end, c_S of every set within the 100 ms before)
        own = st.r_ts[np.clip(end, 0, None)]
        cnt_t = np.maximum(own, _dependency_times(st, sw, i))
        never = cnt_t == NEVER
        late = _ceil_min(np.where(never, 0, cnt_t)) > _ceil_min(own)
        counts["refills_never_counted"] += int((good & never).sum())
        counts["refill_tests_nc_never_counted"] += int((nc & never).sum())
        counts["refills_late_mark"] += int((good & ~never & late).sum())
        counts["refill_tests_nc_late_mark"] += int((nc & ~never & late).sum())
        good &= ~never
        nc &= ~never
        times.append(cnt_t[good])
        sides.append(np.full(int(good.sum()), side_out, np.int8))
        nc_times.append(cnt_t[nc])
        counts["refills_bid" if side_out == 0 else "refills_ask"] += int(good.sum())
        counts["refill_tests_not_computable"] += int(nc.sum())
    t = np.concatenate(times) if times else np.zeros(0, np.int64)
    s_ = np.concatenate(sides) if sides else np.zeros(0, np.int8)
    order = np.argsort(t, kind="stable")
    out = (t[order], s_[order], counts)
    if with_nc:
        nct = np.sort(np.concatenate(nc_times)) if nc_times else np.zeros(0, np.int64)
        return (*out, nct)
    return out


# ------------------------------------------------------------------ F10.7 QI1s ----
class RangeMin:
    """Sparse table for range minima over a fixed int64 array (inclusive ranges)."""

    def __init__(self, values: np.ndarray) -> None:
        v = np.asarray(values, np.int64)
        self.levels = [v]
        k = 1
        while 2 * k <= len(v):
            prev = self.levels[-1]
            self.levels.append(np.minimum(prev[:-k], prev[k:]))
            k *= 2

    def query(self, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
        lo = np.asarray(lo, np.int64)
        hi = np.asarray(hi, np.int64)
        length = hi - lo + 1
        if np.any(length < 1):
            raise ValueError("empty range")
        j = np.floor(np.log2(length)).astype(np.int64)  # then made exact (no float rounding at 2^k)
        j -= (np.left_shift(np.int64(1), j) > length).astype(np.int64)
        j += (np.left_shift(np.int64(1), j + 1) <= length).astype(np.int64)
        out = np.empty(len(lo), np.int64)
        for lev in np.unique(j):
            sel = j == lev
            arr = self.levels[int(lev)]
            out[sel] = np.minimum(arr[lo[sel]], arr[hi[sel] - (1 << int(lev)) + 1])
        return out


@dataclass
class AsOfStates:
    """The as-of function of the book on the program's clock: the last update at each distinct ts_recv
    (READING FeatureCoder2-7, after E33:R-L11)."""

    ts: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    bq: np.ndarray
    aq: np.ndarray
    hasb: np.ndarray
    hasa: np.ndarray
    bad: np.ndarray
    iid: np.ndarray

    @classmethod
    def of(cls, st: ZLStream) -> AsOfStates:
        i = st.u_idx
        ts = st.r_ts[i]
        keep = np.r_[ts[1:] != ts[:-1], True] if len(ts) else np.zeros(0, bool)
        ii = i[keep]
        return cls(st.r_ts[ii], st.r_bid[ii], st.r_ask[ii], st.r_bq[ii], st.r_aq[ii], st.r_hasb[ii],
                   st.r_hasa[ii], st.batch_bad[keep], st.r_iid[ii])

    @classmethod
    def every_update(cls, st: ZLStream) -> AsOfStates:
        """Every F_LAST book update as a state, including earlier updates that share a ts_recv with a later
        one (READING R-B3-F1, F10.7's "book states"; overrules FeatureCoder2-7 for F10.7 and F10.8)."""
        i = st.u_idx
        return cls(st.r_ts[i], st.r_bid[i], st.r_ask[i], st.r_bq[i], st.r_aq[i], st.r_hasb[i], st.r_hasa[i],
                   st.batch_bad.copy(), st.r_iid[i])

    def index(self, u: np.ndarray) -> np.ndarray:
        """P0.3 "as of u": index of the last state with ts_recv <= u, -1 if none."""
        return np.searchsorted(self.ts, np.asarray(u, np.int64), side="right") - 1

    def mid2(self, u: np.ndarray, front: int) -> tuple[np.ndarray, np.ndarray]:
        """bid_1 + ask_1 as of u and whether the mid is defined (both sides, bid_1 < ask_1, not bad) on
        D's front (READING FeatureCoder2-14: a state of another instrument_id is not D's book)."""
        k = self.index(u)
        if not len(self.ts):
            return np.zeros(k.shape, np.int64), np.zeros(k.shape, bool)
        kk = np.clip(k, 0, None)
        ok = ((k >= 0) & self.hasb[kk] & self.hasa[kk] & (self.bid[kk] < self.ask[kk]) & ~self.bad[kk]
              & (self.iid[kk] == front))
        return np.where(ok, self.bid[kk] + self.ask[kk], 0).astype(np.int64), ok


def _last_true_index(mask: np.ndarray) -> np.ndarray:
    idx = np.where(mask, np.arange(len(mask)), -1)
    return np.maximum.accumulate(idx) if len(idx) else idx


def qi1s(s: AsOfStates, q: np.ndarray, open_mask_of_ts, front: int | None = None) -> tuple[np.ndarray, np.ndarray]:  # noqa: ANN001, E501
    """F10.7 at query instants q (UTC ns). qb~ = 0 if the most recent change of bid_1 with ts_recv in
    (q - 1 s, q] was an increase (from an undefined bid_1 counts as an increase); else the min of qb_1 over
    the states with ts_recv in [t_c, q] and the state as of t_c, t_c = max(q - 1 s, last change of bid_1);
    when t_c is the change's time the set starts at the change's own state (READING R-S3-E06).
    qa~ symmetric (0 after a decrease of ask_1; from undefined counts as a decrease).
    Valid iff M_ZL is defined as of q (both sides, bid_1 < ask_1, not bad: READING R-S3-E08) and at every
    state of the bid's and the ask's state sets (READING R-S5-B2; a side that is 0 by the increase or
    decrease rule is checked over the set from its last change: READING FixCoderB2-3), no state
    from the one as of q - 1 s to the one as of q lies outside open time (READING FeatureCoder2-8) or (with
    ``front``) belongs to another instrument_id (READING FeatureCoder2-14), and qb~ + qa~ > 0.
    READING R-S8-1: a bad state outside both state sets does not invalidate, and a bad update's bid_1 and
    ask_1 are undefined in change detection (the first good state after it is a change from undefined).
    ``open_mask_of_ts`` maps an array of ts to a bool array (open time). The states passed are every F_LAST
    update (AsOfStates.every_update, READING R-B3-F1); change detection runs over consecutive states."""
    q = np.asarray(q, np.int64)
    n_q = len(q)
    val = np.zeros(n_q)
    ok = np.zeros(n_q, bool)
    n = len(s.ts)
    if n == 0 or n_q == 0:
        return val, ok
    k = np.searchsorted(s.ts, q, side="right") - 1
    k1 = np.searchsorted(s.ts, q - SEASON_NS, side="right") - 1
    have = k >= 0
    kk = np.clip(k, 0, None)
    kk1 = np.clip(k1, 0, None)
    # states that can enter the minimum start at the state as of q - 1 s or at the first state with
    # ts_recv == q - 1 s, whichever is earlier (equal for as-of states; READING R-B3-F1 for every update)
    lo_chk = np.minimum(np.where(k1 >= 0, kk1, 0), np.searchsorted(s.ts, q - SEASON_NS, side="left"))
    closed = ~open_mask_of_ts(s.ts)
    closed_c = np.concatenate([[0], np.cumsum(closed.astype(np.int64))])
    # READING R-S8-1 (i): FeatureCoder2-8's bad term is overruled; bad states count only at the instant and in
    # the state sets (no_mid below). Its closed-time, other-id and no-state-as-of-q-1s terms stay (R-B3-F2).
    clean = (closed_c[kk + 1] - closed_c[lo_chk]) == 0
    if front is not None:
        other_c = np.concatenate([[0], np.cumsum((s.iid != front).astype(np.int64))])
        clean &= (other_c[kk + 1] - other_c[lo_chk]) == 0
    clean &= k1 >= 0  # the state as of q - 1 s must exist
    # READING R-S3-E08: invalid unless M_ZL is defined at the instant (both sides, bid_1 < ask_1, update
    # not bad; with ``front``, D's front): a locked or crossed state as of q gives no value; READING
    # R-S5-B2 extends the test to every state of either side's set (in the loop below)
    no_mid = ~(s.hasb & s.hasa & (s.bid < s.ask) & ~s.bad)
    if front is not None:
        no_mid |= s.iid != front
    mid_ok = ~no_mid[kk]
    no_mid_c = np.concatenate([[0], np.cumsum(no_mid.astype(np.int64))])
    qt = []
    for px, sz, has, improve_up in ((s.bid, s.bq, s.hasb, True), (s.ask, s.aq, s.hasa, False)):
        # READING R-S8-1 (ii): a bad update's bid_1 and ask_1 are undefined in change detection, so the first
        # good state after it is a change from undefined (an increase for bid_1, a decrease for ask_1)
        hasd = has & ~s.bad
        chg = np.ones(n, bool)
        chg[1:] = (hasd[1:] != hasd[:-1]) | (hasd[1:] & hasd[:-1] & (px[1:] != px[:-1]))
        imp = np.zeros(n, bool)
        imp[0] = hasd[0]
        moved = (px[1:] > px[:-1]) if improve_up else (px[1:] < px[:-1])
        imp[1:] = (hasd[1:] & ~hasd[:-1]) | (hasd[1:] & hasd[:-1] & moved)
        lastc = _last_true_index(chg)
        c = lastc[kk]
        recent = s.ts[c] > q - SEASON_NS
        zero = recent & imp[c]
        t_c = np.maximum(q - SEASON_NS, s.ts[c])
        kc = np.searchsorted(s.ts, t_c, side="right") - 1
        kc = np.clip(kc, 0, None)
        kl = np.searchsorted(s.ts, t_c, side="left")  # first state with ts_recv >= t_c (READING R-B3-F1)
        rm = RangeMin(np.where(has, sz, 0))
        lo = np.minimum(np.minimum(kc, kl), kk)
        # READING R-S3-E06: when t_c is the time of the last change (ts_recv of c >= q - 1 s, so t_c =
        # ts_recv of c), the set starts at the change's own state c in record order; states at the old
        # price that share its ts_recv are not in the minimum. (Otherwise every state from lo on is at
        # the current price already: lo > c.)
        lo = np.where(s.ts[c] >= q - SEASON_NS, c, lo)
        mins = rm.query(lo, kk)
        qt.append(np.where(zero, 0, mins))
        # READING R-S5-B2: M_ZL defined at every state of this side's set (R-S3-E06 / R-S5-B1 bounds),
        # checked also when the side is 0 by the increase (decrease) rule (READING FixCoderB2-3)
        mid_ok &= (no_mid_c[kk + 1] - no_mid_c[lo]) == 0
    qb, qa = qt
    den = qb + qa
    ok = have & clean & mid_ok & (den > 0)
    val = np.where(ok, (qb - qa) / np.where(den > 0, den, 1), 0.0)
    return val, ok
