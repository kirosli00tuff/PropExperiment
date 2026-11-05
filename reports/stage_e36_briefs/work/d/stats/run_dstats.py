"""Stage E.36 Part D, branch N (Tier A empty): D1, D3 and the P10.5 items.

    PYTHONPYCACHEPREFIX=<scratch> nice -n 10 uv run python reports/stage_e36_briefs/work/d/stats/run_dstats.py

Writes W/d/D_stats.json, W/d/stats/fig/fig_data.json, derived/e36/stats_d/per_config_full.json and its manifest. Prints
counts and summaries only. Never re-selects: the selection is select36's output, compared against, not replaced.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
for _p in (str(REPO), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dstats_io as IO  # noqa: E402
import dstats_lib as L  # noqa: E402
import dstats_null as NB  # noqa: E402
import dstats_p105 as PB  # noqa: E402
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe  # noqa: E402
from screening.stage_e_verdict import moments, null_power, pbo as verdict_pbo, resampled_means  # noqa: E402
from screening.stage_e_verdict import summarize_means, t_stat  # noqa: E402
from screening.trial_registry import current_n  # noqa: E402

NUM_FIELDS = ("sharpe", "t", "dsr", "se", "sr_lower", "trade_count", "dates_with_trade", "mean_net_per_trade",
              "total_net", "trades_per_date", "share_dates_with_trade")
G5_FIELDS = ("quarters_positive", "max_month_sum", "max_month_share", "min_lomo_t", "lomo_undefined", "total")
PBO_FIELDS = ("n_strategies", "n_days", "block_days", "pbo", "n_splits", "degenerate",
              "winner_mean_oos_ticks_per_micro", "p_winner_positive_oos")
FEE_INTEGER_TOL = 1e-6


# ---------------------------------------------------------------- P6.2 recomputation per configuration
def p62(c: dict, dates: list, sigma: list) -> dict:
    """The P6.2 sums and shares from daily.parquet and trades.parquet."""
    x, net = c["x"], c["trade_net"]
    folds = {str(k + 1): math.fsum(x[j] for j in s) for k, s in enumerate(L.fold_slices(len(x)))}
    quarters = {k: {"sum": math.fsum(x[j] for j in idx), "mean": math.fsum(x[j] for j in idx) / len(idx),
                    "n_dates": len(idx)} for k, idx in L.group_indices(dates, L.quarter_key).items()}
    months = {k: {"sum": math.fsum(x[j] for j in idx), "n_dates": len(idx)}
              for k, idx in L.group_indices(dates, lambda d: d[:7]).items()}
    terc = [math.fsum(x[j] for j in s) / len(s) for s in L.tercile_slices(dates, sigma)]
    n = len(net)
    return {"hit_rate": float(np.mean(net > 0)) if n else None,
            "mean_net_per_trade_from_trades": float(math.fsum(net) / n) if n else None,
            "trades_rows": n, "per_fold_sums": folds, "per_quarter": quarters, "per_month_sums": months,
            "tercile_means": terc}


def trade_integrity(c: dict, dates: list) -> dict:
    """[quote removed: 18 words]"""
    net = c["trade_net"]
    by_date: dict = {}
    for d, v in zip(c["trade_dates"], net.tolist()):
        by_date.setdefault(d, []).append(v)
    sum_diff = max((abs(c["x"][j] - math.fsum(by_date.get(d, []))) for j, d in enumerate(dates)), default=0.0)
    count_diff = max((abs(c["nt"][j] - len(by_date.get(d, []))) for j, d in enumerate(dates)), default=0)
    gross = net + L.F_TOPSTEP
    off = int(np.sum(np.abs(gross - np.round(gross)) > FEE_INTEGER_TOL)) if len(net) else 0
    return {"max_sum_diff": sum_diff, "max_count_diff": count_diff, "n_trades": int(len(net)),
            "n_gross_not_integer_ticks": off, "dates_outside_series": len(set(by_date) - set(dates))}


def check_vs_stats(mine: dict, rec: dict, st: dict) -> dict:
    """Max abs differences between this recomputation and the configuration's stats.json (search output)."""
    m = mine["moments"]
    d = {k: L.diff_num(m[k], st["moments"][k]) for k in ("mean", "sd", "skew", "kurtosis", "sharpe")}
    d["t"] = L.diff_num(mine["t"], st.get("t_stat"))
    d["trade_count"] = L.diff_num(mine["trade_count"], st["trade_count"])
    d["trades_per_date"] = L.diff_num(mine["trades_per_date"], st["trades_per_date"])
    d["share_dates_with_trade"] = L.diff_num(mine["share_dates_with_trade"], st["share_dates_with_trade"])
    d["mean_net_per_trade"] = L.diff_num(mine["mean_net_per_trade"], st.get("mean_net_per_trade"))
    d["hit_rate"] = L.diff_num(rec["hit_rate"], st.get("hit_rate"))
    d["per_fold"] = max(L.diff_num(rec["per_fold_sums"][k], st["per_fold"][k]["sum"]) for k in st["per_fold"])
    d["per_quarter"] = max(L.diff_num(rec["per_quarter"][k]["sum"], v["sum"]) for k, v in st["per_quarter"].items())
    d["per_month"] = max(L.diff_num(rec["per_month_sums"][k]["sum"], v["sum"]) for k, v in st["per_month"].items())
    d["terciles"] = max(L.diff_num(rec["tercile_means"][i], st["vol_terciles"][str(i + 1)]["mean"]) for i in range(3))
    d["trades_vs_daily_mean_net"] = L.diff_num(rec["mean_net_per_trade_from_trades"], mine["mean_net_per_trade"])
    return d


def check_vs_select(mine: dict, sel: dict) -> dict:
    """Max abs differences between this recomputation and select36's row, and the flag mismatches."""
    d = {k: L.diff_num(mine[k], sel[k]) for k in NUM_FIELDS}
    d.update({f"g5.{k}": L.diff_num(mine["g5"][k], sel["g5"][k]) for k in G5_FIELDS})
    d["g5.tercile_means"] = max(L.diff_num(a, b) for a, b in zip(mine["g5"]["tercile_means"], sel["g5"]["tercile_means"]))
    d["g5.quarter_means"] = max(L.diff_num(v, sel["g5"]["quarter_means"][k]) for k, v in mine["g5"]["quarter_means"].items())
    d["moments"] = max(L.diff_num(mine["moments"][k], sel["moments"][k]) for k in ("mean", "sd", "skew", "kurtosis", "sharpe"))
    d["gates_mismatch"] = float(sum(1 for g in mine["gates"] if mine["gates"][g] != sel["gates"][g]))
    d["g5_parts_mismatch"] = float(sum(1 for p in "abcd" if mine["g5"][p] != sel["g5"][p]))
    d["constant_mismatch"] = float(mine["constant"] != sel["constant"])
    return d


# ---------------------------------------------------------------- D1
def d1(dates: list, sigma: list, real: dict, sel: dict, n: int) -> tuple:
    """[quote removed: 17 words]"""
    per, vs_stats, vs_sel, integrity = {}, {}, {}, {}
    for cid, c in real.items():
        mine = L.evaluate(c["x"], c["nt"], dates, sigma, n, sel["b_test"], moments, t_stat, deflated_sharpe_ratio)
        rec = p62(c, dates, sigma)
        vs_stats[cid] = check_vs_stats(mine, rec, c["stats"])
        vs_sel[cid] = check_vs_select(mine, sel["configs"][cid])
        integrity[cid] = trade_integrity(c, dates)
        st = c["stats"]
        per[cid] = {**L.parse_id(cid), **mine, "p62": rec, "p_one_sided": L.one_sided_p(mine["t"]),
                    "counts_p32": st["counts"], "reported_only": st["reported_only"]}
    fun = L.funnel([per[c]["gates"] for c in per])
    order = sorted(per, key=lambda c: L.rank_key(c, per[c]["sharpe"], per[c]["trade_count"]))
    pv = [per[c]["p_one_sided"] for c in per]
    pb = verdict_pbo({c: np.asarray(real[c]["x"], dtype=np.float64) for c in per})
    pb = {k: pb[k] for k in PBO_FIELDS}
    agree = {
        "funnel_equal": fun["alone"] == {k: sel["funnel"]["alone"][k] for k in fun["alone"]}
        and fun["in_order"] == {k: sel["funnel"]["in_order"][k] for k in fun["in_order"]},
        "ranking_all_equal": order == sel["ranking_all"],
        "first_rank_difference": next((i for i, (a, b) in enumerate(zip(order, sel["ranking_all"])) if a != b), None),
        "bh_q010_equal": L.bh_count(pv, 0.10) == len(sel["bh_q010"]["bh_rejected"]),
        "bh_q005_equal": L.bh_count(pv, 0.05) == len(sel["bh_holm"]["bh_rejected"]),
        "holm_equal": L.holm_count(pv, 0.05) == len(sel["bh_holm"]["holm_rejected"]),
        "min_p_diff": abs(min(pv) - sel["bh_q010"]["min_p"]),
        "p_values_max_diff": max(abs(per[c]["p_one_sided"] - sel["bh_q010"]["p_values"][c]) for c in per),
        "pbo_equal": all(pb[k] == sel["pbo"][k] for k in pb),
        "max_diff_vs_select": L.max_diffs(vs_sel), "max_diff_vs_stats_json": L.max_diffs(vs_stats),
        "configs_with_gate_mismatch": sorted(c for c, d in vs_sel.items() if d["gates_mismatch"]),
        "configs_with_g5_part_mismatch": sorted(c for c, d in vs_sel.items() if d["g5_parts_mismatch"]),
        "fields_disagreeing_by_more_than_1e-9": sorted(k for k, v in L.max_diffs(vs_sel).items() if v > 1e-9),
    }
    multi = {"m": len(pv), "min_p": min(pv), "min_p_config": min(per, key=lambda c: (per[c]["p_one_sided"], c)),
             "bh_q010_rejections": L.bh_count(pv, 0.10), "bh_q005_rejections": L.bh_count(pv, 0.05),
             "holm_a005_rejections": L.holm_count(pv, 0.05), "holm_a010_rejections": L.holm_count(pv, 0.10),
             "bh_q010_closest": L.bh_closest(pv, 0.10), "bh_q005_closest": L.bh_closest(pv, 0.05),
             "n_p_below_0.05": sum(1 for p in pv if p < 0.05), "n_p_below_0.10": sum(1 for p in pv if p < 0.10),
             "reading": "[quote removed: 23 words]",
             "reference_thresholds_select36": sel["reference_thresholds"]}
    integ = {"max_sum_diff": max(v["max_sum_diff"] for v in integrity.values()),
             "max_count_diff": max(v["max_count_diff"] for v in integrity.values()),
             "n_trades_total": sum(v["n_trades"] for v in integrity.values()),
             "n_gross_not_integer_ticks": sum(v["n_gross_not_integer_ticks"] for v in integrity.values()),
             "dates_outside_series": sum(v["dates_outside_series"] for v in integrity.values())}
    return per, fun, order, multi, pb, agree, integ


def stats_json_uniform(real: dict) -> dict:
    """Run provenance across the 200 stats.json files."""
    seen = {k: sorted({str(c["stats"][k]) for c in real.values()}) for k in
            ("feat_sha", "label_sha", "pipeline_sha", "tables_fingerprint", "n_dates", "failed")}
    folds = {tuple(c["stats"]["per_fold"][k]["n_dates"] for k in sorted(c["stats"]["per_fold"])) for c in real.values()}
    return {"values": seen, "per_fold_n_dates": [list(f) for f in folds],
            "fold_sizes_match_P6_1": folds == {L.FOLD_SIZES}}


def g5_counts(per: dict) -> dict:
    """[quote removed: 16 words]"""
    shares = [r["g5"]["max_month_share"] for r in per.values() if r["g5"]["max_month_share"] is not None]
    return {"a_alone": sum(r["g5"]["a"] for r in per.values()), "b_alone": sum(r["g5"]["b"] for r in per.values()),
            "c_alone": sum(r["g5"]["c"] for r in per.values()), "d_alone": sum(r["g5"]["d"] for r in per.values()),
            "n_total_net_positive": sum(r["g5"]["total"] > 0 for r in per.values()),
            "largest_month_share_where_total_positive": L.quantiles(shares, (0.0, 0.5, 1.0)) if shares else {},
            "max_quarters_positive": max(r["g5"]["quarters_positive"] for r in per.values()),
            "max_min_lomo_t": max(r["g5"]["min_lomo_t"] for r in per.values() if r["g5"]["min_lomo_t"] is not None),
            "n_quarters": 13, "n_months": 39}


def counts_block(per: dict) -> dict:
    """[quote removed: 15 words]"""
    labels = {}
    for lab in L.LABEL_KEY:
        cids = [c for c in per if per[c]["label"] == lab]
        tc = [per[c]["trade_count"] for c in cids]
        traded = [t for t in tc if t > 0]
        labels[lab] = {"n_configs": len(cids), "n_never_trade": len(tc) - len(traded), "trades_pooled": sum(tc),
                       "n_G1": sum(per[c]["gates"]["G1"] for c in cids), "n_G2": sum(per[c]["gates"]["G2"] for c in cids),
                       "n_sharpe_gt_0": sum(per[c]["sharpe"] > 0 for c in cids),
                       "trades_min": min(traded) if traded else None,
                       "trades_median": statistics.median(traded) if traded else None,
                       "trades_max": max(traded) if traded else None}
    g1 = [c for c in per if per[c]["gates"]["G1"]]
    nets = [per[c]["mean_net_per_trade"] for c in per if per[c]["mean_net_per_trade"] is not None]
    return {"n_never_trade": sum(r["trade_count"] == 0 for r in per.values()),
            "never_trade_ids": sorted(c for c, r in per.items() if r["trade_count"] == 0),
            "n_sharpe_gt_0": sum(r["sharpe"] > 0 for r in per.values()),
            "n_t_gt_0": sum(r["t"] is not None and r["t"] > 0 for r in per.values()),
            "n_mean_net_gt_0": sum(v > 0 for v in nets), "mean_net_with_trades": L.summary(nets),
            "per_label": labels,
            "g1_passers": {"n": len(g1), "max_mean_net": max(per[c]["mean_net_per_trade"] for c in g1) if g1 else None,
                           "max_mean_net_config": max(g1, key=lambda c: per[c]["mean_net_per_trade"]) if g1 else None,
                           "max_sharpe": max(per[c]["sharpe"] for c in g1) if g1 else None,
                           "n_sharpe_gt_0": sum(per[c]["sharpe"] > 0 for c in g1)},
            "g2_passers": {c: {"trade_count": per[c]["trade_count"], "dates_with_trade": per[c]["dates_with_trade"],
                               "mean_net_per_trade": per[c]["mean_net_per_trade"], "sharpe": per[c]["sharpe"],
                               "t": per[c]["t"], "G1": per[c]["gates"]["G1"]}
                           for c in per if per[c]["gates"]["G2"]}}


# ---------------------------------------------------------------- output
def _jsonable(o):
    if isinstance(o, float) and not math.isfinite(o):
        return None if math.isnan(o) else ("inf" if o > 0 else "-inf")
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return _jsonable(o.item())
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def _write(path: Path, obj) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(_jsonable(obj), indent=1, sort_keys=True))
    tmp.replace(path)
    return IO.sha256(path)


def _top10(per: dict, order: list) -> dict:
    keys = ("set", "set_name", "label", "grid", "family", "h", "moments", "t", "trade_count", "trades_per_date",
            "mean_net_per_trade", "share_dates_with_trade", "dates_with_trade", "total_net", "dsr", "se", "sr_lower",
            "gates", "g5", "reported_only", "counts_p32", "p_one_sided")
    return {c: {k: per[c][k] for k in keys} | {"p62": per[c]["p62"], "rank": i + 1} for i, c in enumerate(order[:10])}


def main() -> int:
    t0 = time.time()
    hashes = IO.check_hashes()
    ids = L.all_ids()
    dates, real = IO.load_real(ids)
    sigma = IO.load_sigma(dates)
    sel = IO.load_selection()
    p7 = IO.load_p7()
    n = current_n()
    if not (n == sel["n_trials"] == p7["n"] == 1038) or sel["t_disc"] != len(dates) or set(sel["configs"]) != set(ids):
        raise SystemExit(f"REFUSE: N {n}, selection N {sel['n_trials']}, p7 N {p7['n']}, T {len(dates)} or ids differ")
    if sel["b_test"] != p7["b_test"]:
        raise SystemExit("REFUSE: b_test in the selection differs from p7_2_at_N.json")
    per, fun, order, multi, pb, agree, integ = d1(dates, sigma, real, sel, n)
    print(f"D1 done {time.time() - t0:.1f} s", flush=True)
    null = NB.null_block(dates, moments, expected_max_sharpe)
    dist = NB.real_block(per, null, p7)
    corr = NB.correlation_block(per, real)
    sets = PB.set_rows(per, L.rank_key)
    k6_eps = IO.k6_zl()["zl_members"][0]["eps_ticks"]
    boot = PB.bootstrap_reference(per, real, k6_eps, resampled_means, summarize_means, null_power)
    print(f"null, bootstrap done {time.time() - t0:.1f} s", flush=True)
    fams = PB.families_block(per, sets, sel, dates, boot)
    core_keys = ("set", "set_name", "label", "grid", "family", "h", "sharpe", "t", "constant", "trade_count",
                 "trades_per_date", "dates_with_trade", "share_dates_with_trade", "mean_net_per_trade", "total_net",
                 "dsr", "se", "sr_lower", "gates", "p_one_sided", "counts_p32", "moments", "g5")
    core = {c: {k: per[c][k] for k in core_keys} | {"hit_rate": per[c]["p62"]["hit_rate"],
                                                     "rank": order.index(c) + 1, "boot_reference": boot.get(c)}
            for c in ids}
    full_sha = _write(IO.STATS_D / "per_config_full.json", {"dates": dates, "configs": per})
    manifest = {c: {"daily_sha256": real[c]["daily_sha256"], "trades_sha256": real[c]["trades_sha256"]} for c in ids}
    man_sha = _write(IO.STATS_D / "inputs_manifest.json", manifest)
    out = {
        "written_by": IO.rel(HERE / "run_dstats.py"), "branch": "N (Tier A empty, K1)",
        "inputs": {**hashes, "search_root": str(IO.SEARCH), "feature_sha": IO.FEAT_SHA, "label_sha": IO.LABEL_SHA,
                   "n_dates": len(dates), "first_date": dates[0], "last_date": dates[-1], "registry_current_n": n,
                   "inputs_manifest": str(IO.STATS_D / "inputs_manifest.json"), "inputs_manifest_sha256": man_sha,
                   "stats_json_provenance": stats_json_uniform(real)},
        "thresholds": {k: p7[k] for k in ("n", "t_disc", "t_test", "sr0_disc", "g3", "b_test", "g4", "binding",
                                          "sr80_test", "sr80_disc")} | {"source": IO.rel(IO.P7_JSON)},
        "selection_as_written": {k: sel[k] for k in ("n_trials", "b_test", "t_disc", "funnel", "tier_a", "tier_a_log",
                                                     "tier_b", "tier_b_reading", "tier_b_log", "tier_b_filled",
                                                     "best_config", "best_sharpe", "pbo", "ranking_pass")},
        "agreement_with_select36": agree, "trade_integrity": integ, "funnel": fun, "g5_counts": g5_counts(per),
        "ranking_top10": order[:10], "ranking_all": order, "multiple_comparisons": multi,
        "pbo": pb | {"null_band_quoted": [0.13, 0.83], "null_band_source": "E.32 P6.3 line 639: M5a e's null band",
                     "strategies": "all 200 series, the no-trade series included at 0 (as select36)",
                     "mean_oos_per_date": pb["winner_mean_oos_ticks_per_micro"] / (4 * pb["block_days"]),
                     "oos_dates_per_split": 4 * pb["block_days"],
                     "unused_tail_dates": dates[8 * pb["block_days"]:],
                     "unit_note": ("the function's field name is inherited from MES; here the unit is ZL ticks per "
                                   "[quote removed: 16 words]"
                                   "test blocks")},
        "top10": _top10(per, order), "configs": core, "counts": counts_block(per), "sets": sets,
        "correlation": corr, "real_distribution": dist, "null": null, "mde": PB.mde_block(per, p7),
        "lt11": PB.lt11_block(sets), "families": fams,
        "per_config_full": {"path": str(IO.STATS_D / "per_config_full.json"), "sha256": full_sha},
    }
    sha = _write(IO.OUT / "D_stats.json", out)
    (IO.STATS_D / "MANIFEST.sha256").write_text("".join(
        f"{IO.sha256(p)}  {p.name}  {p.stat().st_size} bytes\n" for p in sorted(IO.STATS_D.glob("*.json"))))
    fig = {"real_sharpe": [per[c]["sharpe"] for c in ids], "real_constant": [per[c]["constant"] for c in ids],
           "null_sharpe": null["sharpe_all"], "null_seed_maxima": null["seed_maxima_with_trades"],
           "null_n_constant": null["verify"]["n_constant"], "lines": dist["lines"],
           "e_max_200_zero_edge_df": null["expected_max_report"]["E_max_zero_edge_df"]["200"],
           "e_max_200_costed_df": null["expected_max_report"]["E_max_costed_df"]["200"]}
    _write(HERE / "fig" / "fig_data.json", fig)
    print(f"D_stats.json sha256 {sha[:16]}; per_config_full {full_sha[:16]}; {time.time() - t0:.1f} s")
    print(f"funnel alone {fun['alone']} in order {fun['in_order']}")
    print("agreement:", {k: v for k, v in agree.items() if not k.startswith("max_diff")})
    print("max diff vs select36:", {k: f"{v:.1e}" for k, v in agree["max_diff_vs_select"].items()})
    print("max diff vs stats.json:", {k: f"{v:.1e}" for k, v in agree["max_diff_vs_stats_json"].items()})
    print("integrity:", integ)
    print(f"BH q10 {multi['bh_q010_rejections']} q05 {multi['bh_q005_rejections']} Holm {multi['holm_a005_rejections']} "
          f"min p {multi['min_p']:.4f}; PBO {pb['pbo']:.4f}")
    print("null verify:", {k: v for k, v in null["verify"].items() if k != "statistic"})
    rep = null["expected_max_report"]
    print("E max df:", rep["E_max_zero_edge_df"], "costed:", rep["E_max_costed_df"], "check:", rep["check_n20"])
    print("real:", dist["n_at_or_above"], "max", round(dist["real_max"], 4), "corr", round(corr["mean_pairwise_corr"], 4))
    return 0


if __name__ == "__main__":
    sys.exit(main())
