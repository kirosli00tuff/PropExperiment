"""Stage E.36 Part D: writes W/d/D_stats.md and W/d/selection_table_200.md from W/d/D_stats.json and P8_select36.json.

Written fresh for E.36 (E.33c's make_md.py was not opened; its sha256 is in SOURCES.sha256 for the record). Every number
is read from the JSON files at run time; only protocol text and labels are typed here. Reports, never gates; no verdict
and no closing sentence (both belong to the lead).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dstats_io as IO  # noqa: E402

SRC_SEL = "reports/stage_e36_briefs/work/select/P8_select36.json"
SRC_STATS = "derived/e36/search/<cid>/stats.json"
SRC_DAILY = "derived/e36/search/<cid>/daily.parquet"
SRC_TRADES = "derived/e36/search/<cid>/trades.parquet"
SRC_P7 = "reports/stage_e36_briefs/work/c1/p7_2_at_N.json"
SRC_NULL = "derived/e36/proofs/seed1..seed20/search/<cid>/daily.parquet"


def f(v, d: int = 4) -> str:
    if v is None:
        return "-"
    return f"{v:.{d}f}"


def sci(v) -> str:
    if v is None:
        return "-"
    return f"{v:.2e}" if abs(v) < 1e-3 and v != 0 else f"{v:.4f}"


def yn(v) -> str:
    return "Y" if v else "N"


SET_ORDER = ("S_crush", "S_prop", "S_book", "S_pool")      # P8's set index


def detail(v) -> str:
    """A check's detail: text as it is, a per-set mapping in the protocol's set order."""
    if isinstance(v, dict):
        return "; ".join(f"{k}: {v[k]}" for k in SET_ORDER if k in v)
    return str(v)


def table(head: list, rows: list) -> list:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(str(c) for c in r) + " |" for r in rows)]


def now() -> str:
    return subprocess.run(["date", "+%F %T %Z"], capture_output=True, text=True, check=True).stdout.strip()


# ---------------------------------------------------------------- selection_table_200.md
def selection_table(sel: dict, stats: dict, sha: str) -> list:
    rows_by_id = {c["config"]: c for c in sel["configs"]}
    agree = stats["agreement_with_select36"]
    out = ["# Stage E.36 selection table: all 200 configurations in P8's total order", "",
           f"Written {now()} by reports/stage_e36_briefs/work/d/stats/make_md.py. Values as select36 wrote them: "
           f"{SRC_SEL} (sha256 {sha}). Independent recomputation from daily.parquet: flags equal on all 200 "
           f"({len(agree['configs_with_gate_mismatch'])} configurations with a gate mismatch), order equal "
           f"({agree['ranking_all_equal']}); W/d/D_stats.md section 1.2.",
           "",
           "[quote removed: 16 words]"
           "[quote removed: 18 words]"
           "[quote removed: 23 words]"
           "[quote removed: 21 words]", ""]
    head = ["rank", "id", "set", "label", "model", "SR_d", "se", "SR_d - se", "t", "DSR", "trades", "trades/date",
            "dates share", "mean net", "G1", "G2", "G3", "G4", "G5"]
    rows = []
    for i, cid in enumerate(sel["ranking_all"], 1):
        c = rows_by_id[cid]
        g = c["gates"]
        rows.append([i, cid, stats["configs"][cid]["set_name"], c["label"], c["family"], f(c["sharpe"]), f(c["se"]),
                     f(c["sr_lower"]), f(c["t"], 3), sci(c["dsr"]), c["trade_count"], f(c["trades_per_date"], 3),
                     f(c["share_dates_with_trade"], 3), f(c["mean_net_per_trade"], 3), yn(g["G1"]), yn(g["G2"]),
                     yn(g["G3"]), yn(g["G4"]), yn(g["G5"])])
    return out + table(head, rows) + [""]


# ---------------------------------------------------------------- D_stats.md sections
def sec_inputs(d: dict) -> list:
    i = d["inputs"]
    pv = i["stats_json_provenance"]
    t = d["thresholds"]
    return ["## 0. Inputs", "",
            *table(["item", "value"], [
                ["protocol v1.1 sha256 (checked against reports/stage_e36_zl_protocol_v1.1.sha256)", i["protocol_sha256"]],
                ["readings sha256", i["readings_sha256"]],
                ["P8_select36.json sha256 (checked against its .sha256 file)", i["select_json_sha256"]],
                [f"{SRC_P7} sha256", i["p7_json_sha256"]],
                ["reports/stage_e36_briefs/work/B5_proofs.md sha256", i["b5_md_sha256"]],
                ["registry current_n()", i["registry_current_n"]],
                ["OOF dates", f"{i['n_dates']}, {i['first_date']} .. {i['last_date']}; every date inside the discovery window"],
                ["feature store, label store", f"{i['feature_sha']}, {i['label_sha']}"],
                ["stats.json provenance over the 200", f"feat_sha {pv['values']['feat_sha']}, label_sha {pv['values']['label_sha']}, "
                 f"pipeline_sha {pv['values']['pipeline_sha']}, tables_fingerprint (one per label, checked) {pv['values']['tables_fingerprint']}, "
                 f"n_dates {pv['values']['n_dates']}, failed {pv['values']['failed']}; fold sizes {pv['per_fold_n_dates']}"],
                ["daily and trades sha256 of every configuration", f"{i['inputs_manifest']} (sha256 {i['inputs_manifest_sha256']})"],
            ]), "",
            f"Thresholds at N {t['n']} (source {SRC_P7}): SR0 {t['sr0_disc']:.4f}; G3 {t['g3']:.4f}; b_test {t['b_test']:.6f}; "
            f"G4 = binding {t['binding']:.4f}; SR80_test {t['sr80_test']:.4f}; SR80 discovery {t['sr80_disc']:.4f}; "
            f"T_disc {t['t_disc']}, T_test {t['t_test']}.", ""]


def sec_d1(d: dict) -> list:
    s, a, fun, m, p = d["selection_as_written"], d["agreement_with_select36"], d["funnel"], d["multiple_comparisons"], d["pbo"]
    integ, g5, cnt = d["trade_integrity"], d["g5_counts"], d["counts"]
    maxsel = a["max_diff_vs_select"]
    maxst = a["max_diff_vs_stats_json"]
    sf = s["funnel"]
    out = ["## 1. D1: P8 on all 200", "",
           "### 1.1 The funnel, as select36 wrote it and as recomputed", "",
           *table(["gate", "alone (select36)", "alone (recomputed)", "in order (select36)", "in order (recomputed)"],
                  [[g, sf["alone"][g], fun["alone"][g], sf["in_order"]["G1" if g == "G1" else f"G1..{g}"],
                    fun["in_order"]["G1" if g == "G1" else f"G1..{g}"]] for g in ("G1", "G2", "G3", "G4", "G5")]),
           "", f"Failed configurations: {sf['failed_configs']} of {sf['n_configs']}. Source: {SRC_SEL} and {SRC_DAILY}.", "",
           "### 1.2 Agreement of the recomputation with select36 and with the search output", "",
           *table(["check", "result"], [
               ["G1..G5 flags, 200 configurations", f"{len(a['configs_with_gate_mismatch'])} with a mismatch"],
               ["G5 parts a..d", f"{len(a['configs_with_g5_part_mismatch'])} with a mismatch"],
               ["order of all 200 (P8's total order)", f"equal: {a['ranking_all_equal']}; first difference {a['first_rank_difference']}"],
               ["funnel alone and in order", f"equal: {a['funnel_equal']}"],
               ["[quote removed: 18 words]",
                f"{max(maxsel.values()):.1e}"],
               ["[quote removed: 18 words]",
                f"{max(maxst.values()):.1e}"],
               ["one-sided p, largest difference", f"{a['p_values_max_diff']:.1e}"],
               ["BH q 0.10, BH q 0.05, Holm counts", f"equal: {a['bh_q010_equal']}, {a['bh_q005_equal']}, {a['holm_equal']}"],
               ["PBO fields", f"equal: {a['pbo_equal']}"],
               [f"trades.parquet against daily.parquet, {integ['n_trades_total']} trades pooled over the 200",
                f"largest daily sum difference {integ['max_sum_diff']:.1e}; largest daily count difference {integ['max_count_diff']}; "
                f"trade dates outside the series {integ['dates_outside_series']}"],
               ["net + 0.880 on a whole number of ZL ticks (fee check)", f"{integ['n_gross_not_integer_ticks']} trades off"],
           ]), "",
           "No disagreement with select36. The gate code is this worker's (W/d/stats/dstats_lib.py, from the protocol text); "
           "moments(), t_stat(), deflated_sharpe_ratio() and pbo() are the program's functions in both, so an error inside "
           "those functions would not show here.", "",
           "### 1.3 Mean net per trade, trade counts, DSR", "",
           "[quote removed: 30 words]", "",
           f"Over the {int(cnt['mean_net_with_trades']['n'])} configurations with trades: mean net per trade min {cnt['mean_net_with_trades']['q0']:.3f}, "
           f"median {cnt['mean_net_with_trades']['q0.5']:.3f}, max {cnt['mean_net_with_trades']['q1']:.3f} ticks; {cnt['n_mean_net_gt_0']} above 0. "
           f"DSR at N 1038, per configuration, in W/d/selection_table_200.md; G3 passes {fun['alone']['G3']}. "
           f"Largest DSR {max(c['dsr'] for c in d['configs'].values() if c['dsr'] is not None):.4f}. Source: {SRC_DAILY}, {SRC_TRADES}.", "",
           *table(["label", "configs", "never trade", "trades pooled", "trades min (with trades)", "median (with trades)", "max", "G1", "G2", "SR_d > 0"],
                  [[lab, r["n_configs"], r["n_never_trade"], r["trades_pooled"], r["trades_min"], r["trades_median"], r["trades_max"],
                    r["n_G1"], r["n_G2"], r["n_sharpe_gt_0"]] for lab, r in cnt["per_label"].items()]), "",
           f"G1 passers ({cnt['g1_passers']['n']}): largest mean net {cnt['g1_passers']['max_mean_net']:.3f} ticks ({cnt['g1_passers']['max_mean_net_config']}), "
           f"[quote removed: 21 words]", "",
           *table(["id", "trades", "dates with a trade", "mean net", "SR_d", "t", "G1"],
                  [[c, r["trade_count"], r["dates_with_trade"], f(r["mean_net_per_trade"], 3), f(r["sharpe"]), f(r["t"], 3), yn(r["G1"])]
                   for c, r in sorted(cnt["g2_passers"].items(), key=lambda kv: -kv[1]["mean_net_per_trade"])]), "",
           "### 1.4 BH and Holm (reports, never gates; P6, E.32 P8 line 744)", "",
           f"m = {m['m']} one-sided p-values of the OOF daily t ({m['reading']}). Smallest p {m['min_p']:.4f} ({m['min_p_config']}). "
           f"p below 0.10: {m['n_p_below_0.10']}; below 0.05: {m['n_p_below_0.05']}.", "",
           *table(["procedure", "level", "rejections", "first step: line, p_(1) / line", "smallest p_(k) / line over all ranks (rank k)"], [
               ["Benjamini-Hochberg (P6)", "q = 0.10", m["bh_q010_rejections"], f"{0.10 / m['m']:.6f}, {m['min_p'] / (0.10 / m['m']):.1f}",
                f"{m['bh_q010_closest']['ratio_p_to_line']:.1f} (k = {m['bh_q010_closest']['rank']})"],
               ["Benjamini-Hochberg (E.33's level, beside it)", "q = 0.05", m["bh_q005_rejections"], f"{0.05 / m['m']:.6f}, {m['min_p'] / (0.05 / m['m']):.1f}",
                f"{m['bh_q005_closest']['ratio_p_to_line']:.1f} (k = {m['bh_q005_closest']['rank']})"],
               ["Holm (reference)", "alpha 0.05", m["holm_a005_rejections"], f"{0.05 / m['m']:.6f}, {m['min_p'] / (0.05 / m['m']):.1f}", "-"],
               ["Holm (reference)", "alpha 0.10", m["holm_a010_rejections"], f"{0.10 / m['m']:.6f}, {m['min_p'] / (0.10 / m['m']):.1f}", "-"],
           ]), "", "[quote removed: 22 words]", "",
           f"Source: {SRC_DAILY}; {SRC_SEL} reports.bh_q010 and reports.bh_holm.", "",
           "### 1.5 Discovery PBO (P6.3; screening.stage_e_verdict.pbo; a report, not a gate)", "",
           *table(["item", "value"], [
               ["PBO", f"{p['pbo']:.4f}"],
               ["null band the protocol quotes", f"about {p['null_band_quoted'][0]}-{p['null_band_quoted'][1]} for a null search on 39 months ({p['null_band_source']})"],
               ["strategies, dates", f"{p['n_strategies']} ({p['strategies']}); {p['n_days']} dates"],
               ["blocks", f"8 of {p['block_days']} dates (n_days // 8); {len(p['unused_tail_dates'])} tail dates unused: {p['unused_tail_dates']}"],
               ["splits, degenerate", f"{p['n_splits']}, {p['degenerate']}"],
               ["IS winner's mean OOS net", f"{p['winner_mean_oos_ticks_per_micro']:.2f} ticks over {p['oos_dates_per_split']} dates, {p['mean_oos_per_date']:.3f} ticks a date"],
               ["share of splits with the IS winner's OOS net > 0", f"{p['p_winner_positive_oos']:.4f}"],
           ]), "", f"Unit: {p['unit_note']}. Source: {SRC_DAILY}; equal to {SRC_SEL} reports.pbo.", "",
           "### 1.6 G5's parts and the largest month's share", "",
           *table(["part", "rule", "passing alone"], [
               ["a", f"mean daily net > 0 in at least 9 of {g5['n_quarters']} quarters", g5["a_alone"]],
               ["b", "total net > 0 and no month above 25% of the total", g5["b_alone"]],
               ["c", f"leave-one-month-out t >= 2.5 for each of {g5['n_months']} months", g5["c_alone"]],
               ["d", "mean daily net > 0 in each sigma_ZL tercile", g5["d_alone"]],
           ]), "",
           f"[quote removed: 31 words]"
           f"min {g5['largest_month_share_where_total_positive']['q0']:.3f}, median {g5['largest_month_share_where_total_positive']['q0.5']:.3f}, "
           f"max {g5['largest_month_share_where_total_positive']['q1']:.3f}. Most quarters positive {g5['max_quarters_positive']}. "
           f"Largest minimum leave-one-month-out t {g5['max_min_lomo_t']:.3f}. Per configuration: W/d/D_stats.json configs.<id>.g5. Source: {SRC_DAILY}, "
           "features/bf1ff5ecb006/_day (sigma_zl).", "",
           "### 1.7 Tier A and Tier B, as select36 wrote them", "",
           f"[quote removed: 17 words]"
           f"[quote removed: 29 words]"
           f"Passing all gates: {len(s['ranking_pass'])}. Best by SR_d, gates ignored: {s['best_config']} at {s['best_sharpe']:.4f}. Source: {SRC_SEL}.", ""]
    return out


def _row_label(lab: str, s: dict) -> list:
    return [lab, s["n"], f(s.get("mean")), f(s.get("sd")), f(s.get("q0.05")), f(s.get("q0.5")), f(s.get("q0.95")), f(s.get("q1"))]


def sec_d3(d: dict) -> list:
    n, r = d["null"], d["real_distribution"]
    v, e = n["verify"], n["expected_max_report"]
    head = ["series", "n", "mean", "SD", "q05", "median", "q95", "max"]
    rows = [_row_label("real, all 200", r["summary_all"]), _row_label("real, with trades", r["summary_with_trades"]),
            _row_label("real, S_pool x {F15, T30} (the null's own grid), all", r["summary_like_for_like_all"]),
            _row_label("real, S_pool x {F15, T30}, with trades", r["summary_like_for_like_with_trades"]),
            _row_label("null per-configuration, all (no-trade at 0)", n["summary"]["per_config_all"]),
            _row_label("null per-configuration, with trades", n["summary"]["per_config_with_trades"])]
    for lab in ("F15", "T30"):
        rows.append(_row_label(f"null {lab}, all", n["summary"]["per_label"][lab]["all"]))
        rows.append(_row_label(f"null {lab}, with trades", n["summary"]["per_label"][lab]["with_trades"]))
    for lab, s in r["summary_per_label"].items():
        rows.append(_row_label(f"real {lab}, all", s["all"]))
        rows.append(_row_label(f"real {lab}, with trades", s["with_trades"]))
    rows.append(_row_label("null per-seed maxima over 20 configurations, among those that traded", n["summary"]["seed_maxima_with_trades"]))
    rows.append(_row_label("null per-seed maxima over 20 configurations, no-trade series at 0", n["summary"]["seed_maxima_all_constants_at_0"]))
    z, cz, c = e["E_max_zero_edge_df"], e["E_max_zero_edge"], e["check_n20"]
    if not all(c[k] > c["observed_mean_of_seed_maxima"] for k in ("A_all_common_sd", "B_traded_common_sd", "C_traded_own_sd")):
        raise SystemExit("the n = 20 check's sentence no longer holds: rewrite it")
    return ["## 2. D3: the 200 real SR_d beside B5's null", "",
            "[quote removed: 30 words]", "",
            *table(head, rows), "",
            f"Lines (source {SRC_P7}): SR0 {r['lines']['SR0']:.4f}, G3 {r['lines']['G3']:.4f}, binding {r['lines']['binding']:.4f}. Real SR_d at or above: "
            f"SR0 {r['n_at_or_above']['SR0']}, G3 {r['n_at_or_above']['G3']}, binding {r['n_at_or_above']['binding']}. Real maximum {r['real_max']:.4f}. "
            f"[quote removed: 16 words]"
            f"Real SR_d above 0: {r['n_above_zero']}; above the null's q95 {r['null_q95_all']:.4f} (all): {r['n_above_null_q95_all']}; "
            f"above the null's q95 {r['null_q95_with_trades']:.4f} (with trades, real with trades): {r['n_above_null_q95_with_trades']}; "
            f"above the largest of the 400 ({r['null_max_of_400']:.4f}): {r['n_above_null_max_of_400']}. Source: {SRC_DAILY}, {SRC_NULL}.", "",
            "### 2.1 The null, verified from B5_proofs.md and the files", "",
            *table(["check", "result"], [
                ["seeds, configurations, series", f"{v['n_seeds']} x {v['n_configs']} = {v['n_series']}"],
                ["grid S_pool x {F15, T30} x 10 points", v["configs_are_S_pool_x_F15_T30"]],
                ["dates of every series equal the real 796 OOF dates (the loader refuses otherwise)", v["dates_equal_real_oof"]],
                ["statistic", v["statistic"]],
                ["no-trade series, series with trades", f"{v['n_constant']}, {v['n_with_trades']}"],
                ["never trades in any seed", ", ".join(e["never_traded_configs"]) or "none"],
                ["best configuration and SR_d per seed against B5's null table", f"{v['b5_best_agree_seeds']} of {v['n_seeds']} agree"],
                ["centred SD against B5 line 41 (printed values)", f"reproduced: {v['b5_spreads_reproduced']}; {v['b5_spreads_printed']}"],
                ["SR_d against each seed's stats.json, largest difference", f"{v['max_abs_diff_sharpe_vs_stats_json']:.1e}"],
                ["trades per series with trades: min, median, max", f"{n['summary']['trades_per_series_with_trades']['q0']:.0f}, {n['summary']['trades_per_series_with_trades']['q0.5']:.0f}, {n['summary']['trades_per_series_with_trades']['q1']:.0f}"],
            ]), "",
            "### 2.2 Expected null maximum (a report, not a gate)", "",
            f"Method: {e['method']}", "",
            *table(["n", "zero edge, sigma_c", "zero edge, sigma_c,df", "costed null, sigma_c,df"],
                   [[k, f(cz[k]), f(z[k]), f(e["E_max_costed_df"].get(k)) if k in e["E_max_costed_df"] else "-"] for k in ("20", "200", "1038")]), "",
            f"sigma_c {e['sigma_c']:.4f}, sigma_c,df {e['sigma_c_df']:.4f}; 1/sqrt(795) = {1 / 795 ** 0.5:.4f}.", "",
            f"Check: {e['check_method']}", "",
            *table(["construction", "E[max over 20]", "minus observed, in observed SEs"], [
                ["observed mean of the 20 per-seed maxima (SE " + f"{c['observed_se']:.4f})", f(c["observed_mean_of_seed_maxima"]), "-"],
                ["A: all 20 means, common sigma_c,df", f(c["A_all_common_sd"]), f((c["A_all_common_sd"] - c["observed_mean_of_seed_maxima"]) / c["observed_se"], 2)],
                ["B: without the never-trading configuration, common sigma_c,df", f(c["B_traded_common_sd"]), f(c["B_minus_observed_in_se"], 2)],
                ["C: as B, each configuration's own SD", f(c["C_traded_own_sd"]), f(c["C_minus_observed_in_se"], 2)],
            ]), "",
            f"[quote removed: 35 words]"
            f"[quote removed: 16 words]"
            f"Caveats: {'; '.join(e['caveats'])}.", ""]


def _top10_tables(d: dict) -> list:
    top = dict(sorted(d["top10"].items(), key=lambda kv: kv[1]["rank"]))
    ids = list(top)
    n_g1 = sum(1 for t in top.values() if t["gates"]["G1"])
    counts = sorted(t["trade_count"] for t in top.values())
    a = [[t["rank"], c, t["set_name"], t["label"], t["family"], f(t["moments"]["mean"], 3), f(t["moments"]["sd"], 3), f(t["moments"]["sharpe"]),
          f(t["moments"]["skew"], 2), f(t["moments"]["kurtosis"], 1), f(t["t"], 3), t["trade_count"], f(t["trades_per_date"], 3),
          f(t["mean_net_per_trade"], 3), f(t["p62"]["hit_rate"], 3), f(t["share_dates_with_trade"], 3)] for c, t in top.items()]
    b = [[c, sci(t["dsr"]), f(t["se"]), f(t["sr_lower"]), "".join(yn(t["gates"][g]) for g in ("G1", "G2", "G3", "G4", "G5")),
          "".join(yn(t["g5"][p]) for p in "abcd"), t["g5"]["quarters_positive"], f(t["g5"]["max_month_share"], 3), t["g5"]["max_month"], f(t["g5"]["min_lomo_t"], 3),
          " / ".join(f(v, 3) for v in t["g5"]["tercile_means"])] for c, t in top.items()]
    ro = [[c, f(t["reported_only"]["rho_chosen_ev_net_rows"], 4), f(t["reported_only"]["rho_chosen_ev_net_trades"], 4), t["reported_only"]["n_rows"],
           f(t["reported_only"]["mid_sign_hit_rate"], 4), t["reported_only"]["mid_sign"]["n_used"], f(t["reported_only"]["top_decile_mean_net"], 3), t["reported_only"]["top_decile_n"]]
          for c, t in top.items()]
    folds = [[c, *[f(t["p62"]["per_fold_sums"][k], 1) for k in sorted(t["p62"]["per_fold_sums"])]] for c, t in top.items()]
    quarters = sorted(top[ids[0]]["p62"]["per_quarter"])
    months = sorted(top[ids[0]]["p62"]["per_month_sums"])
    qrows = [[q, *[f(top[c]["p62"]["per_quarter"][q]["sum"], 1) for c in ids]] for q in quarters]
    mrows = [[m, *[f(top[c]["p62"]["per_month_sums"][m]["sum"], 1) for c in ids]] for m in months]
    short = [c.replace("E36-", "") for c in ids]
    return [f"[quote removed: 24 words]", "",
            "#### Moments and trades (P6.2; moments() and t_stat())", "",
            *table(["rank", "id", "set", "label", "model", "mean", "SD", "SR_d", "skew", "raw kurt", "t", "trades", "trades/date", "mean net", "hit rate", "dates share"], a), "",
            f"Source: {SRC_DAILY}, {SRC_TRADES}; equal to {SRC_STATS}.", "",
            "#### DSR, G4 and G5", "",
            *table(["id", "DSR", "se", "SR_d - se", "G1..G5", "G5 a..d", "quarters > 0", "largest month share", "largest month", "min LOMO t", "tercile means (low / mid / high sigma_ZL)"], b), "",
            f"Source: {SRC_DAILY}, features/bf1ff5ecb006/_day (sigma_zl); equal to {SRC_SEL}.", "",
            "[quote removed: 17 words]", "",
            *table(["id", "rho, all OOF rows", "rho, trades", "rows", "mid-sign hit rate", "trades used", "top-decile mean net", "top-decile rows"], ro), "",
            f"Source: {SRC_STATS} reported_only.", "",
            f"Fold, quarter and month sums below: {SRC_DAILY}; equal to {SRC_STATS}.", "",
            "#### Per-fold sums (ticks)", "", *table(["id", "1", "2", "3", "4", "5", "6"], folds), "",
            "#### Per-quarter sums (ticks; quarters named by first month)", "", *table(["quarter", *short], qrows), "",
            "#### Per-month sums (ticks)", "", *table(["month", *short], mrows), ""]


def sec_p105(d: dict) -> list:
    m, lt, fam, fun = d["mde"], d["lt11"], d["families"], d["funnel"]
    out = ["## 3. P10.5's numeric items", "",
           "### (a) The funnel", "",
           f"Alone: {fun['alone']}. In order: {fun['in_order']}. Section 1.1.", "",
           "### (b) The 10 best by SR_d, with every P6.2 statistic", "", *_top10_tables(d),
           "### (c) The distribution beside the null", "", "Section 2.", "",
           "### (d) The discovery PBO", "", f"{d['pbo']['pbo']:.4f}. Section 1.5.", "",
           "### (e) Minimum detectable net edge per trade at 80% power", "", m["note"], "",
           f"Formula (SR80_test {m['sr80_test']:.4f}, SR80 discovery {m['sr80_discovery']:.4f}; {m['source']}). "
           "[quote removed: 25 words]", "",
           *table(["h", "sigma_h", "trades a date", "e80, test SR80 (ticks)", "e80, discovery SR80 (ticks)"],
                  [[r["h"], f(r["sigma_h"], 2), r["n_per_date"], f(r["e80_test"], 2), f(r["e80_discovery"], 2)]
                   for r in m["formula"]["fh_caps"] + m["formula"]["h30_rows"]]), "",
           "Measured per configuration, by label:", ""]
    rows = []
    for lab, r in m["measured"].items():
        for name in ("test", "discovery"):
            w, g = r[name]["with_trades"], r[name]["g1"]
            rows.append([lab, name, r["n_with_trades"], f(w.get("q0"), 2), f(w.get("q0.25"), 2), f(w.get("q0.5"), 2), r["n_g1"],
                         f(g["min"], 2) if g else "-", f(g["median"], 2) if g else "-", r[name]["n_mean_net_at_or_above"]])
    out += table(["label", "SR80", "with trades", "min", "q25", "median", "G1 passers", "G1 min", "G1 median", "configurations with mean net >= own e80"], rows)
    out += ["", f"[quote removed: 19 words]", "",
            "### (f) F09 flags by construction (LT11), beside the F09 sets", "",
            f"Both files on {lt['oof_dates']} OOF dates and {lt['rows']} rows; violations A {lt['violations']['A']}, B {lt['violations']['B']}. "
            f"A and B agree on every field compared ({lt['agree_all']}: {lt['agree_fields']}). Sources: {lt['source']['A']}, {lt['source']['B']}.", ""]
    rows = []
    for fm, r in lt["families"].items():
        c = r["flag0_rows_by_first_cause"]
        rows.append([fm, f"{r['A']['dates_flag0_all_rows']:.4f}", f"{r['B']['dates_flag0_all_rows']:.4f}", r["flag0_dates"], f"{r['A']['rows_flag0']:.4f}", f"{r['B']['rows_flag0']:.4f}",
                     f"{c['l13_null']} / {c['multi_id_window']} / {c['stale']} / {c['other']}", f"{r['share_rows_named_causes']:.4f}", f"{r['share_rows_other']:.4f}"])
    out += table(["family", "dates share A", "dates share B", "dates", "rows share A", "rows share B", "rows by first cause: l13_null / multi_id / stale / other", "rows share, named causes", "rows share, other"], rows)
    out += ["", lt["cause_note"], "",
            "[quote removed: 34 words]", ""]
    rows = []
    for fm, r in lt["families"].items():
        for lab, s in (("own set", r["own_set_results"]), ("pooled set", r["pooled_set_results"])):
            name = r["own_set"] if lab == "own set" else "S_pool"
            rows.append([fm, name, s["n_configs"], s["n_with_trades"], s["n_G1"], s["n_sharpe_gt_0"], s["best_with_trades"], f(s["best_sharpe"]), f(s["best_t"], 3), s["best_trade_count"], f(s["best_mean_net"], 3)])
    out += table(["family", "set", "configs", "with trades", "G1", "SR_d > 0", "best with trades", "SR_d", "t", "trades", "mean net"], rows)
    out += ["", f"Source of the set columns: {SRC_DAILY}, {SRC_TRADES}.", "", "### (g) Per family: results and the null statement", ""]
    rows = [[n, r["idea_family"], r["n_configs"], r["n_with_trades"], r["n_G1"], r["n_sharpe_gt_0"], r["best_with_trades"], f(r["best_sharpe"]), r["statement"]]
            for n, r in ((k, fam["families"][k]) for k in SET_ORDER)]
    out += table(["set", "P2 idea family", "configs", "with trades", "G1", "SR_d > 0", "best with trades", "SR_d", "null statement"], rows)
    k = fam["k6"]
    out += ["", f"Source of the set columns: {SRC_DAILY}, {SRC_TRADES}; idea families: protocol v1.1 P2 headings.", "", f"[quote removed: 23 words]"
            f"[quote removed: 20 words]", "",
            f"[quote removed: 16 words]", ""]
    for q in fam["quotes"]:
        out.append(f"- Section {q['section']}: \"{q['text']}\" Found verbatim: {q['found_verbatim']}. Check: {q['result']}. {detail(q['detail'])}")
    rows = [[n, r["reference_boot"]["n"], r["reference_boot"]["n_ucb95_below_eps"], r["reference_boot"]["n_power_at_least_0.80"], f(r["reference_boot"]["max_ucb95"], 3), f(r["reference_boot"]["min_power"], 4)]
            for n, r in ((k, fam["families"][k]) for k in SET_ORDER)]
    out += ["", "[quote removed: 30 words]", "",
            *table(["set", "traded configurations", "UCB95 < eps", "power >= 0.80", "largest UCB95 (ticks a day)", "smallest power"], rows), "", f"Method: {fam['boot_reference_method']}", ""]
    return out


def sec_other(d: dict) -> list:
    c, cnt, s = d["correlation"], d["counts"], d["sets"]
    rows = [[n, r["n_configs"], r["n_never_trade"], r["n_sharpe_gt_0"], r["n_G1"], r["n_G2"], r["best_with_trades"], f(r["best_sharpe"]), f(r["best_t"], 3), r["best_trade_count"], f(r["best_mean_net"], 3), f(r["median_sharpe_with_trades"])]
            for n, r in ((k, s[k]) for k in SET_ORDER)]
    return ["## 4. Other counts", "",
            f"Configurations that never trade: {cnt['n_never_trade']} ({', '.join(cnt['never_trade_ids']) or 'none'}). SR_d > 0: {cnt['n_sharpe_gt_0']}.", "",
            f"[quote removed: 21 words]"
            f"largest {c['max_corr']:.4f} ({c['max_pair'][0]}, {c['max_pair'][1]}). Source: {SRC_DAILY}.", "",
            "Best per set (P8's total order among configurations with trades):", "",
            *table(["set", "configs", "never trade", "SR_d > 0", "G1", "G2", "best", "SR_d", "t", "trades", "mean net", "median SR_d, with trades"], rows), "",
            f"Source: {SRC_DAILY}, {SRC_TRADES}.", "",
            "Per-label trade counts: section 1.3.", ""]


def sec_limits(d: dict) -> list:
    return ["## 5. Not done, and limits", "",
            "[quote removed: 49 words]",
            "[quote removed: 27 words]",
            "[quote removed: 30 words]",
            "[quote removed: 43 words]",
            "[quote removed: 23 words]",
            "[quote removed: 33 words]",
            "[quote removed: 24 words]",
            "[quote removed: 25 words]",
            "[quote removed: 28 words]",
            "[quote removed: 25 words]",
            "[quote removed: 26 words]",
            "[quote removed: 39 words]",
            "[quote removed: 39 words]",
            "[quote removed: 51 words]",
            ""]


def main() -> int:
    stats_path = IO.OUT / "D_stats.json"
    d = json.loads(stats_path.read_text())
    sel = json.loads(IO.SELECT_JSON.read_text())
    sha = IO.sha256(IO.SELECT_JSON)
    (IO.OUT / "selection_table_200.md").write_text("\n".join(selection_table(sel, d, sha)))
    md = ["# Stage E.36 Part D statistics (branch N: Tier A empty, K1)", "",
          f"Written {now()} by reports/stage_e36_briefs/work/d/stats/make_md.py from W/d/D_stats.json (sha256 {IO.sha256(stats_path)}). W = reports/stage_e36_briefs/work. "
          "Reports, never gates. Paths starting derived/e36 are under /mnt/large-storage/market_data/PropExperiment/. No verdict here: the lead's.", "",
          *sec_inputs(d), *sec_d1(d), *sec_d3(d), *sec_p105(d), *sec_other(d), *sec_limits(d)]
    (IO.OUT / "D_stats.md").write_text("\n".join(md))
    print(f"D_stats.md {len(md)} blocks; selection_table_200.md {len(sel['ranking_all'])} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
