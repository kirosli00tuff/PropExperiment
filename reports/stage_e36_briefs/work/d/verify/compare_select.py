"""VerifyWorker (Stage E.36 Part D4): compare my selection (D/verify_d/my_select.json) with the pipeline's
W/select/P8_select36.json and the registration thresholds W/c1/p7_2_at_N.json. Tolerance: floats 1e-9 relative,
1e-12 absolute; integers, flags, memberships and orders exactly.

Output: D/verify_d/compare_select.json and a summary to stdout.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from statistics import NormalDist

os.nice(10)

import pyarrow.parquet as pq  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO))
from funnel.multiple_comparisons import expected_max_sharpe  # noqa: E402

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = DERIVED / "verify_d"
W = REPO / "reports/stage_e36_briefs/work"
REL, ABS = 1e-9, 1e-12
Z = NormalDist()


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
    return a == b


def quarter_key(date: str) -> str:
    y, m = int(date[:4]), int(date[5:7])
    if m == 12:
        return f"{y}-12"
    if m <= 2:
        return f"{y - 1}-12"
    start = 3 if m <= 5 else 6 if m <= 8 else 9
    return f"{y}-{start:02d}"


def main() -> int:
    with open(OUT / "my_select.json") as fh:
        mine = json.load(fh)
    with open(W / "select/P8_select36.json") as fh:
        pipe = json.load(fh)
    with open(W / "c1/p7_2_at_N.json") as fh:
        c1 = json.load(fh)
    diffs: list[dict] = []
    checked = 0

    def check(item: str, a, b, where: str = "") -> None:
        nonlocal checked
        checked += 1
        if not close(a, b):
            diffs.append({"item": item, "where": where, "mine": a, "pipeline": b})

    # thresholds
    lib, frm = mine["thresholds"]["library"], mine["thresholds"]["formula"]
    sr0_test_lib = expected_max_sharpe(1038, 1.0 / 869)
    for name, a, b in [("n_trials", 1038, pipe["n_trials"]), ("t_disc", 796, pipe["t_disc"]),
                       ("b_test (P8 file)", lib["b_test"], pipe["b_test"]),
                       ("c1 n", 1038, c1["n"]), ("c1 t_disc", 796, c1["t_disc"]), ("c1 t_test", 870, c1["t_test"]),
                       ("c1 sr0_disc", lib["SR0"], c1["sr0_disc"]), ("c1 sr0_test", sr0_test_lib, c1["sr0_test"]),
                       ("c1 g3", lib["G3"], c1["g3"]), ("c1 t_bar", lib["t_bar"], c1["t_bar"]),
                       ("c1 dsr_test_sharpe", lib["dsr_test"], c1["dsr_test_sharpe"]), ("c1 b_test", lib["b_test"], c1["b_test"]),
                       ("c1 g4", lib["G4"], c1["g4"]), ("c1 binding", lib["binding"], c1["binding"]),
                       ("c1 sr80_test", lib["SR80_test"], c1["sr80_test"]), ("c1 sr80_disc", lib["SR80_disc"], c1["sr80_disc"])]:
        check(name, a, b, "thresholds")
    formula_vs_library = {k: {"library": lib[k], "formula": frm[k], "abs_diff": abs(lib[k] - frm[k]),
                              "within_tol": close(frm[k], lib[k])} for k in frm}
    # funnel
    for g in ("G1", "G2", "G3", "G4", "G5"):
        check(f"funnel alone {g}", mine["funnel_alone"][g], pipe["funnel"]["alone"][g], "funnel")
    order_keys = {"G1": "G1", "G2": "G1..G2", "G3": "G1..G3", "G4": "G1..G4", "G5": "G1..G5"}
    for g, pk in order_keys.items():
        check(f"funnel in order {pk}", mine["funnel_in_order"][g], pipe["funnel"]["in_order"][pk], "funnel")
    check("funnel failed_configs", 0, pipe["funnel"]["failed_configs"], "funnel")
    check("funnel n_configs", 200, pipe["funnel"]["n_configs"], "funnel")
    # per configuration
    my_cfg = {row["config"]: row for row in mine["ranking"]}
    my_per = mine["per_config"]
    pipe_cfg = {c["config"]: c for c in pipe["configs"]}
    check("config id set", sorted(my_cfg), sorted(pipe_cfg), "configs")
    for cid in sorted(my_cfg):
        m, p, g = my_cfg[cid], pipe_cfg[cid], my_per[cid]
        w = cid
        for k in ("mean", "sd", "skew", "kurtosis", "sharpe", "n"):
            check(f"moments.{k}", m[k] if k != "sharpe" else m["SR_d"], p["moments"][k], w) if k != "n" else check("moments.n", 796, p["moments"]["n"], w)
        check("sharpe", m["SR_d"], p["sharpe"], w)
        check("t", m["t"], p["t"], w)
        check("trade_count", m["trades"], p["trade_count"], w)
        check("trades_per_date", m["trades_per_date"], p["trades_per_date"], w)
        check("mean_net_per_trade", m["mean_net"], p["mean_net_per_trade"], w)
        check("share_dates_with_trade", m["share_dates"], p["share_dates_with_trade"], w)
        check("dates_with_trade", round(m["share_dates"] * 796), p["dates_with_trade"], w)
        check("total_net", g["G5"]["b_total_net"], p["total_net"], w)
        check("dsr", g["G3"]["DSR_library"], p["dsr"], w)
        check("se", g["G4"]["se"], p["se"], w)
        check("sr_lower", g["G4"]["lower"], p["sr_lower"], w)
        check("constant", m["sd"] <= 0, p["constant"], w)
        check("defined", True, p["defined"], w)
        check("failed", False, p["failed"], w)
        for gate in ("G1", "G2", "G3", "G4", "G5"):
            check(f"gate {gate}", m[gate], p["gates"][gate], w)
        check("passes_all", m["pass_all"], p["passes_all"], w)
        g5 = p["g5"]
        check("g5.a", g["G5"]["a_pass"], g5["a"], w)
        check("g5.b", g["G5"]["b_pass"], g5["b"], w)
        check("g5.c", g["G5"]["c_pass"], g5["c"], w)
        check("g5.d", g["G5"]["d_pass"], g5["d"], w)
        check("g5.quarters_positive", g["G5"]["a_quarters_positive"], g5["quarters_positive"], w)
        check("g5.n_quarters", g["G5"]["a_n_quarters"], g5["n_quarters"], w)
        check("g5.total", g["G5"]["b_total_net"], g5["total"], w)
        check("g5.max_month_sum", g["G5"]["b_max_month_net"], g5["max_month_sum"], w)
        check("g5.max_month_share", g["G5"]["b_max_month_share"], g5["max_month_share"], w)
        check("g5.min_lomo_t", g["G5"]["c_lomo_t_min"], g5["min_lomo_t"], w)
        check("g5.lomo_undefined", sum(1 for v in g["G5"]["c_lomo_t"].values() if v is None), g5["lomo_undefined"], w)
        terc_mine = [g["G5"]["d_tercile_means"][k] for k in ("1", "2", "3")]
        check("g5.tercile_means", terc_mine, g5["tercile_means"], w) if len(g5["tercile_means"]) != 3 else [
            check(f"g5.tercile_means[{i}]", terc_mine[i], g5["tercile_means"][i], w) for i in range(3)]
        # quarter means from my daily series
        t = pq.read_table(OUT / cid / "my_daily.parquet")
        dates, x = t.column("date").to_pylist(), t.column("X_D").to_pylist()
        qsum, qn = {}, {}
        for d, v in zip(dates, x):
            q = quarter_key(d)
            qsum[q] = qsum.get(q, 0.0) + v
            qn[q] = qn.get(q, 0) + 1
        check("g5.quarter_means keys", sorted(qsum), sorted(g5["quarter_means"]), w)
        for q in sorted(set(qsum) & set(g5["quarter_means"])):
            check(f"g5.quarter_means.{q}", qsum[q] / qn[q], g5["quarter_means"][q], w)
    # rankings and walks
    check("ranking_all (200, order)", [r["config"] for r in mine["ranking"]], pipe["ranking_all"], "ranking")
    my_pass_order = [r["config"] for r in mine["ranking"] if r["pass_all"]]
    check("ranking_pass", my_pass_order, pipe["ranking_pass"], "ranking")
    check("tier_a", mine["tier_a"], pipe["tier_a"], "walks")
    check("tier_a_log length", len(mine["tier_a_detail"]), len(pipe["tier_a_log"]), "walks")
    check("tier_b_reading", mine["tier_b_reading"], pipe["tier_b_reading"], "walks")
    check("tier_b", mine["tier_b"], pipe["tier_b"], "walks")
    cont, rest = pipe["tier_b_detail"]["continue"], pipe["tier_b_detail"]["restart"]
    check("tier_b continue.tier_b", mine["tier_b"], cont["tier_b"], "walks")
    check("tier_b continue.start_position", mine["tier_b_start_position"], cont["start_position"], "walks")
    check("tier_b continue.filled", bool(mine["tier_b_fill"]), bool(cont["filled"]), "walks")
    check("tier_b restart.tier_b", mine["tier_b_restart_variant"]["tier_b"], rest["tier_b"], "walks")
    check("best_config", mine["ranking"][0]["config"], pipe["best_config"], "walks")
    check("best_sharpe", mine["ranking"][0]["SR_d"], pipe["best_sharpe"], "walks")
    pipe_walk = {"continue_walked": cont.get("walked"), "continue_log_len": len(cont.get("log", [])) if isinstance(cont.get("log"), list) else cont.get("log"),
                 "continue_fill_correlations": cont.get("fill_correlations"), "restart_start_position": rest.get("start_position")}
    # reports (never gates)
    rep = pipe["reports"]
    check("report bh_q010 bh_rejected", mine["reports_not_gates"]["bh_q010"]["bh_rejects"], rep["bh_q010"]["bh_rejected"], "reports")
    check("report bh_q010 holm_rejected", mine["reports_not_gates"]["bh_q010"]["holm_rejects"], rep["bh_q010"]["holm_rejected"], "reports")
    check("report bh_q010 q", 0.10, rep["bh_q010"]["q"], "reports")
    check("report bh_q010 m", 200, rep["bh_q010"]["m"], "reports")
    check("report bh_holm (q 0.05) bh_rejected", mine["reports_not_gates"]["bh_q005"]["bh_rejects"], rep["bh_holm"]["bh_rejected"], "reports")
    check("report bh_holm (q 0.05) holm_rejected", mine["reports_not_gates"]["bh_q005"]["holm_rejects"], rep["bh_holm"]["holm_rejected"], "reports")
    check("report bh_holm q", 0.05, rep["bh_holm"]["q"], "reports")
    my_min_p = min(1.0 - Z.cdf(r["t"]) if r["t"] is not None else 1.0 for r in mine["ranking"])
    check("report min_p", my_min_p, rep["bh_q010"]["min_p"], "reports")
    pv = rep["bh_q010"].get("p_values")
    if isinstance(pv, dict):
        for r in mine["ranking"]:
            if r["config"] in pv:
                check("report p_value", 1.0 - Z.cdf(r["t"]) if r["t"] is not None else 1.0, pv[r["config"]], r["config"])
    my_pbo = mine["reports_not_gates"]["pbo"]
    for k in ("pbo", "n_splits", "n_strategies", "n_days", "block_days", "degenerate", "winner_mean_oos_ticks_per_micro", "p_winner_positive_oos"):
        check(f"report pbo.{k}", my_pbo.get(k), rep["pbo"].get(k), "reports")
    by_c = sum(1.0 / j for j in range(1, 201))
    ref_mine = {"N": 1038, "m": 200, "bh_rank1": Z.inv_cdf(1 - 0.05 / 200), "bonferroni_holm_step1_m": Z.inv_cdf(1 - 0.05 / 200),
                "bonferroni_at_N": Z.inv_cdf(1 - 0.05 / 1038), "by_c_m": by_c, "by_rank1": Z.inv_cdf(1 - 0.05 / (200 * by_c)), "hlz_t": 3.0,
                "test_holm_K9": {"1": Z.inv_cdf(1 - 0.05 / 9), "2": Z.inv_cdf(1 - 0.05 / 8), "3": Z.inv_cdf(1 - 0.05 / 7)}}
    for k, v in ref_mine.items():
        if isinstance(v, dict):
            for kk, vv in v.items():
                check(f"report reference_thresholds.{k}.{kk}", vv, rep["reference_thresholds"][k][kk], "reports")
        else:
            check(f"report reference_thresholds.{k}", v, rep["reference_thresholds"][k], "reports")
    result = {"checked": checked, "n_differences": len(diffs), "differences": diffs,
              "formula_vs_library_thresholds": formula_vs_library, "pipeline_tier_b_walk_fields": pipe_walk,
              "pipeline_strict": pipe.get("strict")}
    with open(OUT / "compare_select.json", "w") as fh:
        json.dump(result, fh, indent=1, default=str)
    print(f"checked {checked} items; differences {len(diffs)}")
    for d in diffs[:40]:
        print("  DIFF", d)
    print("formula vs library thresholds:", {k: f"{v['abs_diff']:.2e}" + ("" if v["within_tol"] else " OUT") for k, v in formula_vs_library.items()})
    print("pipeline tier B walk fields:", pipe_walk)
    return 0


if __name__ == "__main__":
    sys.exit(main())
