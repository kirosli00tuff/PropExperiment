"""Implementation B (Stage E.36 B2, FeatureCoder2): the per-date pass ("day raw") of one trade date X.

Everything a later feature, trailing reference, sigma or L1.3 fit reads from X is computed here once, as
numpy arrays (searchsorted as-of lookups and cumulative sums over open-time windows; no event loop).

Marks (P0.3, INTERFACE36 2): the 279 wall-clock minutes g_m = 08:35 + m min, m = 0..278 (08:35..13:13) of
X, built per date in CT; rows i = 0..262 of the feature table are m = 0..262 (G_15, 263 minutes).
- Instant states (the book at t, sigma's mids, the L1.3 samples, rule B at t) are read at the wall minute
  (READING E33:F31 = FA-31).
- Windows of k minutes run on the open-time axis (calB36.Axis): items with ts_recv in open time and axis
  position in (P(t) - k min, P(t)] (READING E33:F33 = B-WIN-1); window sample points t - j min are the
  lattice positions P(08:35) + n min mapped to wall time by READING E33:F01.
- Records: P1.2's drops (dropsB36) on load_zl_raw's output, per stream day with that day's front. The
  previous trade date's records join the stream only when the look-back from 08:35 reaches before X's
  ts_recv window (a scheduled late open; READING E33:F30) and its ZL front equals X's (a window over two
  ZL ids is invalid, P4 G2, LT11); a window that reaches before the loaded records is invalid (READING
  FeatureCoder2-15).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import barsB36 as bb  # noqa: E402
import bookB36 as bk  # noqa: E402
import calB36 as cal  # noqa: E402
import dropsB36 as dr  # noqa: E402

NS, MIN_NS = cal.NS, cal.MIN_NS
N_MARKS = 279  # 08:35..13:13
N_GRID = 263  # rows i = 0..262 (08:35..12:57)
LB_MIN = 125  # lattice look-back from 08:35 (L1.2's 120 samples, rule B's 2 minutes, margin)
K_WIN = (5, 15, 30)  # F10.1-F10.6
QI_MARKS, QI_MIN_VALID = 300, 150  # F10.8
LAM_N, LAM_MIN = 60, 30  # F10.12
CR_MIN, SW_MIN, RF_MIN, V_MIN = 5, 15, 15, 15  # F10.9, F10.10, F10.11, C.5 and L1.7
L14_LAG, L14_WIN = 5, 30  # L1.4's zC30(t - 5 min) (READING R-S9-8)
ZL_TICK = 10_000_000  # P0.3: 0.01 cents/lb in 1e-9 units (asserted against the definitions)
ZS_TICK = 250_000_000  # P0.3: 0.25 cents/bu
ZM_TICK = 100_000_000  # P0.3: 0.10 USD/short ton
ROOTS = ("ZL", "ZS", "ZM")
UNDEF_TS = np.iinfo(np.uint64).max


@dataclass
class DayInputs:
    """The inputs of one date after loading (unit tests build these from synthetic arrays)."""

    d: date
    axis: cal.Axis
    rec: np.ndarray  # kept ZL MBP-1 records of the stream days, ts_recv order
    bars: dict  # root -> raw ohlcv-1m bars of the stream days
    front: int | None  # D's ZL front (P0.3)
    cover_ns: int  # the first loaded ts_recv window start: windows reaching before it are invalid
    rel: tuple = ()  # D's release instants (P3.6 rule 3)
    expiration: int = -1  # ns UTC of the front's expiration (last definition <= 08:30 CT on D)
    bar_ids: dict = field(default_factory=dict)  # root -> instrument_ids of D's own bars
    counts: dict = field(default_factory=dict)  # drop and load counts


# ------------------------------------------------------------------ windows ----
class OpenSums:
    """[quote removed: 19 words]"""

    def __init__(self, axis: cal.Axis, ts: np.ndarray, vals: list[np.ndarray]) -> None:
        ts = np.asarray(ts, np.int64)
        keep = axis.is_open(ts) if len(ts) else np.zeros(0, bool)
        self.pos = axis.pos(ts[keep]) if keep.any() else np.zeros(0, np.int64)
        if len(self.pos) > 1 and np.any(np.diff(self.pos) < 0):
            raise RuntimeError("window items are not in time order")
        self.cum = [np.concatenate([[0], np.cumsum(np.asarray(v, np.int64)[keep])]) for v in vals]

    def at(self, p_end: np.ndarray, k_ns: int, which: int = 0) -> np.ndarray:
        p_end = np.asarray(p_end, np.int64)
        hi = np.searchsorted(self.pos, p_end, side="right")
        lo = np.searchsorted(self.pos, p_end - k_ns, side="right")
        c = self.cum[which]
        return c[hi] - c[lo]


# ------------------------------------------------------------------ loading ----
class Defs:
    """ZL definitions (data36.zl_definitions, ts_recv order) indexed by instrument_id."""

    def __init__(self, arr: np.ndarray) -> None:
        self.by_iid: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        iid = arr["instrument_id"].astype(np.int64)
        order = np.argsort(iid, kind="stable")  # stable: ts_recv order kept inside an id
        iid_s = iid[order]
        cuts = np.flatnonzero(np.r_[True, iid_s[1:] != iid_s[:-1]])
        for a, b in zip(cuts, np.r_[cuts[1:], len(iid_s)], strict=True):
            rows = order[a:b]
            self.by_iid[int(iid_s[a])] = (arr["ts_recv"][rows].astype(np.int64),
                                          arr["expiration"][rows].astype(np.uint64),
                                          arr["min_price_increment"][rows].astype(np.int64))

    def last_before(self, iid: int | None, u: int) -> tuple[int, int] | None:
        """(expiration ns, min_price_increment) of the id's last definition with ts_recv <= u."""
        if iid is None or int(iid) not in self.by_iid:
            return None
        ts, exp, mpi = self.by_iid[int(iid)]
        k = int(np.searchsorted(ts, u, side="right")) - 1
        if k < 0:
            return None
        e = int(exp[k])
        return (-1 if exp[k] == UNDEF_TS else e), int(mpi[k])


def stream_days(d: date) -> tuple[list[date], cal.Axis, int]:
    """The axis covers the previous trade date and D; the stream holds D's records, plus the previous
    trade date's when the LB_MIN look-back from 08:35 reaches before D's ts_recv window and both dates
    have the same ZL front. Returns (stream days, axis, cover_ns)."""
    prev = cal.previous_trade_date(d)
    axis = cal.Axis.for_dates([prev, d] if prev is not None else [d])
    d_lo = cal.day_bounds(d)[0]
    need = int(axis.pos(np.array([cal.ct_ns(d, "08:35:00")]))[0]) - LB_MIN * MIN_NS
    start_pos = int(axis.pos(np.array([d_lo]))[0])
    if prev is not None and need < start_pos and cal.zl_front(prev) == cal.zl_front(d):
        return [prev, d], axis, cal.day_bounds(prev)[0]
    return [d], axis, d_lo


def load_inputs(d: date, defs: Defs, cutoff_ns: int | None = None) -> DayInputs:
    """Guarded loads (data36 raw loaders call guard36), P1.2 drops, bars of the three roots."""
    import data36  # noqa: PLC0415  (E.36 pipeline: only the raw loaders are used; INTERFACE36 1)

    days, axis, cover_ns = stream_days(d)
    front = cal.zl_front(d)
    parts, counts = [], {}
    for x in days:
        raw = data36.load_zl_raw(x, cutoff_ns)
        kept, cnt = dr.drop_records(raw, cal.zl_front(x))
        counts[f"drops_{x.isoformat()}"] = cnt
        parts.append(kept)
    rec = np.concatenate(parts) if len(parts) > 1 else parts[0]
    ts = rec["ts_recv"].astype(np.int64)
    if len(ts) > 1 and np.any(np.diff(ts) < 0):
        raise RuntimeError(f"{d}: records not in ts_recv order")
    bars, bar_ids = {}, {}
    for root in ROOTS:
        bparts = []
        for x in days:
            b = data36.load_bars_raw(root, x, cutoff_ns)
            if cutoff_ns is not None:  # bars usable at the cutoff under rule B (INTERFACE36 3.1)
                b = b[b["ts_event"].astype(np.int64) <= cutoff_ns - MIN_NS]
            if x == d:
                bar_ids[root] = sorted(int(v) for v in np.unique(b["instrument_id"]))
            bparts.append(b)
        bars[root] = np.concatenate(bparts) if len(bparts) > 1 else bparts[0]
    got = defs.last_before(front, cal.ct_ns(d, "08:30:00"))
    expiration = -1
    if got is not None:
        expiration, mpi = got
        if mpi != ZL_TICK:
            raise RuntimeError(f"{d}: ZL front {front} tick {mpi} differs from P0.3's {ZL_TICK}")
    counts["stream_days"] = [x.isoformat() for x in days]
    counts["definition_found"] = got is not None
    return DayInputs(d=d, axis=axis, rec=rec, bars=bars, front=front, cover_ns=int(cover_ns),
                     rel=cal.releases(d), expiration=int(expiration), bar_ids=bar_ids, counts=counts)


# ------------------------------------------------------------------ the day ----
def compute_day(inp: DayInputs) -> dict:
    """Pure numpy from here (unit-testable with synthetic DayInputs)."""
    d, axis = inp.d, inp.axis
    front = -1 if inp.front is None else int(inp.front)
    g = cal.grid_ns(d, N_MARKS)
    pg = axis.pos(g)
    p0 = int(pg[0])
    off = pg - p0
    if np.any(off % MIN_NS):
        raise RuntimeError(f"{d}: mark positions are off the one-minute lattice")
    m_idx = (off // MIN_NS).astype(np.int64)  # lattice index n of each mark
    cover_pos = int(axis.pos(np.array([inp.cover_ns]))[0])
    st = bk.build_stream(inp.rec)
    if len(st.r_iid) and np.any(st.r_iid != front):
        raise RuntimeError(f"{d}: a record of another instrument_id reached the stream")
    s = bk.AsOfStates.of(st)
    k_rec = axis.interval_of(st.r_ts)
    bars = {r: bb.Bars.of(inp.bars[r], axis) for r in ROOTS}
    out: dict = {"date": d.isoformat(), "front": front, "g": g, "pg": pg, "m_idx": m_idx,
                 "cover_pos": cover_pos, "expiration": int(inp.expiration)}
    _instant(out, s, g, front, bars, axis)
    lat = _lattice(out, axis, s, front, bars, p0, cover_pos)
    _lag5_fc19(out, d, bars, lat, m_idx, front)  # READING R-S9-8
    _f10(out, axis, st, s, k_rec, g, pg, m_idx, lat, cover_pos, int(inp.cover_ns), front)
    _volumes(out, bars, pg, cover_pos)
    out["release_clear"] = cal.release_clear(g, tuple(inp.rel))
    counts = dict(inp.counts)
    counts.update({f"stream_{k}": v for k, v in st.counts.items()})
    counts.update({f"bars_{r}_{k}": v for r in ROOTS for k, v in bars[r].counts.items()})
    out["counts"] = counts
    out["bar_ids"] = {r: list(inp.bar_ids.get(r, [])) for r in ROOTS}
    return out


def open_wall_minute(axis: cal.Axis, g: np.ndarray) -> np.ndarray:
    """READING R-S5-A4: a wall instant is closed when it lies in no open interval and is not an interval's
    end (READING FixCoderB2-2: the close instant itself, 12:05:00 on an early-close date, is not closed; the
    closed decision minutes are 12:06-12:57)."""
    g = np.asarray(g, np.int64)
    if not len(axis.lo):
        return np.zeros(len(g), bool)
    k = np.searchsorted(axis.lo, g, side="right") - 1
    kk = np.clip(k, 0, None)
    return (k >= 0) & (g <= axis.hi[kk])


def _instant(out: dict, s: bk.AsOfStates, g: np.ndarray, front: int, bars: dict, axis: cal.Axis) -> None:
    """Book and bars at the wall marks (READING E33:F31)."""
    m2, ok = s.mid2(g, front)
    # READING R-S5-A4: C.3, C.4 and F10.7 are invalid at a closed wall minute, whatever the as-of state
    out["m_open"] = open_wall_minute(axis, g)
    # READING R-S9-6, READING R-S9-7: a closed wall minute has no valid mid, so O(t) is undefined there; sigma_ZL,
    # the L1.3 fit and every feature using O(t) read m_ok and inherit this (READING FixCoderB4-1)
    ok = ok & out["m_open"]
    out["m_mid2"], out["m_ok"] = np.where(ok, m2, 0), ok
    k = np.clip(s.index(g), 0, None)
    if len(s.ts):
        out["m_spread"] = np.where(ok, s.ask[k] - s.bid[k], 0).astype(np.int64)  # C.3
        out["m_depth"] = np.where(ok, s.bq[k] + s.aq[k], 0).astype(np.int64)  # C.4
    else:
        out["m_spread"] = np.zeros(len(g), np.int64)
        out["m_depth"] = np.zeros(len(g), np.int64)
    for root in ("ZS", "ZM"):
        close, fresh, iid = bars[root].at_wall(g)  # rule B at the decision instant / fit samples
        key = root.lower()
        out[f"m_{key}"], out[f"m_{key}_ok"], out[f"m_{key}_iid"] = close, fresh, iid
        close, hit, iid = bars[root].strict_wall(g)  # sigma_X: the bar stamped m - 1 min, no fill
        out[f"sg_{key}"], out[f"sg_{key}_ok"], out[f"sg_{key}_iid"] = close, hit, iid


def _lattice(out: dict, axis: cal.Axis, s: bk.AsOfStates, front: int, bars: dict, p0: int,
             cover_pos: int) -> dict:
    """[quote removed: 16 words]"""
    n = np.arange(-LB_MIN, N_MARKS, dtype=np.int64)
    lpos = p0 + n * MIN_NS
    cov = lpos >= cover_pos
    wall = axis.wall(lpos)
    cov &= wall >= 0
    o2, o_ok = s.mid2(np.where(wall >= 0, wall, 0), front)
    o_ok &= cov
    lat = {"n": n, "pos": lpos, "wall": wall, "o2": np.where(o_ok, o2, 0), "o_ok": o_ok,
           "day": axis.day_of_pos(lpos)}
    for root in ("ZS", "ZM"):
        # rule B: the bar chosen on the open axis (READING FeatureCoder2-3), stale against the sample's
        # wall instant (READING R-S3-E02)
        close, fresh, iid = bars[root].at_pos(lpos, wall)
        key = root.lower()
        lat[key], lat[f"{key}_ok"], lat[f"{key}_iid"] = close, fresh & cov, iid
    for k, v in lat.items():
        out[f"lat_{k}"] = v
    return lat


def _lag5_fc19(out: dict, d: date, bars: dict, lat: dict, m_idx: np.ndarray, front: int) -> None:
    """READING R-S9-8, READING R-S9-11 (c): L1.4's zC30(t - 5 min) is L1.1 as known at t - 5, so R-S3-FC19 applies
    at that instant: a lagged window reaching into the previous date needs, for each of ZS, ZM and ZL, a bar on D
    usable at t - 5 that carries the segment's ids (READING FixCoderB4-2, FixCoderB4-3)."""
    b5 = m_idx - int(lat["n"][0]) - L14_LAG  # lattice array position of each mark's t - 5 min
    on_d = lat["day"] == d.toordinal()
    first_on_d = int(np.argmax(on_d)) if on_d.any() else len(on_d)
    reaches_prev = b5 - L14_WIN < first_on_d
    u = lat["wall"][b5]
    usable = np.ones(len(b5), bool)
    d_lo = cal.day_bounds(d)[0]
    for root in ROOTS:
        b = bars[root]
        on_day = b.ts >= d_lo
        if root == "ZL":  # the segment's ZL id is D's front (P4 G2)
            on_day = on_day & (b.iid == front)
        stamps = b.ts[on_day]
        usable &= (len(stamps) > 0) & (u - MIN_NS >= (stamps[0] if len(stamps) else 0))
    out["lag5_fc19"] = ~reaches_prev | usable


def _f10(out: dict, axis: cal.Axis, st: bk.ZLStream, s: bk.AsOfStates, k_rec: np.ndarray,
         g: np.ndarray, pg: np.ndarray, m_idx: np.ndarray, lat: dict, cover_pos: int, cover_ns: int,
         front: int) -> None:
    is_t = st.r_act == bk.A_TRADE
    sz = st.r_sz
    buy = is_t & (st.r_side == bk.S_BID)
    sell = is_t & (st.r_side == bk.S_ASK)
    t_ts = st.r_ts[is_t]
    trades = OpenSums(axis, t_ts, [sz[is_t], np.where(buy, sz, 0)[is_t], np.where(sell, sz, 0)[is_t],
                                   np.ones(int(is_t.sum()), np.int64)])
    # C.5 / L1.7-free ZL contracts (all sides), F10.4-F10.6 B_k, S_k
    out["v15"] = trades.at(pg, V_MIN * MIN_NS, 0)
    out["v15_ok"] = pg - V_MIN * MIN_NS >= cover_pos
    for k in K_WIN:
        out[f"tib{k}"] = trades.at(pg, k * MIN_NS, 1)
        out[f"tis{k}"] = trades.at(pg, k * MIN_NS, 2)
        out[f"ti_ok{k}"] = pg - k * MIN_NS >= cover_pos
    # F10.1-F10.3 OFI: the first update of an open interval has no term (READING E33:R-B3-FD3a (d));
    # a pair with a one-sided or bad state contributes 0 and is counted (P4 F10.1, verbatim).
    e, pair_ok = bk.ofi_terms(st)
    u_ts = st.u_ts
    u_int = axis.interval_of(u_ts)
    inc = np.zeros(len(u_ts), bool)
    if len(u_ts) > 1:
        inc[1:] = (u_int[1:] >= 0) & (u_int[1:] == u_int[:-1])
    ofi = OpenSums(axis, u_ts, [np.where(inc, e, 0), (inc & ~pair_ok).astype(np.int64)])
    for k in K_WIN:
        out[f"ofi{k}"] = ofi.at(pg, k * MIN_NS, 0)
        out[f"ofi_zero{k}"] = ofi.at(pg, k * MIN_NS, 1)
        # READING R-B3-F3 (overrules FeatureCoder2-16): a window holding a one-sided or bad pair is invalid
        out[f"ofi_ok{k}"] = (pg - k * MIN_NS >= cover_pos) & (out[f"ofi_zero{k}"] == 0)
    # F10.7 QI1s at the wall instants t; F10.8 the 300 one-second marks t - 299 s .. t on the open axis;
    # every F_LAST update is a state (READING R-B3-F1)
    s_upd = bk.AsOfStates.every_update(st)
    qv, qok = bk.qi1s(s_upd, g, axis.is_open, front)
    out["qi1s"], out["qi1s_ok"] = qv, qok & (g - bk.SEASON_NS >= cover_ns) & out["m_open"]  # R-S5-A4
    secs = np.arange(QI_MARKS, dtype=np.int64) * NS
    qpos = pg[:, None] - secs[None, :]
    qwall = axis.wall(qpos.ravel())
    qv5, qok5 = bk.qi1s(s_upd, np.where(qwall >= 0, qwall, 0), axis.is_open, front)
    qok5 &= (qwall >= 0) & (qwall - bk.SEASON_NS >= cover_ns) & (qpos.ravel() >= cover_pos)
    qv5, qok5 = qv5.reshape(qpos.shape), qok5.reshape(qpos.shape)
    nval = qok5.sum(axis=1)
    out["qibar_n"] = nval.astype(np.int64)
    out["qibar_sum"] = np.where(qok5, qv5, 0.0).sum(axis=1)
    out["qibar5"] = np.where(nval > 0, out["qibar_sum"] / np.maximum(nval, 1), 0.0)
    out["qibar_ok"] = nval >= QI_MIN_VALID
    # F10.9 CR5 per batch, counted at its F_LAST ts_recv
    cb, ca, cr_cnt, cr_nc = bk.batch_removals(st, k_rec, with_nc=True)
    crs = OpenSums(axis, u_ts, [cb, ca, cr_nc.astype(np.int64)])
    out["cb5"], out["ca5"] = crs.at(pg, CR_MIN * MIN_NS, 0), crs.at(pg, CR_MIN * MIN_NS, 1)
    out["cr_nc5"] = crs.at(pg, CR_MIN * MIN_NS, 2)  # READING R-B3-F3: batches with a non-computable pair
    out["cr_ok"] = (pg - CR_MIN * MIN_NS >= cover_pos) & (out["cr_nc5"] == 0)
    # F10.10 sweeps at c_S; F10.11 refills at max(the A record's batch end, c_S of the sets they depend
    # on) (READING R-S5-A3)
    sw = bk.sweeps(st, k_rec)
    # READING R-S5-A3 (ii), (iv): results and not-computable flags enter windows at c_S (sw.count_ts)
    o_sw = np.argsort(sw.count_ts, kind="stable")
    sws = OpenSums(axis, sw.count_ts[o_sw], [sw.buy[o_sw].astype(np.int64), sw.sell[o_sw].astype(np.int64),
                                             sw.nc[o_sw].astype(np.int64)])
    out["swb15"], out["sws15"] = sws.at(pg, SW_MIN * MIN_NS, 0), sws.at(pg, SW_MIN * MIN_NS, 1)
    out["sw_nc15"] = sws.at(pg, SW_MIN * MIN_NS, 2)  # READING R-B3-F4: not-computable sweep tests
    out["sw_ok"] = (pg - SW_MIN * MIN_NS >= cover_pos) & (out["sw_nc15"] == 0)
    rf_t, rf_side, rf_cnt, rf_nc_t = bk.refills(st, sw, with_nc=True)
    rfs = OpenSums(axis, rf_t, [(rf_side == 0).astype(np.int64), (rf_side == 1).astype(np.int64)])
    out["rfb15"], out["rfa15"] = rfs.at(pg, RF_MIN * MIN_NS, 0), rfs.at(pg, RF_MIN * MIN_NS, 1)
    rf_nc = OpenSums(axis, rf_nc_t, [np.ones(len(rf_nc_t), np.int64)])
    # READING R-B3-F4 (refills follow F10.10): invalid when the window holds a not-computable refill test
    # or a not-computable sweep test (the union, READING FeatureCoder2-32)
    out["rf_nc15"] = rf_nc.at(pg, RF_MIN * MIN_NS, 0) + out["sw_nc15"]
    out["rf_ok"] = (pg - RF_MIN * MIN_NS >= cover_pos) & (out["rf_nc15"] == 0)
    # F10.12 lam60 on the lattice intervals (L_{n-1}, L_n]
    _lam60(out, lat, trades, m_idx, cover_pos)
    cnt = {f"cr_{k}": v for k, v in cr_cnt.items()}
    cnt.update({f"sw_{k}": v for k, v in sw.counts.items()})
    cnt.update({f"rf_{k}": v for k, v in rf_cnt.items()})
    cnt["ofi_terms_included"] = int(inc.sum())
    cnt["ofi_pairs_zero"] = int((inc & ~pair_ok).sum())
    out["f10_counts"] = cnt


def _lam60(out: dict, lat: dict, trades: OpenSums, m_idx: np.ndarray, cover_pos: int) -> None:
    """F10.12: OLS slope with intercept of dM_i (ticks) on sv_i = B_i - S_i over the trade-bearing
    one-minute intervals among the 60 ending at t whose mid change is defined (READING E33:F12, F13),
    exact integer sums; invalid with fewer than 30 intervals or no variation in sv."""
    lpos, o2, o_ok, n = lat["pos"], lat["o2"], lat["o_ok"], lat["n"]
    cnt = trades.at(lpos, MIN_NS, 3)  # T records (any side) in (L_{n-1}, L_n]
    sv = trades.at(lpos, MIN_NS, 1) - trades.at(lpos, MIN_NS, 2)
    dm = np.zeros(len(lpos), np.int64)
    dm_ok = np.zeros(len(lpos), bool)
    dm[1:] = o2[1:] - o2[:-1]
    dm_ok[1:] = o_ok[1:] & o_ok[:-1]
    use = dm_ok & (cnt > 0)
    x = np.where(use, sv, 0).astype(np.int64)
    y = np.where(use, dm, 0).astype(np.int64)
    cs = [np.concatenate([[0], np.cumsum(v)]) for v in (use.astype(np.int64), x, y, x * x, x * y)]
    j = m_idx - n[0]  # array position of each mark's lattice index
    lo, hi = j - LAM_N + 1, j + 1  # intervals ending at L_{j-59} .. L_j
    if np.any(lo < 1):
        raise RuntimeError("lattice too short for F10.12")
    nn, sx, sy, sxx, sxy = (c[hi] - c[lo] for c in cs)
    den = nn * sxx - sx * sx
    num = nn * sxy - sx * sy
    ok = (nn >= LAM_MIN) & (den != 0) & (lpos[j - LAM_N] >= cover_pos)
    out["lam_slope"] = np.where(ok, num / np.where(den != 0, den, 1) / (2.0 * ZL_TICK), 0.0)
    out["lam_ok"] = ok
    out["lam_n"] = nn


def _volumes(out: dict, bars: dict, pg: np.ndarray, cover_pos: int) -> None:
    """[quote removed: 21 words]"""
    cov = pg - V_MIN * MIN_NS >= cover_pos
    for root in ROOTS:
        key = root.lower()
        out[f"vb_{key}"] = bars[root].volume_before(pg, V_MIN)
        out[f"vb_{key}_uni"] = bars[root].ids_uniform(pg, V_MIN) & cov


# ------------------------------------------------------------------ storage ----
SCALARS = ("date", "front", "cover_pos", "expiration")
DICTS = ("counts", "f10_counts", "bar_ids")


def save_raw(path: Path, raw: dict) -> None:
    import json  # noqa: PLC0415

    arrays = {k: v for k, v in raw.items() if k not in SCALARS + DICTS}
    meta = {k: raw[k] for k in SCALARS}
    meta.update({k: raw[k] for k in DICTS})
    tmp = path.with_name(f".{path.name}.tmp.npz")
    np.savez(tmp, __meta__=np.array(json.dumps(meta, default=str)), **arrays)
    tmp.replace(path)


def load_raw(path: Path) -> dict:
    import json  # noqa: PLC0415

    with np.load(path, allow_pickle=False) as z:
        raw = {k: z[k] for k in z.files if k != "__meta__"}
        raw.update(json.loads(str(z["__meta__"])))
    return raw
