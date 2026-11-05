"""E.36 P4 features of the ZL program, Coder-A (event-loop implementation; brief_FeatureCoder.md).

Protocol: reports/stage_e34_zl_protocol_v1.1.md (FROZEN v1.1), cited P<n>; "as E.32" text is
reports/stage_e32_discovery_protocol.md after P0.4's substitutions. Readings are marked
``# READING E33:<id>`` (E.33's readings file, inherited under INTERFACE36 section 0) or
``# READING FeatureCoder-<n>`` / ``# READING FixCoderA-<n>`` (new; reports/stage_e36_briefs/work/
FeatureCoder_readings.md) or ``# READING R-B3-<id>`` / ``# READING R-S3-E<nn>`` (lead rulings,
reports/stage_e36_protocol_readings.md).

Two passes per trade date D.

Pass 1 (``stream_zl``, ``bar_tables``): D's ZL MBP-1 records (P1.2 drops already applied by
data36.load_zl) are streamed once in ts_recv order. At every instant of D's open-time axis (minute
marks), at the 279 wall minutes 08:35..13:13 (instant states; READING E33:FA-31) and the one-second
marks F10.7/F10.8 need, the loop samples the book as of the instant (the last book update with
ts_recv <= instant, P0.3) and cumulative counters of every windowed quantity over open-time records
with ts_recv <= instant; a window of k minutes ending at axis mark p is cum[p] - cum[p - k] (P0.3,
READING E33:FA-1, E33:B-WIN-1). The ZS, ZM and ZL ohlcv-1m bars are placed on the same axis by
rule B (P0.3): the bar covering the open minute (mark q-1, mark q] is the bar stamped q - 1 min.

Pass 2 (``features_day``): the 43 features at the 263 decision minutes i = 0..262 (t = 08:35 + i
min) from D's pass-1 tables and those of the 20 trade dates before D (sigma_X(D), the trailing
20-date references, L1.3's fit on the 10 dates before D).

Units: Databento prices are int64 in 1e-9 units of the quote (ZL cents/lb, ZS cents/bu, ZM USD/short
ton). ZL mids are kept as the exact integer raw2 = bid_1 + ask_1 (twice the mid); the crush as the
exact integer C2 = 2e9 x C (READING E33:FA-29).
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np

# ------------------------------------------------------------------ constants ----
NS = 1_000_000_000
MIN_NS = 60 * NS
SEASON_NS = NS  # F10.7: seasoning 1.000 s
REFILL_NS = 100_000_000  # F10.11: refill window 100 ms
CT = ZoneInfo("America/Chicago")
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
I64_MAX = 2**63 - 1  # Databento UNDEF_PRICE
I64_MIN = -(2**63)
ACT_ADD, ACT_CANCEL, ACT_MODIFY = ord("A"), ord("C"), ord("M")
ACT_CLEAR, ACT_TRADE, ACT_FILL = ord("R"), ord("T"), ord("F")
SIDE_ASK, SIDE_BID, SIDE_NONE = ord("A"), ord("B"), ord("N")
F_LAST, F_MAYBE_BAD_BOOK = 1 << 7, 1 << 2

N_GRID = 263  # i = 0..262, t = 08:35 .. 12:57 (G_15, the largest grid; INTERFACE36 2)
N_REF = 279  # wall minutes 08:35..13:13 (trailing references, sigma_X, L1.3 samples)
TOD_DEN = 278.0  # C.1: (13:13 - 08:35) in minutes
I_1130 = 175  # 08:35 + 175 min = 11:30 (C.9)
MAX_LOOKBACK = 120  # L1.2: C(t - j min), j = 1..120
N_HIST = 20  # trade dates before D that pass 2 reads (sigma_X, trailing references)
N_FIT = 10  # L1.3: the 10 trade dates before D
FIT_MIN_DATES = 3  # L1.3: at least 3 dates or invalid
QI_MARKS = 300  # F10.8: the 300 one-second marks t - 299 s .. t
QI_MIN_VALID = 150  # F10.8: invalid if fewer than 150 valid marks
LAM_N, LAM_MIN = 60, 30  # F10.12: 60 intervals, invalid with fewer than 30
CLIP = 5.0  # P4 G4
TICK_CENTS_ZL = 0.01  # P0.3: ZL tick 0.01 cents/lb (L1.3 e_L, L2.7-L2.9 "/0.01")
TICK_CENTS_ZS = 0.25  # L2.1-L2.3 "/0.25"
TICK_USD_ZM = 0.10  # L2.4-L2.6 "/0.10"
TICK9 = {"ZL": 10_000_000, "ZS": 250_000_000, "ZM": 100_000_000}  # the same in 1e-9 units

FEATURES = (
    [f"C_{k}" for k in range(1, 14)] + ["C_15"]
    + [f"L1_{k}" for k in range(1, 9)] + [f"L2_{k}" for k in range(1, 10)]
    + [f"F10_{k}" for k in range(1, 13)]
)  # INTERFACE36 2: 43 columns in this order
FI = {name: k for k, name in enumerate(FEATURES)}
N_FEAT = len(FEATURES)
# P4 G4: clipped to [-5, 5] after their own normalisation: C.5, L1.1-L1.3, F10.1-F10.3,
# F10.10-F10.12, L2.1-L2.9; L1.4, L1.6 and L1.8 from the clipped L1.1, then clipped.
CLIPPED = tuple(
    ["C_5", "L1_1", "L1_2", "L1_3", "L1_4", "L1_6", "L1_8"] + [f"L2_{k}" for k in range(1, 10)]
    + ["F10_1", "F10_2", "F10_3", "F10_10", "F10_11", "F10_12"])
# not clipped: C.1-C.4, C.6-C.13, C.15, L1.5, L1.7, F10.4-F10.9
UNCLIPPED = tuple(f for f in FEATURES if f not in CLIPPED)
FAMILIES = {"F09c": [f"L1_{k}" for k in range(1, 9)], "F09p": [f"L2_{k}" for k in range(1, 10)],
            "F10": [f"F10_{k}" for k in range(1, 13)]}
FLAG_OF = {"F09c": "C_11", "F09p": "C_12", "F10": "C_13"}  # P4 G3

# ZL counters of pass 1, cumulative over open-time records with ts_recv <= instant
CNT = ("vol", "buy", "sell", "ntr", "ofi", "ofi_bad", "crb", "cra", "cr_bad",
       "swb", "sws", "sw_bad", "rfb", "rfa", "rf_bad", "idchg")
CI = {name: k for k, name in enumerate(CNT)}
N_CNT = len(CNT)


# ------------------------------------------------------------------ the open-time axis ----
def wall_ns(day: date, hh: int, mm: int, ss: int = 0) -> int:
    """CT wall time on calendar date ``day`` as UTC ns (zoneinfo, fold 0)."""
    dt = datetime(day.year, day.month, day.day, hh, mm, ss, tzinfo=CT)
    return (dt - EPOCH) // timedelta(microseconds=1) * 1000


@dataclass(frozen=True)
class Axis:
    """D's open-time axis (P0.3; READING E33:FA-1: open intervals (lo, hi], marks lo + 1 min .. hi,
    the instant shared by a skipped interval's two ends represented by the earlier end, 07:45:00;
    READING E33:FA-30 with rulings R-B3-FD1/FD2: D's actual session, a closed decision minute maps
    to the last mark before it, and a date without an overnight session starts with the previous
    trade date's day session)."""

    day: date
    intervals: tuple[tuple[int, int], ...]
    marks: np.ndarray  # minute marks (UTC ns)
    mark_iv: np.ndarray  # open interval of each mark
    n_prev: int  # marks that lie on the previous trade date (FD2)
    wall: np.ndarray  # the N_REF wall minutes 08:35..13:13 on D
    map_pos: np.ndarray  # index of the last mark <= wall[j]
    secs: np.ndarray  # one-second marks of the axis used by F10.7 and F10.8
    sec_iv: np.ndarray  # open interval of each second mark
    grid_sec: np.ndarray  # N_GRID: index in secs of the mapped decision mark of minute i

    def iv_of(self, ts: np.ndarray) -> np.ndarray:
        """Index of the open interval (lo, hi] holding each ts, or -1 (closed time)."""
        out = np.full(len(ts), -1, dtype=np.int64)
        for k, (lo, hi) in enumerate(self.intervals):
            out[(ts > lo) & (ts <= hi)] = k
        return out


def regular_intervals(day: date) -> list[tuple[int, int]]:
    """The regular grains schedule of D: (19:00 D-1, 07:45 D], (08:30, 13:20] (READING E33:FA-2)."""
    prev = day - timedelta(days=1)
    return [(wall_ns(prev, 19, 0), wall_ns(day, 7, 45)),
            (wall_ns(day, 8, 30), wall_ns(day, 13, 20))]


def build_axis(day: date, intervals: list[tuple[int, int]],
               prev_interval: tuple[int, int] | None = None) -> Axis:
    """Axis of D from its open intervals and, when D has no overnight session, the previous trade
    date's day session first (FD2)."""
    ivs = ([prev_interval] if prev_interval is not None else []) + list(intervals)
    marks, miv, n_prev, secs, siv = [], [], 0, [], []
    for k, (lo, hi) in enumerate(ivs):
        if (lo % MIN_NS) or (hi % MIN_NS) or hi <= lo:
            raise ValueError(f"{day}: open interval not on whole minutes")
        m = np.arange(lo + MIN_NS, hi + 1, MIN_NS, dtype=np.int64)
        marks.append(m)
        miv.append(np.full(len(m), k, dtype=np.int64))
        s = np.arange(lo + NS, hi + 1, NS, dtype=np.int64)
        secs.append(s)
        siv.append(np.full(len(s), k, dtype=np.int64))
        if prev_interval is not None and k == 0:
            n_prev = len(m)
    marks_a, secs_a = np.concatenate(marks), np.concatenate(secs)
    if np.any(np.diff(marks_a) <= 0):
        raise ValueError(f"{day}: minute marks not increasing")
    wall = np.array([wall_ns(day, (515 + j) // 60, (515 + j) % 60) for j in range(N_REF)],
                    dtype=np.int64)  # 515 = 08:35 in minutes
    map_pos = np.searchsorted(marks_a, wall, side="right") - 1
    if map_pos[0] < MAX_LOOKBACK:
        raise ValueError(f"{day}: fewer than {MAX_LOOKBACK} open minutes before 08:35")
    gmarks = marks_a[map_pos[:N_GRID]]
    gpos = np.searchsorted(secs_a, gmarks)
    if np.any(secs_a[gpos] != gmarks):
        raise ValueError(f"{day}: a decision mark is not a second mark")
    first = max(0, int(gpos[0]) - (QI_MARKS - 1))
    last = int(gpos[-1])
    return Axis(day, tuple(ivs), marks_a, np.concatenate(miv), n_prev, wall, map_pos,
                secs_a[first:last + 1], np.concatenate(siv)[first:last + 1], gpos - first)


def axis(day: date) -> Axis:
    """The regular-schedule axis of D (tests; the builder passes D's actual session)."""
    return build_axis(day, regular_intervals(day))


def _check_order(ts: np.ndarray, where: str) -> None:
    if len(ts) > 1 and np.any(np.diff(ts) < 0):  # P0.3 / LT4: every ordering on ts_recv
        raise ValueError(f"{where}: records are not in ts_recv order")


def _px_defined(p: int) -> bool:
    return p != I64_MAX and p != I64_MIN


# ------------------------------------------------------------------ OFI term (F10.1-F10.3) ----
def ofi_e(pb0: int, qb0: int, pa0: int, qa0: int, pb1: int, qb1: int, pa1: int, qa1: int) -> int:
    """F10.1: e_n = 1{bid_n >= bid_n-1} qb_n - 1{bid_n <= bid_n-1} qb_n-1
    - 1{ask_n <= ask_n-1} qa_n + 1{ask_n >= ask_n-1} qa_n-1 (crossed or locked states allowed)."""
    e = 0
    if pb1 >= pb0:
        e += qb1
    if pb1 <= pb0:
        e -= qb0
    if pa1 <= pa0:
        e -= qa1
    if pa1 >= pa0:
        e += qa0
    return e


# ------------------------------------------------------------------ F10.7 one side ----
class SideQI:
    """F10.7 seasoned-depth proxy of one side of the ZL touch (qb~ for the bid, qa~ for the ask).

    qb~ = 0 if the most recent change of bid_1 with ts_recv in (t - 1 s, t] was an increase (a
    change from an undefined bid_1 counts as an increase); else the min of qb_1 over the book
    states with ts_recv in [t_c, t] and the state as of t_c, t_c = max(t - 1.000 s, last change of
    bid_1). The ask is symmetric with "decrease". An undefined bid is -inf and an undefined ask
    +inf, so a change from undefined is an increase (bid) or a decrease (ask), as the text says; an
    undefined side has size 0. READING FeatureCoder-4: every book update is a state (several may
    share a ts_recv; ruling R-B3-F1); the set holds the states from the last change on (states
    before it, at the old price, are never in it); a bad update has both sides undefined. Only
    open-time updates of the instant's open interval are states here. READING R-B3-F2 (overrules
    FeatureCoder-4 (iv): no virtual state at the open; the ruling's chosen reading FeatureCoder2-8):
    the value is invalid (None) when the state as of u - 1 s is not an open-time state of the
    interval (no open-time update with ts_recv <= u - 1 s), so the one-second range never starts
    from a pre-open state.

    READING R-S5-B1 (checked, unchanged): at the tie, the last change of the touch price at
    exactly u - 1 s, the change is not in (u - 1 s, u] (no 0), t_c is the change's time, and the
    set starts at the change's own state (the deque restarts there), so old-price states that
    share that ts_recv are out. READING R-S5-B2: every state carries whether M_ZL is defined there
    (both sides, bid_1 < ask_1, update not bad); ``value`` sets ``set_ok`` to whether M_ZL is
    defined at every state of this side's set. READING R-S7-2 (overrules FixCoderA2-2 (a)): a side
    that is 0 by the change rule is still checked, its set running from the change's own state
    through the state as of u; the state before the change stays out, so a change from an
    undefined bid_1 keeps its effect. ``min_ok`` (reports only) is the overruled reading: True in
    the 0 case, else the same as ``set_ok``.
    """

    __slots__ = ("bid", "px", "first_ts", "chg_ts", "chg_fav", "dq", "set_ok", "min_ok")

    def __init__(self, bid: bool) -> None:
        self.bid = bid
        self.reset()

    def reset(self) -> None:
        """The start of an open interval: no open-time state yet (READING R-B3-F2)."""
        self.px: int | None = None
        self.first_ts: int | None = None
        self.chg_ts: int | None = None  # the last change between two open-time states
        self.chg_fav = False
        self.dq: deque = deque()  # (ts_recv, size, M_ZL defined at the state)
        self.set_ok = self.min_ok = True

    def update(self, ts: int, px: int, sz: int, mok: bool = True) -> None:
        """Apply a book update: px is the touch price (I64_MIN / I64_MAX when undefined); mok:
        M_ZL is defined at the state (READING R-S5-B2)."""
        if self.px is None:  # the interval's first state: its change status needs the pre-open
            self.px, self.first_ts = px, ts
            self.dq = deque([(ts, sz, mok)])
        elif px != self.px:
            self.chg_fav = px > self.px if self.bid else px < self.px
            self.chg_ts = ts
            self.dq = deque([(ts, sz, mok)])
            self.px = px
        else:
            self.dq.append((ts, sz, mok))

    def value(self, u: int) -> int | None:
        """qb~ (qa~) at instant u, every update with ts_recv <= u applied; u never decreases;
        None when the state as of u - 1 s is a pre-open state (READING R-B3-F2). Sets
        ``set_ok`` (READING R-S5-B2, R-S7-2) and ``min_ok`` (reports only)."""
        self.set_ok = self.min_ok = True
        lo = u - SEASON_NS
        if self.first_ts is None or self.first_ts > lo:
            return None  # READING R-B3-F2: the range would start from a pre-open state
        dq = self.dq
        # every state in (u - 1 s, u] now has an open-time predecessor, so chg_ts (the last change
        # between two open-time states) is the most recent change of the text
        if self.chg_ts is not None and self.chg_ts > lo and self.chg_fav:
            # READING R-S7-2: no minimum is taken, but the side's set is still checked. The deque
            # restarted at the change's own state and is not pruned while the change lies in the
            # last second (u never decreases), so it holds exactly that set
            self.set_ok = all(m for _, _, m in dq)
            return 0
        # keep the state as of t_c = max(u - 1 s, last change) and every state with ts_recv >= t_c
        # (READING R-S5-B1: at the tie the deque starts at the change's own state)
        while len(dq) >= 2 and dq[1][0] <= lo and dq[0][0] < lo:
            dq.popleft()
        self.set_ok = self.min_ok = all(m for _, _, m in dq)  # READING R-S5-B2
        return min(s for _, s, _ in dq)


def qi_value(qb: int, qa: int) -> float:
    """F10.7 QI1s = (qb~ - qa~)/(qb~ + qa~); NaN (invalid) if the denominator is 0."""
    den = qb + qa
    return (qb - qa) / den if den > 0 else math.nan


# ------------------------------------------------------------- pass 1: the ZL MBP-1 stream ----
class _Set:
    """F10.10 trade set: the T records sharing one ts_event (any side)."""

    __slots__ = ("ev", "pre_bid", "pre_ask", "pre_iv", "pre_iid", "pre_in_batch", "pre_bad",
                 "any_bad", "end_j", "close_j", "batch_mark", "n_batches", "last_end_ts",
                 "straddle")

    def __init__(self, ev: int, end_j: int = -1, close_j: int = -1) -> None:
        self.ev = ev
        self.pre_bid = self.pre_ask = I64_MAX
        self.pre_iv, self.pre_iid = -1, -1
        self.pre_in_batch, self.pre_bad, self.any_bad = False, None, False
        # READING R-S3-E11: the set's single test point (the F_LAST record at or after its last
        # T) and the first record of another ts_event after its last T (reports only)
        self.end_j, self.close_j = end_j, close_j
        self.batch_mark, self.n_batches = -1, 0
        self.last_end_ts, self.straddle = -1, False  # reports only (READING FixCoderA-3)


def set_test_points(ev: np.ndarray, act: np.ndarray, fl: np.ndarray) -> dict[int, tuple[int, int]]:
    """READING R-S3-E11: the single test point of every F10.10 trade set of a record stream.

    A set is the T records of one maximal run of consecutive records sharing a ts_event (READING
    E33:FA-10: a set ends at a record of another ts_event), as _ZLStream.run forms them. Its test
    point is the first F_LAST record at or after its last T (the batch end that completes the set;
    -1 if the stream holds none). Returns {index of the set's first T: (test point, index of the
    first record of another ts_event after the last T, or len(ev) if none)}."""
    tix = np.flatnonzero(act == ACT_TRADE)
    if len(tix) == 0:
        return {}
    n = len(ev)
    new_run = np.r_[True, ev[1:] != ev[:-1]]
    run = np.cumsum(new_run) - 1  # 0-based run id of every record
    starts = np.r_[np.flatnonzero(new_run), n]  # starts[r] = first record of run r; then n
    rt = run[tix]
    first = tix[np.r_[True, rt[1:] != rt[:-1]]]
    last = tix[np.r_[rt[1:] != rt[:-1], True]]
    fli = np.flatnonzero(fl & F_LAST)
    if len(fli):
        pos = np.searchsorted(fli, last)  # the first F_LAST index >= the last T
        end = np.where(pos < len(fli), fli[np.minimum(pos, len(fli) - 1)], -1)
    else:
        end = np.full(len(last), -1, np.int64)
    close = starts[run[last] + 1]
    return {int(f): (int(e), int(c)) for f, e, c in zip(first, end, close, strict=True)}


class _ZLStream:
    """One ts_recv-ordered pass over D's ZL MBP-1 records, sampling at the axis instants.

    A book update is the state after a record carrying F_LAST, of any action (F and R included),
    timed at that record's ts_recv; its batch is the records after the previous F_LAST record up to
    and including its own; the update is bad iff any record of its batch carries F_MAYBE_BAD_BOOK
    (P0.3, READING E33:FA-4). "As of u" is the last book update with ts_recv <= u."""

    def __init__(self, rec: np.ndarray, ax: Axis) -> None:
        ts_a = rec["ts_recv"].astype(np.int64)
        _check_order(ts_a, f"ZL {ax.day}")
        self.ax = ax
        self.ts = ts_a.tolist()
        self.ev = rec["ts_event"].astype(np.int64).tolist()
        self.act, self.side = rec["action"].tolist(), rec["side"].tolist()
        self.px, self.sz = rec["price"].tolist(), rec["size"].tolist()
        self.fl = rec["flags"].tolist()
        self.bpx, self.apx = rec["bid_px_00"].tolist(), rec["ask_px_00"].tolist()
        self.bsz, self.asz = rec["bid_sz_00"].tolist(), rec["ask_sz_00"].tolist()
        self.iid = rec["instrument_id"].astype(np.int64).tolist()
        self.iv = ax.iv_of(ts_a).tolist()
        # READING R-S3-E11: each trade set is tested once, at its completing batch end
        self.set_pts = set_test_points(rec["ts_event"].astype(np.int64),
                                       rec["action"].astype(np.int64),
                                       rec["flags"].astype(np.int64))
        inst = np.union1d(np.union1d(ax.marks, ax.wall), ax.secs)
        self.inst = inst
        self.inst_l = inst.tolist()
        self.inst_iv = ax.iv_of(inst).tolist()
        self.mark_at = np.searchsorted(inst, ax.marks)
        self.wall_at = np.searchsorted(inst, ax.wall)
        self.sec_at = np.searchsorted(inst, ax.secs)
        need = np.zeros(len(inst), bool)
        need[self.sec_at] = True
        self.need_qi = need.tolist()
        self.r_inst = (np.searchsorted(ts_a, inst, side="right") - 1).tolist()
        n = len(inst)
        self.o_raw2 = np.zeros(n, np.int64)
        self.o_ok = np.zeros(n, bool)
        self.o_spread = np.zeros(n, np.int64)
        self.o_touch = np.zeros(n, np.int64)
        self.o_iid = np.full(n, -1, np.int64)
        self.o_cnt = np.zeros((N_CNT, n), np.int64)
        self.o_qi = np.full(n, np.nan)
        self.cnt = [0] * N_CNT
        # book state as of the last update (P0.3)
        self.cur_raw2, self.cur_ok, self.cur_spread = 0, False, 0
        self.cur_touch, self.cur_iid = 0, -1
        # OFI predecessor (F10.1-F10.3)
        self.prev_state, self.prev_iv, self.prev_iid = None, None, None
        # F10.7
        self.qb, self.qa, self.qi_iv = SideQI(True), SideQI(False), None
        # current batch
        self.batch_bad, self.last_batch_bad, self.batch_no = False, False, 0
        self.n_onesided = 0
        self.db, self.da, self.tbb, self.tba = {}, {}, {}, {}
        self.bsets: list[_Set] = []
        self.cur_set: _Set | None = None
        # open refill windows [side_is_ask, p, deadline, iv, iid, after_j]
        self.rwin: list[list] = []
        # READING R-S3-E88: the 100 ms after a not-computable set [deadline, iv, iid, after_j]
        self.ncwin: list[list] = []
        # refill tests of this batch: (is_ask, match, near_nc, pre_bad, makes, dep); dep: the
        # latest count index c_S of the sets it depends on (None: one of them is never complete)
        self.rf_cand: list[tuple[bool, bool, bool, bool, bool, int | None]] = []
        # READING R-S5-A3: counts that enter the counters at a later record index (the count
        # time's record): {index: [(counter index, increment), ...]}
        self.pend: dict[int, list[tuple[int, int]]] = {}
        # READING R-S5-A3 (iii): every set's test point within the last 100 ms in stream order:
        # [ts_recv of the test point, its record index, its count index c_S or None]
        self.tp_recent: deque = deque()
        self.last_open_iid: int | None = None
        self.stats = {k: 0 for k in (
            "records", "records_open", "updates", "updates_open", "bad_updates_open", "trades_open",
            "ofi_terms", "ofi_bad_pairs", "cr_onesided_pairs", "cr_bad_batches", "sets",
            "sets_multi_batch", "sets_tested", "sets_known_late", "sets_known_late_mark",
            "sets_multi_straddle_mark", "sets_unclosed", "rf_unclosed", "rf_count_late",
            "rf_count_late_mark", "qi_b2_invalid", "qi_b2_wide_extra",
            "sets_bridge", "sw_bad", "sweeps_buy", "sweeps_sell", "refill_windows", "refills",
            "rf_bad", "rf_bad_state", "rf_nc_set", "nc_set_windows", "id_changes",
            "fr_records_open")}

    # -------------------------------------------------------------- the loop ----
    def run(self) -> tuple[dict[str, np.ndarray], dict[str, int]]:
        n_inst, ip = len(self.inst_l), 0
        r_inst = self.r_inst
        while ip < n_inst and r_inst[ip] < 0:
            self._snap(ip)
            ip += 1
        ts, ev, act, iv, iid, fl = self.ts, self.ev, self.act, self.iv, self.iid, self.fl
        cnt = self.cnt
        for j in range(len(ts)):
            k, f, a = iv[j], fl[j], act[j]
            o = k >= 0
            if o:
                if self.last_open_iid is not None and iid[j] != self.last_open_iid:
                    cnt[CI["idchg"]] += 1  # P4 G2: an F10 window spanning two ZL ids is invalid
                    self.stats["id_changes"] += 1
                self.last_open_iid = iid[j]
                self.stats["records_open"] += 1
                if a in (ACT_FILL, ACT_CLEAR):
                    self.stats["fr_records_open"] += 1
            if self.cur_set is not None and ev[j] != self.cur_set.ev:
                self.cur_set = None  # READING E33:FA-10: a set ends at a record of another ts_event
            if f & F_MAYBE_BAD_BOOK:
                self.batch_bad = True
            if j > 0 and o and iv[j - 1] == k and iid[j - 1] == iid[j]:
                self._cr_pair(j)  # F10.9 state difference of the pair (j-1, j), any action
            if a == ACT_TRADE:
                self._trade(j, o)
            elif a == ACT_ADD and (self.rwin or self.ncwin):  # READING R-S3-E88
                self._refill_check(j)
            if f & F_LAST:
                self._batch_end(j)
            if j in self.pend:  # READING R-S5-A3: counts whose count time is this record's
                for ci, inc in self.pend.pop(j):
                    cnt[ci] += inc
            while ip < n_inst and r_inst[ip] == j:
                self._snap(ip)
                ip += 1
        if self.pend:  # every count index is a record of the stream (READING R-S5-A3)
            raise ValueError(f"ZL {self.ax.day}: counts pending past the stream's end")
        self.stats["records"] = len(ts)
        return self._outputs(), self.stats

    # -------------------------------------------------------------- per record ----
    def _cr_pair(self, j: int) -> None:
        """F10.9 D_b(p): the decrease of the bid (ask) touch at p over the consecutive pair of
        front records (j-1, j) of any action: same price and lower size -> the decrease; touch
        price fell (ask: rose) from p -> the whole previous size at p. A pair with a one-sided
        state contributes 0 and is counted (READING FeatureCoder-2: a window holding one is
        invalid). READING FeatureCoder-5: a pair that bridges a skipped interval or two instrument
        ids has no term (the caller only passes pairs inside one open interval and one id)."""
        b0, a0, b1, a1 = self.bpx[j - 1], self.apx[j - 1], self.bpx[j], self.apx[j]
        if not (_px_defined(b0) and _px_defined(a0) and _px_defined(b1) and _px_defined(a1)):
            self.n_onesided += 1
            return
        if (self.fl[j - 1] & F_LAST) and self.last_batch_bad:
            # READING FeatureCoder-2: the state before b is a bad update (the book is undefined
            # from a bad update to the next good one, P0.3): a pair with a bad state
            self.n_onesided += 1
            return
        q0, q1 = self.bsz[j - 1], self.bsz[j]
        if b1 == b0:
            if q1 < q0:
                self.db[b0] = self.db.get(b0, 0) + (q0 - q1)
        elif b1 < b0:
            self.db[b0] = self.db.get(b0, 0) + q0
        q0, q1 = self.asz[j - 1], self.asz[j]
        if a1 == a0:
            if q1 < q0:
                self.da[a0] = self.da.get(a0, 0) + (q0 - q1)
        elif a1 > a0:
            self.da[a0] = self.da.get(a0, 0) + q0

    def _trade(self, j: int, o: bool) -> None:
        """A T record: C.5 / TI_k / lam60 counts by its own ts_recv (G1; READING E33:FA-22: sides A,
        B, N in volume, B and A in TI and sv), T_b(p) of F10.9, and the F10.10 trade set."""
        sz, sd, cnt = self.sz[j], self.side[j], self.cnt
        if o:
            cnt[CI["vol"]] += sz
            cnt[CI["ntr"]] += 1
            self.stats["trades_open"] += 1
            if sd == SIDE_BID:
                cnt[CI["buy"]] += sz
            elif sd == SIDE_ASK:
                cnt[CI["sell"]] += sz
        p = self.px[j]
        if sd in (SIDE_ASK, SIDE_NONE):  # T_b(p) for the bid: side A or N
            self.tbb[p] = self.tbb.get(p, 0) + sz
        if sd in (SIDE_BID, SIDE_NONE):  # for the ask: side B or N (FixVerify F8)
            self.tba[p] = self.tba.get(p, 0) + sz
        s = self.cur_set
        if s is None:
            s = _Set(self.ev[j], *self.set_pts[j])  # READING R-S3-E11: its single test point
            if j > 0:  # "the ask_1 as of the record before the set's first T"
                s.pre_bid, s.pre_ask = self.bpx[j - 1], self.apx[j - 1]
                s.pre_iv, s.pre_iid = self.iv[j - 1], self.iid[j - 1]
                s.pre_in_batch = not (self.fl[j - 1] & F_LAST)
                s.pre_bad = None if s.pre_in_batch else self.last_batch_bad
            self.cur_set = s
            self.stats["sets"] += 1
        if s.batch_mark != self.batch_no:
            if s.n_batches and not s.straddle:  # reports only (READING FixCoderA-3)
                m = self.ax.marks
                s.straddle = bool(np.searchsorted(m, s.last_end_ts, "left")
                                  < np.searchsorted(m, self.ts[j], "left"))
            s.batch_mark = self.batch_no
            self.bsets.append(s)

    def _refill_check(self, j: int) -> None:
        """F10.11: an A record at price p, side X, ts_recv within 100 ms after the batch end of a
        trade set that emptied touch level p on side X (F10.10 rule), that makes p the touch again
        (READING FeatureCoder-7: after the batch end in stream order, ts_recv <= batch end +
        100 ms; its own state shows p at the touch and the previous record's does not; one count
        per A record). READING R-S3-E88 (the ruling's chosen reading; extends FeatureCoder-7): the
        test is not computable when (i) it would read a bad state (its batch, or the state before
        it, is bad) and a computable sweep at its price on its side, or a not-computable set, lies
        within the 100 ms before it; or (ii) its states are good, it makes p the touch again, no
        computable sweep at p matches, and a not-computable set lies within the 100 ms before it.
        The A record is classified here and resolved at its batch end, where its batch's mark is
        known (G1)."""
        t = self.ts[j]
        self.rwin = [w for w in self.rwin if w[2] >= t]
        self.ncwin = [w for w in self.ncwin if w[0] >= t]
        sd, p, k, iid = self.side[j], self.px[j], self.iv[j], self.iid[j]
        if sd not in (SIDE_ASK, SIDE_BID):
            return
        is_ask = sd == SIDE_ASK
        match = any(w[0] == is_ask and w[1] == p and w[3] == k and w[4] == iid and j > w[5]
                    for w in self.rwin)
        # READING R-S3-E88 / FixCoderA-2: "a not-computable set" names no side or price: any set
        # whose F10.10 test (either side) was not computable, its batch end before j in stream
        # order, same open interval and id, ts_recv(j) <= that batch end + 100 ms
        near_nc = any(w[1] == k and w[2] == iid and j > w[3] for w in self.ncwin)
        if not (match or near_nc):
            return
        # READING R-S3-E88: the state before the A record is bad when the record before it ends a
        # bad batch (the book is undefined from a bad update to the next good one, P0.3); a
        # predecessor inside the A record's own batch shares that batch's mark
        pre_bad = bool(self.fl[j - 1] & F_LAST) and self.last_batch_bad
        tp = self.apx if is_ask else self.bpx
        makes = tp[j] == p and tp[j - 1] != p
        self.rf_cand.append((is_ask, match, near_nc, pre_bad, makes, self._rf_dep(j)))

    def _rf_dep(self, j: int) -> int | None:
        """READING R-S5-A3 (iii): the latest completion index c_S (max of test point and closing
        record) over every set whose 100 ms refill window or not-computable span holds A record j,
        or whose test point lies within the 100 ms before it (test point before j in stream order,
        ts_recv(j) <= its ts_recv + 100 ms; the windows and spans belong to such sets). None when
        one of them has no closing record in the stream (READING FixCoderA2-1: the test is then
        never counted); -1 when there is none."""
        t, tpr = self.ts[j], self.tp_recent
        while tpr and tpr[0][0] + REFILL_NS < t:
            tpr.popleft()
        dep = -1
        for _ts, tj, c in tpr:
            if tj < j:
                if c is None:
                    return None
                dep = max(dep, c)
        return dep

    # -------------------------------------------------------------- a book update ----
    def _batch_end(self, j: int) -> None:
        """The F_LAST record j ends its batch: the book update (P0.3) and the per-batch counts."""
        t, k, iid = self.ts[j], self.iv[j], self.iid[j]
        o, bad, cnt = k >= 0, self.batch_bad, self.cnt
        b, a, qb, qa = self.bpx[j], self.apx[j], self.bsz[j], self.asz[j]
        b_def, a_def = _px_defined(b), _px_defined(a)
        two = b_def and a_def and not bad
        new = (b, qb, a, qa) if two else None
        self.stats["updates"] += 1
        if o:
            self.stats["updates_open"] += 1
            self.stats["bad_updates_open"] += int(bad)
        # F10.1-F10.3: consecutive book updates; ruling R-B3-FD3a: no term for the first update
        # of an open interval; FD3c: crossed or locked two-sided states use the literal e_n; a pair
        # with a one-sided or bad state is counted (READING FeatureCoder-2: its window is invalid)
        if o and self.prev_iv == k and self.prev_iid == iid:
            if self.prev_state is None or new is None:
                cnt[CI["ofi_bad"]] += 1
                self.stats["ofi_bad_pairs"] += 1
            else:
                cnt[CI["ofi"]] += ofi_e(*self.prev_state, *new)
                self.stats["ofi_terms"] += 1
        self.prev_state, self.prev_iv, self.prev_iid = new, k, iid
        # P0.3: the book as of this update; the mid needs both sides, bid < ask and a good update
        self.cur_ok = two and b < a
        self.cur_raw2 = b + a if self.cur_ok else 0
        self.cur_spread = a - b if self.cur_ok else 0
        self.cur_touch = qb + qa if self.cur_ok else 0
        self.cur_iid = iid
        if o:  # F10.7 (READING FeatureCoder-4: open-time updates only; bad -> both sides undefined)
            if self.qi_iv != k:
                self._qi_reset(k)
            bok, aok = b_def and not bad, a_def and not bad
            mok = self.cur_ok  # READING R-S5-B2: M_ZL defined at this state
            self.qb.update(t, b if bok else I64_MIN, qb if bok else 0, mok)
            self.qa.update(t, a if aok else I64_MAX, qa if aok else 0, mok)
            self._cr_close(bad)
        cs = self.cur_set
        if cs is not None and cs.batch_mark != self.batch_no:
            # READING R-S5-A1: a batch inside the set's ts_event run that holds none of its T
            # records (between two of them, or after the last) still lies between the state
            # before the set's first T and its test point when the set has more T to come
            cs.any_bad = cs.any_bad or bad
        for s in self.bsets:
            self._eval_set(s, j, bad)
        # F10.11: a refill test counts once its batch's F_LAST is known (G1). Every candidate holds
        # match or near_nc (_refill_check). READING R-S3-E88: (i) a bad batch or a bad predecessor
        # state -> not computable; (ii) good states, p made the touch again, no computable sweep
        # matches (so a not-computable set lies within the 100 ms) -> not computable. READING
        # R-S5-A3 (iii): counted at max(this batch end, c_S of every set it depends on)
        for is_ask, match, _near_nc, pre_bad, makes, dep in self.rf_cand:
            if not o:
                continue
            if bad or pre_bad or (makes and not match):
                key = "rf_bad"
            elif makes:
                key = "rfa" if is_ask else "rfb"
            else:
                continue  # a computable test that finds no refill: nothing to count
            c = None if dep is None else max(j, dep)
            if c is None or self.iv[c] != k:
                # READING FixCoderA2-1: a set it depends on is not complete inside this open
                # interval, so its count time never comes there: not counted, no window holds it
                self.stats["rf_unclosed"] += 1
                continue
            self._count(c, j, CI[key])
            if key == "rf_bad":
                self.stats["rf_bad"] += 1
                self.stats["rf_bad_state" if (bad or pre_bad) else "rf_nc_set"] += 1
            else:
                self.stats["refills"] += 1
            if self.ts[c] > t:  # reports only: the count time lies after the batch end
                self.stats["rf_count_late"] += 1
                if self._mark_between(t, self.ts[c]):
                    self.stats["rf_count_late_mark"] += 1
        self.last_batch_bad = bad
        self.batch_bad, self.n_onesided, self.batch_no = False, 0, self.batch_no + 1
        self.db, self.da, self.tbb, self.tba = {}, {}, {}, {}
        self.bsets, self.rf_cand = [], []

    def _cr_close(self, bad: bool) -> None:
        """F10.9 at an open-time batch end: Cb += sum_p max(0, D_b(p) - T_b(p)) (fills attributed
        first, no carry across batches); Ca symmetric. A bad batch contributes 0 and is counted."""
        cnt = self.cnt
        if bad:
            cnt[CI["cr_bad"]] += 1
            self.stats["cr_bad_batches"] += 1
            return
        if self.n_onesided:
            cnt[CI["cr_bad"]] += self.n_onesided
            self.stats["cr_onesided_pairs"] += self.n_onesided
        cnt[CI["crb"]] += sum(max(0, v - self.tbb.get(p, 0)) for p, v in self.db.items())
        cnt[CI["cra"]] += sum(max(0, v - self.tba.get(p, 0)) for p, v in self.da.items())

    def _eval_set(self, s: _Set, j: int, bad: bool) -> None:
        """F10.10 at the batch end j of a batch holding a T record of set s: a buy sweep if ask_1
        at the batch end > the ask_1 as of the record before the set's first T, or the ask side is
        empty; a sell sweep symmetric on the bid. READING R-S3-E11 (overrules FeatureCoder-6 (i)):
        the test is made once, at the set's test point s.end_j, the F_LAST record at or after its
        last T (the batch end that completes the set); the refill window opens there; an earlier
        batch end of the set tests nothing. READING R-S5-A3 (corrects R-S3-E11's count time): the
        results and not-computable flags are counted at c_S = max(ts_recv of the test point,
        ts_recv of the closing record, the first record after the last T of another ts_event),
        when the closing record lies in the set's open interval; else (v) the set is not counted.
        READING FeatureCoder-6 (ii)-(iv), R-B3-F4: a set whose pre-record lies in another open
        interval (or closed time, or another instrument) is not evaluated (ruling R-B3-FD3a by
        analogy; R-S3-E89: it never invalidates a window); a bad state before the set or at the
        batch end, or an undefined pre-touch on a side, makes the test not computable and its
        windows invalid (counted in sw_bad). READING FixCoderA-1 / R-S5-A1: a bad batch anywhere
        from the state before the set's first T to its test point (a batch of the set's ts_event
        run without a T of it included, _batch_end) makes the test not computable."""
        s.n_batches += 1
        if s.n_batches == 2:
            self.stats["sets_multi_batch"] += 1
        if s.pre_in_batch and s.pre_bad is None:
            s.pre_bad = bad  # the pre-record belongs to this batch
        s.any_bad = s.any_bad or bad  # READING FixCoderA-1, R-S5-A1
        s.last_end_ts = self.ts[j]
        if j != s.end_j:  # READING R-S3-E11: not the batch end that completes the set
            return
        k, iid, t = self.iv[j], self.iid[j], self.ts[j]
        # READING R-S5-A3 (i): the set is complete at its closing record; comp = max(test point,
        # closing record) (None: no record of another ts_event follows in the stream)
        comp = max(j, s.close_j) if s.close_j < len(self.ts) else None
        tpr = self.tp_recent  # READING R-S5-A3 (iii): every set's test point, for refill tests
        while tpr and tpr[0][0] + REFILL_NS < t:
            tpr.popleft()
        tpr.append((t, j, comp))
        # (ii), (v): its own results count at c_S = comp when the closing record lies in the
        # set's open interval, else never
        c_s = comp if (comp is not None and k >= 0 and self.iv[s.close_j] == k) else None
        if k < 0 or s.pre_iv != k or s.pre_iid != iid:
            self.stats["sets_bridge"] += 1
            return
        self.stats["sets_tested"] += 1
        # READING R-S5-A3 (v): with no closing record in the set's open interval (the interval or
        # the date's stream ends first) the test is made as R-S3-E11 says and opens its refill
        # windows and its not-computable span, but nothing of it is counted, so it invalidates no
        # window; a refill test that depends on it is not counted either (READING FixCoderA2-1)
        closed = c_s is not None
        if closed:
            self._late_stat(j, c_s)
            self.stats["sets_multi_straddle_mark"] += int(s.straddle)
        else:
            self.stats["sets_unclosed"] += 1
        a_end, b_end = self.apx[j], self.bpx[j]
        if s.any_bad or s.pre_bad:
            buy_ok = sell_ok = False
            n_bad = 1  # one not-computable test for the set (R-B3-F4)
        else:
            # READING FeatureCoder-6 (iv): a side whose pre-trade touch is undefined (a one-sided
            # state, G3 "empty book side") cannot be tested: not computable (its windows invalid)
            buy_ok, sell_ok = _px_defined(s.pre_ask), _px_defined(s.pre_bid)
            n_bad = int(not buy_ok) + int(not sell_ok)
        # READING R-S5-A3 (ii): the results and the not-computable flags enter the counters at
        # c_S; the refill window and the not-computable span open at the test point (R-S3-E11)
        if n_bad:
            if closed:
                self._count(c_s, j, CI["sw_bad"], n_bad)
                self.stats["sw_bad"] += n_bad
            # READING R-S3-E88: a not-computable set opens a 100 ms span for the refill test
            self.ncwin.append([t + REFILL_NS, k, iid, j])
            self.stats["nc_set_windows"] += 1
        if buy_ok and (not _px_defined(a_end) or a_end > s.pre_ask):
            if closed:
                self._count(c_s, j, CI["swb"])
                self.stats["sweeps_buy"] += 1
            # F10.11: the emptied ask level p = the pre-trade ask_1
            self.rwin.append([True, s.pre_ask, t + REFILL_NS, k, iid, j])
            self.stats["refill_windows"] += 1
        if sell_ok and (not _px_defined(b_end) or b_end < s.pre_bid):
            if closed:
                self._count(c_s, j, CI["sws"])
                self.stats["sweeps_sell"] += 1
            self.rwin.append([False, s.pre_bid, t + REFILL_NS, k, iid, j])
            self.stats["refill_windows"] += 1

    def _count(self, c: int, j: int, ci: int, inc: int = 1) -> None:
        """READING R-S5-A3: add inc to counter ci at count index c (now if c <= the current record
        j, else when the stream reaches record c, before the instants at its ts_recv are read)."""
        if c <= j:
            self.cnt[ci] += inc
        else:
            self.pend.setdefault(c, []).append((ci, inc))

    def _mark_between(self, t0: int, t1: int) -> bool:
        """Reports only: an axis minute mark lies in [t0, t1)."""
        m = self.ax.marks
        return bool(np.searchsorted(m, t0, "left") < np.searchsorted(m, t1, "left"))

    def _late_stat(self, j: int, c: int) -> None:
        """Reports only (READING FixCoderA-3, R-S5-A3): a counted set whose count time c_S (record
        c) lies after its test point j; "_mark" when an axis minute mark lies in [ts_recv(j),
        ts_recv(c)): the set's results enter a later minute than its test point.
        sets_multi_straddle_mark (set in _trade): a set of several batches with an axis mark in
        [ts_recv of a batch end of the set, ts_recv of the set's next T)."""
        if self.ts[c] <= self.ts[j]:
            return
        self.stats["sets_known_late"] += 1
        if self._mark_between(self.ts[j], self.ts[c]):
            self.stats["sets_known_late_mark"] += 1

    def _qi_reset(self, k: int) -> None:
        self.qb.reset()  # READING R-B3-F2: no virtual state at the open
        self.qa.reset()
        self.qi_iv = k

    # -------------------------------------------------------------- sampling ----
    def _snap(self, q: int) -> None:
        self.o_raw2[q], self.o_ok[q] = self.cur_raw2, self.cur_ok
        self.o_spread[q], self.o_touch[q] = self.cur_spread, self.cur_touch
        self.o_iid[q] = self.cur_iid
        self.o_cnt[:, q] = self.cnt
        if self.need_qi[q]:
            k = self.inst_iv[q]
            if k < 0:
                return
            if self.qi_iv != k:
                self._qi_reset(k)
            u = self.inst_l[q]
            qb, qa = self.qb.value(u), self.qa.value(u)  # always called: keeps the deques pruned
            # READING E33:FA-9: QI invalid when M_ZL at the instant is undefined; READING R-B3-F2
            if self.cur_ok and qb is not None and qa is not None:
                # READING R-S5-B2, R-S7-2: and invalid unless M_ZL is defined at every state of
                # the bid's and the ask's state sets (R-S3-E06 / R-S5-B1), a side that is 0 by the
                # change rule included
                if not (self.qb.set_ok and self.qa.set_ok):
                    self.stats["qi_b2_invalid"] += 1
                    # reports only: the instants R-S7-2 newly invalidates (the overruled reading
                    # passed them and their denominator is not 0)
                    if self.qb.min_ok and self.qa.min_ok and qb + qa > 0:
                        self.stats["qi_b2_wide_extra"] += 1
                    return
                self.o_qi[q] = qi_value(qb, qa)

    def _outputs(self) -> dict[str, np.ndarray]:
        ma, wa, sa = self.mark_at, self.wall_at, self.sec_at
        return {
            "zl_raw2": self.o_raw2[ma], "zl_ok": self.o_ok[ma], "zl_spread": self.o_spread[ma],
            "zl_touch": self.o_touch[ma], "zl_iid": self.o_iid[ma], "zl_cnt": self.o_cnt[:, ma],
            # READING R-S9-7: a closed wall minute has no valid mid (R-S9-6), so an open-time test
            # goes into zl_wok, the one mask of every consumer of this state (sigma_zl, l13_fit)
            "zl_wraw2": self.o_raw2[wa], "zl_wiid": self.o_iid[wa],
            "zl_wok": self.o_ok[wa] & (np.array(self.inst_iv)[wa] >= 0),
            "qi": self.o_qi[sa],
        }


def stream_zl(rec: np.ndarray, ax: Axis) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """[quote removed: 17 words]"""
    return _ZLStream(rec, ax).run()


# ------------------------------------------------------------------ pass 1: bars (rule B) ----
def bar_tables(bars: dict[str, np.ndarray],
               ax: Axis) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """Rule B (P0.3) on D's axis for each root's ohlcv-1m bars (ts_event = the bar's start; a bar
    stamped m covers [m, m + 1 min) and is usable at t iff m <= t - 1 min).

    At axis marks: X(q) = the close of the last usable bar, the latest bar covering an open minute
    up to (mark q-1, mark q]; READING FeatureCoder-1: defined only when the root is not stale at q
    (its last bar is stamped t - 1 min or t - 2 min on the wall clock, so at a session's first
    mark only its opening bar counts), at every sample point, and only when that minute holds
    exactly one bar (two bars of different ids in one minute give no price). bvolcum: cumulative
    bar volume of the axis minutes (L1.7: a missing bar adds 0; every bar of the minute is
    summed). bmulti: a minute with bars of two ids (P4 G2 front change). At the wall minutes w
    (instant states, READING E33:FA-31): ws* = the bar stamped w - 1 min (sigma_X: "an interval
    with a missing bar is skipped, not filled"); wb* = the same or, if missing, the bar stamped
    w - 2 min (L1.3 samples, READING FeatureCoder-1). Bars with volume 0 never exist in
    ohlcv-1m; any such bar is ignored and counted."""
    stamp = ax.marks - MIN_NS
    n = len(stamp)
    out: dict[str, np.ndarray] = {}
    stats: dict[str, int] = {}
    for root, arr in bars.items():
        r = root.lower()
        st = arr["ts_event"].astype(np.int64)
        vol = arr["volume"].astype(np.int64)
        cl = arr["close"].astype(np.int64)
        iid = arr["instrument_id"].astype(np.int64)
        pos = np.searchsorted(stamp, st)
        on = (pos < n) & (stamp[np.minimum(pos, n - 1)] == st)
        live = on & (vol > 0)
        svol = np.zeros(n, np.int64)
        np.add.at(svol, pos[live], vol[live])
        nb = np.zeros(n, np.int64)
        np.add.at(nb, pos[live], 1)
        close = np.zeros(n, np.int64)
        biid = np.full(n, -1, np.int64)
        close[pos[live]], biid[pos[live]] = cl[live], iid[live]
        multi = np.zeros(n, bool)
        for q in np.flatnonzero(nb > 1):
            ids = set(iid[live & (pos == q)].tolist())
            multi[q] = len(ids) > 1
        has = nb == 1
        idx = np.arange(n)
        last_any = np.maximum.accumulate(np.where(nb > 0, idx, -1))
        # P0.3 staleness on the wall clock (READING FeatureCoder-1): fresh iff the last bar is
        # stamped t - 1 min (slot q) or t - 2 min (slot q - 1 when mark q - 1 = mark q - 1 min)
        adj = np.r_[False, np.diff(ax.marks) == MIN_NS]
        fresh = (last_any >= 0) & ((last_any == idx) | ((last_any == idx - 1) & adj))
        ok = fresh & has[np.maximum(last_any, 0)]
        src = np.maximum(last_any, 0)
        out[f"{r}_bclose"] = np.where(ok, close[src], 0)
        out[f"{r}_bok"] = ok
        out[f"{r}_biid"] = np.where(ok, biid[src], -1)
        out[f"{r}_slot_iid"] = np.where(has, biid, -1)
        out[f"{r}_bstale"] = ~fresh
        out[f"{r}_bmulti"] = multi
        out[f"{r}_bvolcum"] = np.cumsum(svol)
        out.update(_wall_bars(r, st, vol, cl, iid, ax.wall))
        stats[f"{r}_bars"] = int(len(st))
        stats[f"{r}_bars_off_axis"] = int(np.count_nonzero(~on))
        stats[f"{r}_bars_vol0"] = int(np.count_nonzero(on & (vol <= 0)))
        stats[f"{r}_minutes_multi_id"] = int(np.count_nonzero(multi))
        stats[f"{r}_minutes_two_bars"] = int(np.count_nonzero(nb > 1))
    return out, stats


def _wall_bars(r: str, st: np.ndarray, vol: np.ndarray, cl: np.ndarray, iid: np.ndarray,
               wall: np.ndarray) -> dict[str, np.ndarray]:
    """[quote removed: 16 words]"""
    good: dict[int, tuple[int, int]] = {}
    dup: set[int] = set()
    for s_, v_, c_, i_ in zip(st.tolist(), vol.tolist(), cl.tolist(), iid.tolist(), strict=True):
        if v_ <= 0:
            continue
        if s_ in good or s_ in dup:
            dup.add(s_)
            good.pop(s_, None)
            continue
        good[s_] = (c_, i_)
    m = len(wall)
    ws_c, ws_ok, ws_i = np.zeros(m, np.int64), np.zeros(m, bool), np.full(m, -1, np.int64)
    wb_c, wb_ok, wb_i = np.zeros(m, np.int64), np.zeros(m, bool), np.full(m, -1, np.int64)
    for j, w in enumerate(wall.tolist()):
        b1, b2 = good.get(w - MIN_NS), good.get(w - 2 * MIN_NS)
        if b1 is not None:
            ws_c[j], ws_ok[j], ws_i[j] = b1[0], True, b1[1]
            wb_c[j], wb_ok[j], wb_i[j] = b1[0], True, b1[1]
        elif b2 is not None and (w - MIN_NS) not in dup:
            wb_c[j], wb_ok[j], wb_i[j] = b2[0], True, b2[1]
    return {f"{r}_wsclose": ws_c, f"{r}_wsok": ws_ok, f"{r}_wsiid": ws_i,
            f"{r}_wbclose": wb_c, f"{r}_wbok": wb_ok, f"{r}_wbiid": wb_i}


# ------------------------------------------------------------------ pass 1: one trade date ----
def win(cum: np.ndarray, p: int | np.ndarray, k: int) -> np.ndarray:
    """Sum over the open-time window of k minutes ending at axis mark p: records with ts_recv in
    (mark p-k, mark p] that lie in open time (P0.3; READING E33:B-WIN-1)."""
    return cum[..., p] - cum[..., p - k]


def zl_mid_ticks(p1: dict) -> np.ndarray:
    """M_ZL at every axis mark in ZL ticks, NaN where undefined (P0.3). raw2 is a multiple of the
    tick, so every value is an exact multiple of 0.5."""
    return np.where(p1["zl_ok"], p1["zl_raw2"] / (2.0 * TICK9["ZL"]), np.nan)


def _window_ok(cnt: np.ndarray, p: int | np.ndarray, k: int, bad: tuple[str, ...]) -> np.ndarray:
    """An F10 window is computable iff it holds no non-computable term of its own kind
    (READING FeatureCoder-2) and does not span two ZL instrument ids (P4 G2)."""
    ok = win(cnt[CI["idchg"]], p, k) == 0
    for b in bad:
        ok = ok & (win(cnt[CI[b]], p, k) == 0)
    return ok


def lam_slope(dm: np.ndarray, sv: np.ndarray) -> float:
    """F10.12 / P0.3: OLS slope of dM on sv with an intercept, numpy.linalg.lstsq on the centred
    regressor; NaN when the regressor has no variation (READING E33:FA-13)."""
    xc = sv - sv.mean()
    if not np.any(xc != 0):
        return math.nan
    a = np.column_stack([np.ones(len(xc)), xc])
    return float(np.linalg.lstsq(a, dm, rcond=None)[0][1])


def lam60_at(p1: dict, p: int, mz: np.ndarray | None = None) -> float:
    """F10.12 raw slope at axis mark p: the 60 one-minute intervals (mark q-1, mark q], q = p-59..p,
    of the open-time axis; an interval enters if it holds a T record (READING E33:FA-12) and both
    end mids are defined and of one ZL id (READING E33:FA-13); dM in ZL ticks, sv = B - S
    contracts (side N excluded); NaN with fewer than 30 such intervals, or when the 60-minute
    window spans two ZL ids (P4 G2)."""
    if p - LAM_N < 0:
        return math.nan
    cnt = p1["zl_cnt"]
    if win(cnt[CI["idchg"]], p, LAM_N) != 0:
        return math.nan
    mz = zl_mid_ticks(p1) if mz is None else mz
    q = np.arange(p - LAM_N + 1, p + 1)
    has_tr = (cnt[CI["ntr"], q] - cnt[CI["ntr"], q - 1]) > 0
    dm = mz[q] - mz[q - 1]
    iid = p1["zl_iid"]
    use = has_tr & ~np.isnan(dm) & (iid[q] == iid[q - 1])  # READING FeatureCoder-14
    if int(use.sum()) < LAM_MIN:
        return math.nan
    sv = ((cnt[CI["buy"], q] - cnt[CI["buy"], q - 1])
          - (cnt[CI["sell"], q] - cnt[CI["sell"], q - 1])).astype(np.float64)
    return lam_slope(dm[use], sv[use])


def day_series(p1: dict) -> dict[str, np.ndarray]:
    """Per-date statistics at the 279 reference minutes 08:35..13:13 that later dates' trailing
    20-date references pool (P0.3). Window statistics are taken at each minute's axis mark (a closed
    minute maps to the last mark before it; ruling R-B3-FD1), NaN where the window is not computable
    (READING E33:FA-16: undefined values carry no scale information; READING FeatureCoder-13)."""
    ps = p1["map_pos"][:N_REF]
    cnt = p1["zl_cnt"]
    s: dict[str, np.ndarray] = {}
    for k in (5, 15, 30):  # F10.1-F10.3 Obar_k: |OFI_k|
        v = np.abs(win(cnt[CI["ofi"]], ps, k)).astype(np.float64)
        s[f"ref_aofi{k}"] = np.where(_window_ok(cnt, ps, k, ("ofi_bad",)), v, np.nan)
    sw = (win(cnt[CI["swb"]], ps, 15) + win(cnt[CI["sws"]], ps, 15)).astype(np.float64)
    s["ref_sw15"] = np.where(_window_ok(cnt, ps, 15, ("sw_bad",)), sw, np.nan)  # F10.10 sbar_15
    rf = np.abs(win(cnt[CI["rfb"]], ps, 15) - win(cnt[CI["rfa"]], ps, 15)).astype(np.float64)
    s["ref_arf15"] = np.where(_window_ok(cnt, ps, 15, ("rf_bad", "sw_bad")), rf, np.nan)  # rbar_15
    mz = zl_mid_ticks(p1)
    s["ref_lam"] = np.array([lam60_at(p1, int(p), mz) for p in ps])  # F10.12 median
    s["ref_v15"] = win(cnt[CI["vol"]], ps, 15).astype(np.float64)  # C.5 Vbar (all sides)
    return s


def stream_day(zl: np.ndarray, bars: dict[str, np.ndarray], ax: Axis) -> tuple[dict, dict]:
    """Pass 1 of D: the ZL tables, the bar tables of ZL, ZS, ZM, the axis and the reference
    series; returns (tables, counts)."""
    zl_t, zl_stats = stream_zl(zl, ax)
    bar_t, bar_stats = bar_tables(bars, ax)
    p1 = {**zl_t, **bar_t, "marks": ax.marks, "map_pos": ax.map_pos, "wall_ns": ax.wall,
          "grid_sec": ax.grid_sec, "n_prev": np.int64(ax.n_prev)}
    p1.update(day_series(p1))
    return p1, {**zl_stats, **bar_stats}


# ------------------------------------------------------------------ pass 2: references ----
@dataclass(frozen=True)
class DayInfo:
    """Calendar facts of one trade date (cal36)."""

    day: date
    zl_front: int  # P0.3 ZL front (Z3 symbology)
    zs_ids: tuple[int, ...]  # instrument_ids on D's ZS.v.0 bars
    zm_ids: tuple[int, ...]
    seg: int  # P4 G2 segment (cal36.segment_id)
    releases: tuple[int, ...] = ()  # P3.6 rule 3 instants R (UTC ns)
    expiry_dates: int | None = None  # C.7 (cal36.expiry_trade_dates)
    monday_or_after_closure: bool = False  # C.10
    jja: bool = False  # C.15
    # the previous trade date's complete facts, known before D opens (READING R-B3-F5); D's own
    # zs_ids, zm_ids and seg come from its whole day and are reports only, never feature inputs
    prev_zl_front: int | None = None
    prev_bar_ids: tuple[tuple[int, ...], ...] | None = None  # (ZS, ZM, ZL) bar ids of that date
    prev_seg: int | None = None


def id_runs(slot_iid: np.ndarray, bmulti: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """One root's bar ids on the axis as runs (READING R-B3-F5): chg[q] = the number of live slots
    s <= q whose bars carry another id than the previous live slot's, or two ids; src[q] = the last
    live slot <= q (-1 if none). The bars of the live slots s..s' (s <= s') carry one id iff
    chg[s'] == chg[s]. Causal: chg[q] and src[q] read no slot after q."""
    n = len(slot_iid)
    live = (slot_iid >= 0) | bmulti
    src = np.maximum.accumulate(np.where(live, np.arange(n), -1))
    idx = np.flatnonzero(live)
    if len(idx) == 0:
        return np.zeros(n, np.int64), src
    sid = np.where(bmulti, -3, slot_iid)[idx]
    inc = (sid == -3) | np.concatenate([[False], sid[1:] != sid[:-1]])
    pos = np.searchsorted(idx, np.arange(n), side="right") - 1
    chg = np.where(pos >= 0, np.cumsum(inc)[np.maximum(pos, 0)], 0)
    return chg.astype(np.int64), src


def seg_cont(p1: dict, info: DayInfo) -> np.ndarray:
    """At each axis mark q: D continues the previous trade date's segment as known at q (P4 G2,
    point in time; READING R-B3-F5): that date's ZL front equals D's, its ZS, ZM and ZL bars carry
    one id each, and D's own bars usable at q (rule B: slots <= q) include at least one bar of each
    root and all carry that date's id of their root (READING FeatureCoder-19: a root not traded
    yet on D gives no evidence, so the segment is not confirmed). Never reads a bar after q."""
    n, n_prev = len(p1["marks"]), int(p1["n_prev"])
    if (info.prev_zl_front is None or info.prev_bar_ids is None
            or info.prev_zl_front != info.zl_front
            or any(len(ids) != 1 for ids in info.prev_bar_ids)):
        return np.zeros(n, bool)  # no previous date, another ZL front, or a two-id previous date
    ok = np.ones(n, bool)
    for r, ids in zip(("zs", "zm", "zl"), info.prev_bar_ids, strict=True):
        sid, multi = p1[f"{r}_slot_iid"], p1[f"{r}_bmulti"]
        bad = ((sid >= 0) & (sid != ids[0])) | multi
        bad[:n_prev] = False  # the previous date's own bars on an FD2 axis
        seen = (sid >= 0) | multi
        seen[:n_prev] = False
        ok &= (np.cumsum(bad) == 0) & (np.cumsum(seen) >= 1)
    return ok


def _complete(hist20: list[dict | None]) -> bool:
    return len(hist20) == N_HIST and all(h is not None for h in hist20)


def sigma_zl(hist20: list[dict | None]) -> float | None:
    """sigma_ZL(D) (P0.3 = E.32 0.3): the population SD of the 1-minute ZL mid changes, ticks,
    over the 278 one-minute intervals inside 08:35-13:13 of each of the 20 trade dates before D
    with valid mids at both ends, pooled across the dates (chained across rolls: no change spans
    two dates). Mids as of the wall minutes (READING E33:FA-31); an interval whose two mids belong
    to two ZL ids is skipped. READING E33:FA-15: None unless all 20 dates exist, or if no change."""
    if not _complete(hist20):
        return None
    ch = []
    for h in hist20:
        # READING R-S9-7 (i): zl_wok is false at a closed wall minute, so an interval with an end
        # there leaves the pool (an early close at 12:05: 278 intervals to 210)
        r2, ok, iid = h["zl_wraw2"][:N_REF], h["zl_wok"][:N_REF], h["zl_wiid"][:N_REF]
        use = ok[1:] & ok[:-1] & (iid[1:] == iid[:-1])
        ch.append((r2[1:] - r2[:-1])[use] / (2.0 * TICK9["ZL"]))
    allc = np.concatenate(ch)
    return float(np.std(allc)) if len(allc) else None


def sigma_bar(hist20: list[dict | None], root: str) -> float | None:
    """sigma_ZS(D), sigma_ZM(D) (P0.3): the population SD of the 1-minute bar-close changes, ticks
    of X, over the intervals inside 08:35-13:13 whose two end marks w - 1 min and w both have a
    usable bar under rule B (the bar stamped mark - 1 min; an interval with a missing bar is
    skipped, not filled: ProtocolReview N5), pooled over the 20 trade dates before D (chained
    across rolls); an interval whose two bars carry two ids is skipped. None as sigma_zl."""
    if not _complete(hist20):
        return None
    r, tick = root.lower(), float(TICK9[root])
    ch = []
    for h in hist20:
        c, ok, iid = h[f"{r}_wsclose"], h[f"{r}_wsok"], h[f"{r}_wsiid"]
        use = ok[1:] & ok[:-1] & (iid[1:] == iid[:-1])
        ch.append((c[1:] - c[:-1])[use] / tick)
    allc = np.concatenate(ch)
    return float(np.std(allc)) if len(allc) else None


def pooled_ref(hist20: list[dict | None], key: str, median: bool = False) -> float | None:
    """Trailing 20-date reference (P0.3): the mean (median where stated) of a statistic over the
    minute marks 08:35-13:13 of the 20 trade dates before D, over the marks where it is defined
    (READING E33:FA-16); None with fewer than 20 dates or no defined value."""
    if not _complete(hist20):
        return None
    allv = np.concatenate([h[key][~np.isnan(h[key])] for h in hist20])
    if len(allv) == 0:
        return None
    return float(np.median(allv)) if median else float(np.mean(allv))


def l13_fit(cur: DayInfo, hist: list[tuple[dict, DayInfo] | None]) -> dict | None:
    """L1.3's fit, before D's open: OLS O = a + b_S S + b_M M in natural units (O cents/lb, S
    cents/bu, M USD/short ton) on the clean 1-minute samples 08:35-13:13 of the 10 trade dates
    before D in D's segment, which before D's open is the previous trade date's segment (READING
    R-B3-F5; the fit applies at t only while D continues it, seg_cont). A sample at wall minute u:
    O = M_ZL as of u (READING E33:FA-31), S and
    M the closes of the last usable bars under rule B (stamped u - 1 min, or u - 2 min when that bar
    is missing; READING FeatureCoder-1), all on D's fronts, u outside every [R - 2 min, R + 30 min]
    of that date (P3.6 rule 3; READING E33:FA-18). At least 3 dates contributing a sample (READING
    E33:FA-17), else None. Centred lstsq with an intercept, a from the means (P0.3, P4 F09
    readings); rank < 3 -> None (READING E33:FA-19); sd_e = sqrt(SSR/n)/0.01 ZL ticks, and sd_e = 0
    -> None (READING FeatureCoder-9). READING R-B3-F5 (G2's fit-sample clause): a fit sample that
    carries another id than the previous date's makes the fit invalid; it is never fitted on the
    remaining samples. Every sample lies on a date before D."""
    if (cur.prev_zl_front is None or cur.prev_bar_ids is None or cur.prev_seg is None
            or any(len(ids) != 1 for ids in cur.prev_bar_ids)):
        return None  # no previous date, or a two-id previous date (its own segment)
    zs_id, zm_id = cur.prev_bar_ids[0][0], cur.prev_bar_ids[1][0]
    ys, xs, xm, n_dates = [], [], [], 0
    for item in hist[-N_FIT:]:
        if item is None or item[1].seg != cur.prev_seg:
            continue
        h, info = item
        other = ((h["zl_wok"] & (h["zl_wiid"] != cur.prev_zl_front)).any()
                 or (h["zs_wbok"] & (h["zs_wbiid"] != zs_id)).any()
                 or (h["zm_wbok"] & (h["zm_wbiid"] != zm_id)).any())
        if other:
            return None  # READING R-B3-F5: a fit sample would cross a front change
        # READING R-S9-7 (ii): zl_wok is false at a closed wall minute: no fit sample there
        ok = (h["zl_wok"] & h["zs_wbok"] & h["zm_wbok"])[:N_REF]
        wall = h["wall_ns"][:N_REF]
        for rel in info.releases:
            ok = ok & ~((wall >= rel - 2 * MIN_NS) & (wall <= rel + 30 * MIN_NS))
        if not ok.any():
            continue
        n_dates += 1
        ys.append(h["zl_wraw2"][:N_REF][ok] / 2e9)
        xs.append(h["zs_wbclose"][:N_REF][ok] / 1e9)
        xm.append(h["zm_wbclose"][:N_REF][ok] / 1e9)
    if n_dates < FIT_MIN_DATES:
        return None
    y, s, m = np.concatenate(ys), np.concatenate(xs), np.concatenate(xm)
    ms_, mm_ = float(s.mean()), float(m.mean())
    a_mat = np.column_stack([np.ones(len(y)), s - ms_, m - mm_])
    coef, _, rank, _ = np.linalg.lstsq(a_mat, y, rcond=None)
    if rank < 3:
        return None
    b_s, b_m = float(coef[1]), float(coef[2])
    resid = y - a_mat @ coef
    sd_e = math.sqrt(float(np.sum(resid * resid)) / len(y)) / TICK_CENTS_ZL
    if not sd_e > 0:
        return None
    return {"a": float(y.mean()) - b_s * ms_ - b_m * mm_, "b_S": b_s, "b_M": b_m, "sd_e": sd_e,
            "n_dates": n_dates, "n_samples": int(len(y))}


@dataclass
class Refs:
    """Everything pass 2 of D takes from the trade dates before D (constant within D)."""

    sigma: dict = field(default_factory=dict)  # "zl", "zs", "zm" -> ticks or None
    obar: dict = field(default_factory=dict)  # 5, 15, 30 -> F10.1-F10.3 Obar_k
    sbar15: float | None = None  # F10.10
    rbar15: float | None = None  # F10.11
    lam_med: float | None = None  # F10.12
    vbar: np.ndarray | None = None  # C.5, per grid minute
    l13: dict | None = None  # L1.3 fit


def build_refs(cur: DayInfo, hist: list[tuple[dict, DayInfo] | None]) -> Refs:
    """Constant-within-D inputs of pass 2; ``hist`` holds the N_HIST = 20 trade dates before D,
    oldest first (None where the date does not exist)."""
    if len(hist) != N_HIST:
        raise ValueError(f"hist must hold the {N_HIST} trade dates before D")
    h20 = [None if x is None else x[0] for x in hist]
    ref = Refs()
    ref.sigma = {"zl": sigma_zl(h20), "zs": sigma_bar(h20, "ZS"), "zm": sigma_bar(h20, "ZM")}
    ref.obar = {k: pooled_ref(h20, f"ref_aofi{k}") for k in (5, 15, 30)}
    ref.sbar15 = pooled_ref(h20, "ref_sw15")
    ref.rbar15 = pooled_ref(h20, "ref_arf15")
    ref.lam_med = pooled_ref(h20, "ref_lam", median=True)
    if _complete(h20):  # C.5: Vbar = the mean of V_ZL(15) at the same minute over the 20 dates
        ref.vbar = np.mean(np.stack([h["ref_v15"][:N_GRID] for h in h20]), axis=0)
    ref.l13 = l13_fit(cur, hist)
    return ref


# ------------------------------------------------------------------ pass 2: features ----
class _Row:
    """Feature values and validity of one decision minute (invalid -> 0, P4 G3)."""

    def __init__(self) -> None:
        self.v = np.zeros(N_FEAT)
        self.ok = np.ones(N_FEAT, bool)

    def set(self, name: str, value: float | None) -> None:
        k = FI[name]
        if value is None or not math.isfinite(value):
            self.v[k], self.ok[k] = 0.0, False
        else:
            self.v[k], self.ok[k] = float(value), True


def _div(num: float | None, den: float | None) -> float | None:
    if num is None or den is None or den == 0 or math.isnan(num) or math.isnan(den):
        return None
    return num / den


def _clip(x: float | None) -> float | None:
    return None if x is None else min(max(x, -CLIP), CLIP)


def _pos(x: float | None) -> float | None:
    """A scale that must be positive (sigma_X(D)); None otherwise (READING E33:FA-15)."""
    return x if (x is not None and x > 0) else None


class _DayCalc:
    """Pass-2 quantities of D shared by its rows. F09 sample points (P4 G3): O at an axis mark is
    defined iff M_ZL is defined there on D's ZL front (P0.3 symbology); S and M iff the root's last
    usable bar is defined there (rule B, not stale, one bar in the minute: READING FeatureCoder-1).
    P4 G2 per window (READING R-B3-F5): see win_ok; L1.3 applies at t only while D continues the
    previous date's segment as known at t (seg_cont)."""

    def __init__(self, p1: dict, info: DayInfo, ref: Refs) -> None:
        self.p1, self.info, self.ref = p1, info, ref
        self.n_prev = int(p1["n_prev"])
        self.o_ok = p1["zl_ok"] & (p1["zl_iid"] == info.zl_front)
        self.s_ok = p1["zs_bok"]
        self.m_ok = p1["zm_bok"]
        self.c_ok = self.o_ok & self.s_ok & self.m_ok
        self.runs = {"S": id_runs(p1["zs_slot_iid"], p1["zs_bmulti"]),
                     "M": id_runs(p1["zm_slot_iid"], p1["zm_bmulti"])}
        self.seg_cont = seg_cont(p1, info)
        self.raw2 = p1["zl_raw2"].astype(np.int64)
        self.zs = p1["zs_bclose"].astype(np.int64)
        self.zm = p1["zm_bclose"].astype(np.int64)
        if np.any(self.zm[self.m_ok] % 5):
            raise ValueError("ZM close not a multiple of 5e-9 USD: 4.4 x close is not an integer")
        # READING E33:FA-29: the crush exactly, C2 = 2e9 x C = 11 raw2_ZL + 4.4 M - 2 S (1e-9 units)
        self.c2 = np.where(self.c_ok, 11 * self.raw2 + (22 * self.zm) // 5 - 2 * self.zs, 0)
        self.mz = zl_mid_ticks(p1)
        self.cnt = p1["zl_cnt"]
        self.sig = {k: _pos(v) for k, v in ref.sigma.items()}

    def win_ok(self, a: int, b: int, roots: str, every: bool) -> bool:
        """P4 G2 per window, at t = mark b (READING R-B3-F5): the window's sample points (every
        mark a..b, or its two ends a and b) are defined for each root used ("O" the ZL book, "S",
        "M"; READING E33:FA-5); the bars of each leader root from the first to the last bar the
        window uses carry one id (a window holding bars of two ids is invalid, one wholly on one id
        is computed); a window reaching the previous trade date's session (FD2 axis) needs D to
        continue that date's segment as known at t. Reads no bar after t (rule B)."""
        if a < 0:
            return False
        if a < self.n_prev and not self.seg_cont[b]:
            return False
        for r in roots:
            okm = self.o_ok if r == "O" else (self.s_ok if r == "S" else self.m_ok)
            if not (okm[a:b + 1].all() if every else (okm[a] and okm[b])):
                return False
            if r != "O":
                chg, src = self.runs[r]
                if chg[src[b]] != chg[src[a]]:
                    return False
        return True

    def zc(self, p: int, k: int) -> float | None:
        """L1.1 / L1.2: (C(t) - mean_k)/sd_k, population mean and SD over C(t - j min), j = 1..k
        (P4 F09 readings); every sample point and C(t) defined (READING E33:FA-5) and the window
        on one id per root (G2, READING R-B3-F5); sd_k = 0 -> invalid (G3)."""
        if not self.win_ok(p - k, p, "OSM", True):
            return None
        w = self.c2[p - k:p]
        base = int(w[0])  # exact integer centring before the float statistics
        x = (w - base).astype(np.float64) / 2e9
        sd = float(x.std())
        if not sd > 0:
            return None
        return (float(int(self.c2[p]) - base) / 2e9 - float(x.mean())) / sd

    def l13(self, p: int) -> float | None:
        """[quote removed: 21 words]"""
        f = self.ref.l13
        if f is None or not self.c_ok[p] or not self.seg_cont[p]:  # READING R-B3-F5
            return None
        o = int(self.raw2[p]) / 2e9
        s, m = int(self.zs[p]) / 1e9, int(self.zm[p]) / 1e9
        return _div((o - f["a"] - f["b_S"] * s - f["b_M"] * m) / TICK_CENTS_ZL, f["sd_e"])

    def ol30(self, p: int) -> float | None:
        """L1.5 oL30 = 11 dO_30/(|11 dO_30| + |2.2 dM_30| + |dS_30|), dX_30 = X(t) - X(t - 30 min)
        on the open-time axis, in exact integers (each term x 2e9); invalid if the denominator is
        0 (G3)."""
        q = p - 30
        if not self.win_ok(q, p, "OSM", False):
            return None
        do2 = 11 * (int(self.raw2[p]) - int(self.raw2[q]))
        dm2 = 22 * (int(self.zm[p]) - int(self.zm[q])) // 5
        ds2 = 2 * (int(self.zs[p]) - int(self.zs[q]))
        den = abs(do2) + abs(dm2) + abs(ds2)
        return do2 / den if den else None

    def vrel(self, p: int) -> float | None:
        """L1.7 vrelL15 = V_ZL(15)/(V_ZL(15) + V_ZS(15) + V_ZM(15)), each the bar volume over the 15
        bars covering (mark p-15, mark p] (a missing bar adds 0); invalid if ZS or ZM is stale at t
        (G3) or the denominator is 0. No segment rule (G2 names L1.1-L1.6, L1.8; E33:B-F15;
        READING FeatureCoder-11). READING R-S3-E16 (overrules FeatureCoder-11's "bars of any id
        count"; R-B3-F5 as corrected 20:34 covers L1.7): invalid when, inside the window, a root's
        bars carry two ids (ZL, ZS and ZM: the feature uses all three)."""
        p1 = self.p1
        if p1["zs_bstale"][p] or p1["zm_bstale"][p]:
            return None
        if not all(self.bars_one_id(r, p - 14, p) for r in ("zl", "zs", "zm")):
            return None  # READING R-S3-E16
        vl, vs, vm = (float(win(p1[f"{r}_bvolcum"], p, 15)) for r in ("zl", "zs", "zm"))
        return _div(vl, vl + vs + vm)

    def bars_one_id(self, r: str, a: int, b: int) -> bool:
        """READING R-S3-E16: the bars of root r in the axis slots a..b (slot q = the bar stamped
        mark q - 1 min) carry one instrument id: no slot holds bars of two ids and the single-bar
        slots carry one id. A window without a bar passes (L1.7 adds 0 for a missing bar). Reads
        no slot after b (rule B)."""
        if self.p1[f"{r}_bmulti"][a:b + 1].any():
            return False
        sid = self.p1[f"{r}_slot_iid"][a:b + 1]
        ids = sid[sid >= 0]
        return len(ids) == 0 or bool(np.all(ids == ids[0]))

    def lead_ret(self, root: str, p: int, k: int) -> float | None:
        """L2.1-L2.6: (X(t) - X(t - k))/tick_X/(sigma_X(D) sqrt k), X = S (ZS) or M (ZM)."""
        close, sig = (self.zs, self.sig["zs"]) if root == "ZS" else (self.zm, self.sig["zm"])
        if sig is None or not self.win_ok(p - k, p, "S" if root == "ZS" else "M", False):
            return None
        return (int(close[p]) - int(close[p - k])) / TICK9[root] / (sig * math.sqrt(k))

    def gap(self, p: int, k: int) -> float | None:
        """L2.7-L2.9 gR_k = [b_S dS_k + b_M dM_k - dO_k]/0.01/(sigma_ZL(D) sqrt k), natural units,
        b_S and b_M from L1.3's fit for D."""
        f, sig = self.ref.l13, self.sig["zl"]
        if f is None or sig is None or not self.win_ok(p - k, p, "OSM", False):
            return None
        ds = (int(self.zs[p]) - int(self.zs[p - k])) / 1e9
        dm = (int(self.zm[p]) - int(self.zm[p - k])) / 1e9
        do = (int(self.raw2[p]) - int(self.raw2[p - k])) / 2e9
        return (f["b_S"] * ds + f["b_M"] * dm - do) / TICK_CENTS_ZL / (sig * math.sqrt(k))

    def w(self, key: str, p: int, k: int) -> int:
        return int(win(self.cnt[CI[key]], p, k))

    def wok(self, p: int, k: int, bad: tuple[str, ...] = ()) -> bool:
        return bool(_window_ok(self.cnt, p, k, bad))


def wall_is_open(p1: dict, i: int, p: int) -> bool:
    """READING R-S3-E17: the wall minute t = 08:35 + i min lies in open time iff it is itself an
    axis mark, i.e. its mapped mark p (the last mark <= t) equals t."""
    return int(p1["marks"][p]) == int(p1["wall_ns"][i])


# READING R-S9-6: the F09 features built from O(t): all but L1.7 (bar volumes) and L2.1-L2.6
F09_USES_O = ("L1_1", "L1_2", "L1_3", "L1_4", "L1_5", "L1_6", "L1_8", "L2_7", "L2_8", "L2_9")


def stale_at_closed_wall(p1: dict, r: str, i: int, p: int) -> bool:
    """READING R-S9-5, FixCoderA3-1: P0.3 staleness of root r at a closed wall minute t, on the wall
    clock (R-S3-E02): stale iff its last bar on the axis is stamped earlier than t - 2 min. The
    latest axis bar lies in slot p (stamped mark p - 1 min), so it is fresh only at t = mark p + 1
    min with a bar in slot p. A bar stamped in closed time is not on the axis and never counts."""
    vol = p1[f"{r}_bvolcum"]
    return not (int(p1["wall_ns"][i]) - int(p1["marks"][p]) == MIN_NS and vol[p] > vol[p - 1])


def _closed_wall_f09(row: _Row, d: _DayCalc, i: int, p: int) -> None:
    """READING R-S9-5, R-S9-6: F09 at a closed wall minute t, on top of the mapped mark's values.
    O(t) is undefined there, so every feature using it is invalid; a root stale at t (not at the
    mapped mark) makes every feature using it invalid (P4 G3). What stays is rS_k or rM_k and L1.7
    while their roots are fresh at t, whose closes are then the mark's (t = 12:06, the 12:04 bar).
    Windows stay on the mapped axis (R-S9-9). An open t changes nothing."""
    if wall_is_open(d.p1, i, p):
        return
    for name in F09_USES_O:  # READING R-S9-6
        row.set(name, None)
    s_stale = stale_at_closed_wall(d.p1, "zs", i, p)  # READING R-S9-5
    m_stale = stale_at_closed_wall(d.p1, "zm", i, p)  # READING R-S9-5
    if s_stale:
        for name in ("L2_1", "L2_2", "L2_3"):
            row.set(name, None)
    if m_stale:
        for name in ("L2_4", "L2_5", "L2_6"):
            row.set(name, None)
    if s_stale or m_stale:
        row.set("L1_7", None)


def _context(row: _Row, d: _DayCalc, i: int, p: int) -> None:
    """C.1-C.10, C.15 (P4 C = E.32 C on ZL); C.11-C.13 are set after the families."""
    p1, info, ref = d.p1, d.info, d.ref
    tod = i / TOD_DEN  # READING E33:FA-32: the wall minute index i (t = 08:35 + i min)
    row.set("C_1", tod)  # C.1 tod = (t - 08:35)/(13:13 - 08:35)
    row.set("C_2", tod * tod)  # C.2 tod^2
    # READING R-S3-E17 (overrules FeatureCoder-12): C.3 and C.4 are read as of the wall minute t
    # (E33:F31). At an open t the wall minute is t's axis mark, the same instant and state; at a
    # closed t (after an early halt, before a late open) the state is not a valid book, so the
    # value is invalid, never the copied state of the mapped mark (READING FixCoderA-4)
    ok = bool(p1["zl_ok"][p]) and wall_is_open(p1, i, p)  # READING E33:FA-24: a defined M_ZL
    row.set("C_3", min(int(p1["zl_spread"][p]) / TICK9["ZL"], 5.0) if ok else None)  # C.3
    row.set("C_4", math.log(1 + int(p1["zl_touch"][p])) if ok else None)  # C.4
    v15 = float(d.w("vol", p, 15))  # C.5 V_ZL(15): contracts of T records of all sides
    vbar = None if ref.vbar is None else float(ref.vbar[i])
    row.set("C_5", None if vbar is None else math.log((v15 + 1) / (vbar + 1)))
    sz = d.sig["zl"]
    row.set("C_6", None if sz is None else math.log(sz))  # C.6 log sigma_ZL(D)
    row.set("C_7", None if info.expiry_dates is None
            else min(info.expiry_dates, 60) / 60.0)  # C.7
    c8 = 1.0 if info.releases else 0.0  # C.8 the P3.6 rule-3 release flag (11:00 CT releases)
    row.set("C_8", c8)
    row.set("C_9", c8 if i >= I_1130 else 0.0)  # C.9 C.8 x 1{t >= 11:30}
    row.set("C_10", 1.0 if info.monday_or_after_closure else 0.0)  # C.10
    row.set("C_15", 1.0 if info.jja else 0.0)  # C.15 June-August


def _f09c(row: _Row, d: _DayCalc, p: int) -> None:
    """F09c L1.1-L1.8. P4 G4: L1.4, L1.6 and L1.8 are computed from the clipped L1.1 (READING
    FeatureCoder-3: the ZL text states it; E33:FA-3's unclipped composites do not apply)."""
    z30 = d.zc(p, 30)
    row.set("L1_1", z30)  # L1.1 zC30
    row.set("L1_2", d.zc(p, 120))  # L1.2 zC120
    row.set("L1_3", d.l13(p))  # L1.3 zRL
    z30c, z30c_5 = _clip(z30), _clip(d.zc(p - 5, 30))
    row.set("L1_4", None if (z30c is None or z30c_5 is None) else z30c - z30c_5)  # L1.4 dzC5
    ol = d.ol30(p)
    row.set("L1_5", ol)  # L1.5 oL30
    row.set("L1_6", None if (z30c is None or ol is None) else z30c * (1.0 - abs(ol)))  # L1.6
    vr = d.vrel(p)
    row.set("L1_7", vr)  # L1.7 vrelL15
    row.set("L1_8", None if (z30c is None or vr is None) else z30c * vr)  # L1.8


def _f09p(row: _Row, d: _DayCalc, p: int) -> None:
    """F09p L2.1-L2.9 (k = 5, 15, 30). READING FeatureCoder-10: gR_k is invalid whenever L1.3 is
    invalid at t."""
    l13_ok = bool(row.ok[FI["L1_3"]])
    for n, k in enumerate((5, 15, 30)):
        row.set(f"L2_{n + 1}", d.lead_ret("ZS", p, k))  # L2.1-L2.3 rS_k
        row.set(f"L2_{n + 4}", d.lead_ret("ZM", p, k))  # L2.4-L2.6 rM_k
        row.set(f"L2_{n + 7}", d.gap(p, k) if l13_ok else None)  # L2.7-L2.9 gR_k


def _f10(row: _Row, d: _DayCalc, i: int, p: int) -> None:
    """F10.1-F10.12 on the ZL book (P4 F10)."""
    ref = d.ref
    for n, k in enumerate((5, 15, 30)):
        ofi = d.w("ofi", p, k) if d.wok(p, k, ("ofi_bad",)) else None  # F10.1-F10.3 OFI_k
        row.set(f"F10_{n + 1}", _div(None if ofi is None else float(ofi), ref.obar.get(k)))
        b, s = float(d.w("buy", p, k)), float(d.w("sell", p, k))  # F10.4-F10.6 TI_k
        row.set(f"F10_{n + 4}", _div(b - s, b + s) if d.wok(p, k) else None)
    qi = d.p1["qi"]
    g = int(d.p1["grid_sec"][i])
    # F10.7 QI1s at t (NaN -> invalid). READING R-S3-E17: an instant, read as of the wall minute;
    # at a closed t it is invalid (no open-time book; never the mapped mark's value)
    row.set("F10_7", float(qi[g]) if wall_is_open(d.p1, i, p) else None)
    marks = qi[g - (QI_MARKS - 1):g + 1]  # F10.8: the 300 one-second marks t - 299 s .. t
    good = marks[~np.isnan(marks)]
    row.set("F10_8", float(good.mean()) if (len(good) >= QI_MIN_VALID and d.wok(p, 5))
            else None)  # READING FeatureCoder-15: the 5-minute window must hold one ZL id
    ca, cb = float(d.w("cra", p, 5)), float(d.w("crb", p, 5))  # F10.9 CR5
    row.set("F10_9", _div(ca - cb, ca + cb) if d.wok(p, 5, ("cr_bad",)) else None)
    sw = float(d.w("swb", p, 15) - d.w("sws", p, 15))  # F10.10 SW15
    row.set("F10_10", _div(sw, ref.sbar15) if d.wok(p, 15, ("sw_bad",)) else None)
    rf = float(d.w("rfb", p, 15) - d.w("rfa", p, 15))  # F10.11 RF15 (READING FeatureCoder-8)
    row.set("F10_11", _div(rf, ref.rbar15) if d.wok(p, 15, ("rf_bad", "sw_bad")) else None)
    med = None if ref.lam_med is None else abs(ref.lam_med)  # F10.12 lam60 / |median|
    row.set("F10_12", _div(lam60_at(d.p1, p, d.mz), med))


def features_day(p1: dict, info: DayInfo, ref: Refs) -> tuple[np.ndarray, np.ndarray]:
    """The 43 P4 features at i = 0..262 of D. Returns (values N_GRID x 43, valid N_GRID x 43);
    invalid values are 0 (G3), the family flags C.11-C.13 are set, then G4 clipping."""
    d = _DayCalc(p1, info, ref)
    vals = np.zeros((N_GRID, N_FEAT))
    oks = np.zeros((N_GRID, N_FEAT), bool)
    clip_k = np.array([FI[f] for f in CLIPPED])
    for i in range(N_GRID):
        p = int(p1["map_pos"][i])  # the axis mark of t (a closed t maps back; ruling R-B3-FD1)
        row = _Row()
        _context(row, d, i, p)
        _f09c(row, d, p)
        _f09p(row, d, p)
        _closed_wall_f09(row, d, i, p)  # READING R-S9-5, R-S9-6: before the family flags
        _f10(row, d, i, p)
        for fam, names in FAMILIES.items():  # P4 G3: C.11 F09c, C.12 F09p, C.13 F10
            row.set(FLAG_OF[fam], 1.0 if all(row.ok[FI[nm]] for nm in names) else 0.0)
        row.v[clip_k] = np.clip(row.v[clip_k], -CLIP, CLIP)  # P4 G4
        vals[i], oks[i] = row.v, row.ok
    return vals, oks
