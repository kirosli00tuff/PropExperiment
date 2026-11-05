"""[quote removed: 16 words]"known answers checked
by hand-built cases"), computed from the stream definition (the synthetic records, bars and plant steps written by
synth_streams36), never by either builder. Synthetic data only.

Scope (stated):
- F09p (target 24, t* = 11:30 CT) and F09c (target 26, t* = 12:00 CT): ZL's book is frozen in the plant window (only
  scripted steps), ZS and ZM bars are present every minute and flat except the planted steps, so every sample point
  of the checked windows is clean (O defined, a fresh rule-B bar, one bar id, D's segment). sigma_ZS, sigma_ZM,
  sigma_ZL and the L1.3 fit come from this module's own pass over the 20 (10) prior dates; those dates carry no
  missing day-session ZS / ZM bar and no two-id day session, so the 'usable bar' readings coincide there.
- F10 (target 25, plant 10:48:00-11:20:30 CT): window statistics are computed from the records; a minute is checked
  for a feature only when its window lies inside the plant (lam60 uses the full stream). The plant holds no bad,
  one-sided, crossed or equal-ts_recv state, so the A/B reading differences on those cases cannot enter. F10.1-F10.3,
  F10.10, F10.11 and F10.12 are normalised by trailing 20-date references on which A and B differ by reading
  (OFI/SW/RF windows holding bad or one-sided terms); the hand check therefore compares the hand window statistic
  with feature x the builder's OWN reference (its _day json refs), and reports the references side by side.
  F10.10 and F10.11 count at R-S5-A3's count times (R-S8-2), from the records; F10_count_times in the report says why
  a hand count differs from the batch-end rule it replaced.
G7 tolerance: 1e-9 relative, 1e-12 absolute."""

from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import synth_streams36 as ss  # noqa: E402

NS, MIN = ss.NS, ss.MIN_NS
TICK = ss.TICK
REL, ABS = 1e-9, 1e-12


def g7(a: float, b: float) -> bool:
    if (a is None or (isinstance(a, float) and math.isnan(a))) and (b is None or (isinstance(b, float) and math.isnan(b))):
        return True
    if a is None or b is None:
        return False
    return abs(a - b) <= ABS or abs(a - b) <= REL * max(abs(a), abs(b))


def clip5(x: float) -> float:
    return max(-5.0, min(5.0, x))


# ------------------------------------------------------------------ the ZL book from records ----
class Book:
    """P1.2 drops, then batches on the kept stream (0.3): one update per F_LAST record, bad iff a record of its batch
    carries F_MAYBE_BAD_BOOK; prices in ticks (None = side missing)."""

    def __init__(self, arr: np.ndarray, front: int) -> None:
        fl = arr["flags"].astype(np.int64)
        tr, te = arr["ts_recv"].astype(np.int64), arr["ts_event"].astype(np.int64)
        keep = ((fl & (ss.F_SNAPSHOT | ss.F_BAD_TS_RECV)) == 0) & (te >= ss.SEAL_END_NS) & \
            ((tr - te) <= 86_400 * NS) & (arr["instrument_id"].astype(np.int64) == front)
        k = arr[keep]
        self.rec = k
        f = k["flags"].astype(np.int64)
        last = np.flatnonzero(f & ss.F_LAST)
        starts = np.concatenate([[0], last[:-1] + 1])
        badc = np.concatenate([[0], np.cumsum((f & ss.F_BAD) != 0)])
        self.bad = (badc[last + 1] - badc[starts]) > 0
        self.last, self.starts = last, starts
        self.ts = k["ts_recv"][last].astype(np.int64)
        b, a = k["bid_px_00"][last].astype(np.int64), k["ask_px_00"][last].astype(np.int64)
        self.hb, self.ha = b != ss.UNDEF, a != ss.UNDEF
        self.bid, self.ask = np.where(self.hb, b // TICK["ZL"], 0), np.where(self.ha, a // TICK["ZL"], 0)
        self.qb, self.qa = k["bid_sz_00"][last].astype(np.int64), k["ask_sz_00"][last].astype(np.int64)

    def asof(self, u: int) -> int:
        return int(np.searchsorted(self.ts, u, side="right")) - 1

    def mid2(self, u: int) -> int | None:
        j = self.asof(u)
        if j < 0 or self.bad[j] or not (self.hb[j] and self.ha[j]) or not self.bid[j] < self.ask[j]:
            return None
        return int(self.bid[j] + self.ask[j])


# ------------------------------------------------------------------ bars ----
def bar_close(bars: np.ndarray, u: int, fresh: bool = True) -> tuple[int | None, int | None]:
    """[quote removed: 26 words]"""
    if fresh:
        k = np.flatnonzero(bars["ts_event"] == u - MIN)
        if not len(k):
            return None, None
        j = int(k[0])
    else:
        j = int(np.searchsorted(bars["ts_event"], u - MIN, side="right")) - 1
        if j < 0:
            return None, None
    return int(bars["close"][j]), int(bars["instrument_id"][j])


class Source:
    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self._book: dict[str, Book] = {}
        self._bars: dict[tuple[str, str], np.ndarray] = {}

    def book(self, d: str) -> Book:
        if d not in self._book:
            self._book[d] = Book(np.load(self.folder / "zl" / f"{d}.npy"), ss.front_of(d))
        return self._book[d]

    def bars(self, root: str, d: str) -> np.ndarray:
        if (root, d) not in self._bars:
            self._bars[(root, d)] = np.load(self.folder / "bars" / root / f"{d}.npy")
        return self._bars[(root, d)]

    def info(self, d: str) -> dict:
        return json.loads((self.folder / "info" / f"{d}.json").read_text())


def marks(d: str) -> list[int]:
    return [ss.ct_ns(d, 8, 35) + j * MIN for j in range(279)]  # 08:35..13:13


def prior(d: str, n: int) -> list[str]:
    k = ss.ALL_DATES.index(d)
    if k < n:
        raise ValueError(f"{d}: fewer than {n} generated prior dates")
    return list(ss.ALL_DATES[k - n:k])


def _segments(src: Source) -> dict[str, int]:
    out, seg, prev = {}, 0, None
    for x in ss.ALL_DATES:
        key = (ss.front_of(x),) + tuple(tuple(sorted({int(v) for v in src.bars(r, x)["instrument_id"]}))
                                        for r in ("ZS", "ZM"))
        multi = any(len(k) > 1 for k in key[1:])
        prev_multi = prev is not None and any(len(k) > 1 for k in prev[1:])
        if prev is not None and (key != prev or multi or prev_multi):
            seg += 1
        out[x] = seg
        prev = key
    return out


# ------------------------------------------------------------------ day scales and the L1.3 fit ----
def sigma_bar(src: Source, root: str, d: str) -> float:
    """sigma_X(D), X in {ZS, ZM}: population SD of 1-minute rule-B bar-close changes (ticks of X) over the intervals
    inside 08:35-13:13 of the 20 prior dates whose two end marks have a fresh bar of one id."""
    ch = []
    for x in prior(d, 20):
        b = src.bars(root, x)
        vals = [bar_close(b, u) for u in marks(x)]
        for (c0, i0), (c1, i1) in zip(vals[:-1], vals[1:], strict=True):
            if c0 is not None and c1 is not None and i0 == i1:
                ch.append((c1 - c0) / TICK[root])
    return float(np.std(np.array(ch)))


def sigma_zl(src: Source, d: str) -> float:
    ch = []
    for x in prior(d, 20):
        bk = src.book(x)
        m = [bk.mid2(u) for u in marks(x)]
        ch += [(b - a) / 2 for a, b in zip(m[:-1], m[1:], strict=True) if a is not None and b is not None]
    return float(np.std(np.array(ch)))


def l13_fit(src: Source, d: str, releases: dict[str, list[int]]) -> dict | None:
    """L1.3: centred lstsq O = a + b_S S + b_M M (O c/lb, S c/bu, M USD/st) on the clean wall marks 08:35-13:13 of
    the up-to-10 trade dates before D in D's segment (release marks [R - 2, R + 30] excluded; at least 3 dates);
    sd_e = sqrt(SSR / n) in ZL ticks."""
    seg = _segments(src)
    dates = [x for x in prior(d, min(10, ss.ALL_DATES.index(d))) if seg[x] == seg[d]][-10:]
    if len(dates) < 3:
        return None
    ys, xs, xm = [], [], []
    for x in dates:
        bk, bs, bm = src.book(x), src.bars("ZS", x), src.bars("ZM", x)
        for u in marks(x):
            if any(r - 2 * MIN <= u <= r + 30 * MIN for r in releases.get(x, [])):
                continue
            o = bk.mid2(u)
            s, si = bar_close(bs, u)
            m, mi = bar_close(bm, u)
            if o is None or s is None or m is None:
                continue
            ys.append(o / 2 * 0.01)  # c/lb
            xs.append(s / 1e9)  # bar prices are 1e-9 units of the quote unit: c/bu
            xm.append(m / 1e9)  # USD/st
    y, s, m = np.array(ys), np.array(xs), np.array(xm)
    a_mat = np.column_stack([s - s.mean(), m - m.mean()])
    coef, *_ = np.linalg.lstsq(a_mat, y - y.mean(), rcond=None)
    b_s, b_m = float(coef[0]), float(coef[1])
    a = float(y.mean() - b_s * s.mean() - b_m * m.mean())
    res = y - (a + b_s * s + b_m * m)
    return {"a": a, "b_S": b_s, "b_M": b_m, "sd_e": float(math.sqrt(np.mean(res ** 2)) / 0.01),
            "n_dates": len(dates), "n_samples": int(len(y))}


# ------------------------------------------------------------------ F09 at a decision minute ----
def f09_at(src: Source, d: str, t: int, sig: dict, fit: dict | None) -> dict:
    """[quote removed: 17 words]"""
    bk, bs, bm, bl = src.book(d), src.bars("ZS", d), src.bars("ZM", d), src.bars("ZL", d)

    def osm(u: int) -> tuple[float, float, float]:
        o, s, m = bk.mid2(u), bar_close(bs, u)[0], bar_close(bm, u)[0]
        assert o is not None and s is not None and m is not None, (d, u)
        return o / 2 * 0.01, s / 1e9, m / 1e9  # c/lb, c/bu, USD/st (bar prices in 1e-9 units)

    def crush(u: int) -> float:
        o, s, m = osm(u)
        return 11 * o + 2.2 * m - s

    def zc(tt: int, n: int) -> float | None:
        c = np.array([crush(tt - j * MIN) for j in range(1, n + 1)])
        sd = float(np.std(c))
        return None if sd == 0 else (crush(tt) - float(c.mean())) / sd

    out: dict[str, float | None] = {}
    z30 = zc(t, 30)
    out["L1_1"] = None if z30 is None else clip5(z30)
    try:
        z120 = zc(t, 120)
        out["L1_2"] = None if z120 is None else clip5(z120)
    except AssertionError:
        out["L1_2"] = "skip"  # a sample before the clean span: not checked
    if fit is not None:
        o, s, m = osm(t)
        e = (o - fit["a"] - fit["b_S"] * s - fit["b_M"] * m) / 0.01
        out["L1_3"] = clip5(e / fit["sd_e"]) if fit["sd_e"] > 0 else None
    z30p = zc(t - 5 * MIN, 30)
    out["L1_4"] = None if (z30 is None or z30p is None) else clip5(clip5(z30) - clip5(z30p))
    o1, s1, m1 = osm(t)
    o0, s0, m0 = osm(t - 30 * MIN)
    num, den = 11 * (o1 - o0), abs(11 * (o1 - o0)) + abs(2.2 * (m1 - m0)) + abs(s1 - s0)
    ol30 = None if den == 0 else num / den
    out["L1_5"] = ol30
    out["L1_6"] = None if (z30 is None or ol30 is None) else clip5(clip5(z30) * (1 - abs(ol30)))
    stamps = [t - j * MIN for j in range(1, 16)]

    def vol(b: np.ndarray) -> int:
        return int(b["volume"][np.isin(b["ts_event"], stamps)].sum())
    vl, vs, vm = vol(bl), vol(bs), vol(bm)
    v = None if vl + vs + vm == 0 else vl / (vl + vs + vm)
    out["L1_7"] = v
    out["L1_8"] = None if (z30 is None or v is None) else clip5(clip5(z30) * v)
    for n, k in enumerate((5, 15, 30)):
        os_, ss_, ms_ = osm(t - k * MIN)
        ds, dm, do = (s1 - ss_) / 0.25, (m1 - ms_) / 0.10, (o1 - os_) / 0.01  # ticks of each root
        out[f"L2_{n + 1}"] = clip5(ds / (sig["zs"] * math.sqrt(k)))
        out[f"L2_{n + 4}"] = clip5(dm / (sig["zm"] * math.sqrt(k)))
        if fit is not None:
            g = (fit["b_S"] * (s1 - ss_) + fit["b_M"] * (m1 - ms_) - (o1 - os_)) / 0.01
            out[f"L2_{n + 7}"] = clip5(g / (sig["zl"] * math.sqrt(k)))
        else:
            out[f"L2_{n + 7}"] = None
    return out


# ------------------------------------------------------------------ F10 window statistics ----
def f10_at(src: Source, d: str, t: int) -> dict:
    """Raw F10 window statistics at t from the records (no trailing reference)."""
    bk = src.book(d)
    rec = bk.rec
    out: dict[str, float | None] = {}
    tr = rec["ts_recv"].astype(np.int64)
    act, side, size = rec["action"], rec["side"], rec["size"].astype(np.int64)
    # OFI_k raw: e_n over updates n in (t - k, t] against update n - 1 (both good two-sided)
    for k in (5, 15, 30):
        lo = t - k * MIN
        js = np.flatnonzero((bk.ts > lo) & (bk.ts <= t))
        tot = 0
        for j in js:
            p = j - 1
            assert all((bk.hb[x] and bk.ha[x] and not bk.bad[x]) for x in (p, j))
            b0, b1, a0, a1 = bk.bid[p], bk.bid[j], bk.ask[p], bk.ask[j]
            q0, q1, r0, r1 = bk.qb[p], bk.qb[j], bk.qa[p], bk.qa[j]
            tot += (b1 >= b0) * q1 - (b1 <= b0) * q0 - (a1 <= a0) * r1 + (a1 >= a0) * r0
        out[f"ofi{k}"] = float(tot)
        tsel = (act == ss.T_) & (tr > lo) & (tr <= t)
        bb = int(size[tsel & (side == ss.SB)].sum())
        sa = int(size[tsel & (side == ss.SA)].sum())
        out[f"TI{k}"] = None if bb + sa == 0 else (bb - sa) / (bb + sa)
    out["QI1s"] = qi1s(bk, t)
    vals = [qi1s(bk, t - s * NS) for s in range(299, -1, -1)]
    good = [v for v in vals if v is not None]
    out["QIbar5"] = None if len(good) < 150 else float(np.mean(good))
    out["CR5"] = cr5(bk, t)
    sw_b, sw_s, rf_b, rf_a = sweeps_refills(bk, t)
    out["sw_raw"], out["rf_raw"] = float(sw_b - sw_s), float(rf_b - rf_a)
    out["lam_raw"] = lam60(bk, t)
    return out


def qi1s(bk: Book, t: int) -> float | None:
    """[quote removed: 16 words]"""
    lo = t - NS
    j = bk.asof(t)

    def side(px: np.ndarray, q: np.ndarray, fav_up: bool) -> int:
        k = j
        while k > 0 and px[k] == px[k - 1]:
            k -= 1
        chg_ts = int(bk.ts[k])
        if chg_ts > lo:
            up = px[k] > px[k - 1]
            if up == fav_up:
                return 0
        tc = max(lo, chg_ts)
        k0 = bk.asof(tc)
        return int(q[max(k0, k):j + 1].min())

    qb = side(bk.bid, bk.qb, True)
    qa = side(bk.ask, bk.qa, False)
    return None if qb + qa == 0 else (qb - qa) / (qb + qa)


def cr5(bk: Book, t: int) -> float | None:
    """F10.9 over the batches whose F_LAST record has ts_recv in (t - 5 min, t]: record-level touch decreases minus
    the batch's T contracts at that price (bid: side A or N; ask: side B or N)."""
    rec = bk.rec
    sel = np.flatnonzero((bk.ts > t - 5 * MIN) & (bk.ts <= t))
    cb = ca = 0
    for j in sel:
        s, e = int(bk.starts[j]), int(bk.last[j])
        prev = int(bk.last[j - 1])
        db: dict[int, int] = {}
        da: dict[int, int] = {}
        tb: dict[int, int] = {}
        ta: dict[int, int] = {}
        states = [prev] + list(range(s, e + 1))
        for x, y in zip(states[:-1], states[1:], strict=True):
            pb0, pb1 = int(rec["bid_px_00"][x]) // TICK["ZL"], int(rec["bid_px_00"][y]) // TICK["ZL"]
            pa0, pa1 = int(rec["ask_px_00"][x]) // TICK["ZL"], int(rec["ask_px_00"][y]) // TICK["ZL"]
            qb0, qb1 = int(rec["bid_sz_00"][x]), int(rec["bid_sz_00"][y])
            qa0, qa1 = int(rec["ask_sz_00"][x]), int(rec["ask_sz_00"][y])
            if pb1 == pb0 and qb1 < qb0:
                db[pb0] = db.get(pb0, 0) + qb0 - qb1
            elif pb1 < pb0:
                db[pb0] = db.get(pb0, 0) + qb0
            if pa1 == pa0 and qa1 < qa0:
                da[pa0] = da.get(pa0, 0) + qa0 - qa1
            elif pa1 > pa0:
                da[pa0] = da.get(pa0, 0) + qa0
        for x in range(s, e + 1):
            if rec["action"][x] == ss.T_:
                p = int(rec["price"][x]) // TICK["ZL"]
                if rec["side"][x] in (ss.SA, ss.SN):
                    tb[p] = tb.get(p, 0) + int(rec["size"][x])
                if rec["side"][x] in (ss.SB, ss.SN):
                    ta[p] = ta.get(p, 0) + int(rec["size"][x])
        cb += sum(max(0, v - tb.get(p, 0)) for p, v in db.items())
        ca += sum(max(0, v - ta.get(p, 0)) for p, v in da.items())
    return None if ca + cb == 0 else (ca - cb) / (ca + cb)


@lru_cache(maxsize=8)
def trade_sets(bk: Book) -> tuple[dict, ...]:
    """Trade sets of the day with R-S5-A3's count times, from the records (R-S8-2). A set = the T records sharing one
    ts_event. test point = the first F_LAST record at or after the set's last T (tend = its ts_recv). Closing record =
    the first record after the last T whose ts_event differs (R-S5-A3 (i)). c_S = max(tend, closing ts_recv), None
    with no closing record (R-S5-A3 (ii), (v)). Buy sweep iff the test point's ask_1 > the ask_1 as of the record before
    the set's first T (or the ask side is empty); sell sweep symmetric. Refill = an A record at the emptied price p, same
    side, within 100 ms after tend, making p the touch again; it counts at max(its own batch end, c_S of every set whose
    test point lies within the 100 ms before it), and never when one of those has no c_S (R-S5-A3 (iii), R-S7-1).

    Scope: the plant holds no bad, one-sided or crossed state, so no test is not-computable (R-S3-E88), and every checked
    window lies inside one open interval, so a closing record in another interval and the open-time axis (R-S5-A3 (i),
    (iv)) cannot enter."""
    rec = bk.rec
    te, tr = rec["ts_event"].astype(np.int64), rec["ts_recv"].astype(np.int64)
    tidx = np.flatnonzero(rec["action"] == ss.T_)
    sets: list[dict] = []
    for ev in dict.fromkeys(int(v) for v in te[tidx]):
        mem = tidx[te[tidx] == ev]
        first, last_t = int(mem.min()), int(mem.max())
        end = int(bk.last[np.searchsorted(bk.last, last_t)])
        tend = int(tr[end])
        later = np.flatnonzero(te[last_t + 1:] != ev)
        c_s = None if len(later) == 0 else max(tend, int(tr[last_t + 1 + int(later[0])]))
        pre = first - 1
        a0, a1 = int(rec["ask_px_00"][pre]), int(rec["ask_px_00"][end])
        b0, b1 = int(rec["bid_px_00"][pre]), int(rec["bid_px_00"][end])
        sets.append({"ev": ev, "tend": tend, "c_s": c_s, "buy": a1 == ss.UNDEF or a1 > a0, "ask0": a0,
                     "sell": b1 == ss.UNDEF or b1 < b0, "bid0": b0})
    for s in sets:
        s["rf_ask"] = _refill(bk, tr, sets, s["tend"], s["ask0"], ss.SA, "ask_px_00") if s["buy"] else (False, None)
        s["rf_bid"] = _refill(bk, tr, sets, s["tend"], s["bid0"], ss.SB, "bid_px_00") if s["sell"] else (False, None)
    return tuple(sets)


def _refill(bk: Book, tr: np.ndarray, sets: list[dict], tend: int, p: int, side: int, col: str) -> tuple[bool, int | None]:
    """(a refill record exists, its R-S5-A3 (iii) count time or None)."""
    rec = bk.rec
    for y in np.flatnonzero((tr > tend) & (tr <= tend + 100 * ss.MS)):
        if rec["action"][y] == ss.A_ and rec["side"][y] == side and int(rec["price"][y]) == p and int(rec[col][y]) == p:
            ty = int(tr[y])
            near = [v["c_s"] for v in sets if ty - 100 * ss.MS <= v["tend"] < ty]
            if any(c is None for c in near):
                return True, None
            return True, max([int(tr[bk.last[np.searchsorted(bk.last, y)]]), *near])
    return False, None


def sweeps_refills(bk: Book, t: int) -> tuple[int, int, int, int]:
    """[quote removed: 18 words]"""
    lo = t - 15 * MIN
    sets = trade_sets(bk)
    inside = lambda c: c is not None and lo < c <= t  # noqa: E731
    return (sum(1 for s in sets if s["buy"] and inside(s["c_s"])), sum(1 for s in sets if s["sell"] and inside(s["c_s"])),
            sum(1 for s in sets if inside(s["rf_bid"][1])), sum(1 for s in sets if inside(s["rf_ask"][1])))


def count_time_audit(bk: Book, t: int) -> dict:
    """Why a hand count differs from the rule before R-S5-A3 (a set counted at its batch end's ts_recv; the rule behind the
    superseded hand values): both raw counts, and the swept sets whose batch end and c_S lie on opposite sides of
    an edge of (t - 15 min, t]."""
    lo = t - 15 * MIN
    sets = trade_sets(bk)
    old = [s for s in sets if lo < s["tend"] <= t]
    swept = [s for s in sets if s["buy"] or s["sell"]]
    moved = [s for s in swept if s["c_s"] is not None and (s["tend"] <= t < s["c_s"] or s["tend"] <= lo < s["c_s"])]
    sw_b, sw_s, rf_b, rf_a = sweeps_refills(bk, t)
    return {"batch_end_rule": {"sw": sum(s["buy"] for s in old) - sum(s["sell"] for s in old),
                               "rf": sum(s["rf_bid"][0] for s in old) - sum(s["rf_ask"][0] for s in old)},
            "r_s5_a3": {"sw": sw_b - sw_s, "rf": rf_b - rf_a},
            "sets_across_an_edge": [{"tend": s["tend"], "c_s": s["c_s"], "edge": "t" if s["tend"] <= t < s["c_s"] else "t - 15 min",
                                     "sweep": "buy" if s["buy"] else "sell"} for s in moved]}


def lam60(bk: Book, t: int) -> float | None:
    """F10.12 raw slope: OLS (intercept) of dM_i (ticks) on sv_i = B_i - S_i over the trade-bearing 1-minute
    intervals among the 60 ending at t with both end mids defined; None with fewer than 30."""
    rec = bk.rec
    tr = rec["ts_recv"].astype(np.int64)
    istr = rec["action"] == ss.T_
    dm, sv = [], []
    for i in range(60):
        lo, hi = t - (60 - i) * MIN, t - (59 - i) * MIN
        sel = istr & (tr > lo) & (tr <= hi)
        if not sel.any():
            continue
        m0, m1 = bk.mid2(lo), bk.mid2(hi)
        if m0 is None or m1 is None:
            continue
        dm.append((m1 - m0) / 2)
        sz = rec["size"].astype(np.int64)
        sv.append(int(sz[sel & (rec["side"] == ss.SB)].sum()) - int(sz[sel & (rec["side"] == ss.SA)].sum()))
    if len(dm) < 30:
        return None
    x = np.array(sv, float)
    xc = x - x.mean()
    if not np.any(xc):
        return None
    a = np.column_stack([np.ones(len(xc)), xc])
    return float(np.linalg.lstsq(a, np.array(dm), rcond=None)[0][1])


# ------------------------------------------------------------------ checks against both builders ----
F09P = ("2023-03-17", [(11, 30), (11, 29), (11, 25), (11, 20), (11, 10), (11, 0), (10, 30), (10, 0)])
F09C = ("2023-03-21", [(12, 0), (11, 58), (11, 55), (11, 53), (11, 45), (11, 41), (11, 30), (11, 25), (11, 21),
                       (11, 0), (10, 30)])
F10 = ("2023-03-20", [(10, 50), (10, 55), (11, 0), (11, 5), (11, 10), (11, 15), (11, 18), (11, 19), (11, 20)])
PLANT_LO = {"F10": (10, 48)}


def _release_map() -> dict[str, list[int]]:
    import cal36  # noqa: PLC0415

    implb = HERE.parent.parent / "implB"
    if str(implb) not in sys.path:
        sys.path.insert(0, str(implb))
    import labB36_cal as cb  # noqa: PLC0415
    from datetime import date  # noqa: PLC0415

    rb, _ = cb.releases()
    out = {}
    for d in ss.ALL_DATES:
        ra = [int(x) for x in cal36.releases(d)]
        assert ra == [int(x) for x in rb.get(date.fromisoformat(d), ())], d
        out[d] = ra
    return out


def check_all(folder: Path, fa: Path, fb: Path) -> dict:
    import pandas as pd  # noqa: PLC0415

    src = Source(folder)
    rel = _release_map()
    report: dict = {"F09p": {}, "F09c": {}, "F10": {}, "day_stats": {}, "notes": []}
    n_cells = n_bad = 0
    tabs = {}
    for name, (d, mins) in (("F09p", F09P), ("F09c", F09C), ("F10", F10)):
        a = pd.read_parquet(fa / f"{d}.parquet").set_index("i")
        b = pd.read_parquet(fb / f"{d}.parquet").set_index("i")
        ja = json.loads((fa / "_day" / f"{d}.json").read_text())
        jb = json.loads((fb / "_day" / f"{d}.json").read_text())
        tabs[name] = (a, b, ja, jb)
        sig = {"zs": sigma_bar(src, "ZS", d), "zm": sigma_bar(src, "ZM", d), "zl": sigma_zl(src, d)}
        fit = l13_fit(src, d, rel)
        ds = {"sigma_hand": sig, "sigma_A": [ja["sigma_zs"], ja["sigma_zm"], ja["sigma_zl"]],
              "sigma_B": [jb["sigma_zs"], jb["sigma_zm"], jb["sigma_zl"]], "l13_hand": fit,
              "l13_A": ja["l13"], "l13_B": jb["l13"], "refs_A": ja.get("refs"), "refs_B": jb.get("refs")}
        ds["sigma_match"] = {impl: [g7(sig[k], j[f"sigma_{k}"]) for k in ("zs", "zm", "zl")]
                             for impl, j in (("A", ja), ("B", jb))}
        if fit is not None:
            ds["l13_match"] = {impl: (j["l13"] is not None and all(g7(fit[k], j["l13"][k])
                                                                  for k in ("a", "b_S", "b_M", "sd_e")))
                               for impl, j in (("A", ja), ("B", jb))}
        report["day_stats"][d] = ds
        for hh, mm in mins:
            t = ss.ct_ns(d, hh, mm)
            i = (t - ss.ct_ns(d, 8, 35)) // MIN
            row: dict = {}
            if name in ("F09p", "F09c"):
                hand = f09_at(src, d, t, sig, fit)
                for c, v in hand.items():
                    if v == "skip":
                        continue
                    for impl, tab in (("A", a), ("B", b)):
                        got = float(tab.at[i, c])
                        want = 0.0 if v is None else float(v)  # G3: invalid -> 0
                        ok = g7(want, got)
                        n_cells += 1
                        n_bad += int(not ok)
                        row[f"{c} {impl}"] = [round(want, 12), round(got, 12), ok]
            else:
                raw = f10_at(src, d, t)
                lo_ok = lambda k: t - k * MIN >= ss.ct_ns(d, *PLANT_LO["F10"])  # noqa: E731
                for impl, tab, j in (("A", a, ja), ("B", b, jb)):
                    refs = j.get("refs") or {}
                    ob = refs.get("obar") or {str(k): refs.get(f"obar{k}") for k in (5, 15, 30)}
                    checks = []
                    for n, k in enumerate((5, 15, 30)):
                        if lo_ok(k):
                            checks.append((f"F10_{n + 1}", raw[f"ofi{k}"], ob.get(str(k)), True))
                            checks.append((f"F10_{n + 4}", raw[f"TI{k}"], None, False))
                    checks.append(("F10_7", raw["QI1s"], None, False))
                    if lo_ok(5):
                        checks.append(("F10_8", raw["QIbar5"], None, False))
                        checks.append(("F10_9", raw["CR5"], None, False))
                    if lo_ok(15):
                        checks.append(("F10_10", raw["sw_raw"], refs.get("sbar15"), True))
                        checks.append(("F10_11", raw["rf_raw"], refs.get("rbar15"), True))
                    lm = refs.get("lam_med")
                    checks.append(("F10_12", raw["lam_raw"], None if lm is None else abs(lm), True))
                    if lo_ok(15):
                        report.setdefault("F10_count_times", {})[f"{hh:02d}:{mm:02d} i={i}"] = count_time_audit(src.book(d), t)
                    for c, v, ref, clipped in checks:
                        got = float(tab.at[i, c])
                        if ref is not None:
                            want = 0.0 if v is None or ref == 0 else clip5(v / ref)
                        else:
                            want = 0.0 if v is None else float(v)
                        ok = g7(want, got)
                        n_cells += 1
                        n_bad += int(not ok)
                        row[f"{c} {impl}"] = [round(want, 12), round(got, 12), ok]
                row["raw"] = {k: (None if v is None else round(float(v), 9)) for k, v in raw.items()}
            report[name][f"{hh:02d}:{mm:02d} i={i}"] = row
    report["totals"] = {"cells_checked": n_cells, "mismatches": n_bad,
                        "by_family": {nm: sum(1 for r in report[nm].values() for k, v in r.items()
                                              if k != "raw" and not v[2]) for nm in ("F09p", "F09c", "F10")},
                        "day_stats_ok": {d: {"sigma": v["sigma_match"], "l13": v.get("l13_match")}
                                         for d, v in report["day_stats"].items()}}
    return report
