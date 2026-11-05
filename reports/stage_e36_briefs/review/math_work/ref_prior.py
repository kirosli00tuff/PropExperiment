"""Trailing references for D from the 20 (or 10) trade dates before D, by hand (0.3; P4 C.5,
L1.3, F10.1): sigma_ZL(D), Vbar(08:35), Obar_5, and the L1.3 fit. Usage: ref_prior.py D."""
import json
import sys

import numpy as np

from common import *  # noqa

NMARK = 279  # 08:35 .. 13:13


def marks_of(d) -> np.ndarray:
    return ct_ns(d, 8, 35) + MIN * np.arange(NMARK, dtype=np.int64)


def mids_at(day: Day, u: np.ndarray) -> np.ndarray:
    """M_ZL as of each wall instant u, in ticks (NaN when undefined)."""
    k = np.searchsorted(day.upd_ts, u, side="right") - 1
    ok = k >= 0
    kk = np.where(ok, k, 0)
    bp, ap = day.upd_bp[kk], day.upd_ap[kk]
    good = ok & (~day.upd_bad[kk]) & (bp != UNDEF) & (ap != UNDEF) & (bp < ap)
    return np.where(good, (bp + ap) / 2 / TICK, np.nan)


def ofi_terms(day: Day, ax: Axis):
    """e_n for every update n (0.3, F10.1): its predecessor is update n-1; no term for the first
    update of an open interval (E.33 FD3a d); a pair with a one-sided or bad state is flagged."""
    n = day.n_upd
    bp, ap, qb, qa = day.upd_bp, day.upd_ap, day.upd_bs, day.upd_as
    e = np.zeros(n)
    bad_pair = np.zeros(n, dtype=bool)
    no_term = np.zeros(n, dtype=bool)
    no_term[0] = True
    pos = ax.p(day.upd_ts)
    iv = np.full(n, -1)
    for j, (s, en) in enumerate(ax.ivs):
        iv[(day.upd_ts >= s) & (day.upd_ts < en)] = j
    # first update of each open interval, and any update whose predecessor is not in its interval
    no_term[1:] |= (iv[1:] != iv[:-1]) | (iv[1:] < 0)
    b1, b0 = bp[1:], bp[:-1]
    a1, a0 = ap[1:], ap[:-1]
    e[1:] = ((b1 >= b0) * qb[1:] - (b1 <= b0) * qb[:-1] - (a1 <= a0) * qa[1:] + (a1 >= a0) * qa[:-1])
    two = (bp != UNDEF) & (ap != UNDEF) & (~day.upd_bad)
    bad_pair[1:] = ~(two[1:] & two[:-1])
    return e, bad_pair, no_term, pos


def window_sum(pos: np.ndarray, vals: np.ndarray, flags: np.ndarray, pt: int, k: int):
    """[quote removed: 16 words]"""
    lo = np.searchsorted(pos, pt - k * MIN, side="right")
    hi = np.searchsorted(pos, pt, side="right")
    return float(vals[lo:hi].sum()), int(hi - lo), int(flags[lo:hi].sum())


def main(ds: str) -> None:
    d = D(ds)
    prev20 = cal36.previous_trade_dates(d, 20)
    prev10 = prev20[-10:]
    seg_d = cal36.segment_id(d)
    rel = releases_from_csv()
    out = {"date": ds, "prev20": [str(x) for x in prev20], "per_date": {}}
    dmid_all = []
    vbar_vals = []
    obar_vals = []
    fit = {"O": [], "S": [], "M": [], "n_per_date": {}, "dates_used": [], "release_marks_excluded": {}}
    for pd_ in prev20:
        day, ax = make_axis(pd_)
        mk = marks_of(pd_)
        open_mark = np.array([ax.is_open(int(u)) for u in mk])
        mids = mids_at(day, mk)
        # sigma: 1-minute intervals with valid mids at both ends; both marks open (R-S5-A4's principle)
        dm = mids[1:] - mids[:-1]
        okd = ~np.isnan(dm) & open_mark[1:] & open_mark[:-1]
        dmid_all.append(dm[okd])
        # V_ZL(15) at 08:35: T contracts of all sides, ts_recv in the mapped window
        t0 = ct_ns(pd_, 8, 35)
        wm = ax.window_mask(day.ts, t0, 15) & day.is_T
        v15 = int(day.sz[wm].sum())
        vbar_vals.append(v15)
        # |OFI_5| at the 279 marks
        e, bad_pair, no_term, pos = ofi_terms(day, ax)
        keep = (pos >= 0)
        pos_o, e_o, bad_o, nt_o = pos[keep], e[keep], bad_pair[keep], no_term[keep]
        e_use = np.where(nt_o, 0.0, e_o)
        bad_use = bad_o & ~nt_o
        ofi5 = []
        for u in mk:
            if not ax.is_open(int(u)):
                ofi5.append(np.nan)  # closed minute: no trailing reference (R-S5-A4)
                continue
            s, n, nb = window_sum(pos_o, e_use, bad_use, int(ax.p(int(u))), 5)
            ofi5.append(np.nan if nb > 0 else s)
        ofi5 = np.array(ofi5)
        obar_vals.append(np.abs(ofi5[~np.isnan(ofi5)]))
        rec = {"n_upd": day.n_upd, "drops": day.drop_counts, "fd2": ax.fd2,
               "sigma_intervals_used": int(okd.sum()), "V15_0835": v15,
               "ofi5_valid_marks": int((~np.isnan(ofi5)).sum()), "ofi5_first5": [None if np.isnan(x) else x for x in ofi5[:5]],
               "mean_abs_ofi5": float(np.nanmean(ofi5)), "segment": cal36.segment_id(pd_)}
        # L1.3 fit samples on the 10 dates before D in D's segment
        if pd_ in prev10:
            if cal36.segment_id(pd_) != seg_d:
                rec["l13"] = "outside segment"
            else:
                zs, zm = bars("ZS", pd_), bars("ZM", pd_)
                rmarks = set()
                for R in rel.get(pd_, []):
                    for j in range(-2, 31):
                        rmarks.add(R + j * MIN)
                n_clean = 0
                for u, o in zip(mk, mids):
                    if int(u) in rmarks or np.isnan(o) or not ax.is_open(int(u)):
                        continue
                    rs, st_s = usable_bar(zs, int(u))
                    rm, st_m = usable_bar(zm, int(u))
                    if rs is None or rm is None or st_s or st_m:
                        continue
                    fit["O"].append(o * TICK / 1e9)  # cents/lb
                    fit["S"].append(int(rs["close"]) / 1e9)  # cents/bu
                    fit["M"].append(int(rm["close"]) / 1e9)  # USD/short ton
                    n_clean += 1
                fit["n_per_date"][str(pd_)] = n_clean
                fit["release_marks_excluded"][str(pd_)] = len(rmarks)
                fit["dates_used"].append(str(pd_))
                rec["l13_clean_samples"] = n_clean
        out["per_date"][str(pd_)] = rec
        print(str(pd_), rec["n_upd"], rec["sigma_intervals_used"], v15, rec["ofi5_valid_marks"], flush=True)
    dm = np.concatenate(dmid_all)
    out["sigma_zl"] = float(np.sqrt(np.mean((dm - dm.mean()) ** 2)))
    out["sigma_n_intervals"] = int(len(dm))
    out["vbar_0835"] = float(np.mean(vbar_vals))
    ob = np.concatenate(obar_vals)
    out["obar_5"] = float(ob.mean())
    out["obar_5_n_marks"] = int(len(ob))
    # L1.3 centred lstsq with intercept (0.3 statistics conventions)
    O, S, M = (np.array(fit[k]) for k in ("O", "S", "M"))
    if len(fit["dates_used"]) >= 3:
        X = np.column_stack([S - S.mean(), M - M.mean()])
        coef, *_ = np.linalg.lstsq(X, O - O.mean(), rcond=None)
        b_s, b_m = float(coef[0]), float(coef[1])
        a = float(O.mean() - b_s * S.mean() - b_m * M.mean())
        resid_ticks = (O - a - b_s * S - b_m * M) / 0.01
        sd_e = float(np.sqrt(np.mean(resid_ticks**2)))
        out["l13"] = {"a": a, "b_S": b_s, "b_M": b_m, "sd_e": sd_e, "n_dates": len(fit["dates_used"]),
                      "n_samples": int(len(O)), "dates": fit["dates_used"], "n_per_date": fit["n_per_date"],
                      "mean_O": float(O.mean()), "mean_S": float(S.mean()), "mean_M": float(M.mean())}
    else:
        out["l13"] = None
    (WORK / f"ref_{ds}.json").write_text(json.dumps(out, indent=1))
    print("sigma_zl", out["sigma_zl"], "vbar", out["vbar_0835"], "obar5", out["obar_5"], "l13", out["l13"] and {k: out["l13"][k] for k in ("a", "b_S", "b_M", "sd_e", "n_samples")})


if __name__ == "__main__":
    main(sys.argv[1])
