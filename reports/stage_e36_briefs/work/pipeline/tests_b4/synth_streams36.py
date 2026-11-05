"""Record-level synthetic streams for E.36 B4 (protocol v1.1 P4.2: E.32 P4.2 first bullet with the planted
mechanisms moved to F09c, F09p and F10). Synthetic data only (RULES36 rule 4 does not bind it).

One trade date D gives
- ZL MBP-1 records in data36.MBP1_SPLIT (the format data36.load_zl_raw returns): event batches ending in an
  F_LAST record; adds, cancels, modifies (at the touch and deeper), trades (T records with aggressor side B, A
  or N; the post-fill size reduction on the T record itself, on a later C or M record of the batch, or in a later
  batch), sweeps and refills within 100 ms, F and R records, F_MAYBE_BAD_BOOK batches, records with
  ts_recv < ts_event, records that each P1.2 drop rule removes (snapshot / bad-ts_recv flags, ts_event before
  2020-11-30T22:00Z or 2 days before ts_recv, another instrument id), empty, locked and crossed books;
- ohlcv-1m bars for ZL (built from the synthetic ZL T records by ts_recv minute), ZS and ZM (latent minute paths
  correlated with ZL; every day-session minute present except the planted stale and missing minutes; one clean
  ZM bar-id change and one ZS date that carries two bar ids);
- ZL definition records (data36.zl_definitions format: limits, expiration, tick fields).

Rates follow reports/stage_e34_data_facts.md sections 2-4 (median 188,782 records a date, 131,302 in the day
session; A 42.5 %, C 39.2 %, M 8.0 %, T 10.1 %, F 0.1 %; F_LAST on 90 % of records; ts_event > ts_recv on
0.146 %; one snapshot-flagged record a date; side N on 1.4 % of records; day-session bars 290 of 290 for ZS and
ZM; ZL day-session sigma_1m 5.52 ticks, protocol 0.5).

Planted windows (label paths, F09 leader steps, F10 order-flow episodes) are scripted: inside a window no random
event is emitted, every book update is a scripted step, and the steps with their absolute times and prices are
returned in the date's info (the stream definition from which the tests compute hand values).

Dates: the 30 targets and the 22 history dates are real grains trade dates (2023-01-10..2023-03-24) so that both
builders run with their own real calendars, release files and Z3 symbology; FRONTS are the real ZL.v.0 ids of
those dates (checked against both calendars by test_synth36_streams.py)."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import guard36 as g  # noqa: E402,F401  (first: blocks `import databento`)
import data36  # noqa: E402  (dtypes only: MBP1_SPLIT, BAR_DTYPE, _def_dtype)
import databento_dbn as dbn  # noqa: E402  (InstrumentDefMsg dtype only)

CT = ZoneInfo("America/Chicago")
NS = 1_000_000_000
MS = 1_000_000
US = 1_000
MIN_NS = 60 * NS
TICK = {"ZL": 10_000_000, "ZS": 250_000_000, "ZM": 100_000_000}
F_LAST, F_SNAPSHOT, F_BAD_TS_RECV, F_BAD = 128, 32, 8, 4
A_, C_, M_, T_, F_, R_ = (ord(c) for c in "ACMTFR")
SA, SB, SN = ord("A"), ord("B"), ord("N")
UNDEF = int(np.iinfo(np.int64).max)
SEAL_END_NS = g.SEAL_END_NS

HISTORY = (
    "2023-01-10", "2023-01-11", "2023-01-12", "2023-01-13", "2023-01-17", "2023-01-18", "2023-01-19",
    "2023-01-20", "2023-01-23", "2023-01-24", "2023-01-25", "2023-01-26", "2023-01-27", "2023-01-30",
    "2023-01-31", "2023-02-01", "2023-02-02", "2023-02-03", "2023-02-06", "2023-02-07", "2023-02-08",
    "2023-02-09",
)
TARGETS = (
    "2023-02-10", "2023-02-13", "2023-02-14", "2023-02-15", "2023-02-16", "2023-02-17", "2023-02-21",
    "2023-02-22", "2023-02-23", "2023-02-24", "2023-02-27", "2023-02-28", "2023-03-01", "2023-03-02",
    "2023-03-03", "2023-03-06", "2023-03-07", "2023-03-08", "2023-03-09", "2023-03-10", "2023-03-13",
    "2023-03-14", "2023-03-15", "2023-03-16", "2023-03-17", "2023-03-20", "2023-03-21", "2023-03-22",
    "2023-03-23", "2023-03-24",
)
ALL_DATES = HISTORY + TARGETS
FRONT_SWITCH = "2023-02-16"  # real ZL.v.0 roll (cal36: 652024 -> 548775; P1.4 roll and after-roll dates)
FRONT_OLD, FRONT_NEW = 652_024, 548_775
SYMBOL = {FRONT_OLD: b"ZLH3", FRONT_NEW: b"ZLK3", 999_001: b"ZLN3"}
EXPIRY = {FRONT_OLD: "2023-03-14", FRONT_NEW: "2023-05-12", 999_001: "2023-07-14"}
OTHER_IID = 999_001  # a synthetic back-month id: its records meet P1.2 drop rule 3
ZS_IDS, ZS_SWITCH = (800_101, 800_102), ("2023-03-02", 2, 0)  # two ZS bar ids on 2023-03-02 (switch 02:00 CT)
ZM_IDS, ZM_SWITCH = (800_201, 800_202), "2023-02-16"  # clean ZM bar-id change at the trade-date boundary
LIMIT_HALF = 450  # ticks (4.50 c/lb) around the previous close
SIGMA_TB = 5.5  # the fixed sigma_ZL (ticks) both label builders get until the feature builders are final


def front_of(day: str) -> int:
    return FRONT_NEW if day >= FRONT_SWITCH else FRONT_OLD


def ct_ns(day: date | str, hh: int, mm: int, ss: float = 0.0) -> int:
    d = date.fromisoformat(day) if isinstance(day, str) else day
    whole = int(ss)
    stamp = datetime(d.year, d.month, d.day, hh, mm, whole, tzinfo=CT)
    return int(stamp.timestamp()) * NS + int(round((ss - whole) * NS))


def prev_day(day: str) -> date:
    return date.fromisoformat(day) - timedelta(days=1)


# ------------------------------------------------------------------ plants (stream definitions) ----
@dataclass(frozen=True)
class Step:
    """One scripted book update inside a planted window: the state after it (prices in ticks relative to the
    window base P when rel, else absolute), and how it is written (records)."""

    ts: int
    bid: int | None
    ask: int | None
    qb: int = 20
    qa: int = 20
    bad: bool = False
    rel: bool = True


@dataclass
class Window:
    """[lo, hi): no random event; the steps are the only book updates. base: 'bid' = the generator's bid at lo;
    an int = an absolute bid level in ticks (limit plants). kind and meta are saved for the tests."""

    name: str
    lo: int
    hi: int
    steps: list[Step]
    base: str | int = "bid"
    kind: str = "label"
    meta: dict = field(default_factory=dict)


def _label_windows(day: str, k: int, limits_abs: tuple[int, int] | None) -> list[Window]:
    """[quote removed: 16 words]"""
    t = lambda hh, mm, ss=0.0: ct_ns(day, hh, mm, ss)  # noqa: E731
    out: list[Window] = []
    if k == 1:  # LP1: FH up / down moves, TB vertical and up barrier; one step exactly at t + h + L
        steps = [Step(t(8, 54), 0, 1), Step(t(8, 59, 0.25), 9, 10), Step(t(9, 15, 0.5), 3, 4),
                 Step(t(9, 40, 0.75), 40, 41), Step(t(9, 52, 1.0), 12, 13),  # exactly 09:36 + 15 min + L
                 Step(t(10, 5, 0.25), -30, -29), Step(t(10, 20, 0.5), -2, -1)]
        out.append(Window("LP1", t(8, 54), t(10, 40), steps))
    if k == 7:  # LP2: entry fallback (ask empty at t + L), bad updates ignored by TB (one spans the whole
        # second 10:30:01: a bad book at t + L for t = 10:30 and at t + L + h), a TB down barrier
        steps = [Step(t(10, 0), 0, 1), Step(t(10, 5, 0.5), 0, None), Step(t(10, 5, 2.5), 0, 2),
                 Step(t(10, 5, 4.0), 0, 1), Step(t(10, 12, 0.3), 50, 51, bad=True), Step(t(10, 12, 0.6), 2, 3),
                 Step(t(10, 25, 0.2), -25, -24), Step(t(10, 30, 0.5), -24, -23, bad=True),
                 Step(t(10, 30, 1.5), -26, -25), Step(t(10, 41, 0.5), -20, -19)]
        out.append(Window("LP2", t(10, 0), t(11, 5), steps))
    if k in (11, 19):  # LP3: the bid side empties before the close and stays empty past 13:20 (exit marks)
        steps = [Step(t(12, 30), 0, 1), Step(t(12, 50, 0.5), 4, 5), Step(t(12, 59, 30.0), None, 6),
                 Step(t(13, 25), 3, 6)]
        out.append(Window("LP3", t(12, 30), t(13, 26), steps))
    if k == 15 and limits_abs is not None:  # LP4: the mid enters the high-limit proximity band and leaves it
        hl, ll = limits_abs
        band = hl - (2 * (hl + ll)) // 200  # an integer tick level at or below HL - 0.02 c (inside the band)
        steps = [Step(t(9, 30), band - 60, band - 59, rel=False), Step(t(9, 40, 0.5), band + 2, band + 3, rel=False),
                 Step(t(9, 55, 0.5), band - 1, band, rel=False), Step(t(10, 10, 0.5), band - 40, band - 39, rel=False)]
        out.append(Window("LP4", t(9, 30), t(10, 30), steps, base=band - 60, meta={"hl": hl, "ll": ll}))
    if k == 23:  # LP5: a locked book exactly at the decision minute 11:45:00 (i = 190)
        steps = [Step(t(11, 40), 0, 1), Step(t(11, 44, 59.5), 0, 0), Step(t(11, 45, 0.6), 0, 1),
                 Step(t(11, 50, 0.25), 3, 4)]
        out.append(Window("LP5", t(11, 40), t(12, 10), steps, meta={"entry_false_i": [190]}))
    if k == 2:  # LPbad: the update as of the decision minute 10:15:00 (i = 100) is bad (F_MAYBE_BAD_BOOK)
        steps = [Step(t(10, 14, 30.0), 0, 1), Step(t(10, 14, 59.7), 0, 1, bad=True), Step(t(10, 15, 0.4), 0, 1)]
        out.append(Window("LPbad", t(10, 14, 30.0), t(10, 16), steps, meta={"entry_false_i": [100]}))
    if k == 13:  # LP6: the bid side is empty for 20 minutes: short entries find no bid before the planned exit
        steps = [Step(t(10, 58), 0, 1), Step(t(11, 0, 0.5), None, 1), Step(t(11, 20, 0.5), -1, 1),
                 Step(t(11, 20, 2.5), 0, 1), Step(t(11, 30, 0.25), 2, 3)]
        out.append(Window("LP6", t(10, 58), t(11, 50), steps))
    return out


def _f10_window(day: str, k: int) -> list[Window]:
    """F10 plant (target k = 25): from 10:48 to 11:20:30 CT a scripted order-flow episode (sustained buy
    pressure: buyer-initiated trades and rising bids; buy sweeps with refills inside 100 ms; bid-side
    cancellations without trades). The records are scripted in make_zl_day (_f10_records); hand values are
    computed by the oracle from the records."""
    if k != 25:
        return []
    return [Window("F10", ct_ns(day, 10, 48), ct_ns(day, 11, 20, 30.0), [], kind="f10")]


@dataclass(frozen=True)
class BarPlant:
    """Leader-bar steps on one date: close offsets (ticks of the root) applied from bar stamp `from_ns` on,
    added to the latent path (F09c and F09p plants)."""

    root: str
    from_ns: int
    delta: int


def _leader_plants(day: str, k: int) -> tuple[list[BarPlant], list[Window]]:
    """F09p plant (target k = 24, t* = 11:30 CT): ZS steps +6, +5, +4 ticks at bars stamped t* - 3, - 12 and
    - 25 min, ZM steps -3, +4 at t* - 4 and - 20 min, so dS_k, dM_k differ at k = 5, 15, 30. F09c plant (target
    k = 26, t* = 12:00 CT): ZS jumps +12 ticks at bar 11:20 (the crush C = 11 O + 2.2 M - S falls by 3.00 c/bu),
    then ZL's book climbs 2 ticks (11:40) and 3 more (11:52), partly closing the dislocation (11 x 0.05 = 0.55
    c/bu of 3.00). Both freeze ZL's book from t* - 125 min to t* + 1 min (scripted steps only) so O(u) is known;
    ZS and ZM bars are flat in that span except the steps."""
    bars: list[BarPlant] = []
    wins: list[Window] = []
    if k == 24:
        ts = ct_ns(day, 11, 30)
        bars += [BarPlant("ZS", ts - 25 * MIN_NS, 4), BarPlant("ZS", ts - 12 * MIN_NS, 5),
                 BarPlant("ZS", ts - 3 * MIN_NS, 6), BarPlant("ZM", ts - 20 * MIN_NS, 4),
                 BarPlant("ZM", ts - 4 * MIN_NS, -3)]
        steps = [Step(ts - 125 * MIN_NS, 0, 1), Step(ts - 22 * MIN_NS + 250 * MS, 2, 3),
                 Step(ts - 8 * MIN_NS + 500 * MS, 1, 2), Step(ts - 2 * MIN_NS + 750 * MS, 4, 5)]
        wins.append(Window("F09p", ts - 125 * MIN_NS, ts + MIN_NS, steps, kind="f09",
                           meta={"t_star": ts, "flat_from": ts - 125 * MIN_NS}))
    if k == 26:
        ts = ct_ns(day, 12, 0)
        bars += [BarPlant("ZS", ct_ns(day, 11, 20), 12)]
        steps = [Step(ts - 125 * MIN_NS, 0, 1), Step(ct_ns(day, 11, 40, 0.5), 2, 3),
                 Step(ct_ns(day, 11, 52, 0.5), 5, 6)]
        wins.append(Window("F09c", ts - 125 * MIN_NS, ts + MIN_NS, steps, kind="f09",
                           meta={"t_star": ts, "flat_from": ts - 125 * MIN_NS}))
    return bars, wins


# ------------------------------------------------------------------ the ZL MBP-1 day ----
class _Out:
    """Column lists of MBP1_SPLIT records (one batch at a time)."""

    COLS = ("ts_recv", "ts_event", "instrument_id", "action", "side", "price", "size", "flags", "bid_px_00",
            "ask_px_00", "bid_sz_00", "ask_sz_00")

    def __init__(self) -> None:
        self.c: dict[str, list[int]] = {k: [] for k in self.COLS}

    def rec(self, ts: int, te: int, iid: int, act: int, side: int, px: int, sz: int, fl: int,
            bid: int | None, ask: int | None, qb: int, qa: int) -> None:
        c = self.c
        c["ts_recv"].append(ts)
        c["ts_event"].append(te)
        c["instrument_id"].append(iid)
        c["action"].append(act)
        c["side"].append(side)
        c["price"].append(px)
        c["size"].append(sz)
        c["flags"].append(fl)
        c["bid_px_00"].append(UNDEF if bid is None else bid * TICK["ZL"])
        c["ask_px_00"].append(UNDEF if ask is None else ask * TICK["ZL"])
        c["bid_sz_00"].append(0 if bid is None else qb)
        c["ask_sz_00"].append(0 if ask is None else qa)

    def array(self) -> np.ndarray:
        n = len(self.c["ts_recv"])
        arr = np.zeros(n, dtype=data36.MBP1_SPLIT)
        for k, v in self.c.items():
            arr[k] = np.asarray(v, dtype=arr.dtype[k])
        arr["rtype"] = 1
        arr["publisher_id"] = 1
        arr["sequence"] = np.arange(1, n + 1, dtype=np.uint32)
        arr["bid_ct_00"] = (arr["bid_sz_00"] > 0).astype(np.uint32) * 2
        arr["ask_ct_00"] = (arr["ask_sz_00"] > 0).astype(np.uint32) * 2
        arr["ts_in_delta"] = 15_000
        return arr


@dataclass
class _Book:
    bid: int | None
    ask: int | None
    qb: int
    qa: int


@dataclass(frozen=True)
class Rates:
    """[quote removed: 17 words]"""

    day: float = 6.6
    night: float = 1.03
    preopen: float = 0.2
    closed: float = 0.03
    p_move_day: float = 0.068
    p_move_night: float = 0.03
    p_trade: float = 0.112
    p_sweep: float = 0.006
    p_add: float = 0.37
    p_cancel: float = 0.30
    p_modify: float = 0.05
    p_replace: float = 0.03
    p_fill: float = 0.0012


def _session_times(rng: np.random.Generator, day: str, r: Rates) -> list[tuple[int, str]]:
    """Random batch times with their session tag ('open' sessions allow trades)."""
    pv = prev_day(day)
    segs = [(ct_ns(pv, 17, 0), ct_ns(pv, 19, 0), r.preopen / 4, "pre"),
            (ct_ns(pv, 19, 0, 0.5), ct_ns(day, 7, 45), r.night, "night"),
            (ct_ns(day, 7, 45), ct_ns(day, 8, 30), r.preopen, "pre"),
            (ct_ns(day, 8, 30, 0.2), ct_ns(day, 13, 20), r.day, "day"),
            (ct_ns(day, 13, 20), ct_ns(day, 13, 30), 0.5, "pre"),
            (ct_ns(day, 13, 30), ct_ns(day, 15, 59), r.closed, "pre")]
    out: list[tuple[int, str]] = []
    for lo, hi, rate, tag in segs:
        n = int(rng.poisson(rate * (hi - lo) / NS))
        ts = np.sort(rng.integers(lo, hi, size=n, dtype=np.int64))
        out += [(int(x), tag) for x in ts]
    return out


class ZLDay:
    """[quote removed: 16 words]"""

    def __init__(self, day: str, k: int, seed: int, open_bid: int, plants: list[Window],
                 episodes: dict, rates: Rates = Rates()) -> None:
        self.day, self.k = day, k
        self.rng = np.random.default_rng(seed)
        self.front = front_of(day)
        self.book = _Book(open_bid, open_bid + 1, 20, 20)
        self.out = _Out()
        self.windows = sorted(plants, key=lambda w: w.lo)
        self.ep = episodes
        self.r = rates
        self.last_ts = ct_ns(prev_day(day), 16, 0)
        self.swept: int | None = None
        self.info: dict = {"plants": [], "episodes": [], "counts": {}}

    # -- emission helpers --
    def _te(self, ts: int) -> int:
        """ts_event of a batch: ts_recv minus 0.1-2 ms; 0.146 % of batches get ts_event > ts_recv (data facts
        2). Capture lags above 1 s come only from the 'lag' episode (DF34: 354 records in 158M)."""
        u = self.rng.random()
        if u < 0.00146:
            return ts + int(self.rng.integers(1 * US, 5 * MS))
        return ts - int(self.rng.integers(100 * US, 2 * MS))

    def batch(self, ts: int, recs: list[tuple], te: int | None = None, iid: int | None = None) -> None:
        """recs: (action, side, price_ticks, size, extra_flags, book_after or None); F_LAST on the last record;
        book_after None keeps the current book. One ts_recv and one ts_event per batch."""
        ts = max(ts, self.last_ts)
        self.last_ts = ts
        te = self._te(ts) if te is None else te
        iid = self.front if iid is None else iid
        for j, (act, side, px, sz, xf, after) in enumerate(recs):
            if after is not None:
                self.book = after
            b = self.book
            fl = xf | (F_LAST if j == len(recs) - 1 else 0)
            pxv = 0 if px is None else px * TICK["ZL"]
            self.out.rec(ts, te, iid, act, side, pxv, sz, fl, b.bid, b.ask, b.qb, b.qa)

    def bk(self, bid: int | None = ..., ask: int | None = ..., qb: int | None = None,
           qa: int | None = None) -> _Book:
        b = self.book
        return _Book(b.bid if bid is ... else bid, b.ask if ask is ... else ask,
                     b.qb if qb is None else qb, b.qa if qa is None else qa)

    def sz(self, lo: int = 1, hi: int = 40) -> int:
        return int(self.rng.integers(lo, hi))

    # -- random events --
    def random_event(self, ts: int, tag: str) -> None:
        b, r, rng = self.book, self.r, self.rng
        if b.bid is None or b.ask is None:  # rebuild an empty side first
            self.batch(ts, [(A_, SB if b.bid is None else SA, (b.ask - 1) if b.bid is None else (b.bid + 1),
                             s := self.sz(5, 30), 0,
                             self.bk(bid=b.ask - 1, qb=s) if b.bid is None else self.bk(ask=b.bid + 1, qa=s))])
            return
        if b.ask - b.bid >= 2 and rng.random() < 0.7:  # fill a 2-tick spread with an improving add
            s = self.sz(1, 25)
            if rng.random() < 0.5:
                self.batch(ts, [(A_, SB, b.bid + 1, s, 0, self.bk(bid=b.bid + 1, qb=s))])
            else:
                self.batch(ts, [(A_, SA, b.ask - 1, s, 0, self.bk(ask=b.ask - 1, qa=s))])
            return
        trades = tag in ("day", "night")
        p_move = r.p_move_day if tag == "day" else r.p_move_night
        probs = np.array([p_move, r.p_trade if trades else 0.0, r.p_sweep if trades else 0.0, r.p_add,
                          r.p_cancel, r.p_modify, r.p_replace, r.p_fill if trades else 0.0])
        kind = int(rng.choice(8, p=probs / probs.sum()))
        [self._move, self._trade, self._sweep, self._add, self._cancel, self._modify, self._replace,
         self._fill][kind](ts)

    def _move(self, ts: int) -> None:
        b, up = self.book, self.rng.random() < 0.5
        s_new, s_far = self.sz(1, 30), self.sz(3, 40)
        if up:
            c = (C_, SA, b.ask, b.qa, 0, self.bk(ask=b.ask + 1, qa=s_far))
            a = (A_, SB, b.ask, s_new, 0, _Book(b.ask, b.ask + 1, s_new, s_far))
        else:
            c = (C_, SB, b.bid, b.qb, 0, self.bk(bid=b.bid - 1, qb=s_far))
            a = (A_, SA, b.bid, s_new, 0, _Book(b.bid - 1, b.bid, s_far, s_new))
        self.batch(ts, [c, a] if self.rng.random() < 0.8 else [c])

    def _trade(self, ts: int) -> None:
        b, rng = self.book, self.rng
        buy = rng.random() < 0.5
        touch = b.qa if buy else b.qb
        s = int(min(touch - 1, rng.geometric(0.35))) if touch > 1 else 0
        if s <= 0:
            self._add(ts)
            return
        side, px = (SB, b.ask) if buy else (SA, b.bid)
        if rng.random() < 0.137:  # aggressor unknown (data facts 2: side N on 2.19M records, 13.7 % of T)
            side = SN
        after = self.bk(qa=b.qa - s) if buy else self.bk(qb=b.qb - s)
        u = rng.random()
        if u < 0.35:  # the reduction on the T record itself
            self.batch(ts, [(T_, side, px, s, 0, after)])
        elif u < 0.92:  # the reduction on a later C or M record of the same batch
            red = (C_ if rng.random() < 0.55 else M_, SA if buy else SB, px, s, 0, after)
            self.batch(ts, [(T_, side, px, s, 0, None), red])
        else:  # the reduction arrives in a later batch (counted by DC2 as the third case)
            self.batch(ts, [(T_, side, px, s, 0, None)])
            self.batch(ts + int(rng.integers(50 * US, 3 * MS)),
                       [(C_, SA if buy else SB, px, s, 0, after)])

    def _sweep(self, ts: int) -> None:
        """A trade set that empties the touch level p and part of the next one (one ts_event); with probability
        0.5 an A record at p, same side, 15-90 ms later makes p the touch again (a refill)."""
        b, rng = self.book, self.rng
        buy = rng.random() < 0.5
        nxt, s2 = self.sz(4, 30), self.sz(1, 4)
        te = self._te(ts)
        if buy:
            p = b.ask
            recs = [(T_, SB, p, b.qa, 0, None), (T_, SB, p + 1, s2, 0, None),
                    (C_, SA, p + 1, s2, 0, self.bk(ask=p + 1, qa=nxt - s2))]
        else:
            p = b.bid
            recs = [(T_, SA, p, b.qb, 0, None), (T_, SA, p - 1, s2, 0, None),
                    (C_, SB, p - 1, s2, 0, self.bk(bid=p - 1, qb=nxt - s2))]
        self.batch(ts, recs, te=te)
        if rng.random() < 0.5:
            s = self.sz(1, 20)
            after = self.bk(ask=p, qa=s) if buy else self.bk(bid=p, qb=s)
            self.batch(ts + int(rng.integers(15 * MS, 90 * MS)), [(A_, SA if buy else SB, p, s, 0, after)])

    def _add(self, ts: int) -> None:
        b, rng = self.book, self.rng
        bid_side, s = rng.random() < 0.5, self.sz(1, 15)
        if rng.random() < 0.45:  # deeper level: the top of book is unchanged
            px = (b.bid - int(rng.integers(1, 6))) if bid_side else (b.ask + int(rng.integers(1, 6)))
            self.batch(ts, [(A_, SB if bid_side else SA, px, s, 0, None)])
        elif bid_side:
            self.batch(ts, [(A_, SB, b.bid, s, 0, self.bk(qb=b.qb + s))])
        else:
            self.batch(ts, [(A_, SA, b.ask, s, 0, self.bk(qa=b.qa + s))])

    def _cancel(self, ts: int) -> None:
        b, rng = self.book, self.rng
        bid_side = rng.random() < 0.5
        q = b.qb if bid_side else b.qa
        if rng.random() < 0.45 or q <= 1:
            px = (b.bid - int(rng.integers(1, 6))) if bid_side else (b.ask + int(rng.integers(1, 6)))
            self.batch(ts, [(C_, SB if bid_side else SA, px, self.sz(1, 10), 0, None)])
            return
        s = int(rng.integers(1, q))
        after = self.bk(qb=q - s) if bid_side else self.bk(qa=q - s)
        self.batch(ts, [(C_, SB if bid_side else SA, b.bid if bid_side else b.ask, s, 0, after)])

    def _modify(self, ts: int) -> None:
        b, rng = self.book, self.rng
        bid_side = rng.random() < 0.5
        q = b.qb if bid_side else b.qa
        new = max(1, q + int(rng.integers(-5, 6)))
        after = self.bk(qb=new) if bid_side else self.bk(qa=new)
        self.batch(ts, [(M_, SB if bid_side else SA, b.bid if bid_side else b.ask, new, 0, after)])

    def _replace(self, ts: int) -> None:
        b, rng = self.book, self.rng
        bid_side = rng.random() < 0.5
        px = (b.bid - int(rng.integers(1, 4))) if bid_side else (b.ask + int(rng.integers(1, 4)))
        side = SB if bid_side else SA
        self.batch(ts, [(C_, side, px, self.sz(1, 10), 0, None), (A_, side, px, self.sz(1, 10), 0, None)])

    def _fill(self, ts: int) -> None:
        """An F record (not a trade, not a removal by itself; protocol F10 note) with a size change at the
        touch."""
        b, rng = self.book, self.rng
        bid_side = rng.random() < 0.5
        q = b.qb if bid_side else b.qa
        if q <= 1:
            self._add(ts)
            return
        s = int(rng.integers(1, q))
        after = self.bk(qb=q - s) if bid_side else self.bk(qa=q - s)
        self.batch(ts, [(F_, SB if bid_side else SA, b.bid if bid_side else b.ask, s, 0, after)])

    # -- scripted pieces --
    def opening(self, ts: int) -> None:
        """[quote removed: 17 words]"""
        b = self.book
        n = int(self.rng.integers(2, 6))
        recs = [(T_, SN, b.bid, self.sz(1, 20), 0, None) for _ in range(n)]
        recs.append((A_, SA, b.ask, self.sz(5, 30), 0, self.bk(qa=self.sz(5, 30))))
        self.batch(ts, recs)

    def step(self, w: Window, st: Step, base: int) -> dict:
        """[quote removed: 18 words]"""
        bid = None if st.bid is None else (st.bid + base if st.rel else st.bid)
        ask = None if st.ask is None else (st.ask + base if st.rel else st.ask)
        after = _Book(bid, ask, st.qb, st.qa)
        side = SB if bid is not None else SA
        px = bid if bid is not None else ask
        self.batch(st.ts, [(M_, side, px, st.qb, F_BAD if st.bad else 0, after)])
        return {"ts": int(self.last_ts), "bid": bid, "ask": ask, "bad": st.bad}

    def keepalive(self, ts: int) -> None:
        """Size-only update inside a window (prices unchanged; the update is good)."""
        b = self.book
        if b.bid is not None:
            self.batch(ts, [(M_, SB, b.bid, max(1, b.qb + int(self.rng.integers(-3, 4))), 0,
                             self.bk(qb=max(1, b.qb + int(self.rng.integers(-3, 4)))))])

    def run(self) -> tuple[np.ndarray, dict]:
        day, rng = self.day, self.rng
        pv = prev_day(day)
        sched: list[tuple[int, int, object]] = []  # (ts, priority, item)
        for ts, tag in _session_times(rng, day, self.r):
            sched.append((ts, 2, ("rand", tag)))
        sched.append((ct_ns(pv, 16, 0, 30.0), 0, ("snapshot",)))
        sched.append((ct_ns(pv, 19, 0, 0.0002), 1, ("open",)))
        sched.append((ct_ns(day, 8, 30, 0.0003), 1, ("open",)))
        for ts, item in self.ep.get("scripted", []):
            sched.append((ts, 1, item))
        for w in self.windows:
            sched.append((w.lo, 0, ("win_start", w)))
            if w.kind == "f10":
                for ts, item in _f10_schedule(w):
                    sched.append((ts, 0, item))
            else:
                for st in w.steps:
                    sched.append((st.ts, 0, ("step", w, st)))
                for ts in range(w.lo + 2 * NS + 137 * MS, w.hi, 3 * NS):
                    if not any(abs(ts - st.ts) < 400 * MS for st in w.steps):
                        sched.append((ts, 3, ("keep", w)))
        sched.sort(key=lambda x: (x[0], x[1]))
        base: dict[str, int] = {}
        rec_w: dict[str, dict] = {}
        for ts, _, item in sched:
            kind = item[0]
            inside = next((w for w in self.windows if w.lo <= ts < w.hi), None)
            if kind == "rand":
                if inside is None:
                    self.random_event(ts, item[1])
                continue
            if kind == "win_start":
                w = item[1]
                if w.kind == "f10":
                    base[w.name] = int(self.book.bid if self.book.bid is not None else self.book.ask - 1)
                else:
                    base[w.name] = int(self.book.bid) if w.base == "bid" else int(w.base)
                rec_w[w.name] = {"name": w.name, "kind": w.kind, "lo": w.lo, "hi": w.hi, "base": base[w.name],
                                 "meta": w.meta, "steps": []}
                continue
            if kind == "step":
                w, st = item[1], item[2]
                rec_w[w.name]["steps"].append(self.step(w, st, base[w.name]))
                continue
            if kind == "keep":
                self.keepalive(ts)
                continue
            if kind == "f10":
                _f10_apply(self, ts, item)
                continue
            if inside is not None and kind not in ("snapshot", "open"):
                continue  # scripted episodes never land inside a planted window
            _episode(self, ts, item)
        self.info["plants"] = list(rec_w.values())
        arr = self.out.array()
        return arr, self.info


# ------------------------------------------------------------------ scripted episodes ----
def _episode(z: ZLDay, ts: int, item: tuple) -> None:
    kind, b = item[0], z.book
    if kind == "snapshot":  # P1.2 rule 1 (F_SNAPSHOT | F_BAD_TS_RECV), one a date (data facts: 848 records)
        z.batch(ts, [(A_, SB, b.bid, b.qb, F_SNAPSHOT | F_BAD_TS_RECV, None)], te=ts - 3_600 * NS)
    elif kind == "open":
        z.opening(ts)
    elif kind == "bad2":  # a bad batch: M with F_MAYBE_BAD_BOOK then an add carrying F_LAST
        z.batch(ts, [(M_, SB, b.bid, b.qb + 1, F_BAD, z.bk(qb=b.qb + 1)),
                     (A_, SA, b.ask, 3, 0, z.bk(qa=b.qa + 3))])
    elif kind == "bad1":  # a one-record bad batch
        z.batch(ts, [(M_, SA, b.ask, b.qa + 2, F_BAD, z.bk(qa=b.qa + 2))])
    elif kind == "bad_dropped":  # F_MAYBE_BAD_BOOK on a record P1.2 rule 1 drops: the kept batch is good
        z.batch(ts, [(M_, SB, b.bid, b.qb, F_BAD | F_SNAPSHOT | F_BAD_TS_RECV, None),
                     (A_, SB, b.bid, 2, 0, z.bk(qb=b.qb + 2))])
    elif kind == "R_empty":  # an R record clearing the book (both sides empty), rebuilt 0.4 s later
        z.batch(ts, [(R_, SN, None, 0, item[1], _Book(None, None, 0, 0))])
        z.batch(ts + 400 * MS, [(A_, SB, b.bid, 10, 0, _Book(b.bid, None, 10, 0)),
                                (A_, SA, b.ask, 12, 0, _Book(b.bid, b.ask, 10, 12))])
    elif kind == "empty_ask":  # the ask side empties for item[1] seconds
        z.batch(ts, [(C_, SA, b.ask, b.qa, 0, z.bk(ask=None, qa=0))])
        z.batch(ts + int(item[1] * NS), [(A_, SA, b.ask, 7, 0, z.bk(ask=b.ask, qa=7))])
    elif kind == "crossed":  # bid above ask for item[1] seconds (MBP-1 allows it; P4 F10.1)
        z.batch(ts, [(A_, SB, b.ask + 1, 4, 0, z.bk(bid=b.ask + 1, qb=4))])
        z.batch(ts + int(item[1] * NS), [(C_, SB, b.ask + 1, 4, 0, z.bk(bid=b.bid, qb=b.qb))])
    elif kind == "other_iid":  # P1.2 rule 3: a record of another ZL instrument id
        z.batch(ts, [(A_, SB, b.bid - 40, 3, 0, None)], iid=OTHER_IID)
        z.book = b
    elif kind == "other_iid_inside":  # a front batch whose F_LAST-carrying middle record is another id
        te = z._te(ts)
        z.batch(ts, [(C_, SB, b.bid - 2, 1, 0, None)], te=te)  # gets F_LAST: rewritten below
        z.out.c["flags"][-1] &= ~F_LAST
        z.batch(ts, [(A_, SB, b.bid - 40, 3, 0, None)], te=te, iid=OTHER_IID)
        z.batch(ts, [(A_, SA, b.ask + 3, 2, 0, None)], te=te)
    elif kind == "rule2_late":  # P1.2 rule 2: ts_recv - ts_event = 2 days, on the F_LAST record of a batch
        te = z._te(ts)
        z.batch(ts, [(A_, SB, b.bid - 3, 2, 0, None)], te=te)
        z.out.c["flags"][-1] &= ~F_LAST
        z.batch(ts, [(A_, SA, b.ask + 4, 2, 0, None)], te=ts - 2 * 86_400 * NS)
    elif kind == "rule2_early":  # P1.2 rule 2: ts_event before 2020-11-30T22:00Z
        z.batch(ts, [(C_, SA, b.ask + 5, 1, 0, None)], te=SEAL_END_NS - 3_600 * NS)
    elif kind == "lag":  # ts_recv - ts_event above 1 s (LT8 count)
        z.batch(ts, [(A_, SB, b.bid - 1, 2, 0, None)], te=ts - 1_500 * MS)
    else:
        raise ValueError(f"unknown episode {kind}")


def episodes_for(day: str, k_all: int, k_t: int | None, rng: np.random.Generator) -> dict:
    """Scripted episodes of one date (k_all: index in ALL_DATES; k_t: target index or None)."""
    ep: list[tuple[int, tuple]] = []

    def at(hh: int, mm: int, ss: float = 0.0) -> int:
        return ct_ns(day, hh, mm, ss)

    if k_all % 4 == 1:
        ep.append((at(int(rng.integers(9, 13)), int(rng.integers(0, 59)), 17.3), ("bad2",)))
    if k_t == 6:
        ep.append((at(12, 31, 41.7), ("bad1",)))  # a one-record bad batch (unplanned position)
    if k_t == 14:
        ep.append((at(10, 20, 4.2), ("bad_dropped",)))
    if k_t == 8:
        ep.append((ct_ns(prev_day(day), 20, 15), ("R_empty", 0)))
    if k_t == 10:
        ep.append((at(9, 47, 30.0), ("R_empty", F_BAD)))
    if k_t == 3:
        ep.append((at(10, 0, 0.4), ("empty_ask", 12.0)))
    if k_t == 16:
        ep.append((at(9, 15, 0.6), ("crossed", 1.5)))
    if k_all % 5 == 0:
        for _ in range(3):
            ep.append((int(rng.integers(at(8, 31), at(13, 19))), ("other_iid",)))
    if k_t == 9:
        ep.append((at(11, 11, 11.1), ("other_iid_inside",)))
    if k_t in (12, 0):
        ep.append((at(9, 5, 5.5), ("rule2_late",)))
    if k_t == 20:
        ep.append((at(12, 1, 1.0), ("rule2_early",)))
    if k_all % 2 == 0:
        ep.append((int(rng.integers(at(8, 40), at(13, 10))), ("lag",)))
    return {"scripted": ep}


# ------------------------------------------------------------------ F10 plant ----
def _f10_schedule(w: Window) -> list[tuple[int, tuple]]:
    """Scripted batches of the F10 plant, one slot every 2 s from w.lo + 1 s to w.hi - 2 s (slot n = 1, 2, ...):
    n % 10 == 0 a buy sweep (the whole ask level p and 2 lots at p + 1, one ts_event), refilled 40 ms later by an
    A record at p (side A) when n % 20 == 0; else n % 7 == 0 a seller trade at the bid (reduction on the T
    record); else n % 3 == 0 a bid cancellation of 2 lots (no trade); n % 3 == 1 a buyer trade at the ask
    (reduction on a later C record); n % 3 == 2 a bid add (raising the bid when the spread is 2 ticks).
    Unrefilled sweeps lift the ask; the next raising add lifts the bid: sustained buy pressure. No random draw."""
    out = []
    n = 0
    for ts in range(w.lo + NS, w.hi - 2 * NS, 2 * NS):
        n += 1
        if n % 10 == 0:
            out.append((ts, ("f10", "sweep_buy", n)))
            if n % 20 == 0:
                out.append((ts + 40 * MS, ("f10", "refill_ask", n)))
        elif n % 7 == 0:
            out.append((ts, ("f10", "sell_trade", n)))
        elif n % 3 == 0:
            out.append((ts, ("f10", "cancel_bid", n)))
        elif n % 3 == 1:
            out.append((ts, ("f10", "buy_trade", n)))
        else:
            out.append((ts, ("f10", "raise_bid", n)))
    return out


def _f10_apply(z: ZLDay, ts: int, item: tuple) -> None:
    b = z.book
    what, n = item[1], item[2]
    if what == "buy_trade":
        s = 1 + n % 3
        if b.qa <= s:
            z.batch(ts, [(A_, SA, b.ask, 10, 0, z.bk(qa=b.qa + 10))])
            return
        z.batch(ts, [(T_, SB, b.ask, s, 0, None), (C_, SA, b.ask, s, 0, z.bk(qa=b.qa - s))])
    elif what == "sell_trade":
        if b.qb <= 1:
            z.batch(ts, [(A_, SB, b.bid, 10, 0, z.bk(qb=b.qb + 10))])
            return
        z.batch(ts, [(T_, SA, b.bid, 1, 0, z.bk(qb=b.qb - 1))])
    elif what == "cancel_bid":
        if b.qb <= 2:
            z.batch(ts, [(A_, SB, b.bid, 6, 0, z.bk(qb=b.qb + 6))])
            return
        z.batch(ts, [(C_, SB, b.bid, 2, 0, z.bk(qb=b.qb - 2))])
    elif what == "raise_bid":
        if b.ask - b.bid >= 2:
            z.batch(ts, [(A_, SB, b.bid + 1, 8, 0, z.bk(bid=b.bid + 1, qb=8))])
        else:
            z.batch(ts, [(A_, SB, b.bid, 5, 0, z.bk(qb=b.qb + 5))])
    elif what == "sweep_buy":
        p = b.ask
        z.batch(ts, [(T_, SB, p, b.qa, 0, None), (T_, SB, p + 1, 2, 0, None),
                     (C_, SA, p + 1, 2, 0, z.bk(ask=p + 1, qa=12))])
        z.swept = p
    elif what == "refill_ask":
        if z.swept is not None and z.book.ask == z.swept + 1:
            z.batch(ts, [(A_, SA, z.swept, 9, 0, z.bk(ask=z.swept, qa=9))])
        z.swept = None
    else:
        raise ValueError(what)


# ------------------------------------------------------------------ bars ----
def zl_bars_from_records(arr: np.ndarray, front: int) -> np.ndarray:
    """ZL ohlcv-1m from the synthetic T records of the front that P1.2 keeps: the bar stamped m holds the trades
    with ts_recv in [m, m + 1 min) (the saved schema page: 'based on the ts_recv from trade messages')."""
    t = arr[(arr["action"] == T_) & (arr["instrument_id"] == front) & ((arr["flags"] & (F_SNAPSHOT | F_BAD_TS_RECV)) == 0)
            & (arr["ts_event"] >= SEAL_END_NS) & ((arr["ts_recv"] - arr["ts_event"]) <= 86_400 * NS)]
    out = np.zeros(0, dtype=data36.BAR_DTYPE)
    if not len(t):
        return out
    m = (t["ts_recv"] // MIN_NS) * MIN_NS
    keys, start = np.unique(m, return_index=True)
    ends = list(start[1:]) + [len(t)]
    out = np.zeros(len(keys), dtype=data36.BAR_DTYPE)
    for j, (lo, hi) in enumerate(zip(start, ends, strict=True)):
        px = t["price"][lo:hi]
        out[j] = (keys[j], front, px[0], px.max(), px.min(), px[-1], int(t["size"][lo:hi].sum()))
    return out


@dataclass(frozen=True)
class LeaderParams:
    root: str
    sigma_day: float  # ticks per 1-minute bar close change in the day session
    sigma_night: float
    beta_zl: float  # ticks of the root per ZL tick of the minute mid change (crush linkage)
    p_night: float  # share of overnight minutes with a bar
    vol_day: int
    vol_night: int


LEADERS = {"ZS": LeaderParams("ZS", 1.6, 0.6, 0.35, 0.80, 40, 6),
           "ZM": LeaderParams("ZM", 2.0, 0.7, 0.30, 0.65, 30, 4)}


def bar_id(root: str, day: str, ts: int) -> int:
    if root == "ZS":
        sw = ct_ns(ZS_SWITCH[0], ZS_SWITCH[1], ZS_SWITCH[2])
        return ZS_IDS[1] if ts >= sw else ZS_IDS[0]
    return ZM_IDS[1] if day >= ZM_SWITCH else ZM_IDS[0]


def leader_bars(root: str, day: str, seed: int, start_px: int, zl_mid_by_min: dict[int, float],
                plants: list[BarPlant], stale: list[tuple[int, int]], missing: list[int],
                flat: list[tuple[int, int]]) -> tuple[np.ndarray, int]:
    """ZS or ZM ohlcv-1m of D: minute stamps in the evening (19:00 D-1 to 07:44) and day (08:30-13:19) sessions;
    every day minute has a bar except `stale` spans [lo, hi) and `missing` stamps; overnight minutes with
    probability p_night. close(m) follows a latent path: beta x the ZL mid change of the minute + noise; inside a
    `flat` span the noise is 0 and only the ZL linkage... is also 0 (the path is flat) except the planted steps."""
    prm = LEADERS[root]
    rng = np.random.default_rng(seed)
    pv = prev_day(day)
    stamps = list(range(ct_ns(pv, 19, 0), ct_ns(day, 7, 45), MIN_NS)) + \
        list(range(ct_ns(day, 8, 30), ct_ns(day, 13, 20), MIN_NS))
    day_lo = ct_ns(day, 8, 30)
    px = float(start_px)
    rows = []
    prev_close = start_px
    plant_sum = 0
    for m in stamps:
        in_flat = any(lo <= m < hi for lo, hi in flat)
        dz = zl_mid_by_min.get(m, 0.0)
        if not in_flat:
            sd = prm.sigma_day if m >= day_lo else prm.sigma_night
            px += prm.beta_zl * dz + rng.normal(0.0, sd)
        for p in plants:
            if p.root == root and p.from_ns == m:
                plant_sum += p.delta
        close = int(round(px)) + plant_sum
        is_day = m >= day_lo
        present = (is_day or rng.random() < prm.p_night) and m not in missing \
            and not any(lo <= m < hi for lo, hi in stale)
        if in_flat:
            present = True
        if not present:
            continue
        o = prev_close
        hi_ = max(o, close) + (0 if in_flat else int(rng.integers(0, 2)))
        lo_ = min(o, close) - (0 if in_flat else int(rng.integers(0, 2)))
        if in_flat:
            o = hi_ = lo_ = close
        vol = int(rng.poisson(prm.vol_day if is_day else prm.vol_night)) + 1
        t = TICK[root]
        rows.append((m, bar_id(root, day, m), o * t, hi_ * t, lo_ * t, close * t, vol))
        prev_close = close
    out = np.array(rows, dtype=data36.BAR_DTYPE)
    return out, int(round(px)) + plant_sum


# ------------------------------------------------------------------ definitions ----
def definition_dtype() -> np.dtype:
    return data36._def_dtype(np.dtype(dbn.InstrumentDefMsg._dtypes))


def definitions(day_refs: dict[str, int], undefined_limits: tuple[str, ...], tight: dict[str, int]
                ) -> np.ndarray:
    """ZL definition records: one per instrument at 2023-01-08 17:00 CT, then one per front and generated date
    at D-1 17:00 CT with HL / LL = ref +- LIMIT_HALF ticks (ref = the date's synthetic opening bid); dates in
    `undefined_limits` carry UNDEF_PRICE limits (P3.6 rule 5 skip case); `tight` maps a date to a smaller HL
    distance (the limit-band plant)."""
    dt = definition_dtype()
    rows = []

    def rec(ts: int, iid: int, hl: int, ll: int) -> np.void:
        r = np.zeros(1, dtype=dt)[0]
        exp = datetime.fromisoformat(EXPIRY[iid] + "T13:15:00").replace(tzinfo=CT)
        r["ts_recv"] = ts
        r["ts_event"] = ts - 5 * MS
        r["instrument_id"] = iid
        r["raw_symbol"] = SYMBOL[iid]
        r["instrument_class"] = b"F"
        r["security_update_action"] = b"A"
        r["expiration"] = int(exp.timestamp()) * NS
        r["activation"] = ct_ns("2021-01-04", 19, 0)
        r["high_limit_price"] = hl
        r["low_limit_price"] = ll
        r["min_price_increment"] = TICK["ZL"]
        r["display_factor"] = 1_000_000_000
        r["unit_of_measure_qty"] = 60_000 * 1_000_000_000
        r["min_price_increment_amount"] = 6 * 1_000_000_000
        r["max_price_variation"] = 1_000 * TICK["ZL"]
        r["match_algorithm"] = b"F"
        r["maturity_year"] = 2023
        r["maturity_month"] = int({b"ZLH3": 3, b"ZLK3": 5, b"ZLN3": 7}[SYMBOL[iid]])
        r["asset"] = b"ZL"
        r["group"] = b"ZL"
        r["rtype"] = 19
        r["publisher_id"] = 1
        return r

    first = ct_ns("2023-01-08", 17, 0)
    ref0 = next(iter(day_refs.values()))
    for iid in (FRONT_OLD, FRONT_NEW, OTHER_IID):
        rows.append(rec(first, iid, (ref0 + LIMIT_HALF) * TICK["ZL"], (ref0 - LIMIT_HALF) * TICK["ZL"]))
    for day, ref in day_refs.items():
        ts = ct_ns(prev_day(day), 17, 0)
        up = tight.get(day, LIMIT_HALF)
        if day in undefined_limits:
            hl = ll = UNDEF
        else:
            hl, ll = (ref + up) * TICK["ZL"], (ref - LIMIT_HALF) * TICK["ZL"]
        rows.append(rec(ts, front_of(day), hl, ll))
    arr = np.array(rows, dtype=dt)
    return arr[np.argsort(arr["ts_recv"], kind="stable")]
