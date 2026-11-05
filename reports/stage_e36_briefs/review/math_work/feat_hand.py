"""Hand feature values from the protocol text (v1.1 P4, 0.3; rulings cited inline). Every
function returns (value, valid, details) and the driver writes the details to the work log."""
import json
import math
import sys

import numpy as np

from common import *  # noqa
from ref_prior import mids_at, ofi_terms, window_sum

LOG = open(WORK / "feat_hand.log", "a")
STRICT_F2 = True  # see _side_tilde; False reproduces my first reading (feat_hand.log run 1)


def P(*a):
    print(*a, file=LOG, flush=True)


def clip5(x: float) -> float:
    return float(min(5.0, max(-5.0, x)))


# ------------------------------------------------------------------ C and F09 ----
def c3_c4(day: Day, ax: Axis, t: int):
    """C.3 min(s_ZL(t), 5), C.4 log(1 + qb_1 + qa_1) as of the wall instant t; invalid at a closed
    wall minute (R-S3-E17, R-S5-A4, R-S7-4) or when the as-of state is not a two-sided good book."""
    k = day.asof(t)
    s = day.state(k)
    open_ = ax.interval_of(t) == len(ax.ivs) - 1  # D's day interval
    valid = open_ and k >= 0 and (not s["bad"]) and s["bid"] is not None and s["ask"] is not None
    det = {"t": fmt(t), "open": open_, "asof_update": k, "state": {kk: (fmt(v) if kk == "ts" and v else v) for kk, v in s.items()}}
    if not valid:
        return 0.0, 0.0, False, det
    spread = (s["ask"] - s["bid"]) / TICK
    return float(min(spread, 5.0)), float(math.log(1 + s["qb"] + s["qa"])), True, det


def c5(day: Day, ax: Axis, t: int, vbar: float):
    """C.5 = log((V_ZL(15) + 1)/(Vbar + 1)), V = contracts of T records of all sides with ts_recv
    in the 15-minute window ending at t on the open-time axis (G1: each T by its own ts_recv)."""
    wm = ax.window_mask(day.ts, t, 15) & day.is_T
    v = int(day.sz[wm].sum())
    val = math.log((v + 1) / (vbar + 1))
    det = {"t": fmt(t), "V15": v, "n_T": int(wm.sum()), "Vbar": vbar,
           "window_wall": [(fmt(s), fmt(e)) for s, e in _window_wall(ax, t, 15)]}
    return clip5(val), True, det


def _window_wall(ax: Axis, t: int, k: int):
    """The wall segments of the mapped window (p(t) - k min, p(t)] (for the log)."""
    pt = int(ax.p(t))
    lo = pt - k * MIN
    segs = []
    for j, (s, e) in enumerate(ax.ivs):
        a, b = max(lo, ax.cum[j]), min(pt, ax.cum[j + 1])
        if b > a:
            segs.append((s + (a - ax.cum[j]), s + (b - ax.cum[j])))
    return segs


def ti_k(day: Day, ax: Axis, t: int, k: int):
    wm = ax.window_mask(day.ts, t, k) & day.is_T
    B = int(day.sz[wm & (day.side == ord("B"))].sum())
    S = int(day.sz[wm & (day.side == ord("A"))].sum())
    det = {"t": fmt(t), "k": k, "B": B, "S": S, "N_excluded": int(day.sz[wm & (day.side == ord("N"))].sum())}
    if B + S == 0:
        return 0.0, False, det
    return (B - S) / (B + S), True, det


def l17(ax: Axis, t: int, bar: dict):
    """L1.7 = V_ZL/(V_ZL + V_ZS + V_ZM): bar volumes at the 15 marks t-15..t-1 of the axis; a
    missing bar contributes 0; invalid if a used root is stale at t (G3) or the window holds two
    ids of a root (R-S3-E16) or the denominator is 0."""
    pts = ax.sample_points(t, 15, earlier=False)  # bar stamps: the start of each open minute
    vols, ids, stale = {}, {}, {}
    for root in ("ZL", "ZS", "ZM"):
        b = bar[root]
        ev = b["ts_event"].astype(np.int64)
        v = 0
        idset = set()
        found = []
        for u in pts:
            j = np.flatnonzero(ev == u)
            if len(j):
                v += int(b["volume"][j[0]])
                idset.add(int(b["instrument_id"][j[0]]))
                found.append(1)
            else:
                found.append(0)
        vols[root], ids[root] = v, sorted(idset)
        lb = last_bar_with_volume(b, t)
        stale[root] = lb is None or int(lb["ts_event"]) < t - 2 * MIN
        vols[root + "_bars_found"] = found
    det = {"t": fmt(t), "marks": [fmt(u)[11:16] for u in pts], "vols": vols, "ids": ids, "stale_at_t": stale}
    den = vols["ZL"] + vols["ZS"] + vols["ZM"]
    valid = den > 0 and not (stale["ZS"] or stale["ZM"]) and all(len(ids[r]) <= 1 for r in ids)
    if not valid:
        return 0.0, False, det
    return vols["ZL"] / den, True, det


def leaders_at(bar: dict, u: int):
    """S(u), M(u): closes of the usable ZS and ZM bars (rule B) with the staleness test at the
    wall instant u (0.3; R-S3-E02). Returns (S cents/bu, M USD/ton, details) or None values."""
    out = {}
    for root, key in (("ZS", "S"), ("ZM", "M")):
        row, st = usable_bar(bar[root], u)
        if row is None or st:
            out[key] = None
            out[key + "_bar"] = None if row is None else fmt(int(row["ts_event"]))[11:16]
            out[key + "_stale"] = True
        else:
            out[key] = int(row["close"]) / 1e9
            out[key + "_bar"] = fmt(int(row["ts_event"]))[11:16]
            out[key + "_stale"] = False
    return out


def stale_at_t(bar: dict, t: int) -> dict:
    """[quote removed: 19 words]"""
    out = {}
    for root in ("ZS", "ZM"):
        lb = last_bar_with_volume(bar[root], t)
        out[root] = lb is None or int(lb["ts_event"]) < t - 2 * MIN
    return out


def crush_sample(days: dict, bar: dict, u: int):
    """C(u) = 11 O + 2.2 M - S (cents/bu) at wall instant u; O = M_ZL(u) in cents/lb from the
    stream of u's trade date. Returns (C or None, details)."""
    dd = cal36._d(dt.datetime.fromtimestamp(u // NS, tz=CT).date())  # calendar date of u
    day = days.get(dd) or days.get("prev")
    o = day.mid_ticks(u)
    lead = leaders_at(bar, u)
    det = {"u": fmt(u), "O_cents": None if np.isnan(o) else o * TICK / 1e9, **lead}
    if np.isnan(o) or lead["S"] is None or lead["M"] is None:
        return None, det
    O = o * TICK / 1e9
    return 11 * O + 2.2 * lead["M"] - lead["S"], det


def l11(day: Day, ax: Axis, t: int, bar: dict, prev_day: Day | None = None):
    """L1.1 zC30 = (C(t) - mean_30)/sd_30 over C(t - j min), j = 1..30 (open-time axis); population
    SD; clip; invalid if any sample undefined (R-S3-E02 staleness at each sample), sd = 0, a stale
    root at t, or the window crosses a segment boundary (G2)."""
    days = {day.d: day}
    if prev_day is not None:
        days["prev"] = prev_day
        days[prev_day.d] = prev_day
    pts = ax.sample_points(t, 30)
    samples, dets = [], []
    for u in pts:
        if u is None:
            samples.append(None)
            dets.append("no axis")
            continue
        c, det = crush_sample(days, bar, u)
        samples.append(c)
        dets.append(det)
    ct, det_t = crush_sample(days, bar, t)
    st = stale_at_t(bar, t)
    seg_ok = True
    if ax.fd2 and any(u is not None and u < ax.ivs[-1][0] for u in pts):
        seg_ok = cal36.segment_id(ax.prev) == cal36.segment_id(day.d)
    valid = ct is not None and all(s is not None for s in samples) and not st["ZS"] and not st["ZM"] and seg_ok
    det = {"t": fmt(t), "C_t": ct, "C_t_detail": det_t, "samples": [(d if isinstance(d, str) else d["u"], s) for d, s in zip(dets, samples)],
           "sample_details": dets, "stale_at_t": st, "segment_ok": seg_ok}
    if not valid:
        return 0.0, False, det
    arr = np.array(samples, dtype=float)
    mean, sd = arr.mean(), arr.std()
    det.update({"mean_30": float(mean), "sd_30": float(sd)})
    if sd == 0:
        return 0.0, False, det
    return clip5((ct - mean) / sd), True, det


def l13(day: Day, t: int, bar: dict, fit: dict | None):
    o = day.mid_ticks(t)
    lead = leaders_at(bar, t)
    st = stale_at_t(bar, t)
    det = {"t": fmt(t), "O_cents": None if np.isnan(o) else o * TICK / 1e9, **lead, "stale_at_t": st, "fit": fit}
    if fit is None or np.isnan(o) or lead["S"] is None or lead["M"] is None or st["ZS"] or st["ZM"]:
        return 0.0, False, det
    O = o * TICK / 1e9
    e_l = (O - fit["a"] - fit["b_S"] * lead["S"] - fit["b_M"] * lead["M"]) / 0.01
    det["e_L_ticks"] = e_l
    return clip5(e_l / fit["sd_e"]), True, det


def l2(day: Day, ax: Axis, t: int, bar: dict, which: str, k: int, sigma: dict, fit: dict | None):
    """[quote removed: 17 words]"""
    u = ax.sample_points(t, k)[-1]
    st = stale_at_t(bar, t)
    lead_t, lead_u = leaders_at(bar, t), leaders_at(bar, u)
    det = {"t": fmt(t), "u": fmt(u), "lead_t": lead_t, "lead_u": lead_u, "stale_at_t": st, "sigma": sigma}
    if which == "S":
        if lead_t["S"] is None or lead_u["S"] is None or st["ZS"] or not sigma.get("zs"):
            return 0.0, False, det
        v = (lead_t["S"] - lead_u["S"]) / 0.25 / (sigma["zs"] * math.sqrt(k))
        det["dS"] = lead_t["S"] - lead_u["S"]
        return clip5(v), True, det
    if which == "M":
        if lead_t["M"] is None or lead_u["M"] is None or st["ZM"] or not sigma.get("zm"):
            return 0.0, False, det
        v = (lead_t["M"] - lead_u["M"]) / 0.10 / (sigma["zm"] * math.sqrt(k))
        det["dM"] = lead_t["M"] - lead_u["M"]
        return clip5(v), True, det
    # gR_k
    o_t, o_u = day.mid_ticks(t), day.mid_ticks(u)
    det.update({"O_t": None if np.isnan(o_t) else o_t * TICK / 1e9, "O_u": None if np.isnan(o_u) else o_u * TICK / 1e9, "fit": fit})
    if (fit is None or np.isnan(o_t) or np.isnan(o_u) or None in (lead_t["S"], lead_u["S"], lead_t["M"], lead_u["M"])
            or st["ZS"] or st["ZM"] or not sigma.get("zl")):
        return 0.0, False, det
    dS, dM = lead_t["S"] - lead_u["S"], lead_t["M"] - lead_u["M"]
    dO = (o_t - o_u) * TICK / 1e9
    v = (fit["b_S"] * dS + fit["b_M"] * dM - dO) / 0.01 / (sigma["zl"] * math.sqrt(k))
    det.update({"dS": dS, "dM": dM, "dO_cents": dO})
    return clip5(v), True, det


# ------------------------------------------------------------------ F10 ----
def _px(day: Day, k: int, side: str):
    """bid_1 / ask_1 of update k for change detection: None when the side is empty or the update
    is bad (R-S8-1 ii)."""
    if k < 0:
        return None
    if day.upd_bad[k]:
        return None
    p = int(day.upd_bp[k]) if side == "b" else int(day.upd_ap[k])
    return None if p == UNDEF else p


def _side_tilde(day: Day, ax: Axis, t: int, side: str):
    """qb~ (side 'b') or qa~ (side 'a') per F10.7 with R-B3-F1, R-B3-F2, R-S3-E06, R-S5-B1,
    R-S7-2, R-S8-1, R-S9-1. Returns (value or None, k_start, k_end, details)."""
    k_end = day.asof(t)
    det = {"side": side}
    if k_end < 0:
        return None, -1, k_end, {**det, "why": "no update"}
    t1 = t - NS
    k_first = int(np.searchsorted(day.upd_ts, t1, side="left"))  # first update with ts >= t - 1 s
    k_asof = day.asof(t1)
    # R-B3-F2 as both implementations read it (feat36 SideQI.value, bookB36 qi1s `clean`): the mark
    # is invalid when the state as of t - 1 s lies before the open of t's interval, whether or not a
    # change occurred inside the last second (deciding whether the interval's first update is a
    # change would read the pre-open state). My first reading skipped this test in the change case.
    iv_s = ax.ivs[ax.interval_of(t)][0]
    k_iv0 = int(np.searchsorted(day.upd_ts, iv_s, side="left"))  # first update of t's interval
    if STRICT_F2 and (k_iv0 > k_end or int(day.upd_ts[k_iv0]) > t1):
        return None, k_iv0, k_end, {**det, "why": "state as of t - 1 s lies before the open of t's interval (R-B3-F2)"}
    # last change at or after t - 1 s (prices undefined on bad/empty states, R-S8-1 ii)
    k_c, kind = None, None
    for k in range(max(k_first, 1, k_iv0 + 1 if STRICT_F2 else 1), k_end + 1):
        p1, p0 = _px(day, k, side), _px(day, k - 1, side)
        if p1 != p0:
            k_c = k
            if p1 is None:
                kind = "to_undefined"
            elif p0 is None:
                kind = "increase" if side == "b" else "decrease"  # change from undefined
            else:
                kind = ("increase" if p1 > p0 else "decrease") if side == "b" else ("decrease" if p1 < p0 else "increase")
    sz = day.upd_bs if side == "b" else day.upd_as
    if k_c is not None:
        k_start = k_c
        det.update({"k_c": k_c, "ts_c": fmt(int(day.upd_ts[k_c])), "change": kind, "p_before": _px(day, k_c - 1, side), "p_after": _px(day, k_c, side)})
        zero_rule = (side == "b" and kind == "increase") or (side == "a" and kind == "decrease")
        strictly_inside = int(day.upd_ts[k_c]) > t1
        if zero_rule and strictly_inside:
            det["q_tilde"] = 0
            return 0, k_start, k_end, det
        if kind == "to_undefined":
            return None, k_start, k_end, {**det, "why": "side undefined after the last change"}
        det["q_tilde"] = int(sz[k_start:k_end + 1].min())
        det["set_sizes"] = [int(x) for x in sz[k_start:k_end + 1]][:40]
        det["zero_rule_at_exact_t_minus_1s"] = zero_rule and not strictly_inside
        return det["q_tilde"], k_start, k_end, det
    # no change: states with ts in [t - 1 s, t] and the state as of t - 1 s (R-S9-1 ties both in)
    if k_first <= k_end and int(day.upd_ts[k_first]) == t1:
        k_start = k_first
    else:
        k_start = k_asof
    det.update({"k_c": None, "k_start": k_start})
    if k_start < 0:
        return None, k_start, k_end, {**det, "why": "no state as of t - 1 s"}
    if ax.interval_of(int(day.upd_ts[k_start])) != ax.interval_of(t):
        return None, k_start, k_end, {**det, "why": "state as of t_c lies before the open of t's interval (R-B3-F2)", "ts_start": fmt(int(day.upd_ts[k_start]))}
    if _px(day, k_end, side) is None:
        return None, k_start, k_end, {**det, "why": "side undefined"}
    det["q_tilde"] = int(sz[k_start:k_end + 1].min())
    det["set_sizes"] = [int(x) for x in sz[k_start:k_end + 1]][:40]
    return det["q_tilde"], k_start, k_end, det


def qi1s(day: Day, ax: Axis, t: int):
    """F10.7 QI1s at wall instant t; invalid at a closed wall minute (R-S5-A4), when M_ZL is
    undefined at t or at any state of either side's set (R-S5-B2, R-S7-2), or qb~ + qa~ = 0."""
    if ax.interval_of(t) < 0 or (ax.fd2 and ax.interval_of(t) == 0):
        return 0.0, False, {"t": fmt(t), "why": "closed wall minute"}
    qb, kb, ke, db = _side_tilde(day, ax, t, "b")
    qa, ka, _, da = _side_tilde(day, ax, t, "a")
    det = {"t": fmt(t), "k_end": ke, "bid": db, "ask": da}
    if qb is None or qa is None:
        return 0.0, False, {**det, "why": "a side's value undefined"}
    k0 = min(kb, ka)
    for k in range(k0, ke + 1):
        if not day.mid_defined_k(k):
            return 0.0, False, {**det, "why": f"M_ZL undefined at state {k} of a set (R-S5-B2/R-S7-2)"}
    if qb + qa == 0:
        return 0.0, False, {**det, "why": "qb~ + qa~ = 0"}
    det.update({"qb_tilde": qb, "qa_tilde": qa})
    return (qb - qa) / (qb + qa), True, det


def qibar5(day: Day, ax: Axis, t: int):
    """F10.8 = mean of QI1s at the 300 one-second marks t - 299 s .. t (open-time axis); invalid
    marks skipped; invalid if fewer than 150 valid marks."""
    pt = int(ax.p(t))
    vals, n_valid, first_invalid = [], 0, []
    for j in range(299, -1, -1):
        u = ax.wall(pt - j * NS)
        v, ok, det = qi1s(day, ax, u)
        if ok:
            vals.append(v)
            n_valid += 1
        elif len(first_invalid) < 10:
            first_invalid.append((fmt(u), det.get("why")))
    det = {"t": fmt(t), "n_valid": n_valid, "first_invalid_marks": first_invalid, "sum": float(np.sum(vals))}
    if n_valid < 150:
        return 0.0, False, det
    return float(np.mean(vals)), True, det


def ofi_k(day: Day, ax: Axis, t: int, k: int, obar: float):
    e, bad_pair, no_term, pos = ofi_terms(day, ax)
    keep = pos >= 0
    pos_o, e_o = pos[keep], np.where(no_term[keep], 0.0, e[keep])
    bad_o = bad_pair[keep] & ~no_term[keep]
    nt_o = no_term[keep]
    pt = int(ax.p(t))
    s, n, nb = window_sum(pos_o, e_o, bad_o, pt, k)
    _, _, n_noterm = window_sum(pos_o, e_o, nt_o, pt, k)
    det = {"t": fmt(t), "k": k, "OFI_sum": s, "n_updates_in_window": n, "n_bad_pairs": nb, "n_no_term": n_noterm, "obar": obar,
           "window_wall": [(fmt(a), fmt(b)) for a, b in _window_wall(ax, t, k)]}
    if nb > 0 or not obar or obar == 0:
        return 0.0, False, det
    return clip5(s / obar), True, det


def cr5(day: Day, ax: Axis, t: int):
    """F10.9 CR5 per batch (text at v1.1:435); pairs of consecutive front records from the state
    before b to b's F_LAST record; the first pair is skipped when the state before b lies in
    another open interval or skipped time (R-S3-E89); a one-sided pair or a bad batch makes the
    window invalid (R-B3-F3)."""
    pt = int(ax.p(t))
    pos_upd = ax.p(day.upd_ts)
    ks = np.flatnonzero((pos_upd >= 0) & (pos_upd > pt - 5 * MIN) & (pos_upd <= pt))
    Cb = Ca = 0.0
    invalid = 0
    n_pairs = n_skip = 0
    examples = []  # batches where a T at the touch has no in-batch decrease (DC2 third case) or a removal
    iv_t = ax.interval_of(t)
    for k in ks:
        s, e = int(day.batch_start[k]), int(day.last_idx[k])
        if day.upd_bad[k]:
            invalid += 1
            continue
        Db: dict = {}
        Da: dict = {}
        first = s - 1
        for r in range(s, e + 1):
            r0 = r - 1
            if r0 < 0 or (r0 == first and ax.interval_of(int(day.ts[r0])) != iv_t):
                n_skip += 1
                continue
            n_pairs += 1
            bp0, bp1, ap0, ap1 = int(day.bp[r0]), int(day.bp[r]), int(day.ap[r0]), int(day.ap[r])
            if UNDEF in (bp0, bp1, ap0, ap1):
                invalid += 1
                continue
            bs0, bs1, as0, as1 = int(day.bs[r0]), int(day.bs[r]), int(day.as_[r0]), int(day.as_[r])
            if bp1 == bp0 and bs1 < bs0:
                Db[bp0] = Db.get(bp0, 0) + (bs0 - bs1)
            elif bp1 < bp0:
                Db[bp0] = Db.get(bp0, 0) + bs0
            if ap1 == ap0 and as1 < as0:
                Da[ap0] = Da.get(ap0, 0) + (as0 - as1)
            elif ap1 > ap0:
                Da[ap0] = Da.get(ap0, 0) + as0
        Tb: dict = {}
        Ta: dict = {}
        for r in range(s, e + 1):
            if day.is_T[r]:
                sd, p, z = chr(day.side[r]), int(day.px[r]), int(day.sz[r])
                if sd in ("A", "N"):
                    Tb[p] = Tb.get(p, 0) + z
                if sd in ("B", "N"):
                    Ta[p] = Ta.get(p, 0) + z
        cb = sum(max(0, Db[p] - Tb.get(p, 0)) for p in Db)
        ca = sum(max(0, Da[p] - Ta.get(p, 0)) for p in Da)
        Cb += cb
        Ca += ca
        if (Tb or Ta) and len(examples) < 12:
            examples.append({"batch": int(k), "ts": fmt(int(day.upd_ts[k])), "Db": Db, "Tb": Tb, "Da": Da, "Ta": Ta, "cb": cb, "ca": ca})
    det = {"t": fmt(t), "n_batches": int(len(ks)), "n_pairs": n_pairs, "n_skipped_pairs": n_skip, "n_invalid": invalid,
           "Cb": Cb, "Ca": Ca, "examples_with_T": examples}
    if invalid > 0 or Ca + Cb == 0:
        return 0.0, False, det
    return (Ca - Cb) / (Ca + Cb), True, det


# ------------------------------------------------------------------ sweeps (F10.10) ----
def trade_sets(day: Day, ax: Axis):
    """Trade sets (T records sharing one ts_event, after the drops) with their test point, closing
    record and count time c_S (R-S3-E11, R-S5-A3 i-v, R-B3-F4, R-S5-A1). Returns a list of dicts."""
    tidx = np.flatnonzero(day.is_T)
    sets = []
    if len(tidx) == 0:
        return sets
    evs = day.ev[tidx]
    # group consecutive T indices by ts_event (sets are runs of T records with one ts_event)
    order = np.argsort(evs, kind="stable")
    uniq, start = np.unique(evs[order], return_index=True)
    groups = np.split(tidx[order], start[1:])
    n = len(day.rec)
    for g in groups:
        g = np.sort(g)
        first, last = int(g[0]), int(g[-1])
        before = first - 1
        if before < 0:
            continue
        iv = ax.interval_of(int(day.ts[last]))
        if iv < 0 or ax.interval_of(int(day.ts[before])) != iv:
            continue  # not evaluated: the record before the first T lies in skipped time / another interval
        # test point: first F_LAST record at or after the last T
        kt = int(np.searchsorted(day.last_idx, last, side="left"))
        if kt >= day.n_upd:
            continue
        test = int(day.last_idx[kt])
        # closing record: first record after the last T whose ts_event differs, in the same interval
        ev_s = int(day.ev[first])
        close_rec = None
        r = last + 1
        while r < n:
            if int(day.ev[r]) != ev_s:
                close_rec = r
                break
            r += 1
        if close_rec is None or ax.interval_of(int(day.ts[close_rec])) != iv:
            sets.append({"first": first, "last": last, "test": test, "closing": None, "c_S": None, "ev": ev_s})
            continue
        c_s = max(int(day.ts[test]), int(day.ts[close_rec]))
        # bad batch anywhere from the state before the first T to the test point -> not computable
        kb0 = int(day.batch_of[before]) if day.batch_of[before] >= 0 else None
        nc = False
        if kb0 is None:
            nc = True
        else:
            for kk in range(kb0, kt + 1):
                if day.upd_bad[kk]:
                    nc = True
        ask0, bid0 = int(day.ap[before]), int(day.bp[before])
        ask1, bid1 = int(day.ap[test]), int(day.bp[test])
        buy = sell = False
        if not nc:
            if ask0 == UNDEF:
                nc = True
            else:
                buy = (ask1 == UNDEF) or (ask1 > ask0)
            if bid0 == UNDEF:
                nc = True
            else:
                sell = (bid1 == UNDEF) or (bid1 < bid0)
        sets.append({"first": first, "last": last, "test": test, "closing": close_rec, "c_S": c_s, "ev": ev_s,
                     "buy": buy, "sell": sell, "nc": nc, "ask0": ask0, "ask1": ask1, "bid0": bid0, "bid1": bid1})
    return sets


def sweep_counts_at(sets: list, ax: Axis, t: int, k: int = 15):
    pt = int(ax.p(t))
    nb = ns = nnc = 0
    for s in sets:
        if s["c_S"] is None:
            continue
        p = int(ax.p(s["c_S"]))
        if p < 0 or not (pt - k * MIN < p <= pt):
            continue
        if s["nc"]:
            nnc += 1
        nb += int(s["buy"])
        ns += int(s["sell"])
    return nb, ns, nnc


def sw15(day: Day, ax: Axis, t: int, sbar: float, sets=None):
    sets = trade_sets(day, ax) if sets is None else sets
    nb, ns, nnc = sweep_counts_at(sets, ax, t, 15)
    pt = int(ax.p(t))
    inwin = [s for s in sets if s["c_S"] is not None and pt - 15 * MIN < int(ax.p(s["c_S"])) <= pt]
    unclosed = [s for s in sets if s["c_S"] is None]
    det = {"t": fmt(t), "sw_buy": nb, "sw_sell": ns, "n_not_computable": nnc, "n_sets_in_window": len(inwin), "sbar": sbar,
           "sets_no_closing_record_on_date": [(fmt(int(day.ts[s["last"]])), fmt(s["ev"])) for s in unclosed],
           "sweeps_in_window": [(fmt(int(day.ts[s["first"]])), fmt(s["c_S"]), "buy" if s["buy"] else "sell", s["ask0"], s["ask1"], s["bid0"], s["bid1"]) for s in inwin if s["buy"] or s["sell"]][:30],
           "window_wall": [(fmt(a), fmt(b)) for a, b in _window_wall(ax, t, 15)]}
    if nnc > 0 or not sbar:
        return 0.0, False, det
    return clip5((nb - ns) / sbar), True, det
