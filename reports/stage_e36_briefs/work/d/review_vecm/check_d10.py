"""StatsReviewer item 10: recompute the reported-only P6.2 statistics of the 10 best from fold<k>.npz and the label
store; spot-check D_stats.json's null block, real_distribution, families (with S_crush's reference bootstrap), LT11
shares and the e80 tables; check selection_table_200.md against P8_select36.json; and test rule 5's band on the 81
no-trade dates from the ZL bars. Writes check_d10.json beside this script. Reads no E.33 file."""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.nice(10)
import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e36_briefs/work/pipeline"))
import cal36  # noqa: E402
import data36  # noqa: E402
from screening.stage_e_verdict import moments, null_power, resampled_means, summarize_means  # noqa: E402

D = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
W = REPO / "reports/stage_e36_briefs/work"
LAB = D / "labels/04a866e75225"
OUT = Path(__file__).with_name("check_d10.json")
J = json.load(open(W / "d/D_stats.json"))
P8 = json.load(open(W / "select/P8_select36.json"))
P7 = json.load(open(W / "c1/p7_2_at_N.json"))
oof = [d.isoformat() for d in cal36.oof_dates()]
res: dict = {}


def pearson(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def label_of(cid: str) -> str:
    return cid[5:8]  # E36-CT15G2200 -> T15


# ---------------------------------------------------------------- A. reported-only of the 10 best
top10 = list(J["ranking_top10"]) if isinstance(J["ranking_top10"], list) else list(J["top10"].keys())
lab_cache: dict = {}


def load_label(lab: str) -> dict:
    if lab in lab_cache:
        return lab_cache[lab]
    parts = []
    for k, d in enumerate(oof):
        t = pq.read_table(LAB / lab / f"{d}.parquet", columns=["i", "row_ok", "n_long", "n_short", "mid_move"]).to_pandas()
        t["date"] = d
        t["date_idx"] = k
        parts.append(t)
    import pandas as pd
    full = pd.concat(parts, ignore_index=True)
    lab_cache[lab] = full
    return full


rep = {}
for cid in top10:
    lab = load_label(label_of(cid))
    key = {(d, int(i)): r for r, (d, i) in enumerate(zip(lab["date"], lab["i"]))}
    n = len(lab)
    ev_l = np.full(n, np.nan)
    ev_s = np.full(n, np.nan)
    for k in range(1, 7):
        z = np.load(D / "search" / cid / f"fold{k}.npz", allow_pickle=True)
        p, mul, mus = z["p"], z["mu_long"], z["mu_short"]
        el, es = p @ mul, p @ mus
        for d, i, a, b in zip(z["date"], z["i"], el, es):
            r = key[(str(d), int(i))]
            ev_l[r], ev_s[r] = a, b
    assert np.isfinite(ev_l).all() and np.isfinite(ev_s).all(), cid
    row_ok = lab["row_ok"].to_numpy()
    rows = row_ok & (ev_l != ev_s)
    side = np.where(ev_l > ev_s, 1, -1)[rows]
    ev = np.maximum(ev_l, ev_s)[rows]
    net = np.where(side == 1, lab["n_long"].to_numpy()[rows], lab["n_short"].to_numpy()[rows])
    kk = math.ceil(len(ev) / 10)
    order = np.lexsort((lab["i"].to_numpy()[rows], lab["date_idx"].to_numpy()[rows], -ev))[:kk]
    tr = pq.read_table(D / "search" / cid / "trades.parquet").to_pandas()
    trade_ev = np.maximum(tr["ev_long"].to_numpy(), tr["ev_short"].to_numpy())
    nets = tr["net"].to_numpy()
    mv = np.array([lab["mid_move"].iloc[key[(str(d), int(i))]] for d, i in zip(tr["date"].astype(str), tr["i"])])
    sd = tr["side"].to_numpy().astype(int)
    used = np.isfinite(mv) & (mv != 0)
    mine = {"n_rows": int(rows.sum()), "rho_rows": pearson(ev, net), "top_decile_n": int(kk),
            "top_decile_mean_net": float(net[order].mean()), "rho_trades": pearson(trade_ev, nets),
            "mid_sign_hit_rate": float(np.mean(np.sign(mv[used]) == sd[used])) if used.any() else None,
            "mid_used": int(used.sum()), "n_trades": int(len(tr))}
    th = J["top10"][cid]["reported_only"]
    theirs = {"n_rows": th["n_rows"], "rho_rows": th["rho_chosen_ev_net_rows"], "top_decile_n": th["top_decile_n"],
              "top_decile_mean_net": th["top_decile_mean_net"], "rho_trades": th["rho_chosen_ev_net_trades"],
              "mid_sign_hit_rate": th["mid_sign_hit_rate"], "mid_used": th["mid_sign"]["n_used"]}
    diffs = {}
    for k_, v in theirs.items():
        m = mine[k_]
        if v is None or m is None:
            diffs[k_] = "both None" if v is None and m is None else f"mine {m} theirs {v}"
        else:
            diffs[k_] = abs(float(m) - float(v))
    rep[cid] = {"mine": mine, "theirs": theirs, "abs_diff": diffs}
res["A_reported_only_top10"] = rep
res["A_max_abs_diff"] = max(v for r in rep.values() for v in r["abs_diff"].values() if isinstance(v, float))
res["A_non_numeric_diffs"] = {c: {k: v for k, v in r["abs_diff"].items() if not isinstance(v, float)} for c, r in rep.items()}
print("A reported-only max abs diff", res["A_max_abs_diff"], "non-numeric", {c: v for c, v in res["A_non_numeric_diffs"].items() if v})

# ---------------------------------------------------------------- B. null block
ids = J["null"]["ids"]
seed_max_tr, seed_max_all, all_sr, all_sr_tr = [], [], [], []
for s in range(1, 21):
    srs, traded = [], []
    for cid in ids:
        x = pq.read_table(D / "proofs" / f"seed{s}" / "search" / cid / "daily.parquet", columns=["X_D"]).column("X_D").to_numpy().astype(float)
        assert len(x) == 796
        sr = float(moments(x)["sharpe"]) if x.std() > 0 else 0.0
        srs.append(sr)
        traded.append(x.std() > 0)
    srs, traded = np.array(srs), np.array(traded)
    seed_max_tr.append(float(srs[traded].max()))
    seed_max_all.append(float(srs.max()))
    all_sr.extend(srs.tolist())
    all_sr_tr.extend(srs[traded].tolist())


def summ(v):
    v = np.asarray(v, float)
    return {"n": int(len(v)), "mean": float(v.mean()), "sd": float(v.std()), "q05": float(np.quantile(v, 0.05)),
            "median": float(np.median(v)), "q95": float(np.quantile(v, 0.95)), "max": float(v.max())}


res["B_null"] = {
    "seed_maxima_with_trades_max_abs_diff": float(np.max(np.abs(np.array(seed_max_tr) - np.array(J["null"]["seed_maxima_with_trades"])))),
    "seed_maxima_all_max_abs_diff": float(np.max(np.abs(np.array(seed_max_all) - np.array(J["null"]["seed_maxima_all_constants_at_0"])))),
    "summary_all_400": summ(all_sr), "summary_with_trades": summ(all_sr_tr),
    "n_with_trades": len(all_sr_tr),
    "seed_maxima_tr_at_or_above_real_max": int(sum(v >= J["real_distribution"]["real_max"] for v in seed_max_tr)),
    "mean_seed_max_tr": float(np.mean(seed_max_tr)),
}
print("B null:", json.dumps(res["B_null"]))

# ---------------------------------------------------------------- C. real distribution, G1, families, correlation
cids = sorted(p.name for p in (D / "search").iterdir() if p.name.startswith("E36-"))
real = {}
for cid in cids:
    t = pq.read_table(D / "search" / cid / "daily.parquet", columns=["X_D", "n_trades"]).to_pandas()
    x = t["X_D"].to_numpy().astype(float)
    ntr = int(t["n_trades"].sum())
    sr = float(moments(x)["sharpe"]) if x.std() > 0 else 0.0
    real[cid] = {"x": x, "sr": sr, "trades": ntr, "share_dates": float((t["n_trades"] > 0).mean()),
                 "g1": ntr >= 796 and float((t["n_trades"] > 0).mean()) >= 0.5, "set": cid[4], "label": label_of(cid)}
srs = np.array([real[c]["sr"] for c in cids])
tr = np.array([real[c]["trades"] > 0 for c in cids])
res["C_real"] = {"summary_all": summ(srs), "summary_with_trades": summ(srs[tr]), "n_above_zero": int((srs > 0).sum()),
                 "theirs_summary_all": J["real_distribution"]["summary_all"]}
fam = {}
for S in "CPBL":
    members = [c for c in cids if c[4] == S]
    traded = [c for c in members if real[c]["trades"] > 0]
    best = max(traded, key=lambda c: real[c]["sr"])
    fam[S] = {"n_configs": len(members), "n_with_trades": len(traded), "n_G1": sum(real[c]["g1"] for c in members),
              "n_sharpe_gt_0": sum(real[c]["sr"] > 0 for c in members), "best": best, "best_sr": real[best]["sr"],
              "n_never_trade": len(members) - len(traded)}
setname = {"C": "S_crush", "P": "S_prop", "B": "S_book", "L": "S_pool"}
fam_cmp = {}
for S, v in fam.items():
    th = J["families"]["families"][setname[S]]
    fam_cmp[setname[S]] = {k: (v[k], th.get(k if k != "best" else "best_with_trades"), v[k] == th.get(k if k != "best" else "best_with_trades"))
                           for k in ("n_configs", "n_with_trades", "n_G1", "n_sharpe_gt_0", "best", "n_never_trade")}
    fam_cmp[setname[S]]["best_sr_diff"] = abs(v["best_sr"] - th["best_sharpe"])
res["C_families"] = fam_cmp
print("C families all equal:", all(x[2] for f in fam_cmp.values() for k, x in f.items() if k != "best_sr_diff"))

# S_crush reference bootstrap with the program's functions, seed 20260923 + run-order position
order_sets = "LCBP"
order_labels = ["F15", "F30", "F60", "T15", "T30"]
order_grid = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
run_order = [f"E36-{S}{L}{G}" for S in order_sets for L in order_labels for G in order_grid]
assert sorted(run_order) == cids
eps = J["families"]["eps_ticks"] if not isinstance(J["families"]["eps_ticks"], list) else J["families"]["eps_ticks"][0]
ucb, pw = [], []
for pos, cid in enumerate(run_order, 1):
    if cid[4] != "C" or real[cid]["trades"] == 0:
        continue
    b = summarize_means(real[cid]["x"], resampled_means(real[cid]["x"], 10000, 20260923 + pos))
    ucb.append(b.ucb95)
    pw.append(null_power(b.se_boot, eps))
th = J["families"]["families"]["S_crush"]["reference_boot"]
res["C_boot_S_crush"] = {"eps": eps, "n": len(ucb), "max_ucb95": max(ucb), "min_power": min(pw),
                        "n_ucb_below_eps": sum(u < eps for u in ucb), "n_power_ge_080": sum(p >= 0.8 for p in pw),
                        "theirs": th}
print("C boot S_crush:", json.dumps(res["C_boot_S_crush"]))

# ---------------------------------------------------------------- D. LT11 shares
A = json.load(open(W / "b4_runs/LT11_A_r5.json"))
B = json.load(open(W / "b4_runs/LT11_B_r5.json"))
lt = {}
for f_ in ("F09c", "F09p"):
    lt[f_] = {"A_shares": A["shares"][f_], "B_shares": B["shares"][f_], "A_flag0_dates": A["flag0_dates"][f_],
              "A_flag0_rows": A["flag0_rows"][f_], "theirs": J["lt11"]["families"][f_]}
res["D_lt11"] = {"rows_A": A["rows"], "oof_A": A["oof_dates"], "viol_A": A["violations"], "viol_B": B["violations"], "families": lt}
print("D lt11 F09c A shares", A["shares"]["F09c"], "flag0_rows", A["flag0_rows"]["F09c"])

# ---------------------------------------------------------------- E. e80
sig = {15: 20.37, 30: 28.10, 60: 38.21}
rows_e80 = [(15, 17), (30, 8), (60, 4), (30, 1), (30, 2), (30, 4)]
res["E_e80_formula"] = [{"h": h, "k": k, "test": round(P7["sr80_test"] * sig[h] / math.sqrt(k), 2),
                         "disc": round(P7["sr80_disc"] * sig[h] / math.sqrt(k), 2)} for h, k in rows_e80]
meas = {}
for L_ in order_labels:
    members = [c for c in cids if real[c]["label"] == L_ and real[c]["trades"] > 0]
    out = {}
    for name, sr80 in (("test", P7["sr80_test"]), ("discovery", P7["sr80_disc"])):
        e = {c: sr80 * real[c]["x"].std() / (real[c]["trades"] / 796) for c in members}
        v = np.array(list(e.values()))
        g1 = [c for c in members if real[c]["g1"]]
        mn = {c: real[c]["x"].sum() / real[c]["trades"] for c in members}
        out[name] = {"n": len(v), "min": float(v.min()), "q25": float(np.quantile(v, 0.25)), "median": float(np.median(v)),
                     "g1_n": len(g1), "g1_min": float(min(e[c] for c in g1)) if g1 else None,
                     "g1_median": float(np.median([e[c] for c in g1])) if g1 else None,
                     "n_mean_net_ge_e80": int(sum(mn[c] >= e[c] for c in members))}
    meas[L_] = out
res["E_e80_measured"] = meas
print("E e80 formula", res["E_e80_formula"])
print("E e80 measured T30 test", meas["T30"]["test"], "theirs", J["mde"]["measured"]["T30"]["test"])

# ---------------------------------------------------------------- F. selection_table_200.md against P8_select36.json
lines = (W / "d/selection_table_200.md").read_text().splitlines()
tab = [x for x in lines if x.startswith("| ") and "E36-" in x]
hdr = next(x for x in lines if x.startswith("| rank") or x.startswith("| #") or ("| id" in x and x.startswith("|")))
cols = [c.strip() for c in hdr.strip("|").split("|")]
ids_tab = []
sr_tab = []
for x in tab:
    cells = [c.strip() for c in x.strip("|").split("|")]
    rec = dict(zip(cols, cells))
    ids_tab.append(next(c for c in cells if c.startswith("E36-")))
    sr_tab.append(rec.get("SR_d"))
rank_all = P8["ranking_all"] if isinstance(P8["ranking_all"], list) else list(P8["ranking_all"])
rank_ids = [r if isinstance(r, str) else r.get("id", r.get("config")) for r in rank_all]
res["F_selection_table"] = {"n_rows": len(ids_tab), "header": cols, "order_equal_P8_ranking_all": ids_tab == rank_ids,
                            "first_difference": next((k for k, (a, b) in enumerate(zip(ids_tab, rank_ids)) if a != b), None)}
sr_diffs = []
for cid, s in zip(ids_tab, sr_tab):
    try:
        sr_diffs.append(abs(float(s) - P8["configs"][cid]["sharpe"]))
    except Exception:
        pass
res["F_selection_table"]["sr_d_max_abs_diff_vs_P8"] = max(sr_diffs) if sr_diffs else "SR_d column not parsed"
print("F selection table:", res["F_selection_table"])

# ---------------------------------------------------------------- G. rule 5's band on the 81 dates
scan = json.load(open(Path(__file__).with_name("scan_dates.json")))
no_trade = scan["not_traded_not_excl_dates"]
band_share, beyond = {}, 0
for d in no_trade:
    hl, ll = cal36.limits(d)
    c = (hl + ll) / 2
    b = data36.load_bars_raw("ZL", d)
    lo, hi = cal36.ct_ns(d, "08:35:00"), cal36.ct_ns(d, "13:13:00")
    b = b[(b["ts_event"] >= lo) & (b["ts_event"] < hi)]
    cl = b["close"].astype(float)
    near = (cl >= hl - 0.02 * c) | (cl <= ll + 0.02 * c)
    band_share[d] = float(near.mean()) if len(cl) else None
    beyond += bool(((cl > hl) | (cl < ll)).any())
vals = [v for v in band_share.values() if v is not None]
res["G_rule5_on_81"] = {"n": len(no_trade), "min_share_of_closes_in_band": min(vals), "n_dates_all_closes_in_band": sum(v == 1.0 for v in vals),
                       "n_dates_close_beyond_limit": beyond, "by_year": {y: sum(d.startswith(y) for d in no_trade) for y in ("2021", "2022", "2023")}}
print("G rule5:", res["G_rule5_on_81"])
OUT.write_text(json.dumps(res, indent=1, default=str))
print("written", OUT)
