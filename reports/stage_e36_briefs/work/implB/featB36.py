"""Implementation B (Stage E.36 B2, FeatureCoder2): the 43 P4 features, sigma_ZL, sigma_ZS, sigma_ZM and the
L1.3 fit of a target date D, from D's day raw (dayB36) and the day raws of its 20 previous trade dates.

Protocol v1.1 P0.3, P4 (G1-G4, C, F09c, F09p, F10). Statistics (E.32 P0.3): population SD (ddof 0); OLS by
numpy.linalg.lstsq on centred regressors with an intercept, residual SD sqrt(SSR / n). Invalid values (G3)
are 0 and set the family flag (C.11 F09c, C.12 F09p, C.13 F10) to 0; clipping (G4) to [-5, 5] after each
feature's own normalisation; L1.4, L1.6 and L1.8 from the clipped L1.1, then clipped (G4, verbatim).
Prices stay exact integers (1e-9 units) until the last division: 20 C = 110 mid2_ZL + 44 M - 20 S, with
mid2 = bid_1 + ask_1 and S, M the rule-B bar closes (READING E33:F29, adapted to bars).
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import calB36 as cal  # noqa: E402
import dayB36 as day  # noqa: E402

N_ROWS = day.N_GRID  # 263 rows, i = 0..262
N_HIST = 20  # P0.3 sigma_X and trailing references
N_FIT, MIN_FIT_DATES = 10, 3  # L1.3
CLIP = 5.0  # G4
TOD_SPAN = 278.0  # C.1: 13:13 - 08:35 in minutes
I_1130 = 175  # C.9: 08:35 + 175 min = 11:30
K_LEAD = (5, 15, 30)  # L2.1-L2.9
C7_CAP = 60

NAMES = ([f"C_{k}" for k in range(1, 14)] + ["C_15"] + [f"L1_{k}" for k in range(1, 9)]
         + [f"L2_{k}" for k in range(1, 10)] + [f"F10_{k}" for k in range(1, 13)])
FAMILY = {"L1": "C_11", "L2": "C_12", "F10": "C_13"}
CLIPPED = (["C_5", "L1_1", "L1_2", "L1_3", "L1_4", "L1_6", "L1_8"] + [f"L2_{k}" for k in range(1, 10)]
           + ["F10_1", "F10_2", "F10_3", "F10_10", "F10_11", "F10_12"])


# ------------------------------------------------------------------ day statistics ----
def _pstd(x: np.ndarray) -> float | None:
    return float(np.std(x)) if len(x) else None


def sigma_zl(hist: list[dict]) -> float | None:
    """P0.3 sigma_ZL(D): population SD of the 1-minute mid changes (ZL ticks) over every 1-minute interval
    inside 08:35-13:13 of the 20 trade dates before D with valid mids at both ends (as of the wall minutes,
    READING E33:F31), chained across rolls; None unless all 20 dates exist (READING E33:F15)."""
    if len(hist) != N_HIST:
        return None
    parts = []
    for r in hist:
        m2, ok = r["m_mid2"].astype(np.int64), r["m_ok"]
        use = ok[1:] & ok[:-1]
        parts.append((m2[1:] - m2[:-1])[use] / (2.0 * day.ZL_TICK))
    return _pstd(np.concatenate(parts))


def sigma_bar(hist: list[dict], key: str) -> float | None:
    """P0.3 sigma_ZS / sigma_ZM: 1-minute bar-close changes in ticks of X over the intervals inside
    08:35-13:13 whose two end marks both have a usable bar under rule B (the bar stamped one minute before
    each mark; a missing bar skips the interval, not filled), same instrument_id at both ends (READING
    FeatureCoder2-4), the 20 trade dates before D, chained across rolls; None unless all 20 dates exist."""
    if len(hist) != N_HIST:
        return None
    tick = {"zs": day.ZS_TICK, "zm": day.ZM_TICK}[key]
    parts = []
    for r in hist:
        c, ok, iid = r[f"sg_{key}"].astype(np.int64), r[f"sg_{key}_ok"], r[f"sg_{key}_iid"]
        use = ok[1:] & ok[:-1] & (iid[1:] == iid[:-1])
        parts.append((c[1:] - c[:-1])[use] / float(tick))
    return _pstd(np.concatenate(parts))


def references(hist: list[dict]) -> dict:
    """P0.3 trailing 20-date references over the minute marks 08:35-13:13 (all 279 marks of each date, a
    closed mark read at its mapped window, READING E33:F31), pooled over the marks where the statistic is
    defined (READING E33:F16); empty unless all 20 dates exist."""
    if len(hist) != N_HIST:
        return {}
    out: dict = {}
    v = np.stack([r["v15"].astype(np.float64) for r in hist])  # C.5: the same minute of day
    vok = np.stack([r["v15_ok"] for r in hist])
    nv = vok.sum(axis=0)
    out["vbar"] = np.where(nv > 0, np.where(vok, v, 0.0).sum(axis=0) / np.maximum(nv, 1), np.nan)
    for k in day.K_WIN:  # F10.1-F10.3 Obar_k = mean |OFI_k|
        vals = np.concatenate([np.abs(r[f"ofi{k}"][r[f"ofi_ok{k}"]]).astype(np.float64) for r in hist])
        out[f"obar{k}"] = float(np.mean(vals)) if len(vals) else None
    sw = np.concatenate([(r["swb15"] + r["sws15"])[r["sw_ok"]].astype(np.float64) for r in hist])
    out["sbar15"] = float(np.mean(sw)) if len(sw) else None  # F10.10
    rf = np.concatenate([np.abs(r["rfb15"] - r["rfa15"])[r["rf_ok"]].astype(np.float64) for r in hist])
    out["rbar15"] = float(np.mean(rf)) if len(rf) else None  # F10.11
    lam = np.concatenate([r["lam_slope"][r["lam_ok"]] for r in hist])
    out["lam_med"] = float(np.median(lam)) if len(lam) else None  # F10.12
    return out


def fit_l13(hist_seg: list[dict]) -> dict | None:
    """L1.3: before D's open, OLS O = a + b_S S + b_M M (cents/lb, cents/bu, USD/ton) on the clean
    1-minute samples 08:35-13:13 (release marks [R - 2, R + 30] min excluded, closed: READING E33:F18) of
    the trade dates among the 10 before D that lie in D's segment (READING E33:F17); a date counts when it
    gives at least one sample (O valid, S and M usable and not stale at the wall minute); at least 3 dates,
    rank 3 (READING E33:F19) and a positive residual SD, else None. sd_e in ZL ticks."""
    o, s, m, n_dates = [], [], [], 0
    for r in hist_seg:
        use = r["m_ok"] & r["m_zs_ok"] & r["m_zm_ok"] & r["release_clear"]
        if not use.any():
            continue
        n_dates += 1
        o.append(r["m_mid2"][use].astype(np.float64) / 2e9)
        s.append(r["m_zs"][use].astype(np.float64) / 1e9)
        m.append(r["m_zm"][use].astype(np.float64) / 1e9)
    if n_dates < MIN_FIT_DATES:
        return None
    y, xs, xm = np.concatenate(o), np.concatenate(s), np.concatenate(m)
    my, ms, mm = float(y.mean()), float(xs.mean()), float(xm.mean())
    design = np.column_stack([np.ones(len(y)), xs - ms, xm - mm])
    coef, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank < 3:
        return None
    resid = y - design @ coef
    sd = float(np.sqrt(np.sum(resid ** 2) / len(y)))
    if not sd > 0:
        return None
    b_s, b_m = float(coef[1]), float(coef[2])
    return {"a": my - b_s * ms - b_m * mm, "b_S": b_s, "b_M": b_m, "sd_e": sd / 0.01, "n_dates": n_dates,
            "n_samples": int(len(y)), "mean_O": my, "mean_S": ms, "mean_M": mm, "sd_e_natural": sd}


# ------------------------------------------------------------------ table ----
class Table:
    def __init__(self, n: int) -> None:
        self.val = {k: np.zeros(n) for k in NAMES}
        self.ok = {k: np.zeros(n, bool) for k in NAMES}

    def put(self, name: str, val: np.ndarray, ok: np.ndarray) -> None:
        val = np.asarray(val, np.float64)
        ok = np.asarray(ok, bool) & np.isfinite(val)
        self.val[name] = np.where(ok, val, 0.0)
        self.ok[name] = ok


def _clip(x: np.ndarray) -> np.ndarray:
    return np.clip(x, -CLIP, CLIP)


def _div(num: np.ndarray, den: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    num = np.asarray(num, np.float64)
    den = np.asarray(den, np.float64)
    ok = den != 0
    return num / np.where(ok, den, 1.0), ok


# ------------------------------------------------------------------ C ----
def family_c(t: Table, d: date, raw: dict, ref: dict, sig: float | None) -> None:
    i = np.arange(N_ROWS)
    ones = np.ones(N_ROWS, bool)
    t.put("C_1", i / TOD_SPAN, ones)  # C.1
    t.put("C_2", (i / TOD_SPAN) ** 2, ones)  # C.2
    mok = raw["m_ok"][:N_ROWS]  # C.3, C.4: invalid unless M_ZL(t) is defined (READING E33:F24)
    mok = mok & raw["m_open"][:N_ROWS]  # READING R-S5-A4: invalid at a closed wall minute
    t.put("C_3", np.minimum(raw["m_spread"][:N_ROWS] / float(day.ZL_TICK), 5.0), mok)
    t.put("C_4", np.log1p(raw["m_depth"][:N_ROWS].astype(np.float64)), mok)
    if "vbar" in ref:  # C.5
        vbar = ref["vbar"][:N_ROWS]
        ok = raw["v15_ok"][:N_ROWS] & np.isfinite(vbar)
        val = np.log((raw["v15"][:N_ROWS] + 1.0) / (np.where(ok, vbar, 0.0) + 1.0))
        t.put("C_5", _clip(val), ok)
    if sig is not None and sig > 0:  # C.6
        t.put("C_6", np.full(N_ROWS, math.log(sig)), ones)
    exp = int(raw["expiration"])
    if exp >= 0:  # C.7 (READING E33:D12: x with D < x <= E; invalid without a definition)
        n = cal.calendar_trade_dates_between(d, cal.trade_date_of_ns(exp), cap=C7_CAP)
        t.put("C_7", np.full(N_ROWS, min(n, C7_CAP) / float(C7_CAP)), ones)
    c8 = 1.0 if cal.releases(d) else 0.0
    t.put("C_8", np.full(N_ROWS, c8), ones)  # C.8
    t.put("C_9", c8 * (i >= I_1130), ones)  # C.9
    t.put("C_10", np.full(N_ROWS, 1.0 if cal.monday_or_after_closure(d) else 0.0), ones)  # C.10
    t.put("C_15", np.full(N_ROWS, 1.0 if cal.jja(d) else 0.0), ones)  # C.15


# ------------------------------------------------------------------ F09 ----
def _f09_inputs(raw: dict, seg_d: int, seg_of: dict[int, int]) -> dict:
    """Lattice sample validity: O valid, ZS and ZM usable and not stale (READING FeatureCoder2-3), the
    sample's trade date in D's segment (P4 G2), and the same bar instrument_ids as at t (LT11)."""
    n0 = int(raw["lat_n"][0])
    a = raw["m_idx"][:N_ROWS].astype(np.int64) - n0  # lattice array position of each row's t
    seg_ok = np.array([seg_of.get(int(o), -1) == seg_d for o in raw["lat_day"]], bool)
    zs_iid_t, zm_iid_t = raw["m_zs_iid"][:N_ROWS], raw["m_zm_iid"][:N_ROWS]
    lat = {k: raw[f"lat_{k}"] for k in ("o2", "o_ok", "zs", "zs_ok", "zs_iid", "zm", "zm_ok", "zm_iid")}
    o_t, s_t, m_t = (raw[k][:N_ROWS].astype(np.int64) for k in ("m_mid2", "m_zs", "m_zm"))
    o_ok_t, s_ok_t, m_ok_t = raw["m_ok"][:N_ROWS], raw["m_zs_ok"][:N_ROWS], raw["m_zm_ok"][:N_ROWS]
    c_t = 110 * o_t + 44 * m_t - 20 * s_t
    c_ok_t = o_ok_t & s_ok_t & m_ok_t
    c_lat = 110 * lat["o2"].astype(np.int64) + 44 * lat["zm"].astype(np.int64) - 20 * lat["zs"].astype(np.int64)
    return {"a": a, "seg_ok": seg_ok, "lat": lat, "o_t": o_t, "s_t": s_t, "m_t": m_t, "o_ok_t": o_ok_t,
            "s_ok_t": s_ok_t, "m_ok_t": m_ok_t, "c_t": c_t, "c_ok_t": c_ok_t, "c_lat": c_lat,
            "zs_iid_t": zs_iid_t, "zm_iid_t": zm_iid_t}


def _sample_ok(f: dict, idx: np.ndarray, roots: str) -> np.ndarray:
    """Validity of lattice samples idx (rows x samples) for the roots used ('o', 's', 'm')."""
    lat = f["lat"]
    ok = f["seg_ok"][idx]
    if "o" in roots:
        ok = ok & lat["o_ok"][idx]
    if "s" in roots:
        ok = ok & lat["zs_ok"][idx] & (lat["zs_iid"][idx] == f["zs_iid_t"][:, None])
    if "m" in roots:
        ok = ok & lat["zm_ok"][idx] & (lat["zm_iid"][idx] == f["zm_iid_t"][:, None])
    return ok


def _zc(f: dict, c_ref: np.ndarray, ref_ok: np.ndarray, base: np.ndarray, w: int) -> tuple:
    """(C_ref - mean_w)/sd_w over the lattice samples base - j, j = 1..w (population statistics, every
    sample defined: READING E33:F05); sd 0 is invalid. Computed on the exact integer differences."""
    j = np.arange(1, w + 1, dtype=np.int64)
    idx = base[:, None] - j[None, :]
    ok = ref_ok & _sample_ok(f, idx, "osm").all(axis=1)
    x = (f["c_lat"][idx] - c_ref[:, None]).astype(np.float64)
    mu = x.mean(axis=1)
    sd = np.sqrt(((x - mu[:, None]) ** 2).mean(axis=1))
    z, nz = _div(-mu, sd)
    return z, ok & nz


def family_f09c(t: Table, raw: dict, f: dict, fit: dict | None) -> None:
    a = f["a"]
    z30, ok30 = _zc(f, f["c_t"], f["c_ok_t"], a, 30)
    t.put("L1_1", _clip(z30), ok30)  # L1.1
    z120, ok120 = _zc(f, f["c_t"], f["c_ok_t"], a, 120)
    t.put("L1_2", _clip(z120), ok120)  # L1.2
    if fit is not None:  # L1.3: e_L(t)/sd_e, centred form of O - a - b_S S - b_M M
        e = ((f["o_t"] / 2e9 - fit["mean_O"]) - fit["b_S"] * (f["s_t"] / 1e9 - fit["mean_S"])
             - fit["b_M"] * (f["m_t"] / 1e9 - fit["mean_M"]))
        t.put("L1_3", _clip(e / fit["sd_e_natural"]), f["c_ok_t"])
    # L1.4: zC30(t - 5 min) is the z of the lattice sample a - 5 against its own 30 samples
    b5 = a - 5
    # READING R-S9-8, READING R-S9-11 (c): the lagged term is L1.1 as known at t - 5, R-S3-FC19 at that instant
    ok_b5 = _sample_ok(f, b5[:, None], "osm")[:, 0] & raw["lag5_fc19"][:N_ROWS]
    z30b, ok30b = _zc(f, f["c_lat"][b5], ok_b5, b5, 30)
    t.put("L1_4", _clip(_clip(z30) - _clip(z30b)), ok30 & ok30b)
    # L1.5: oL30 = 11 dO_30 / (|11 dO_30| + |2.2 dM_30| + |dS_30|), exact integers x 20
    s30 = a - 30
    lat = f["lat"]
    ok_s = _sample_ok(f, s30[:, None], "osm")[:, 0] & f["c_ok_t"]
    d_o = 110 * (f["o_t"] - lat["o2"][s30].astype(np.int64))
    d_m = 44 * (f["m_t"] - lat["zm"][s30].astype(np.int64))
    d_s = 20 * (f["s_t"] - lat["zs"][s30].astype(np.int64))
    ol, okd = _div(d_o, np.abs(d_o) + np.abs(d_m) + np.abs(d_s))
    ok_ol = ok_s & okd
    t.put("L1_5", ol, ok_ol)
    t.put("L1_6", _clip(_clip(z30) * (1.0 - np.abs(ol))), ok30 & ok_ol)  # L1.6
    # L1.7: vrelL15 from the bar volumes of the three roots; ZS and ZM not stale at t (G3); one id each
    vl, vs, vm = (raw[f"vb_{k}"][:N_ROWS].astype(np.float64) for k in ("zl", "zs", "zm"))
    uni = raw["vb_zl_uni"][:N_ROWS] & raw["vb_zs_uni"][:N_ROWS] & raw["vb_zm_uni"][:N_ROWS]
    vrel, okv = _div(vl, vl + vs + vm)
    ok_v = okv & uni & f["s_ok_t"] & f["m_ok_t"]
    t.put("L1_7", vrel, ok_v)
    t.put("L1_8", _clip(_clip(z30) * vrel), ok30 & ok_v)  # L1.8


def family_f09p(t: Table, f: dict, fit: dict | None, sig: dict, l13_ok: np.ndarray) -> None:
    a, lat = f["a"], f["lat"]
    for n, k in enumerate(K_LEAD):
        sk = a - k
        ok_s = _sample_ok(f, sk[:, None], "s")[:, 0] & f["s_ok_t"]
        ok_m = _sample_ok(f, sk[:, None], "m")[:, 0] & f["m_ok_t"]
        ds = f["s_t"] - lat["zs"][sk].astype(np.int64)
        dm = f["m_t"] - lat["zm"][sk].astype(np.int64)
        if sig["zs"] is not None and sig["zs"] > 0:  # L2.1-L2.3
            t.put(f"L2_{1 + n}", _clip(ds / float(day.ZS_TICK) / (sig["zs"] * math.sqrt(k))), ok_s)
        if sig["zm"] is not None and sig["zm"] > 0:  # L2.4-L2.6
            t.put(f"L2_{4 + n}", _clip(dm / float(day.ZM_TICK) / (sig["zm"] * math.sqrt(k))), ok_m)
        if fit is not None and sig["zl"] is not None and sig["zl"] > 0:  # L2.7-L2.9
            ok_o = _sample_ok(f, sk[:, None], "osm")[:, 0] & l13_ok
            do = f["o_t"] - lat["o2"][sk].astype(np.int64)
            gap = (fit["b_S"] * ds / 1e9 + fit["b_M"] * dm / 1e9 - do / 2e9) / 0.01
            t.put(f"L2_{7 + n}", _clip(gap / (sig["zl"] * math.sqrt(k))), ok_o)


# ------------------------------------------------------------------ F10 ----
def family_f10(t: Table, raw: dict, ref: dict) -> None:
    r = slice(0, N_ROWS)
    for n, k in enumerate(day.K_WIN):  # F10.1-F10.3
        obar = ref.get(f"obar{k}")
        if obar:
            t.put(f"F10_{1 + n}", _clip(raw[f"ofi{k}"][r] / obar), raw[f"ofi_ok{k}"][r])
        b, s = raw[f"tib{k}"][r], raw[f"tis{k}"][r]  # F10.4-F10.6
        ti, ok = _div(b - s, b + s)
        t.put(f"F10_{4 + n}", ti, ok & raw[f"ti_ok{k}"][r])
    t.put("F10_7", raw["qi1s"][r], raw["qi1s_ok"][r])  # F10.7
    t.put("F10_8", raw["qibar5"][r], raw["qibar_ok"][r])  # F10.8
    cb, ca = raw["cb5"][r], raw["ca5"][r]  # F10.9
    cr, ok = _div(ca - cb, ca + cb)
    t.put("F10_9", cr, ok & raw["cr_ok"][r])
    if ref.get("sbar15"):  # F10.10
        t.put("F10_10", _clip((raw["swb15"][r] - raw["sws15"][r]) / ref["sbar15"]), raw["sw_ok"][r])
    if ref.get("rbar15"):  # F10.11
        t.put("F10_11", _clip((raw["rfb15"][r] - raw["rfa15"][r]) / ref["rbar15"]), raw["rf_ok"][r])
    if ref.get("lam_med"):  # F10.12 keeps the slope's sign (/ abs(median))
        t.put("F10_12", _clip(raw["lam_slope"][r] / abs(ref["lam_med"])), raw["lam_ok"][r])


# ------------------------------------------------------------------ assembly ----
def day_stats(hist20: list[dict], hist_seg: list[dict]) -> dict:
    return {"sigma_zl": sigma_zl(hist20), "sigma_zs": sigma_bar(hist20, "zs"),
            "sigma_zm": sigma_bar(hist20, "zm"), "l13": fit_l13(hist_seg)}


def features(d: date, raw: dict, hist20: list[dict], hist_seg: list[dict], seg_d: int,
             seg_of: dict[int, int]) -> tuple[np.ndarray, dict, dict]:
    """[quote removed: 18 words]"""
    stats = day_stats(hist20, hist_seg)
    ref = references(hist20)
    sig = {"zl": stats["sigma_zl"], "zs": stats["sigma_zs"], "zm": stats["sigma_zm"]}
    t = Table(N_ROWS)
    family_c(t, d, raw, ref, sig["zl"])
    f = _f09_inputs(raw, seg_d, seg_of)
    fit = stats["l13"]
    family_f09c(t, raw, f, fit)
    family_f09p(t, f, fit, sig, t.ok["L1_3"])
    family_f10(t, raw, ref)
    for fam, flag in FAMILY.items():  # G3 family flags
        cols = [k for k in NAMES if k.startswith(fam + "_")]
        allok = np.logical_and.reduce([t.ok[k] for k in cols])
        t.put(flag, allok.astype(np.float64), np.ones(N_ROWS, bool))
    table = np.column_stack([t.val[k] for k in NAMES])
    for k in CLIPPED:  # G4 guard: every clipped column lies in [-5, 5]
        j = NAMES.index(k)
        if np.any(np.abs(table[:, j]) > CLIP):
            raise RuntimeError(f"{d}: {k} outside [-5, 5]")
    stats["refs"] = {k: (None if v is None else (v.tolist() if isinstance(v, np.ndarray) else v))
                     for k, v in ref.items() if k != "vbar"}
    return table, stats, dict(t.ok)
