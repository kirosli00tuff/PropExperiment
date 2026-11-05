"""ProofVerify-FableXHigh: independent recomputation of the E.36 B5 proof verdict (P4.2, P7.2, P8).

Reads only the saved proof outputs; does not import select36 or run_proofs36. Harness functions P7.1 names are
called for the thresholds and the statistics conventions (p7_final, p7_thresholds, funnel.multiple_comparisons,
screening.stage_e_verdict.moments). Everything else (G1-G5, the ranking, the Tier A walk, the centred SD) is
re-implemented here from the protocol text (E.32 P8 lines 740-787 with v1.1 P8's values).
"""
from __future__ import annotations

import json
import math
import os
import statistics
import sys
from pathlib import Path
from statistics import NormalDist

os.nice(10)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e32_briefs/protocol"))
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe  # noqa: E402
from screening.stage_e_verdict import moments  # noqa: E402
import p7_final  # noqa: E402
import p7_thresholds  # noqa: E402

PROOFS = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/proofs")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("verify36_out.json")
N_REG = 1038
Z = NormalDist()
GRID_ORDER = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
SET_INDEX = {"C": 1, "P": 2, "B": 3, "L": 4}
NULL_SEEDS = list(range(1, 21))
PLANTED_SEEDS = list(range(101, 121))
CORR_CAP = 0.70
TIER_A_MAX = 3
TERCILE_CUTS = (265, 530, 796)


# ----------------------------------------------------------------------------- thresholds (P7.2 at N 1038)
def thresholds() -> dict:
    t_disc = p7_thresholds.trade_dates(*p7_final.DISCOVERY) - p7_final.BURN_IN
    t_test = p7_thresholds.trade_dates(*p7_final.TEST_MBO) - p7_final.BURN_IN
    v_d, v_t = 1 / (t_disc - 1), 1 / (t_test - 1)
    g3 = p7_thresholds.required_sharpe(N_REG, t_disc, v_d, 0.0, 3.0)
    t_bar = 3.0 / math.sqrt(t_test)
    dsr_test = p7_thresholds.required_sharpe(N_REG, t_test, v_t, 0.0, 3.0)
    b_test = max(t_bar, dsr_test)
    g4 = p7_final.g4_threshold(b_test, t_disc)
    sel = max(g3, g4)
    z80 = Z.inv_cdf(0.8)
    sr80_test = b_test + z80 * p7_final.se_sharpe(b_test, t_test)
    sr80_disc = sel + z80 * p7_final.se_sharpe(sel, t_disc)
    # exact bisection for SR80_test (MathReview N1 says 0.1958 against 0.1957)
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if p7_final.power(mid, b_test, t_test) >= 0.8:
            hi = mid
        else:
            lo = mid
    return {"t_disc": t_disc, "t_test": t_test, "v_disc": v_d, "v_test": v_t,
            "sr0_disc": expected_max_sharpe(N_REG, v_d), "sr0_test": expected_max_sharpe(N_REG, v_t),
            "g3": g3, "t_bar": t_bar, "dsr_test": dsr_test, "b_test": b_test, "b_test_repr": repr(b_test),
            "g4": g4, "binding": sel, "binding_z": sel * math.sqrt(t_disc),
            "sr80_test": sr80_test, "sr80_test_exact": hi, "sr80_disc": sr80_disc}


# ----------------------------------------------------------------------------- helpers from the P8 text
def parse_id(cid: str) -> dict:
    tail = cid.split("-")[1]
    set_, label, grid = tail[0], tail[1:4], tail[4:]
    return {"set": set_, "label": label, "grid": grid, "h": int(label[1:]), "kind": label[0],
            "family": "LOGIT" if grid[0] == "L" else "LGBM"}


def quarter_key(d: str) -> tuple:
    """Dec-Feb, Mar-May, Jun-Aug, Sep-Nov; the Dec-Feb quarter is keyed by its Feb year."""
    y, m = int(d[:4]), int(d[5:7])
    if m == 12:
        return (y + 1, 0)
    if m <= 2:
        return (y, 0)
    if m <= 5:
        return (y, 1)
    if m <= 8:
        return (y, 2)
    return (y, 3)


def pop_t(xs: np.ndarray) -> float | None:
    """[quote removed: 18 words]"""
    n = len(xs)
    if n < 2:
        return None
    sd = float(np.sqrt(np.mean((xs - xs.mean()) ** 2)))
    if sd <= 0:
        return None
    return float(xs.mean() / sd * math.sqrt(n))


def pearson(a: np.ndarray, b: np.ndarray) -> float | None:
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def g5_stability(x: np.ndarray, dates: list, sigma: list) -> tuple[bool, dict]:
    # (a) quarters
    q_groups: dict = {}
    for j, d in enumerate(dates):
        q_groups.setdefault(quarter_key(d), []).append(j)
    q_means = {k: float(x[v].mean()) for k, v in sorted(q_groups.items())}
    quarters_positive = sum(1 for v in q_means.values() if v > 0)
    a = len(q_groups) == 13 and quarters_positive >= 9
    # (b) total and months
    m_groups: dict = {}
    for j, d in enumerate(dates):
        m_groups.setdefault(d[:7], []).append(j)
    m_sums = {k: float(x[v].sum()) for k, v in sorted(m_groups.items())}
    total = float(x.sum())
    max_month_sum = max(m_sums.values())
    max_month_share = max_month_sum / total if total > 0 else None
    b = total > 0 and max_month_share <= 0.25
    # (c) leave-one-month-out t
    lomo = []
    undefined = 0
    for k, idx in m_groups.items():
        mask = np.ones(len(x), dtype=bool)
        mask[idx] = False
        t = pop_t(x[mask])
        if t is None:
            undefined += 1
        else:
            lomo.append(t)
    c = len(m_groups) == 39 and undefined == 0 and min(lomo) >= 2.5
    # (d) sigma_ZL terciles: ranks 1-265, 266-530, 531-796 after sorting ascending, ties by date
    order = sorted(range(len(dates)), key=lambda j: (sigma[j], dates[j]))
    cuts = [0, *TERCILE_CUTS]
    terc = [float(x[order[cuts[i]:cuts[i + 1]]].mean()) for i in range(3)]
    d = all(v > 0 for v in terc)
    return bool(a and b and c and d), {
        "a": bool(a), "b": bool(b), "c": bool(c), "d": bool(d), "n_quarters": len(q_groups),
        "quarters_positive": quarters_positive, "n_months": len(m_groups), "total": total,
        "max_month_sum": max_month_sum, "max_month_share": max_month_share,
        "min_lomo_t": (min(lomo) if lomo else None), "lomo_undefined": undefined, "tercile_means": terc}


def evaluate(cid: str, x: np.ndarray, nt: np.ndarray, dates: list, sigma: list, b_test: float,
             failed: bool) -> dict:
    meta = parse_id(cid)
    n = len(x)
    if failed:
        return {**meta, "config": cid, "failed": True, "defined": False, "constant": None, "passes_all": False,
                "gates": {g: False for g in ("G1", "G2", "G3", "G4", "G5")}}
    mom = moments(list(x))
    trade_count = int(nt.sum())
    tpd = trade_count / n
    dates_with_trade = int((nt > 0).sum())
    share = dates_with_trade / n
    g1 = tpd >= 1.0 and share >= 0.5
    mean_net = float(x.sum()) / trade_count if trade_count > 0 else None
    g2 = mean_net is not None and mean_net >= 0.5
    dsr, dsr_note, dsr_args = None, None, None
    if mom["sd"] > 0:
        dsr_args = {"observed_sharpe": mom["sharpe"], "n_observations": n, "n_trials": N_REG,
                    "sharpe_variance": 1 / (n - 1), "skewness": mom["skew"], "kurtosis": mom["kurtosis"]}
        try:
            dsr = deflated_sharpe_ratio(**dsr_args)["deflated_sharpe_ratio"]
        except ValueError as exc:
            dsr_note = str(exc)
    else:
        dsr_note = "sd = 0"
    g3 = dsr is not None and dsr > 0.95
    se, sr_lower = None, None
    if mom["sd"] > 0:
        den = 1 - mom["skew"] * mom["sharpe"] + (mom["kurtosis"] - 1) / 4 * mom["sharpe"] ** 2
        if den > 0:
            se = math.sqrt(den / (n - 1))
            sr_lower = mom["sharpe"] - se
    g4 = sr_lower is not None and sr_lower >= b_test
    g5, g5_detail = g5_stability(x, dates, sigma)
    t = pop_t(x)
    gates = {"G1": bool(g1), "G2": bool(g2), "G3": bool(g3), "G4": bool(g4), "G5": bool(g5)}
    return {**meta, "config": cid, "failed": False, "defined": True, "constant": mom["sd"] == 0,
            "moments": mom, "sharpe": mom["sharpe"], "t": t, "trade_count": trade_count, "trades_per_date": tpd,
            "dates_with_trade": dates_with_trade, "share_dates_with_trade": share, "mean_net_per_trade": mean_net,
            "total_net": float(x.sum()), "dsr": dsr, "dsr_note": dsr_note, "dsr_args": dsr_args, "se": se,
            "sr_lower": sr_lower, "gates": gates, "passes_all": all(gates.values()), "g5": g5_detail}


def rank_key(r: dict) -> tuple:
    """SR_d rounded to 4 dp (Python round) descending; fewer trades per date; LOGIT before LGBM; lower set index;
    shorter horizon (FH before TB at equal h); earlier grid point in the P7.1 order."""
    return (-round(r["sharpe"], 4), r["trades_per_date"], 0 if r["family"] == "LOGIT" else 1,
            SET_INDEX[r["set"]], r["h"], 0 if r["kind"] == "F" else 1, GRID_ORDER.index(r["grid"]))


def tier_a_walk(ranked_pass: list, series: dict) -> tuple[list, list]:
    taken, log = [], []
    for cid in ranked_pass:
        corrs = {t: pearson(series[cid], series[t]) for t in taken}
        ok = all(c is not None and c <= CORR_CAP for c in corrs.values())
        log.append({"config": cid, "corr_with_taken": corrs, "taken": ok})
        if ok:
            taken.append(cid)
        if len(taken) == TIER_A_MAX:
            break
    return taken, log


def tier_b_walk(ranked_all: list, by_id: dict, tier_a: list, series: dict, start_after_last_a: bool) -> list:
    """E.32 P8 Tier B: continue over all configurations by the same key, gates ignored, next two with corr <= 0.70
    with every taken (A and B); failed or constant series skipped. Two readings of 'continue': from the position
    after the last Tier A member in the all-configuration order, or from the top of that order."""
    taken = list(tier_a)
    out = []
    start = 0
    if start_after_last_a and tier_a:
        start = max(ranked_all.index(c) for c in tier_a) + 1
    for cid in ranked_all[start:]:
        if cid in taken or not by_id[cid]["defined"] or by_id[cid]["constant"]:
            continue
        if all((pearson(series[cid], series[t]) or 0.0) <= CORR_CAP for t in taken):
            out.append(cid)
            taken.append(cid)
        if len(out) == 2:
            break
    return out


# ----------------------------------------------------------------------------- loading the saved outputs
def load_seed(seed: int) -> dict:
    root = PROOFS / f"seed{seed}"
    ids = [l.strip() for l in (root / "ids.txt").read_text().splitlines() if l.strip()]
    assert len(ids) == 20, ids
    feat_dirs = [p for p in (root / "features").iterdir() if p.is_dir()]
    assert len(feat_dirs) == 1, feat_dirs
    day_dir = feat_dirs[0] / "_day"
    all_days = sorted(p.stem for p in day_dir.glob("*.json"))
    configs, dates, rebuild_mismatch, stats_mismatch = {}, None, [], []
    for cid in ids:
        base = root / "search" / cid
        assert (base / "DONE").exists(), f"{seed} {cid}: no DONE"
        st = json.loads((base / "stats.json").read_text())
        if st.get("failed"):
            configs[cid] = {"failed": True, "stats": st}
            continue
        daily = pd.read_parquet(base / "daily.parquet")
        d = [str(v) for v in daily["date"]]
        if dates is None:
            dates = d
        assert d == dates, f"{seed} {cid}: dates differ"
        x = daily["X_D"].to_numpy(dtype=np.float64)
        nt = daily["n_trades"].to_numpy(dtype=np.int64)
        # rebuild the daily series from the trade list (the saved OOF trades)
        tr = pd.read_parquet(base / "trades.parquet")
        if len(tr):
            g = tr.groupby("date")["net"].agg(["sum", "count"])
            rx = np.array([float(g["sum"].get(dd, 0.0)) for dd in dates])
            rn = np.array([int(g["count"].get(dd, 0)) for dd in dates])
        else:
            rx, rn = np.zeros(len(dates)), np.zeros(len(dates), dtype=np.int64)
        if not (np.allclose(rx, x, rtol=0, atol=1e-9) and np.array_equal(rn, nt)):
            rebuild_mismatch.append({"config": cid, "max_abs_x": float(np.max(np.abs(rx - x))),
                                     "n_diff": int(np.sum(rn != nt))})
        bad_dates = sorted(set(tr["date"].astype(str)) - set(dates)) if len(tr) else []
        if bad_dates:
            rebuild_mismatch.append({"config": cid, "trade_dates_outside_oof": bad_dates[:5]})
        # stats.json cross-check (the pipeline's own numbers, not used further)
        mom = moments(list(x))
        for k, mine, theirs in (("sharpe", mom["sharpe"], st["moments"]["sharpe"]),
                                ("trade_count", int(nt.sum()), st["trade_count"]),
                                ("mean_net_per_trade", (float(x.sum()) / nt.sum() if nt.sum() else None),
                                 st["mean_net_per_trade"]),
                                ("share_dates_with_trade", float((nt > 0).mean()), st["share_dates_with_trade"])):
            if mine is None or theirs is None:
                if mine != theirs:
                    stats_mismatch.append({"config": cid, "field": k, "mine": mine, "stats": theirs})
            elif not math.isclose(mine, theirs, rel_tol=1e-9, abs_tol=1e-12):
                stats_mismatch.append({"config": cid, "field": k, "mine": mine, "stats": theirs})
        configs[cid] = {"failed": False, "x": x, "nt": nt, "n_trades_list": int(len(tr))}
    assert dates is not None and len(dates) == 796, len(dates or [])
    assert dates == all_days[-796:], "OOF dates are not the last 796 of the 816 program dates"
    sigma = []
    for dd in dates:
        v = json.loads((day_dir / f"{dd}.json").read_text())["sigma_zl"]
        assert v is not None and math.isfinite(v) and v > 0, (dd, v)
        sigma.append(float(v))
    sel = json.loads((root / "selection.json").read_text())
    oracle_p = root / "synth" / "oracle.json"
    oracle = json.loads(oracle_p.read_text()) if oracle_p.exists() else None
    return {"ids": ids, "dates": dates, "sigma": sigma, "configs": configs, "n_program_days": len(all_days),
            "rebuild_mismatch": rebuild_mismatch, "stats_mismatch": stats_mismatch, "selection": sel,
            "oracle": oracle}


# ----------------------------------------------------------------------------- per-seed selection
def select_seed(seed: int, b_test: float) -> dict:
    L = load_seed(seed)
    results, series = [], {}
    for cid in L["ids"]:
        c = L["configs"][cid]
        if c["failed"]:
            results.append(evaluate(cid, None, None, L["dates"], L["sigma"], b_test, failed=True))
        else:
            results.append(evaluate(cid, c["x"], c["nt"], L["dates"], L["sigma"], b_test, failed=False))
            series[cid] = c["x"]
    by_id = {r["config"]: r for r in results}
    defined = [r for r in results if r["defined"]]
    ranking_all = [r["config"] for r in sorted(defined, key=rank_key)]
    ranking_pass = [r["config"] for r in sorted((r for r in defined if r["passes_all"]), key=rank_key)]
    tier_a, walk_log = tier_a_walk(ranking_pass, series)
    tier_b_continue = tier_b_walk(ranking_all, by_id, tier_a, series, start_after_last_a=True)
    tier_b_restart = tier_b_walk(ranking_all, by_id, tier_a, series, start_after_last_a=False)
    gates = ("G1", "G2", "G3", "G4", "G5")
    alone = {g: sum(1 for r in results if r["gates"][g]) for g in gates}
    in_order = {}
    for i, g in enumerate(gates):
        in_order["G1" if i == 0 else f"G1..{g}"] = sum(1 for r in results if all(r["gates"][h] for h in gates[:i + 1]))
    traded = [r for r in defined if not r["constant"]]
    best = min(traded, key=rank_key) if traded else None  # the P8 total order, gates ignored, among traders
    best_any = min(defined, key=rank_key) if defined else None
    return {"seed": seed, "kind": "null" if seed in NULL_SEEDS else "planted", "results": results,
            "ranking_all": ranking_all, "ranking_pass": ranking_pass, "tier_a": tier_a, "tier_a_log": walk_log,
            "tier_b_continue": tier_b_continue, "tier_b_restart": tier_b_restart,
            "funnel": {"alone": alone, "in_order": in_order, "failed": sum(1 for r in results if r["failed"])},
            "best_config": best["config"] if best else None, "best_sharpe": best["sharpe"] if best else None,
            "best_any_config": best_any["config"] if best_any else None,
            "best_any_sharpe": best_any["sharpe"] if best_any else None,
            "n_constant": sum(1 for r in defined if r["constant"]),
            "constant_configs": [r["config"] for r in defined if r["constant"]],
            "rebuild_mismatch": L["rebuild_mismatch"], "stats_mismatch": L["stats_mismatch"],
            "selection": L["selection"], "oracle": L["oracle"], "n_program_days": L["n_program_days"]}


# ----------------------------------------------------------------------------- comparison with the saved selection
def close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def compare_seed(S: dict) -> list:
    sel = S["selection"]
    diffs = []
    if not close(sel.get("b_test"), S["b_test"]):
        diffs.append({"field": "b_test", "mine": S["b_test"], "saved": sel.get("b_test")})
    if sel.get("n_trials") != N_REG or sel.get("t_disc") != 796:
        diffs.append({"field": "n_trials/t_disc", "saved": (sel.get("n_trials"), sel.get("t_disc"))})
    saved_by = {c["config"]: c for c in sel["configs"]}
    for r in S["results"]:
        s = saved_by.get(r["config"])
        if s is None:
            diffs.append({"config": r["config"], "field": "missing in selection.json"})
            continue
        for k in ("failed", "defined", "constant", "passes_all", "sharpe", "t", "trade_count", "trades_per_date",
                  "dates_with_trade", "share_dates_with_trade", "mean_net_per_trade", "total_net", "dsr", "se",
                  "sr_lower"):
            if k in r or k in s:
                if not close(r.get(k), s.get(k)):
                    diffs.append({"config": r["config"], "field": k, "mine": r.get(k), "saved": s.get(k)})
        for g in ("G1", "G2", "G3", "G4", "G5"):
            if r["gates"][g] != s["gates"][g]:
                diffs.append({"config": r["config"], "field": g, "mine": r["gates"][g], "saved": s["gates"][g]})
        if r.get("moments") and s.get("moments"):
            for k in ("mean", "sd", "skew", "kurtosis", "sharpe", "n"):
                if not close(r["moments"][k], s["moments"][k]):
                    diffs.append({"config": r["config"], "field": f"moments.{k}", "mine": r["moments"][k],
                                  "saved": s["moments"][k]})
        if r.get("g5") and s.get("g5"):
            for k in ("a", "b", "c", "d", "quarters_positive", "max_month_share", "max_month_sum", "min_lomo_t",
                      "lomo_undefined", "total", "n_quarters"):
                if not close(r["g5"].get(k), s["g5"].get(k)):
                    diffs.append({"config": r["config"], "field": f"g5.{k}", "mine": r["g5"].get(k),
                                  "saved": s["g5"].get(k)})
            tm, ts = r["g5"]["tercile_means"], s["g5"]["tercile_means"]
            if len(tm) != len(ts) or any(not close(a, b) for a, b in zip(tm, ts)):
                diffs.append({"config": r["config"], "field": "g5.tercile_means", "mine": tm, "saved": ts})
    for k in ("ranking_all", "ranking_pass", "tier_a"):
        if S[k] != sel.get(k):
            diffs.append({"field": k, "mine": S[k], "saved": sel.get(k)})
    if sel.get("funnel", {}).get("alone") != S["funnel"]["alone"]:
        diffs.append({"field": "funnel.alone", "mine": S["funnel"]["alone"], "saved": sel.get("funnel", {}).get("alone")})
    if sel.get("funnel", {}).get("in_order") != S["funnel"]["in_order"]:
        diffs.append({"field": "funnel.in_order", "mine": S["funnel"]["in_order"],
                      "saved": sel.get("funnel", {}).get("in_order")})
    if sel.get("best_config") != S["best_config"] or not close(sel.get("best_sharpe"), S["best_sharpe"]):
        diffs.append({"field": "best", "mine": (S["best_config"], S["best_sharpe"]),
                      "saved": (sel.get("best_config"), sel.get("best_sharpe"))})
    # Tier B (extra, beyond the brief): the saved reading and both of mine
    tb = {"saved": sel.get("tier_b"), "saved_reading": sel.get("tier_b_reading"),
          "mine_continue": S["tier_b_continue"], "mine_restart": S["tier_b_restart"],
          "saved_detail": sel.get("tier_b_detail")}
    return diffs, tb


def main() -> int:
    th = thresholds()
    b_test = th["b_test"]
    print("thresholds:", json.dumps({k: v for k, v in th.items()}, indent=None))
    per_seed, all_diffs, tier_b_notes = {}, {}, {}
    for seed in NULL_SEEDS + PLANTED_SEEDS:
        S = select_seed(seed, b_test)
        S["b_test"] = b_test
        diffs, tb = compare_seed(S)
        all_diffs[seed] = diffs
        tier_b_notes[seed] = tb
        per_seed[seed] = S
        print(f"seed {seed:>3} {S['kind']:7s} tierA={S['tier_a']} pass={len(S['ranking_pass'])} "
              f"const={S['n_constant']} best={S['best_config']} {S['best_sharpe'] if S['best_sharpe'] is not None else float('nan'):+.4f} "
              f"diffs={len(diffs)} rebuild_mm={len(S['rebuild_mismatch'])} stats_mm={len(S['stats_mismatch'])} "
              f"saved_tierA={S['selection'].get('tier_a')} agree={S['tier_a'] == S['selection'].get('tier_a')}")
    # ---- verdict counts
    null_nonempty = [s for s in NULL_SEEDS if per_seed[s]["tier_a"]]
    null_failed = [s for s in NULL_SEEDS if per_seed[s]["funnel"]["failed"]]
    planted_pass = [s for s in PLANTED_SEEDS
                    if any(parse_id(c)["set"] == "L" and parse_id(c)["label"] in ("F15", "T30")
                           for c in per_seed[s]["tier_a"])]
    planted_failed = [s for s in PLANTED_SEEDS if per_seed[s]["funnel"]["failed"]]
    planted_pass_clean = [s for s in planted_pass if s not in planted_failed]
    # ---- centred SD of the 400 null daily Sharpes
    per_cfg: dict = {}
    for s in NULL_SEEDS:
        for r in per_seed[s]["results"]:
            per_cfg.setdefault(r["config"], []).append((r["sharpe"] if r["defined"] else None, r.get("constant")))
    dev_all, dev_live = [], []
    for cid, vals in per_cfg.items():
        sh = [v for v, _ in vals if v is not None]
        m = statistics.fmean(sh)
        dev_all += [v - m for v in sh]
        live = [v for v, c in vals if v is not None and not c]
        if len(live) >= 2:
            ml = statistics.fmean(live)
            dev_live += [v - ml for v in live]
    n_cfg_live = sum(1 for vals in per_cfg.values() if sum(1 for v, c in vals if v is not None and not c) >= 2)
    csd = {"n_all": len(dev_all), "sd_all": statistics.pstdev(dev_all),
           "sd_all_df": statistics.pstdev(dev_all) * math.sqrt(len(dev_all) / (len(dev_all) - len(per_cfg))),
           "n_live": len(dev_live), "n_cfg_live": n_cfg_live, "sd_live": statistics.pstdev(dev_live),
           "sd_live_df": statistics.pstdev(dev_live) * math.sqrt(len(dev_live) / (len(dev_live) - n_cfg_live)),
           "n_constant": sum(1 for vals in per_cfg.values() for v, c in vals if c),
           "constant_by_config": {cid: sum(1 for _, c in vals if c) for cid, vals in per_cfg.items()
                                  if any(c for _, c in vals)},
           "reference": 1 / math.sqrt(796), "reference_centred": math.sqrt(19 / 20) / math.sqrt(796),
           "sd_uncentred_all": statistics.pstdev([v for vals in per_cfg.values() for v, _ in vals if v is not None])}
    sm = json.loads((PROOFS / "summary.json").read_text())
    verdict = {
        "null": {"tier_a_nonempty": null_nonempty, "seeds_with_failed_config": null_failed,
                 "counted_against": sorted(set(null_nonempty) | set(null_failed)),
                 "verdict": "FAIL" if len(set(null_nonempty) | set(null_failed)) >= 2 else "PASS",
                 "best_sharpes": {s: per_seed[s]["best_sharpe"] for s in NULL_SEEDS},
                 "best_any_sharpes": {s: per_seed[s]["best_any_sharpe"] for s in NULL_SEEDS},
                 "centred_sd": csd},
        "planted": {"tier_a_nonempty": [s for s in PLANTED_SEEDS if per_seed[s]["tier_a"]],
                    "pass_seeds": planted_pass, "pass_count": len(planted_pass_clean),
                    "seeds_with_failed_config": planted_failed,
                    "verdict": "PASS" if len(planted_pass_clean) >= 14 else "FAIL",
                    "best_sharpes": {s: per_seed[s]["best_sharpe"] for s in PLANTED_SEEDS},
                    "best_configs": {s: per_seed[s]["best_config"] for s in PLANTED_SEEDS},
                    "oracle_sharpes": {s: (per_seed[s]["oracle"] or {}).get("sharpe") for s in PLANTED_SEEDS},
                    "tier_a_counts": {cid: sum(1 for s in PLANTED_SEEDS if cid in per_seed[s]["tier_a"])
                                      for cid in [r["config"] for r in per_seed[101]["results"]]}},
        "summary_json": {"null": sm["null"], "planted": {k: v for k, v in sm["planted"].items() if k != "best_vs_oracle"},
                         "best_vs_oracle": sm["planted"]["best_vs_oracle"], "n": sm["n"],
                         "seeds_tier_a": {k: v["tier_a"] for k, v in sm["seeds"].items()},
                         "seeds_best": {k: (v["best_config"], v["best_sharpe"]) for k, v in sm["seeds"].items()},
                         "seeds_oracle": {k: v["oracle_sharpe"] for k, v in sm["seeds"].items()}}}
    # summary.json agreement
    sm_diffs = []
    for s in NULL_SEEDS + PLANTED_SEEDS:
        e = sm["seeds"][str(s)]
        if e["tier_a"] != per_seed[s]["tier_a"]:
            sm_diffs.append({"seed": s, "field": "tier_a", "mine": per_seed[s]["tier_a"], "summary": e["tier_a"]})
        if e["best_config"] != per_seed[s]["best_config"] or not close(e["best_sharpe"], per_seed[s]["best_sharpe"]):
            sm_diffs.append({"seed": s, "field": "best", "mine": (per_seed[s]["best_config"], per_seed[s]["best_sharpe"]),
                             "summary": (e["best_config"], e["best_sharpe"])})
        if not close(e["b_test"], b_test):
            sm_diffs.append({"seed": s, "field": "b_test", "mine": b_test, "summary": e["b_test"]})
        if e.get("failed"):
            sm_diffs.append({"seed": s, "field": "failed", "summary": e["failed"]})
        if per_seed[s]["funnel"]["alone"] != e["funnel"]["alone"] or per_seed[s]["funnel"]["in_order"] != e["funnel"]["in_order"]:
            sm_diffs.append({"seed": s, "field": "funnel", "mine": per_seed[s]["funnel"], "summary": e["funnel"]})
    for k in ("sd_all", "sd_all_df", "sd_live", "sd_live_df", "n_all", "n_live", "n_constant", "reference"):
        if not close(csd[k], sm["null"]["centred_sharpe_sd"].get(k)):
            sm_diffs.append({"field": f"centred_sharpe_sd.{k}", "mine": csd[k], "summary": sm["null"]["centred_sharpe_sd"].get(k)})
    if sm["null"]["tier_a_nonempty"] != null_nonempty or sm["null"]["counted_against"] != len(set(null_nonempty) | set(null_failed)):
        sm_diffs.append({"field": "null counts", "mine": (null_nonempty, null_failed), "summary": (sm["null"]["tier_a_nonempty"], sm["null"]["counted_against"])})
    if sm["planted"]["pass_count"] != len(planted_pass_clean) or sm["planted"]["tier_a_nonempty"] != verdict["planted"]["tier_a_nonempty"]:
        sm_diffs.append({"field": "planted counts", "mine": (len(planted_pass_clean), verdict["planted"]["tier_a_nonempty"]), "summary": (sm["planted"]["pass_count"], sm["planted"]["tier_a_nonempty"])})
    if sm["planted"]["tier_a_counts"] != verdict["planted"]["tier_a_counts"]:
        sm_diffs.append({"field": "tier_a_counts", "mine": verdict["planted"]["tier_a_counts"], "summary": sm["planted"]["tier_a_counts"]})
    out = {"thresholds": th, "verdict": verdict, "selection_diffs": all_diffs, "summary_diffs": sm_diffs,
           "tier_b": tier_b_notes,
           "rebuild_mismatch": {s: per_seed[s]["rebuild_mismatch"] for s in per_seed if per_seed[s]["rebuild_mismatch"]},
           "stats_mismatch": {s: per_seed[s]["stats_mismatch"] for s in per_seed if per_seed[s]["stats_mismatch"]},
           "per_seed": {s: {"tier_a": v["tier_a"], "tier_a_log": v["tier_a_log"], "ranking_pass": v["ranking_pass"],
                            "ranking_all": v["ranking_all"], "funnel": v["funnel"], "best_config": v["best_config"],
                            "best_sharpe": v["best_sharpe"], "constant_configs": v["constant_configs"],
                            "n_program_days": v["n_program_days"],
                            "results": [{k: r.get(k) for k in ("config", "failed", "constant", "sharpe", "t", "trade_count",
                                                                "trades_per_date", "share_dates_with_trade",
                                                                "mean_net_per_trade", "dsr", "dsr_note", "dsr_args", "se",
                                                                "sr_lower", "gates", "passes_all", "g5", "moments")}
                                        for r in v["results"]]}
                        for s, v in per_seed.items()}}
    OUT.write_text(json.dumps(out, indent=1, default=float))
    print("\nVERDICT null:", verdict["null"]["verdict"], "nonempty", null_nonempty, "failed", null_failed)
    print("VERDICT planted:", verdict["planted"]["verdict"], "pass_count", len(planted_pass_clean), "nonempty", verdict["planted"]["tier_a_nonempty"])
    print("centred SD:", json.dumps({k: v for k, v in csd.items() if k != "constant_by_config"}), "\n constant_by_config:", csd["constant_by_config"])
    print("selection diffs total:", sum(len(v) for v in all_diffs.values()), "summary diffs:", len(sm_diffs))
    print("rebuild mismatches:", sum(len(v) for v in out["rebuild_mismatch"].values()), "stats mismatches:", sum(len(v) for v in out["stats_mismatch"].values()))
    tb_dis = {s: v for s, v in tier_b_notes.items() if v["saved"] != v["mine_" + (v["saved_reading"] or "continue")]}
    print("tier B disagreements under the saved reading:", len(tb_dis), list(tb_dis)[:10])
    print("b_test unrounded:", repr(b_test))
    return 0


if __name__ == "__main__":
    sys.exit(main())
