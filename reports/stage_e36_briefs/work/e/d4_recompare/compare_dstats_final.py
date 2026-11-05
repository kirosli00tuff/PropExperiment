# Copy of W/d/verify/compare_dstats.py (VerifyWorker) with the output file moved only: re-run against the final D_stats.json by the lead, session 14.
"""VerifyWorker (Stage E.36 Part D4): compare my numbers (D/verify_d/my_select.json, my_stats.json, my_daily and
my_trades) with the StatsCoder's W/d/D_stats.json. Tolerance: floats 1e-9 relative, 1e-12 absolute; integers,
flags, memberships and orders exactly. Blocks outside the selection table (null seeds, real_distribution, families,
lt11, boot_reference) are listed as not verified.

Output: D/verify_d/compare_dstats.json and a summary to stdout.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import statistics
import sys
from itertools import combinations
from pathlib import Path
from statistics import NormalDist

os.nice(10)

import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = DERIVED / "verify_d"
W = REPO / "reports/stage_e36_briefs/work"
REL, ABS = 1e-9, 1e-12
Z = NormalDist()
FEE = 0.880
SIGMA_H = {15: 20.37, 30: 28.10, 60: 38.21}
FH_CAPS = {15: 17, 30: 8, 60: 4}
LABELS = ["F15", "F30", "F60", "T15", "T30"]


def close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        a, b = float(a), float(b)
        if math.isnan(a) and math.isnan(b):
            return True
        return a == b or abs(a - b) <= ABS + REL * abs(b)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return a == b


def quarter_key(date: str) -> str:
    y, m = int(date[:4]), int(date[5:7])
    if m == 12:
        return f"{y}-12"
    if m <= 2:
        return f"{y - 1}-12"
    return f"{y}-{(3 if m <= 5 else 6 if m <= 8 else 9):02d}"


def quantile(xs: list[float], q: float) -> float | None:
    """numpy's default (linear) quantile, which is what a 'q0.25' style key suggests; q0/q1 are min/max."""
    if not xs:
        return None
    return float(np.quantile(np.asarray(xs, dtype=float), q))


def main() -> int:
    path = W / "d/D_stats.json"
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    ds = json.loads(raw)
    with open(OUT / "my_select.json") as fh:
        mine = json.load(fh)
    diffs: list[dict] = []
    checked = 0

    def check(item, a, b, where=""):
        nonlocal checked
        checked += 1
        if not close(a, b):
            diffs.append({"item": item, "where": where, "mine": a, "statscoder": b})

    lib = mine["thresholds"]["library"]
    th = ds["thresholds"]
    for k, v in [("b_test", lib["b_test"]), ("binding", lib["binding"]), ("g3", lib["G3"]), ("g4", lib["G4"]), ("n", 1038),
                 ("sr0_disc", lib["SR0"]), ("sr80_disc", lib["SR80_disc"]), ("sr80_test", lib["SR80_test"]), ("t_disc", 796), ("t_test", 870)]:
        check(f"thresholds.{k}", v, th.get(k), "thresholds")
    for g in ("G1", "G2", "G3", "G4", "G5"):
        check(f"funnel.alone.{g}", mine["funnel_alone"][g], ds["funnel"]["alone"][g], "funnel")
    for g, pk in {"G1": "G1", "G2": "G1..G2", "G3": "G1..G3", "G4": "G1..G4", "G5": "G1..G5"}.items():
        check(f"funnel.in_order.{pk}", mine["funnel_in_order"][g], ds["funnel"]["in_order"][pk], "funnel")

    my_rows = {r["config"]: r for r in mine["ranking"]}
    my_per = mine["per_config"]
    check("configs id set", sorted(my_rows), sorted(ds["configs"]), "configs")
    daily, trades, stats = {}, {}, {}
    for cid in sorted(my_rows):
        t = pq.read_table(OUT / cid / "my_daily.parquet")
        daily[cid] = (t.column("date").to_pylist(), t.column("X_D").to_pylist())
        trades[cid] = pq.read_table(OUT / cid / "my_trades.parquet")
        with open(OUT / cid / "my_stats.json") as fh:
            stats[cid] = json.load(fh)
    for cid in sorted(my_rows):
        m, g, c, st = my_rows[cid], my_per[cid], ds["configs"][cid], stats[cid]
        for k in ("mean", "sd", "skew", "kurtosis"):
            check(f"moments.{k}", m[k], c["moments"][k], cid)
        check("moments.sharpe", m["SR_d"], c["moments"]["sharpe"], cid)
        check("moments.n", 796, c["moments"]["n"], cid)
        check("sharpe", m["SR_d"], c["sharpe"], cid)
        check("t", m["t"], c["t"], cid)
        check("p_one_sided", (1.0 - Z.cdf(m["t"])) if m["t"] is not None else 1.0, c["p_one_sided"], cid)
        check("trade_count", m["trades"], c["trade_count"], cid)
        check("trades_per_date", m["trades_per_date"], c["trades_per_date"], cid)
        check("mean_net_per_trade", m["mean_net"], c["mean_net_per_trade"], cid)
        check("hit_rate", m["hit_rate"], c["hit_rate"], cid)
        check("share_dates_with_trade", m["share_dates"], c["share_dates_with_trade"], cid)
        check("dates_with_trade", round(m["share_dates"] * 796), c["dates_with_trade"], cid)
        check("total_net", g["G5"]["b_total_net"], c["total_net"], cid)
        check("dsr", g["G3"]["DSR_library"], c["dsr"], cid)
        # se / sr_lower: the StatsCoder may report None on constant series, as select36 does
        if not (m["sd"] <= 0 and c["se"] is None):
            check("se", g["G4"]["se"], c["se"], cid)
            check("sr_lower", g["G4"]["lower"], c["sr_lower"], cid)
        check("constant", m["sd"] <= 0, c["constant"], cid)
        check("rank", m["rank"], c["rank"], cid)
        for gate in ("G1", "G2", "G3", "G4", "G5"):
            check(f"gates.{gate}", m[gate], c["gates"][gate], cid)
        g5 = c["g5"]
        check("g5.a", g["G5"]["a_pass"], g5["a"], cid)
        check("g5.b", g["G5"]["b_pass"], g5["b"], cid)
        check("g5.c", g["G5"]["c_pass"], g5["c"], cid)
        check("g5.d", g["G5"]["d_pass"], g5["d"], cid)
        check("g5.pass", g["G5"]["pass"], g5["pass"], cid)
        check("g5.quarters_positive", g["G5"]["a_quarters_positive"], g5["quarters_positive"], cid)
        check("g5.n_quarters", g["G5"]["a_n_quarters"], g5["n_quarters"], cid)
        check("g5.total", g["G5"]["b_total_net"], g5["total"], cid)
        check("g5.max_month_sum", g["G5"]["b_max_month_net"], g5["max_month_sum"], cid)
        check("g5.max_month", max(st["per_month"], key=lambda k: st["per_month"][k]), g5["max_month"], cid)
        check("g5.max_month_share", g["G5"]["b_max_month_share"], g5["max_month_share"], cid)
        check("g5.min_lomo_t", g["G5"]["c_lomo_t_min"], g5["min_lomo_t"], cid)
        check("g5.lomo_undefined", sum(1 for v in g["G5"]["c_lomo_t"].values() if v is None), g5["lomo_undefined"], cid)
        terc_mine = [g["G5"]["d_tercile_means"][k] for k in ("1", "2", "3")]
        check("g5.tercile_means", terc_mine, g5["tercile_means"], cid)
        dates, x = daily[cid]
        qsum, qn = {}, {}
        for d, v in zip(dates, x):
            q = quarter_key(d)
            qsum[q] = qsum.get(q, 0.0) + v
            qn[q] = qn.get(q, 0) + 1
        check("g5.quarter_means", {q: qsum[q] / qn[q] for q in sorted(qsum)}, g5["quarter_means"], cid) if sorted(qsum) != sorted(g5["quarter_means"]) else [
            check(f"g5.quarter_means.{q}", qsum[q] / qn[q], g5["quarter_means"][q], cid) for q in sorted(qsum)]
        for k in st["counts"]:
            check(f"counts_p32.{k}", st["counts"][k], c["counts_p32"].get(k), cid)
    # rankings, top 10 and the P6.2 block
    check("ranking_all", [r["config"] for r in mine["ranking"]], ds["ranking_all"], "ranking")
    check("ranking_top10", mine["best10_by_key"], ds["ranking_top10"], "ranking")
    check("top10 id set", sorted(mine["best10_by_key"]), sorted(ds["top10"]), "ranking")
    for cid in mine["best10_by_key"]:
        if cid not in ds["top10"]:
            continue
        p = ds["top10"][cid]["p62"]
        st = stats[cid]
        check("top10.p62.hit_rate", st["hit_rate"], p["hit_rate"], cid)
        check("top10.p62.mean_net_per_trade_from_trades", st["mean_net_per_trade"], p["mean_net_per_trade_from_trades"], cid)
        check("top10.p62.trades_rows", st["trade_count"], p["trades_rows"], cid)
        for k in sorted(st["per_fold"]):
            v = p["per_fold_sums"].get(k) if isinstance(p["per_fold_sums"], dict) else None
            check(f"top10.p62.per_fold_sums.{k}", st["per_fold"][k], (v["sum"] if isinstance(v, dict) else v), cid)
        for k in sorted(st["per_month"]):
            v = p["per_month_sums"].get(k) if isinstance(p["per_month_sums"], dict) else None
            check(f"top10.p62.per_month_sums.{k}", st["per_month"][k], (v["sum"] if isinstance(v, dict) else v), cid)
        for k in sorted(st["per_quarter"]):
            v = p["per_quarter"].get(k) if isinstance(p["per_quarter"], dict) else None
            if isinstance(v, dict):
                check(f"top10.p62.per_quarter.{k}.sum", st["per_quarter"][k], v.get("sum"), cid)
                if "mean" in v and "n_dates" in v and v["n_dates"]:
                    check(f"top10.p62.per_quarter.{k}.mean", st["per_quarter"][k] / v["n_dates"], v["mean"], cid)
            else:
                check(f"top10.p62.per_quarter.{k}", st["per_quarter"][k], v, cid)
        tm = p["tercile_means"]
        if isinstance(tm, dict):
            for k in ("1", "2", "3"):
                v = tm.get(k)
                check(f"top10.p62.tercile_means.{k}", st["vol_terciles"][k], (v["mean"] if isinstance(v, dict) else v), cid)
        else:
            check("top10.p62.tercile_means", [st["vol_terciles"][k] for k in ("1", "2", "3")], tm, cid)
    # selection as written
    s = ds["selection_as_written"]
    check("selection.tier_a", mine["tier_a"], s["tier_a"], "selection")
    check("selection.tier_b", mine["tier_b"], s["tier_b"], "selection")
    check("selection.ranking_pass", [r["config"] for r in mine["ranking"] if r["pass_all"]], s["ranking_pass"], "selection")
    check("selection.best_config", mine["ranking"][0]["config"], s["best_config"], "selection")
    check("selection.best_sharpe", mine["ranking"][0]["SR_d"], s["best_sharpe"], "selection")
    check("selection.b_test", lib["b_test"], s["b_test"], "selection")
    check("selection.n_trials", 1038, s["n_trials"], "selection")
    check("selection.t_disc", 796, s["t_disc"], "selection")
    check("selection.tier_b_reading", "continue", s["tier_b_reading"], "selection")
    check("selection.tier_b_filled", bool(mine["tier_b_fill"]), bool(s["tier_b_filled"]), "selection")
    check("branch", "N (Tier A empty, K1)", ds["branch"], "selection")
    # counts
    rows = list(my_rows.values())
    g1 = [r for r in rows if r["G1"]]
    cn = ds["counts"]
    check("counts.g1_passers.n", len(g1), cn["g1_passers"]["n"], "counts")
    check("counts.g1_passers.max_sharpe", max(r["SR_d"] for r in g1), cn["g1_passers"]["max_sharpe"], "counts")
    best_g1 = max(g1, key=lambda r: r["mean_net"])
    check("counts.g1_passers.max_mean_net", best_g1["mean_net"], cn["g1_passers"]["max_mean_net"], "counts")
    check("counts.g1_passers.max_mean_net_config", best_g1["config"], cn["g1_passers"]["max_mean_net_config"], "counts")
    check("counts.g1_passers.n_sharpe_gt_0", sum(1 for r in g1 if r["SR_d"] > 0), cn["g1_passers"]["n_sharpe_gt_0"], "counts")
    g2 = {r["config"]: r for r in rows if r["G2"]}
    check("counts.g2_passers ids", sorted(g2), sorted(cn["g2_passers"]), "counts")
    for cid in sorted(set(g2) & set(cn["g2_passers"])):
        r, c = g2[cid], cn["g2_passers"][cid]
        check("counts.g2_passers.G1", r["G1"], c["G1"], cid)
        check("counts.g2_passers.dates_with_trade", round(r["share_dates"] * 796), c["dates_with_trade"], cid)
        check("counts.g2_passers.mean_net_per_trade", r["mean_net"], c["mean_net_per_trade"], cid)
        check("counts.g2_passers.sharpe", r["SR_d"], c["sharpe"], cid)
        check("counts.g2_passers.t", r["t"], c["t"], cid)
        check("counts.g2_passers.trade_count", r["trades"], c["trade_count"], cid)
    never = sorted(r["config"] for r in rows if r["trades"] == 0)
    check("counts.n_never_trade", len(never), cn["n_never_trade"], "counts")
    check("counts.never_trade_ids", never, sorted(cn["never_trade_ids"]), "counts")
    check("counts.n_sharpe_gt_0", sum(1 for r in rows if r["SR_d"] > 0), cn["n_sharpe_gt_0"], "counts")
    check("counts.n_t_gt_0", sum(1 for r in rows if r["t"] is not None and r["t"] > 0), cn["n_t_gt_0"], "counts")
    check("counts.n_mean_net_gt_0", sum(1 for r in rows if r["mean_net"] is not None and r["mean_net"] > 0), cn["n_mean_net_gt_0"], "counts")
    for lab in LABELS:
        rl = [r for r in rows if r["config"][5:8] == lab]
        pl = cn["per_label"][lab]
        tr = [r["trades"] for r in rl]
        check(f"counts.per_label.{lab}.n_configs", len(rl), pl["n_configs"], "counts")
        check(f"counts.per_label.{lab}.n_G1", sum(1 for r in rl if r["G1"]), pl["n_G1"], "counts")
        check(f"counts.per_label.{lab}.n_G2", sum(1 for r in rl if r["G2"]), pl["n_G2"], "counts")
        check(f"counts.per_label.{lab}.n_never_trade", sum(1 for r in rl if r["trades"] == 0), pl["n_never_trade"], "counts")
        check(f"counts.per_label.{lab}.n_sharpe_gt_0", sum(1 for r in rl if r["SR_d"] > 0), pl["n_sharpe_gt_0"], "counts")
        check(f"counts.per_label.{lab}.trades_max", max(tr), pl["trades_max"], "counts")
        check(f"counts.per_label.{lab}.trades_min", min(tr), pl["trades_min"], "counts")
        check(f"counts.per_label.{lab}.trades_median", statistics.median(tr), pl["trades_median"], "counts")
        check(f"counts.per_label.{lab}.trades_pooled", sum(tr), pl["trades_pooled"], "counts")
    # g5 counts
    gc = ds["g5_counts"]
    check("g5_counts.a_alone", sum(1 for r in rows if r["G5a"]), gc["a_alone"], "g5")
    check("g5_counts.b_alone", sum(1 for r in rows if r["G5b"]), gc["b_alone"], "g5")
    check("g5_counts.c_alone", sum(1 for r in rows if r["G5c"]), gc["c_alone"], "g5")
    check("g5_counts.d_alone", sum(1 for r in rows if r["G5d"]), gc["d_alone"], "g5")
    check("g5_counts.max_min_lomo_t", max(r["lomo_t_min"] for r in rows if r["lomo_t_min"] is not None), gc["max_min_lomo_t"], "g5")
    check("g5_counts.max_quarters_positive", max(r["quarters_pos"] for r in rows), gc["max_quarters_positive"], "g5")
    check("g5_counts.n_months", 39, gc["n_months"], "g5")
    check("g5_counts.n_quarters", 13, gc["n_quarters"], "g5")
    check("g5_counts.n_total_net_positive", sum(1 for r in rows if my_per[r["config"]]["G5"]["b_total_net"] > 0), gc["n_total_net_positive"], "g5")
    # correlation summary over the non-constant series
    series = {cid: np.asarray(daily[cid][1], dtype=float) for cid in my_rows if my_rows[cid]["sd"] > 0}
    ids = sorted(series)
    mat = np.corrcoef(np.vstack([series[c] for c in ids]))
    iu = np.triu_indices(len(ids), 1)
    vals = mat[iu]
    k = int(np.argmax(vals))
    cr = ds["correlation"]
    check("correlation.n_series", len(ids), cr["n_series"], "corr")
    check("correlation.n_pairs", len(vals), cr["n_pairs"], "corr")
    check("correlation.max_corr", float(vals[k]), cr["max_corr"], "corr")
    check("correlation.max_pair", sorted([ids[iu[0][k]], ids[iu[1][k]]]), sorted(cr["max_pair"]), "corr")
    check("correlation.mean_pairwise_corr", float(vals.mean()), cr["mean_pairwise_corr"], "corr")
    check("correlation.n_pairs_above_0.70", int((vals > 0.70).sum()), cr["n_pairs_above_0.70"], "corr")
    check("correlation.share_pairs_above_0.70", float((vals > 0.70).sum() / len(vals)), cr["share_pairs_above_0.70"], "corr")
    # trade integrity
    ti = ds["trade_integrity"]
    n_total = sum(my_rows[c]["trades"] for c in my_rows)
    check("trade_integrity.n_trades_total", n_total, ti["n_trades_total"], "integrity")
    non_int = 0
    max_count_diff, max_sum_diff, outside = 0, 0.0, 0
    for cid in my_rows:
        t = trades[cid]
        nets = np.asarray(t.column("net").to_pylist(), dtype=float)
        gross = nets + FEE
        non_int += int(np.sum(np.abs(gross - np.round(gross)) > 1e-9))
        dates, x = daily[cid]
        tdates = t.column("date").to_pylist()
        idx = {d: i for i, d in enumerate(dates)}
        outside += sum(1 for d in tdates if d not in idx)
        sums = np.zeros(len(dates))
        counts = np.zeros(len(dates), dtype=int)
        for d, v in zip(tdates, nets):
            sums[idx[d]] += v
            counts[idx[d]] += 1
        nt = pq.read_table(OUT / cid / "my_daily.parquet").column("n_trades").to_pylist()
        max_count_diff = max(max_count_diff, int(np.max(np.abs(counts - np.asarray(nt)))))
        max_sum_diff = max(max_sum_diff, float(np.max(np.abs(sums - np.asarray(x)))))
    check("trade_integrity.n_gross_not_integer_ticks", non_int, ti["n_gross_not_integer_ticks"], "integrity")
    check("trade_integrity.dates_outside_series", outside, ti["dates_outside_series"], "integrity")
    check("trade_integrity.max_count_diff", max_count_diff, ti["max_count_diff"], "integrity")
    check("trade_integrity.max_sum_diff (<= 1e-9)", 0.0, 0.0 if max_sum_diff <= 1e-9 else max_sum_diff, "integrity")
    # multiple comparisons report
    mc = ds["multiple_comparisons"]
    pv = {r["config"]: (1.0 - Z.cdf(r["t"]) if r["t"] is not None else 1.0) for r in rows}
    rep = mine["reports_not_gates"]
    check("mc.bh_q010_rejections", len(rep["bh_q010"]["bh_rejects"]), mc["bh_q010_rejections"], "mc")
    check("mc.bh_q005_rejections", len(rep["bh_q005"]["bh_rejects"]), mc["bh_q005_rejections"], "mc")
    check("mc.holm_a005_rejections", len(rep["bh_q005"]["holm_rejects"]), mc["holm_a005_rejections"], "mc")
    check("mc.holm_a010_rejections", len(rep["bh_q010"]["holm_rejects"]), mc["holm_a010_rejections"], "mc")
    check("mc.m", 200, mc["m"], "mc")
    check("mc.min_p", min(pv.values()), mc["min_p"], "mc")
    check("mc.min_p_config", min(pv, key=pv.get), mc["min_p_config"], "mc")
    check("mc.n_p_below_0.05", sum(1 for v in pv.values() if v < 0.05), mc["n_p_below_0.05"], "mc")
    check("mc.n_p_below_0.10", sum(1 for v in pv.values() if v < 0.10), mc["n_p_below_0.10"], "mc")
    # PBO report
    pb = ds["pbo"]
    for k in ("pbo", "n_splits", "n_strategies", "n_days", "block_days", "degenerate", "p_winner_positive_oos", "winner_mean_oos_ticks_per_micro"):
        check(f"pbo.{k}", rep["pbo"].get(k), pb.get(k), "pbo")
    # MDE formula rows (P7.2 / P10.5): e80 = SR80 x sigma_h / sqrt(n)
    md = ds["mde"]
    check("mde.sr80_test", lib["SR80_test"], md["sr80_test"], "mde")
    check("mde.sr80_discovery", lib["SR80_disc"], md["sr80_discovery"], "mde")
    for row in md["formula"]["fh_caps"]:
        h = row["h"]
        check(f"mde.formula.fh_caps.h{h}.n_per_date", FH_CAPS[h], row["n_per_date"], "mde")
        check(f"mde.formula.fh_caps.h{h}.e80_test", lib["SR80_test"] * SIGMA_H[h] / math.sqrt(FH_CAPS[h]), row["e80_test"], "mde")
        check(f"mde.formula.fh_caps.h{h}.e80_discovery", lib["SR80_disc"] * SIGMA_H[h] / math.sqrt(FH_CAPS[h]), row["e80_discovery"], "mde")
    for row in md["formula"]["h30_rows"]:
        n = row["n_per_date"]
        check(f"mde.formula.h30.n{n}.e80_test", lib["SR80_test"] * SIGMA_H[30] / math.sqrt(n), row["e80_test"], "mde")
        check(f"mde.formula.h30.n{n}.e80_discovery", lib["SR80_disc"] * SIGMA_H[30] / math.sqrt(n), row["e80_discovery"], "mde")
    # MDE measured: SR80 x pstdev(X_D) / mean trades a date, quantiles over configs with trades and over G1 passers
    for lab in LABELS:
        rl = [r for r in rows if r["config"][5:8] == lab]
        meas = md["measured"][lab]
        check(f"mde.measured.{lab}.n_configs", len(rl), meas["n_configs"], "mde")
        check(f"mde.measured.{lab}.n_g1", sum(1 for r in rl if r["G1"]), meas["n_g1"], "mde")
        with_tr = [r for r in rl if r["trades"] > 0]
        check(f"mde.measured.{lab}.n_with_trades", len(with_tr), meas["n_with_trades"], "mde")
        for side, sr80 in (("test", lib["SR80_test"]), ("discovery", lib["SR80_disc"])):
            e = sorted(sr80 * r["sd"] / r["trades_per_date"] for r in with_tr)
            blk = meas[side]
            for q in ("q0", "q0.25", "q0.5"):
                check(f"mde.measured.{lab}.{side}.with_trades.{q}", quantile(e, float(q[1:])), blk["with_trades"].get(q), "mde")
            g1l = [sr80 * r["sd"] / r["trades_per_date"] for r in rl if r["G1"]]
            if blk["g1"] is None:
                check(f"mde.measured.{lab}.{side}.g1", None if not g1l else "defined", None, "mde")
            else:
                check(f"mde.measured.{lab}.{side}.g1.min", min(g1l), blk["g1"]["min"], "mde")
                check(f"mde.measured.{lab}.{side}.g1.median", statistics.median(g1l), blk["g1"]["median"], "mde")
            check(f"mde.measured.{lab}.{side}.n_mean_net_at_or_above", sum(1 for r in with_tr if r["mean_net"] >= sr80 * r["sd"] / r["trades_per_date"]), blk["n_mean_net_at_or_above"], "mde")
        tpd = sorted(r["trades_per_date"] for r in with_tr)
        for q in ("q0", "q0.5", "q1"):
            check(f"mde.measured.{lab}.trades_per_date_with_trades.{q}", quantile(tpd, float(q[1:])), meas["trades_per_date_with_trades"].get(q), "mde")
    not_verified = ["null (B5 synthetic seeds)", "real_distribution", "families / k6", "lt11", "boot_reference per config",
                    "reports reference_thresholds_select36 (compared against P8 file instead)", "per_config_full file"]
    result = {"D_stats_sha256": sha, "D_stats_bytes": len(raw), "checked": checked, "n_differences": len(diffs), "differences": diffs,
              "not_verified_blocks": not_verified}
    with open(Path("reports/stage_e36_briefs/work/e/d4_recompare/compare_dstats.json"), "w") as fh:
        json.dump(result, fh, indent=1, default=str)
    print(f"D_stats.json sha256 {sha} ({len(raw)} bytes); checked {checked} items; differences {len(diffs)}")
    from collections import Counter
    print("differences by item:", dict(Counter(d["item"] for d in diffs)))
    for d in diffs[:30]:
        print("  DIFF", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
