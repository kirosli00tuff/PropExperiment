"""Render the verification JSONs as markdown tables (tables.md beside this script)."""
from __future__ import annotations

import json
import os

OUT_DIR = "/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e23_briefs/verify"
IDS = ["E23-MEZFh5", "E23-MEZNh5", "E23-MEZBh5", "E23-H6NQh5", "E23-H6NQh20"]


def f(x, d=6):
    if x is None:
        return "-"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        return f"{x:.{d}g}"
    return str(x)


def main() -> None:
    fb = json.load(open(f"{OUT_DIR}/recompute_file_based.json"))
    sp_path = f"{OUT_DIR}/spot_audit.json"
    sp = json.load(open(sp_path)) if os.path.exists(sp_path) else {}
    rows = {r["name"]: r for r in fb["rows"]}
    out = []

    def get(name):
        return rows.get(name, {"run": None, "mine": None, "match": None})

    out.append("### T1. Per trigger-hold statistics (run value / recomputed value / match within 1e-9 relative)\n")
    for case in ("base", "stress"):
        out.append(f"\n**{case} case**\n")
        out.append("[quote removed: 38 words]")
        out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for tid in IDS:
            cells = []
            for key in ("raw/n", "raw/mean", "raw/sd", "raw/sharpe", "raw/t", "raw/t_nw", "alpha/alpha", "alpha/t_nw",
                        "alpha/t_plain", "alpha/p_plain", "alpha/p_nw", "alpha/p_alpha", "alpha/r2"):
                r = get(f"{tid}/{case}/{key}")
                cells.append(f"{f(r['run'])} / {f(r['mine'])} / {'ok' if r['match'] else 'DIFF'}")
            out.append(f"| {tid} | " + " | ".join(cells) + " |")
    out.append("\n### T2. Screen (Holm one-sided 0.05 over five on base p_alpha; survivor rule)\n")
    out.append("[quote removed: 18 words]")
    out.append("|---|---|---|---|")
    for tid in IDS:
        a, b, c = get(f"{tid}/screen/holm_rejects"), get(f"{tid}/screen/t_nw_at_least_2"), get(f"{tid}/screen/sharpe_at_least_0.3")
        out.append(f"| {tid} | {f(a['run'])}/{f(a['mine'])} | {f(b['run'])}/{f(b['mine'])} | {f(c['run'])}/{f(c['mine'])} |")
    s = get("screen/survivors")
    out.append(f"[quote removed: 16 words]")
    out.append("\n### T3. DSR at N 538 and CSCV PBO (descriptive)\n")
    out.append("| quantity | run | mine | match |")
    out.append("|---|---|---|---|")
    for name in ("dsr/n_trials", "dsr/sharpe_variance", "dsr/expected_max_daily_sharpe_under_null", *[f"dsr/{t}" for t in IDS],
                 "pbo/pbo", "pbo/n_splits", "pbo/n_days", "pbo/block_days", "pbo/winner_mean_oos_ticks_per_micro",
                 "pbo/p_winner_positive_oos", "pbo/aligned_dates", "pbo/first", "pbo/last"):
        r = get(name)
        out.append(f"[quote removed: 17 words]")
    out.append("\n### T4. Power table and the W_cf confirmation gate\n")
    out.append("[quote removed: 19 words]")
    out.append("|---|---|---|---|---|---|")
    for tid in IDS:
        for w in ("W_ext", "W_cf"):
            a, b, c, d = (get(f"power/{tid}/{w}/expected_t"), get(f"power/{tid}/{w}/power_gate"),
                          get(f"power/{tid}/{w}/power_holm1"), get(f"power/{tid}/{w}/inconclusive_by_design"))
            out.append(f"| {tid} | {w} | {f(a['run'])}/{f(a['mine'])} | {f(b['run'])}/{f(b['mine'])} | {f(c['run'])}/{f(c['mine'])} | {f(d['run'])}/{f(d['mine'])} |")
    g = fb["w_cf_gate"]
    out.append("[quote removed: 22 words]")
    out.append("[quote removed: 17 words]")
    out.append("|---|---|---|---|---|")
    for s_ in ("1", "2", "3", "4"):
        out.append(f"| {s_} | {f(g[s_]['hurdle'])} | {f(g[s_]['E23-MEZFh5'])} | {f(g[s_]['E23-H6NQh5'])} | {f(g[s_]['all_below_0.2'])} |")
    if sp:
        out.append("\n### T5. Independent re-simulation of the books from the ext2010 stores (spot audit)\n")
        out.append("[quote removed: 51 words]")
        out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for root in ("ZF", "ZN", "ZB", "NQ"):
            if root not in sp:
                continue
            for tid, t in sp[root]["trigger_holds"].items():
                b, s_ = t["series_compare"]["base"], t["series_compare"]["stress"]
                a3 = t["alpha3"]["t_nw"]
                out.append(f"| {tid} | {t['units']['run']}/{t['units']['mine']} | {f(t['unit_counts']['match'])} | {t['nonoverlapping']['run']}/{t['nonoverlapping']['mine']} | "
                           f"{t['n_dates']['run']}/{t['n_dates']['mine']} | {f(t['in_market_fraction']['run'])}/{f(t['in_market_fraction']['mine'])} | "
                           f"{t['fills_total']['run']}/{t['fills_total']['mine']} | {f(b['dates_equal'])}, {f(b['max_abs_diff'], 3)}, {b['n_values_differ_gt_1e-9rel']} | "
                           f"{f(s_['dates_equal'])}, {f(s_['max_abs_diff'], 3)}, {s_['n_values_differ_gt_1e-9rel']} | {f(a3['run'])}/{f(a3['mine'])} ({'ok' if a3['match'] else 'DIFF'}) | "
                           f"{f(t['all_units_exit_h_marks_after_entry'])} | {f(t['all_units_entry_eq_d0'])} |")
        out.append("\n### T6. Spot units\n")
        for root in ("ZF", "ZN", "ZB", "NQ"):
            if root not in sp:
                continue
            for tid, t in sp[root]["trigger_holds"].items():
                out.append(f"\n**{tid}** (store {sp[root]['store']['path'].split('/')[-1]}, sha256 matches the marker's preflight: {f(sp[root]['store']['sha256_equals_marker_preflight'])})\n")
                out.append("[quote removed: 84 words]")
                out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
                for name, u in t["spot_units"].items():
                    o = u.get("order_on_d_e") or {}
                    ec = u.get("entry_cost_cents_per_side") or {}
                    e1 = u.get("entry_day_value_is_cost_only") or {}
                    e2 = u.get("next_day_value_from_mark_move") or {}
                    out.append(f"[quote removed: 19 words]"
                               f"{u['mark_price_ticks_d_e']}{' (close of S-1)' if u['mark_is_close_of_S-1'] else ''} | {f(u['sigma_d_e'])} | {u['n_returns_before_d_e']} | "
                               f"{f(o.get('target_contracts_per_capital'))} ({o.get('kind', 'no order: net unchanged')}) | {ec.get('base', '-')}/{ec.get('stress', '-')} | {f(ec.get('stress_eq_comm_plus_2x_slip'))} | "
                               f"{f(u['run_value_d_e']['base'])}/{f(u['mine_value_d_e']['base'])} | {f(e1.get('match'))} | {f(u['run_value_next']['base'])}/{f(u['mine_value_next']['base'])} | {f(e2.get('match'))} | "
                               f"{f(u['run_value_d_x']['base'])}/{f(u['mine_value_d_x']['base'])} | {u['splices_in_hold']} |")
                if t["spot_excluded_examples"]:
                    out.append("\nExcluded-unit examples (reason: d0, d_e, d_x): " + "; ".join(f"{k}: {v}" for k, v in t["spot_excluded_examples"].items()))
    out.append("\n### T7. Every recomputed row\n")
    out.append("| name | run | mine | match |")
    out.append("|---|---|---|---|")
    for r in fb["rows"]:
        out.append(f"| {r['name']} | {f(r['run'], 12)} | {f(r['mine'], 12)} | {'ok' if r['match'] else 'DIFF'} |")
    open(f"{OUT_DIR}/tables.md", "w").write("\n".join(out) + "\n")
    print("tables.md:", len(out), "lines")


if __name__ == "__main__":
    main()
