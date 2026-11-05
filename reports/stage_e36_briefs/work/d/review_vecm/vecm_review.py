"""StatsReviewer item 7(a): an independent VECM (r = 1, lag 5) on (ZS cents, ZL ticks, ZM ticks) from the
VecmCoder brief's specification alone (reports/stage_e36_briefs/briefs/brief_VecmCoder_d.md items 1-9), on a
seeded sample of OOF dates, compared with D/vecm/per_date.parquet. Nothing under W/d/vecm is imported or read.

Bars through data36.load_bars_raw and cal36 only. Output: review_vecm.json beside this script.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.nice(10)
import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from scipy import linalg  # noqa: E402

REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e36_briefs/work/pipeline"))
import cal36  # noqa: E402
import data36  # noqa: E402

D = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = Path(__file__).with_name("review_vecm.json")
ROOTS = ("ZS", "ZL", "ZM")
UNIT = {"ZS": 1.0, "ZL": 0.01, "ZM": 0.10}  # cents/bu, cents/lb per tick, USD/ton per tick
LAG = 5
STACK = LAG + 2  # P_t .. P_{t-6}
MIN_NS = 60_000_000_000
N_SAMPLE = 24
SEED = 20261105


def session_series(d: str) -> dict:
    """[quote removed: 16 words]"""
    lo = cal36.ct_ns(d, "08:30:00")
    hi = cal36.ct_ns(d, "13:20:00")
    n = int((hi - lo) // MIN_NS)
    out = {}
    for root in ROOTS:
        arr = data36.load_bars_raw(root, d)
        m = (arr["ts_event"] >= lo) & (arr["ts_event"] < hi)
        a = arr[m]
        px = np.full(n, np.nan)
        iid = np.full(n, -1, dtype=np.int64)
        for rec in a:
            k = int((int(rec["ts_event"]) - lo) // MIN_NS)
            if not np.isnan(px[k]):
                raise RuntimeError(f"two bars on one stamp {root} {d} {k}")
            px[k] = float(rec["close"]) / 1e9 / UNIT[root]
            iid[k] = int(rec["instrument_id"])
        out[root] = (px, iid)
    marked = np.zeros(n, dtype=bool)
    for R in cal36.releases(d):
        for k in range(n):
            m_ns = lo + k * MIN_NS
            if R - 2 * MIN_NS <= m_ns <= R + 30 * MIN_NS:
                marked[k] = True
    return {"n": n, "roots": out, "marked": marked, "lo": lo}


def rows_for_date(d: str) -> tuple[np.ndarray, list, dict]:
    """[quote removed: 22 words]"""
    s = session_series(d)
    n = s["n"]
    seg = cal36.segment_id(d)
    levels, groups = [], []
    drops = {"no_stack": 0, "missing_bar": 0, "marked": 0, "two_ids": 0}
    for k in range(n):
        if k < STACK - 1:
            drops["no_stack"] += 1
            continue
        idx = list(range(k, k - STACK, -1))  # k, k-1, ..., k-6
        ok = True
        ids = []
        for root in ROOTS:
            px, iid = s["roots"][root]
            if np.isnan(px[idx]).any():
                drops["missing_bar"] += 1
                ok = False
                break
            u = np.unique(iid[idx])
            if len(u) != 1:
                drops["two_ids"] += 1
                ok = False
                break
            ids.append(int(u[0]))
        if not ok:
            continue
        if s["marked"][idx].any():
            drops["marked"] += 1
            continue
        levels.append(np.stack([s["roots"][r][0][idx] for r in ROOTS], axis=1))  # 7 x 3
        groups.append((seg, tuple(ids)))
    if not levels:
        return np.zeros((0, STACK, 3)), [], drops
    return np.stack(levels), groups, drops


def partial_out(Y: np.ndarray, X: np.ndarray) -> np.ndarray:
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    return Y - X @ b


def johansen_r1(R0: np.ndarray, R1: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    T = R0.shape[0]
    S00 = R0.T @ R0 / T
    S01 = R0.T @ R1 / T
    S11 = R1.T @ R1 / T
    M = S01.T @ np.linalg.solve(S00, S01)
    lam, V = linalg.eigh(M, S11)
    j = int(np.argmax(lam))
    return float(lam[j]), V[:, j], (S00, S01, S11)


def fit_window(levels: np.ndarray, groups: list) -> dict:
    T = levels.shape[0]
    P_t = levels[:, 0, :]
    P_lag = levels[:, 1, :]
    dP = P_t - P_lag
    lagged = np.concatenate([levels[:, j, :] - levels[:, j + 1, :] for j in range(1, LAG + 1)], axis=1)  # T x 15
    keys = sorted(set(groups))
    G = len(keys)
    dum = np.zeros((T, G))
    for r, g in enumerate(groups):
        dum[r, keys.index(g)] = 1.0
    X = np.concatenate([lagged, dum], axis=1)
    R0 = partial_out(dP, X)
    R1 = partial_out(P_lag, X)
    lam1, v, (S00, S01, S11) = johansen_r1(R0, R1)
    beta = v / v[1]
    alpha = (S01 @ beta) / float(beta @ S11 @ beta)
    # Gamma and constants by OLS given beta
    z = P_lag @ beta
    Xf = np.concatenate([z[:, None], lagged, dum], axis=1)
    B, *_ = np.linalg.lstsq(Xf, dP, rcond=None)  # (1 + 15 + G) x 3
    alpha_ols = B[0]
    Gam = [B[1 + 3 * j: 4 + 3 * j].T for j in range(LAG)]  # each 3 x 3: dP_t = ... + Gamma_j dP_{t-j}
    ba = float(beta @ alpha)
    s_plain = beta * alpha / ba
    at = np.linalg.solve(np.eye(3) - sum(Gam), alpha)
    bat = float(beta @ at)
    st = beta * at / bat
    phi = 1.0 + ba
    hl = -math.log(2) / math.log(phi) if 0 < phi < 1 else None
    phi_c = (T * phi + 1) / (T - 3)
    hl_c = -math.log(2) / math.log(phi_c) if 0 < phi_c < 1 else None
    # LR of alpha_L = 0: residualise the S and M rows of R0, and R1, on the ZL row of R0
    zl = R0[:, [1]]
    R0b = partial_out(R0[:, [0, 2]], zl)
    R1b = partial_out(R1, zl)
    lam_star, _, _ = johansen_r1(R0b, R1b)
    LR = T * (math.log(1 - lam_star) - math.log(1 - lam1))
    p = math.erfc(math.sqrt(max(LR, 0.0) / 2))
    # CR1 t of alpha_L in the ZL equation given beta
    y = dP[:, 1]
    e = y - Xf @ B[:, 1]
    XtX_inv = np.linalg.inv(Xf.T @ Xf)
    dates_of_rows = np.array([g[0] for g in groups])  # placeholder, replaced by session ids below
    return {
        "T": T, "G": G, "lam1": lam1, "lam_star": lam_star, "beta": beta, "alpha": alpha, "alpha_ols": alpha_ols,
        "s_plain": s_plain, "st": st, "phi": phi, "hl": hl, "phi_c": phi_c, "hl_c": hl_c, "LR": LR, "p": p,
        "_cr1": (Xf, e, XtX_inv),
    }


def cr1_t(Xf, e, XtX_inv, sessions: np.ndarray, K: int) -> tuple[float, float]:
    N = Xf.shape[0]
    Gs = np.unique(sessions)
    meat = np.zeros((Xf.shape[1], Xf.shape[1]))
    for g in Gs:
        m = sessions == g
        u = Xf[m].T @ e[m]
        meat += np.outer(u, u)
    V = XtX_inv @ meat @ XtX_inv
    V *= len(Gs) / (len(Gs) - 1) * (N - 1) / (N - K)
    return float(math.sqrt(V[0, 0]))


def fit_date(Dstr: str) -> dict:
    W = cal36.previous_trade_dates(Dstr, 20)
    assert len(W) == 20
    levels, groups, sessions, drops_all = [], [], [], {}
    for w in W:
        lv, gr, drops = rows_for_date(w.isoformat())
        drops_all[w.isoformat()] = drops
        if len(lv):
            levels.append(lv)
            groups.extend(gr)
            sessions.extend([w.isoformat()] * len(lv))
    levels = np.concatenate(levels)
    f = fit_window(levels, groups)
    Xf, e, XtX_inv = f.pop("_cr1")
    K = Xf.shape[1]
    sess = np.array(sessions)
    se = cr1_t(Xf, e, XtX_inv, sess, K)
    f["se_alpha_L"] = se
    f["t_alpha_L"] = float(f["alpha"][1] / se)
    f["dates"] = [w.isoformat() for w in W]
    f["n_sessions"] = len(np.unique(sess))
    return f


def main() -> None:
    oof = [d.isoformat() for d in cal36.oof_dates()]
    rng = np.random.default_rng(SEED)
    pick = sorted(rng.choice(len(oof), size=N_SAMPLE, replace=False).tolist())
    sample = [oof[i] for i in pick]
    theirs = pq.read_table(D / "vecm/per_date.parquet").to_pandas()
    theirs["date"] = theirs["date"].astype(str)
    theirs = theirs.set_index("date")
    cols = {"lam1": "lam1", "lam_star": "lam_star", "beta_S": "beta_S", "beta_M": "beta_M", "alpha_S": "alpha_S",
            "alpha_L": "alpha_L", "alpha_M": "alpha_M", "st_L": "st_L", "st_S": "st_S", "st_M": "st_M", "phi": "phi",
            "hl": "hl", "phi_c": "phi_c", "hl_c": "hl_c", "lr": "lr", "lr_p": "lr_p", "t_alpha_L": "t_alpha_L",
            "se_alpha_L": "se_alpha_L", "T": "T", "n_segments": "n_segments"}
    results, worst = [], {}
    for Dstr in sample:
        f = fit_date(Dstr)
        mine = {"lam1": f["lam1"], "lam_star": f["lam_star"], "beta_S": f["beta"][0], "beta_M": f["beta"][2],
                "alpha_S": f["alpha"][0], "alpha_L": f["alpha"][1], "alpha_M": f["alpha"][2],
                "st_S": f["st"][0], "st_L": f["st"][1], "st_M": f["st"][2], "phi": f["phi"], "hl": f["hl"],
                "phi_c": f["phi_c"], "hl_c": f["hl_c"], "lr": f["LR"], "lr_p": f["p"], "t_alpha_L": f["t_alpha_L"],
                "se_alpha_L": f["se_alpha_L"], "T": f["T"], "n_segments": f["G"]}
        row = {"date": Dstr, "mine": {k: (None if v is None else float(v)) for k, v in mine.items()}, "theirs": {},
               "rel_diff": {}, "alpha_ols_vs_rrr_max_abs": float(np.max(np.abs(f["alpha_ols"] - f["alpha"])))}
        if Dstr not in theirs.index:
            row["theirs"] = "MISSING"
            results.append(row)
            continue
        t = theirs.loc[Dstr]
        for k, c in cols.items():
            tv = t[c] if c in t.index else None
            tv = None if tv is None or (isinstance(tv, float) and np.isnan(tv)) else float(tv)
            row["theirs"][k] = tv
            mv = mine[k]
            if mv is None or tv is None:
                row["rel_diff"][k] = None if (mv is None and tv is None) else "one undefined"
                continue
            den = max(abs(tv), 1e-12)
            rd = abs(float(mv) - tv) / den
            row["rel_diff"][k] = rd
            if rd > worst.get(k, (0, ""))[0]:
                worst[k] = (rd, Dstr)
        results.append(row)
    n_within = sum(all((v is None or (isinstance(v, float) and v <= 1e-6)) for v in r["rel_diff"].values())
                   for r in results if r["theirs"] != "MISSING")
    summary = {"seed": SEED, "n_sample": N_SAMPLE, "sample": sample, "n_dates_all_fields_within_1e-6": n_within,
               "worst_rel_diff_by_field": {k: {"rel_diff": v[0], "date": v[1]} for k, v in worst.items()},
               "per_date_columns_available": list(theirs.columns)}
    OUT.write_text(json.dumps({"summary": summary, "results": results}, indent=1))
    print(json.dumps(summary, indent=1))
    for r in results:
        bad = {k: v for k, v in r["rel_diff"].items() if v is not None and not (isinstance(v, float) and v <= 1e-6)}
        print(r["date"], "T", r["mine"]["T"], "theirs T", r["theirs"].get("T") if isinstance(r["theirs"], dict) else r["theirs"],
              "fields over 1e-6:", bad if bad else "none", "alpha ols-rrr", f"{r['alpha_ols_vs_rrr_max_abs']:.2e}")


if __name__ == "__main__":
    main()
