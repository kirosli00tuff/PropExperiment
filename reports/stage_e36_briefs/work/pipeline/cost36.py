"""Stage E.36 cost and fill model (StatsCostCoder; prompt B6; protocol v1.1 0.3, P3.2-P3.3, P6.4, P8 G2).

E.33's cost33.py (reports/stage_e33_briefs/work/pipeline/cost33.py, sha256 505f5252...) with the ZL substitutions of
protocol v1.1 0.4 and the ZL program's own P6.4 text. Every change is marked `# E36 CHANGE` (the diff is
reports/stage_e36_briefs/work/reuse/cost33_to_cost36.diff):
- the traded leg is ZL: tick 0.01 cents/lb = USD 6.00 (0.3; CBOT rule 12102.C), prices in integer ZL ticks
  (10,000,000 Databento 1e-9 units per tick, INTERFACE36 2);
- Topstep only (P6.4 "Topstep fee only"; P8 "Firm: Topstep"): the ZL round-trip fee USD 5.28 from E.28's A2 file
  (reports/stage_e28_briefs/A2_firm_topstep.json, products.ZL.fee_rt), converted at USD 6.00 a tick = 0.88 ticks,
  cross-checked against E.28's A3_firm_products.json (fee_rt_ticks), A3_econ.json (F_rt_ticks, v) and protocol 0.3's
  f = 0.880 (`fee_report`); the other firms of E.32 P6.4 are gone;
- (i) market round trip at L = 1.000 s and 0.300 s, P3.2-P3.3 executable prices with the P3.2 fallback
  (`market_round_trip`), unchanged;
- (ii) trade-through limit entry exactly as P6.4 states it for ZL: "a trade-through limit at the ZL touch, filled on
  the first A or B print strictly through the limit within (t + L, min(t + 60 s, exit decision) + L], side-N prints
  never fill"; (ii-b) "(ii) converted to market at the timeout" (`limit_entry_through`). E.32's window
  min(60 s, h/5) is replaced by the ZL text (no h/5 term);
- the touch comes from lab36's MBP-1 replay (P3.2: "Labels and fills read the ZL MBP-1 book in both windows, with
  the same code") through `Touch.from_history`, and the prints from the front's MBP-1 action-T records
  (`trades_from_mbp1`, 0.3: "the top of book after each event plus action-T trade records with aggressor side").

Units: prices are integer ZL ticks, times int64 ns on the ts_recv clock (0.3: a record is known at u iff
ts_recv <= u). Nets are ZL ticks per contract after Topstep's round-trip fee. The module reads no market data:
callers pass book-update and trade arrays (hand-built or synthetic in the tests; on real data only after the test
list is hashed, P6.4). Inherited E.33 readings are cited `# READING E33:<id>` (reports/stage_e33_protocol_readings.md,
K01-K09 = cost33's C0-C8); new ones `# READING StatsCostCoder-<n>`, logged in
reports/stage_e36_briefs/work/StatsCostCoder_readings.md.
"""
from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[4]
E28 = REPO / "reports" / "stage_e28_briefs"
PILOT = REPO / "reports" / "stage_e31_briefs" / "work" / "pilot"  # E.31 library (P1.2); never pilot/runs/
if str(PILOT) not in sys.path:
    sys.path.insert(0, str(PILOT))

import mbo_book31 as mb  # noqa: E402  # E36 CHANGE: flag and action constants only (as lab36)

NS = 1_000_000_000
MIN_NS = 60 * NS
L_NS = 1 * NS  # L = 1.000 s, the selection latency (0.3)
L_FAST_NS = 300_000_000  # L = 0.300 s, reported for the test list only (0.3, P6.4 (i))
# E36 CHANGE: P6.4 (ii) for ZL: the window is (t + L, min(t + 60 s, exit decision) + L]; E.32's min(60 s, h/5) and
# its horizon argument are gone (equal at every protocol horizon, h >= 15 min, but the ZL text has no h/5 term).
LIMIT_TIMEOUT_NS = 60 * NS
ZL_TICK_USD = 6.0  # E36 CHANGE: 0.01 cents/lb x 60,000 lb (0.3; CBOT rule 12102.C; E.28 A3_econ candidates.ZL.v_usd)
ZL_TICK_PX = 10_000_000  # E36 CHANGE: one ZL tick in Databento's 1e-9 price units (INTERFACE36 2)
NO_PX = int(np.iinfo(np.int64).min)  # an empty side in the touch arrays (same sentinel as lab36)

LONG, SHORT = 1, -1
AGGRESSOR_SIDES = (ord("A"), ord("B"))  # READING E33:K03 (C2): side-N prints never fill (P6.4 (ii) now says so)

# s_flags bits, the same values as INTERFACE36 3.2 / lab36
FLAG_ENTRY_FALLBACK = 1
FLAG_EXIT_FALLBACK = 2
FLAG_EXIT_LIMIT = 4
FLAG_EXIT_LAST_TOUCH = 8
FLAG_ENTRY_NOT_MADE = 16
FLAG_LIMIT_NOT_PLACED = 64  # (ii): no touch on the order's side (or a bad book) at t + L (READING E33:K06)
FLAG_CONVERTED = 128  # (ii-b): the unfilled limit order became a market order at the timeout

# E36 CHANGE: Topstep only (P6.4 "Topstep fee only"); ZL replaces ZM in every fee field.
FIRM = "topstep"
PRODUCT = "ZL"
P03_FEE_TICKS = 0.880  # protocol 0.3: "Fee f = 0.880 ZL ticks per round trip (Topstep USD 5.28 / USD 6.00)"
E28_FEE_FIELD = "fee_rt"  # A2_firm_topstep.json products.ZL.fee_rt.value, USD per round trip
G2_MIN_NET_TICKS = 0.50  # E36 CHANGE: P8 G2 "[quote removed: 16 words]"
G2_MIN_NET_USD = 3.00
FEE_TOL = 1e-9


# ------------------------------------------------------------------------------------------- fees --
@dataclass(frozen=True)
class FirmFee:
    firm: str
    product: str
    fee_rt_usd: float
    fee_rt_ticks: float  # fee_rt_usd / ZL_TICK_USD
    source: str  # file:field of the USD figure
    source_file: str  # the saved page E.28 quotes
    quote: str
    note: str
    a3_products_ticks: float | None  # A3_firm_products.json pairs[topstep, ZL].fee_rt_ticks.value
    a3_econ_ticks: float | None  # A3_econ.json pairs[topstep, ZL].F_rt_ticks
    a3_econ_tick_usd: float | None  # A3_econ.json pairs[topstep, ZL].v (USD per tick)
    a3_econ_flags: tuple[str, ...]  # A3_econ.json pairs[topstep, ZL].flags (reported, never applied)
    protocol_ticks: float  # 0.3 f

    @property
    def per_fill_ticks(self) -> float:
        """Half the round trip: the fee of one fill (Topstep: "Each side (Buy or Sell) incurs half the total")."""
        return self.fee_rt_ticks / 2.0


def _a3_pair(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text())
    hits = [p for p in data["pairs"] if p.get("code") == PRODUCT and p.get("firm") == FIRM]
    if len(hits) != 1:
        raise ValueError(f"{path.name}: {len(hits)} rows for ({FIRM}, {PRODUCT}), expected 1")
    return hits[0]


def load_topstep_fee(e28: Path = E28) -> FirmFee:
    """Topstep's ZL fee per round trip from E.28's A2 file, with the A3 cross-checks and 0.3's f.
    E36 CHANGE: one firm and one product (cost33 looped over five firms on ZM)."""
    a2 = json.loads((e28 / f"A2_firm_{FIRM}.json").read_text())
    rec = a2["products"][PRODUCT][E28_FEE_FIELD]
    usd = float(rec["value"])
    if not math.isfinite(usd) or usd <= 0:
        raise ValueError(f"{FIRM}: {PRODUCT} round-trip fee {usd!r} is not a positive number")
    prod = _a3_pair(e28 / "A3_firm_products.json")
    econ = _a3_pair(e28 / "A3_econ.json")
    return FirmFee(FIRM, PRODUCT, usd, usd / ZL_TICK_USD,
                   f"reports/stage_e28_briefs/A2_firm_{FIRM}.json:products.{PRODUCT}.{E28_FEE_FIELD}",
                   str(rec.get("source_file", "")), str(rec.get("quote", "")), str(rec.get("note", "")),
                   (prod.get("fee_rt_ticks") or {}).get("value"), econ.get("F_rt_ticks"), econ.get("v"),
                   tuple(str(f) for f in econ.get("flags", ())), P03_FEE_TICKS)


def fee_report(fee: FirmFee) -> dict:
    """Differences between E.28's files, the ZL tick value and 0.3's f (empty lists = agreement)."""
    diffs = []
    for name, v in (("A3_firm_products fee_rt_ticks", fee.a3_products_ticks),
                    ("A3_econ F_rt_ticks", fee.a3_econ_ticks)):
        if v is None or abs(v - fee.fee_rt_ticks) > FEE_TOL:
            diffs.append(f"E.28 {name} {v!r} vs A2 {fee.fee_rt_ticks:.6f}")
    if fee.a3_econ_tick_usd is None or abs(fee.a3_econ_tick_usd - ZL_TICK_USD) > FEE_TOL:
        diffs.append(f"E.28 A3_econ v {fee.a3_econ_tick_usd!r} vs ZL tick USD {ZL_TICK_USD}")
    f_diff = [] if abs(fee.fee_rt_ticks - P03_FEE_TICKS) <= FEE_TOL else [
        f"0.3 f {P03_FEE_TICKS} vs Topstep {fee.fee_rt_ticks:.6f}"]
    return {"firm": fee.firm, "product": fee.product, "fee_rt_usd": fee.fee_rt_usd,
            "tick_usd": ZL_TICK_USD, "fee_rt_ticks": round(fee.fee_rt_ticks, 6),
            "per_fill_ticks": round(fee.per_fill_ticks, 6), "source": fee.source,
            "e28_flags": list(fee.a3_econ_flags), "differences": diffs, "p03_difference": f_diff}


def g2_usd_check() -> float:
    """[quote removed: 16 words]"""
    return G2_MIN_NET_TICKS * ZL_TICK_USD


# -------------------------------------------------------------------------------------- the touch --
@dataclass(frozen=True)
class Touch:
    """ZL top of book after each book update (0.3): ts_recv times, bid_1 and ask_1 in ticks (NO_PX = empty
    side) and the bad-update state (an update is bad iff a record of its batch carries F_MAYBE_BAD_BOOK). "As of
    u" = the last update, good or bad, with t <= u."""

    t: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    bad: np.ndarray

    @classmethod
    def of(cls, t, bid, ask, bad=None) -> Touch:
        t = np.asarray(t, dtype=np.int64)
        bid = np.asarray(bid, dtype=np.int64)
        ask = np.asarray(ask, dtype=np.int64)
        bad = np.zeros(len(t), dtype=bool) if bad is None else np.asarray(bad, dtype=bool)
        if not (len(t) == len(bid) == len(ask) == len(bad)):
            raise ValueError("touch arrays differ in length")
        if len(t) > 1 and np.any(np.diff(t) < 0):
            raise ValueError("touch times must be non-decreasing (ts_recv order)")
        return cls(t, bid, ask, bad)

    @classmethod
    def from_history(cls, hist: Any) -> Touch:
        """E36 CHANGE (P3.2: fills read the ZL MBP-1 book "with the same code" as the labels): the touch of a
        lab36.BookHistory (attributes t, bid, ask in ticks with NO_PX = INT64_MIN for an empty side, good)."""
        return cls.of(hist.t, hist.bid, hist.ask, ~np.asarray(hist.good, dtype=bool))

    def asof(self, u: int) -> int:
        return int(np.searchsorted(self.t, u, side="right")) - 1

    def side_ok(self, k: int, side_px: np.ndarray) -> bool:
        return k >= 0 and not bool(self.bad[k]) and int(side_px[k]) != NO_PX

    def mid_ok(self, k: int) -> bool:
        """0.3: both sides exist, bid_1 < ask_1, the update is not bad."""
        return (self.side_ok(k, self.bid) and self.side_ok(k, self.ask)
                and int(self.bid[k]) < int(self.ask[k]))

    def mid(self, u: int) -> float:
        k = self.asof(u)
        return (int(self.bid[k]) + int(self.ask[k])) / 2.0 if self.mid_ok(k) else math.nan


@dataclass(frozen=True)
class Fill:
    price: int  # ticks
    t: int  # ns: the as-of time, or the fallback update's time
    fallback: bool


def _side_px(touch: Touch, buy: bool) -> np.ndarray:
    return touch.ask if buy else touch.bid


def market_fill(touch: Touch, u: int, buy: bool, deadline: int) -> Fill | None:
    """A market order arriving at u fills at ask_1 (buy) or bid_1 (sell) as of u (P3.2, one contract, no depth
    walk). Fallback: if that side is empty or the update is bad at u, the first later update with t < deadline
    (strictly before, as lab36; READING E33:L05) at which the side exists and the update is not bad. None when
    there is none. READING E33:L08: the fill time is u without a fallback, the fallback update's ts_recv otherwise."""
    px = _side_px(touch, buy)
    k = touch.asof(u)
    if touch.side_ok(k, px):
        return Fill(int(px[k]), u, False)
    j = max(k + 1, 0)
    while j < len(touch.t) and int(touch.t[j]) < deadline:
        if touch.side_ok(j, px):
            return Fill(int(px[j]), int(touch.t[j]), True)
        j += 1
    return None


def _last_valid_touch(touch: Touch, u: int, buy: bool) -> int | None:
    px = _side_px(touch, buy)
    k = touch.asof(u)
    while k >= 0:
        if touch.side_ok(k, px):
            return int(px[k])
        k -= 1
    return None


@dataclass(frozen=True)
class RoundTrip:
    made: bool
    net: float  # ticks after the fee; NaN when not made
    gross: float  # ticks before the fee
    entry_px: int | None
    exit_px: int | None
    entry_ns: int
    exit_ns: int
    flags: int


# E36 CHANGE (READING E33:L06 ENTRY-FLAGS: "bit 1 marks every invocation of the fallback rule"): an entry is not made
# only after the fallback rule ran and found no update, so the flags are 1 | 16, as lab36 writes them (cost33 wrote
# 16 alone; found while coding the lab36 equality check).
NOT_MADE = RoundTrip(False, math.nan, math.nan, None, None, -1, -1, FLAG_ENTRY_FALLBACK | FLAG_ENTRY_NOT_MADE)


def _exit(touch: Touch, side: int, exit_decision: int, latency: int, session_end: int,
          limit_px: Mapping[int, int] | None) -> tuple[int, int, int]:
    """Market exit decided at exit_decision, arriving at exit_decision + L, with the P3.2 fallback: the first
    later valid update before session_end (13:20:00 CT), else the front's limit price on the blocking side (the low
    limit for a long's exit, the high limit for a short's exit) when D has limits, else the last valid touch on
    that side. Returns (price, time, flags)."""
    buy = side == SHORT
    u = exit_decision + latency
    f = market_fill(touch, u, buy, session_end)  # "before 13:20:00": t < session_end (as lab36)
    if f is not None:
        return f.price, f.t, FLAG_EXIT_FALLBACK if f.fallback else 0
    # READING E33:L07 (EXIT-MARK-TIME): a marked exit has no fill update; its time is session_end
    if limit_px is not None:
        return int(limit_px[side]), session_end, FLAG_EXIT_FALLBACK | FLAG_EXIT_LIMIT
    last = _last_valid_touch(touch, u, buy)
    if last is None:
        raise ValueError("an exit with no valid touch at any time before it (internal error)")
    return last, session_end, FLAG_EXIT_FALLBACK | FLAG_EXIT_LAST_TOUCH


def _net(side: int, entry_px: int, exit_px: int, fee: float) -> tuple[float, float]:
    gross = float(exit_px - entry_px) if side == LONG else float(entry_px - exit_px)
    return gross - fee, gross


def market_round_trip(touch: Touch, t: int, exit_decision: int, side: int, fee: float = P03_FEE_TICKS, *,
                      latency: int = L_NS, entry_deadline: int | None = None, session_end: int,
                      limit_px: Mapping[int, int] | None = None) -> RoundTrip:
    """P6.4 (i) / P3.3: market entry decided at t (fills as of t + L), market exit decided at exit_decision
    (fills as of exit_decision + L). FH: exit_decision = t + h min gives N_long = bid_1(t + h + L) -
    ask_1(t + L) - f. entry_deadline (default exit_decision, lab36's FH planned exit; a TB caller passes
    t + L + h, READING E33:L05) bounds the entry fallback. limit_px = {LONG: low limit, SHORT: high limit} in
    ticks, or None when D has no limits. E36 CHANGE: fee defaults to 0.3's f (Topstep only)."""
    _check_side(side)
    deadline = exit_decision if entry_deadline is None else entry_deadline
    ent = market_fill(touch, t + latency, side == LONG, deadline)
    if ent is None:
        return NOT_MADE
    flags = FLAG_ENTRY_FALLBACK if ent.fallback else 0
    xpx, xt, xflags = _exit(touch, side, exit_decision, latency, session_end, limit_px)
    net, gross = _net(side, ent.price, xpx, fee)
    return RoundTrip(True, net, gross, ent.price, xpx, ent.t, xt, flags | xflags)


# ------------------------------------------------------------------------- trade-through limit entry --
@dataclass(frozen=True)
class Trades:
    """[quote removed: 18 words]"""

    t: np.ndarray
    px: np.ndarray
    side: np.ndarray

    @classmethod
    def of(cls, t, px, side) -> Trades:
        t = np.asarray(t, dtype=np.int64)
        px = np.asarray(px, dtype=np.int64)
        side = np.asarray([ord(s) if isinstance(s, str) else int(s) for s in side], dtype=np.int64)
        if not (len(t) == len(px) == len(side)):
            raise ValueError("trade arrays differ in length")
        if len(t) > 1 and np.any(np.diff(t) < 0):
            raise ValueError("trade times must be non-decreasing (ts_recv order)")
        return cls(t, px, side)


def trades_from_mbp1(records: Any, front_iid: int, tick: int = ZL_TICK_PX,
                     end_ns: int | None = None) -> tuple[Trades, dict[str, int]]:
    """E36 CHANGE (0.3: the ZL book is MBP-1 "plus action-T trade records with aggressor side"): the prints of the
    front from MBP-1 records (fields ts_recv, instrument_id, action, side, price, flags; data36.load_zl's kept
    records). Only instrument_id == front_iid, ts_recv <= end_ns when given, in ts_recv order (a stable sort keeps
    file order on ties, as lab36.replay_mbp1). Batches as 0.3 (the records after the previous F_LAST record up to
    and including its own). READING StatsCostCoder-1: a print whose batch is bad (a record of it carries
    F_MAYBE_BAD_BOOK) or that lies after the last F_LAST record (no complete batch) never fills, and a print with an
    undefined price is dropped; each is counted. Returns (prints, counts)."""
    if tick <= 0:
        raise ValueError("tick must be positive")
    iid = np.asarray(records["instrument_id"])
    mask = iid == front_iid
    ts = np.asarray(records["ts_recv"])[mask].astype(np.int64)
    cols = {k: np.asarray(records[k])[mask] for k in ("action", "side", "price", "flags")}
    if len(ts) > 1 and np.any(np.diff(ts) < 0):
        order = np.argsort(ts, kind="stable")
        ts = ts[order]
        cols = {k: v[order] for k, v in cols.items()}
    if end_ns is not None:
        keep = int(np.searchsorted(ts, end_ns, side="right"))
        ts = ts[:keep]
        cols = {k: v[:keep] for k, v in cols.items()}
    fl = cols["flags"].astype(np.int64)
    is_last = (fl & mb.F_LAST) != 0
    is_bad = (fl & mb.F_MAYBE_BAD_BOOK) != 0
    batch = np.cumsum(is_last) - is_last  # batch index of each record (its F_LAST record closes it)
    n_batches = int(np.count_nonzero(is_last))
    complete = batch < n_batches
    bad_batch = np.zeros(n_batches + 1, dtype=bool)
    np.logical_or.at(bad_batch, batch, is_bad)
    is_trade = cols["action"].astype(np.int64) == mb.ACT_TRADE
    px = cols["price"].astype(np.int64)
    defined = (px != mb.UNDEF_PRICE) & (px != NO_PX)
    in_bad = is_trade & complete & bad_batch[batch]
    unfinished = is_trade & ~complete
    undefined = is_trade & complete & ~bad_batch[batch] & ~defined
    keep = is_trade & complete & ~bad_batch[batch] & defined
    if np.any(px[keep] % tick != 0):
        raise ValueError("a print price is not a whole number of ticks")
    counts = {"other_instrument_records": int(len(iid) - int(np.count_nonzero(mask))),
              "prints": int(np.count_nonzero(is_trade)), "kept": int(np.count_nonzero(keep)),
              "in_bad_batch": int(np.count_nonzero(in_bad)), "unfinished_batch": int(np.count_nonzero(unfinished)),
              "undefined_price": int(np.count_nonzero(undefined))}
    return Trades.of(ts[keep], px[keep] // tick, cols["side"].astype(np.int64)[keep]), counts


def limit_cancel_decision(t: int, exit_decision: int) -> int:
    """E36 CHANGE (P6.4 (ii) for ZL): the bot's cancel or conversion decision c = min(t + 60 s, exit decision);
    the window is (t + L, c + L]. (READING E33:K04 and K05 are now the protocol's own text.)"""
    return min(t + LIMIT_TIMEOUT_NS, exit_decision)


def through_fill(trades: Trades, price: int, side: int, start: int, end: int) -> int | None:
    """Time of the first A or B print with start < t <= end strictly through the order's price (below a buy,
    above a sell), or None. READING E33:K02 (C1): a print stamped at the placement time is not a fill (the window
    is open at t + L, as P6.4's "(t + L, ...]" now states); READING E33:K03 (C2): side-N prints never fill."""
    _check_side(side)
    lo = int(np.searchsorted(trades.t, start, side="right"))
    hi = int(np.searchsorted(trades.t, end, side="right"))
    if hi <= lo:
        return None
    px = trades.px[lo:hi]
    hit = (px < price) if side == LONG else (px > price)
    hit &= np.isin(trades.side[lo:hi], AGGRESSOR_SIDES)
    idx = np.flatnonzero(hit)
    return int(trades.t[lo + idx[0]]) if len(idx) else None


@dataclass(frozen=True)
class LimitOutcome:
    placed: bool
    filled: bool
    limit_px: int | None
    fill_ns: int  # -1 if not filled
    net: float  # (ii): ticks after the fee if filled, else NaN
    exit_px: int | None
    exit_ns: int
    flags: int
    market: RoundTrip  # the same signal at market (P6.4 (i)): N_mkt for the opportunity cost
    converted: RoundTrip | None  # (ii-b): the conversion at the timeout (None if filled)
    cancel_ns: int  # c = min(t + 60 s, exit decision); the window is (t + L, c + L]

    @property
    def net_iib(self) -> float:
        """(ii-b): the filled limit trade's net, else the converted market trade's net."""
        if self.filled:
            return self.net
        return self.converted.net if self.converted is not None and self.converted.made else math.nan


def limit_entry_through(touch: Touch, trades: Trades, t: int, exit_decision: int, side: int,
                        fee: float = P03_FEE_TICKS, *, latency: int = L_NS, session_end: int,
                        limit_px: Mapping[int, int] | None = None,
                        entry_deadline: int | None = None) -> LimitOutcome:
    """P6.4 (ii) for one signal (decision t, side, exit decision as in the selection simulation).

    At t + L the order rests at the ZL touch (bid_1 as of t + L for a long, ask_1 for a short) and fills at its own
    price at the first A or B print strictly through it inside (t + L, c + L], c = min(t + 60 s, exit decision)
    (E36 CHANGE: the ZL text; E.32's W = min(60 s, h/5) and the h argument are gone). Exit: market as in (i), at the
    selection variant's exit decision (READING E33:K07 (C6): variants differ only in execution). (ii-b): unfilled,
    the order converts to a market entry decided at c and filling as of c + L (READING StatsCostCoder-2: its P3.2
    fallback must fill strictly before the exit decision, as cost33; else the converted entry is not made), exit as
    in (i). READING StatsCostCoder-3: latency defaults to the selection L = 1.000 s for (ii) and (ii-b); P6.4 names
    L = 0.300 s for (i) only, and a caller may pass it. READING E33:K05 (C4): an exit decision before t + 60 s
    ends the window at it; (ii) then has no trade and (ii-b) converts at c, a round trip of zero length (net
    -spread - fee). READING
    E33:K06 (C5): no touch on the order's side (or a bad update) at t + L -> the order is not placed (unfilled;
    (ii-b) still converts at c). E36 CHANGE: entry_deadline (default exit_decision; a TB caller passes t + L + h,
    READING E33:L05) bounds the entry fallback of the market comparison `market`, so that it equals the selection
    variant's trade."""
    _check_side(side)
    mkt = market_round_trip(touch, t, exit_decision, side, fee, latency=latency, entry_deadline=entry_deadline,
                            session_end=session_end, limit_px=limit_px)
    u0 = t + latency
    c = limit_cancel_decision(t, exit_decision)
    k = touch.asof(u0)
    own = touch.bid if side == LONG else touch.ask
    placed = touch.side_ok(k, own)
    price = int(own[k]) if placed else None
    fill_t = through_fill(trades, price, side, u0, c + latency) if placed else None
    if fill_t is not None:
        xpx, xt, xflags = _exit(touch, side, exit_decision, latency, session_end, limit_px)
        net, _ = _net(side, price, xpx, fee)
        return LimitOutcome(True, True, price, fill_t, net, xpx, xt, xflags, mkt, None, c)
    conv = market_round_trip(touch, c, exit_decision, side, fee, latency=latency, session_end=session_end,
                             limit_px=limit_px)
    conv = RoundTrip(conv.made, conv.net, conv.gross, conv.entry_px, conv.exit_px, conv.entry_ns, conv.exit_ns,
                     conv.flags | FLAG_CONVERTED)
    flags = 0 if placed else FLAG_LIMIT_NOT_PLACED
    return LimitOutcome(placed, False, price, -1, math.nan, None, -1, flags, mkt, conv, c)


# ------------------------------------------------------------------------- per-fill accounting --
def entry_leg_net(touch: Touch, side: int, price: int, fill_ns: int, horizon_ns: int,
                  fee_rt: float = P03_FEE_TICKS) -> float:
    """The entry fill's per-fill net: s (mid(t_f + h) - price) - fee_rt / 2 in ticks (E.31's per-fill convention,
    kept from cost33; READING E33:K08 (C7)). NaN when the mid as of t_f + h is undefined."""
    _check_side(side)
    m = touch.mid(fill_ns + horizon_ns)
    return side * (m - price) - fee_rt / 2.0 if math.isfinite(m) else math.nan


def exit_leg_net(touch: Touch, side: int, exit_px: int, exit_ns: int, fee_rt: float = P03_FEE_TICKS) -> float:
    """[quote removed: 20 words]"""
    _check_side(side)
    m = touch.mid(exit_ns)
    return side * (exit_px - m) - fee_rt / 2.0 if math.isfinite(m) else math.nan


# -------------------------------------------------------------------------------- summaries --
def limit_summary(outcomes: Sequence[LimitOutcome]) -> dict:
    """P6.4 (ii) report fields over one signal set: p_fill, E[N | fill], E[N_mkt | no fill], the opportunity
    cost (1 - p_fill) E[N_mkt | no fill], and (ii-b)'s mean net. Means over made trades; counts included."""
    placed_or_not = list(outcomes)
    n = len(placed_or_not)
    if n == 0:
        raise ValueError("no signals")
    fills = [o for o in placed_or_not if o.filled]
    nofill_mkt = [o.market.net for o in placed_or_not if not o.filled and o.market.made]
    iib = [o.net_iib for o in placed_or_not if math.isfinite(o.net_iib)]
    p_fill = len(fills) / n
    e_fill = float(np.mean([o.net for o in fills])) if fills else math.nan
    e_mkt_nofill = float(np.mean(nofill_mkt)) if nofill_mkt else math.nan
    return {"n_signals": n, "n_fills": len(fills), "n_not_placed": sum(not o.placed for o in placed_or_not),
            "p_fill": p_fill, "mean_net_fill": e_fill, "mean_net_mkt_nofill": e_mkt_nofill,
            "opportunity_cost": (1.0 - p_fill) * e_mkt_nofill if nofill_mkt else math.nan,
            "n_iib": len(iib), "mean_net_iib": float(np.mean(iib)) if iib else math.nan}


def _check_side(side: int) -> None:
    if side not in (LONG, SHORT):
        raise ValueError(f"side {side!r} must be +1 (long) or -1 (short)")


if __name__ == "__main__":  # prints the fee check only; reads no market data
    print(json.dumps(fee_report(load_topstep_fee()), indent=1))
