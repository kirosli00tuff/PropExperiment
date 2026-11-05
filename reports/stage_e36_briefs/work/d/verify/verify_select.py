"""VerifyWorker (Stage E.36 Part D4): own selection (P7.2 thresholds, P8 G1-G5, funnel, ranking, Tier A and
Tier B walks) from the daily series and statistics that verify_sim.py wrote under D/verify_d/<cid>/.

Thresholds at N = 1038, T_disc = 796, T_test = 870 (protocol P7.2; p7_final.report's definitions):
  V_d = 1/(T_disc - 1); SR0 = E[max SR] under the null; G3 threshold = smallest SR_d with DSR >= 0.95 (normal
  moments); b_test = max(3/sqrt(T_test), smallest SR with DSR >= 0.95 at N over T_test with V_t = 1/(T_test - 1));
  G4 threshold = smallest SR_d with SR_d - se(SR_d) >= b_test (normal moments); SR80_test = b_test +
  z_0.8 se(b_test, T_test); SR80_disc = max(G3, G4) + z_0.8 se(., T_disc).
Each is computed twice: with the program's functions (funnel.multiple_comparisons, p7_final, p7_thresholds), and
from the formulas with statistics.NormalDist.

Gates (P8 as E.32 P8 after 0.4): G1 trades >= 796 and share of dates with a trade >= 0.5; G2 mean net per trade
>= 0.50; G3 DSR > 0.95 at N 1038, V = 1/795, T = 796, own skew and raw kurtosis (program function; a DSR that
cannot be computed fails); G4 SR_d - se >= b_test with se = sqrt((1 - g3 SR + (g4 - 1)/4 SR^2)/(T - 1)), a
non-positive radicand fails (E.33 Q4 a); G5 (a) mean daily net > 0 in >= 9 of the 13 seasonal quarters, (b) total
net > 0 and no month above 25% of it, (c) leave-one-month-out t >= 2.5 for all 39 months (SD 0 fails, Q5),
(d) mean daily net > 0 in each sigma_ZL tercile.
Ranking key: (-round(SR_d, 4), trades per date, LOGIT before LGBM, set index C1 P2 B3 L4, h, FH before TB,
grid order). Tier A: walk the passers, take if Pearson rho <= 0.70 with every taken (undefined never qualifies),
stop at 3. Tier B ("continue", R-L8): continue from where the Tier A walk stopped in the full order, gates ignored,
skipping constant series, take the next two with rho <= 0.70 with every taken; fill from the top-ranked remaining
with a defined series if fewer than two qualify (correlations reported). The restart-from-top variant is reported.

Output: D/verify_d/my_select.json; a short table to stdout.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import statistics
import sys
from pathlib import Path
from statistics import NormalDist

os.nice(10)

import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e32_briefs/protocol"))
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe  # noqa: E402
from screening.stage_e_verdict import moments as lib_moments, t_stat as lib_t_stat, pbo as lib_pbo  # noqa: E402
import p7_final  # noqa: E402
import p7_thresholds  # noqa: E402

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = DERIVED / "verify_d"
SETS = ["L", "C", "B", "P"]
LABELS = ["F15", "F30", "F60", "T15", "T30"]
GRIDS = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
SET_INDEX = {"C": 1, "P": 2, "B": 3, "L": 4}
HORIZON = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}

N_REG = 1038
T_DISC = 796
T_TEST = 870
V_DISC = 1.0 / (T_DISC - 1)
V_TEST = 1.0 / (T_TEST - 1)
DSR_TARGET = 0.95
G1_TRADES = 796
G1_SHARE = 0.5
G2_EDGE = 0.5
G5_QUARTERS = 9
G5_MONTH_SHARE = 0.25
G5_LOMO_T = 2.5
RHO_MAX = 0.70
TIER_A_MAX = 3
TIER_B_SIZE = 2
EULER = 0.5772156649015329
Z = NormalDist()


def all_config_ids() -> list[str]:
    return [f"E36-{s}{l}{g}" for s in SETS for l in LABELS for g in GRIDS]


# ---- thresholds -------------------------------------------------------------------------------------------
def my_sr0(n: int, v: float) -> float:
    return math.sqrt(v) * ((1 - EULER) * Z.inv_cdf(1 - 1.0 / n) + EULER * Z.inv_cdf(1 - 1.0 / (n * math.e)))


def my_dsr(sr: float, t: int, n: int, v: float, skew: float, kurt: float) -> float | None:
    rad = 1.0 - skew * sr + 0.25 * (kurt - 1.0) * sr * sr
    if rad <= 0:
        return None
    z = (sr - my_sr0(n, v)) * math.sqrt(t - 1) / math.sqrt(rad)
    return Z.cdf(z)


def my_se(sr: float, t: int, skew: float = 0.0, kurt: float = 3.0) -> float | None:
    rad = 1.0 - skew * sr + 0.25 * (kurt - 1.0) * sr * sr
    if rad <= 0:
        return None
    return math.sqrt(rad / (t - 1))


def bisect(pred, lo: float = 0.0, hi: float = 1.0, iters: int = 200) -> float:
    for _ in range(iters):
        mid = (lo + hi) / 2
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


def thresholds() -> dict:
    lib = {}
    lib["SR0"] = expected_max_sharpe(N_REG, V_DISC)
    lib["G3"] = p7_thresholds.required_sharpe(N_REG, T_DISC, V_DISC, 0.0, 3.0)
    lib["t_bar"] = 3.0 / math.sqrt(T_TEST)
    lib["dsr_test"] = p7_thresholds.required_sharpe(N_REG, T_TEST, V_TEST, 0.0, 3.0)
    lib["b_test"] = max(lib["t_bar"], lib["dsr_test"])
    lib["G4"] = p7_final.g4_threshold(lib["b_test"], T_DISC)
    lib["binding"] = max(lib["G3"], lib["G4"])
    lib["SR80_test"] = lib["b_test"] + Z.inv_cdf(0.8) * p7_final.se_sharpe(lib["b_test"], T_TEST)
    lib["SR80_disc"] = lib["binding"] + Z.inv_cdf(0.8) * p7_final.se_sharpe(lib["binding"], T_DISC)
    lib["T_test_from_calendar"] = p7_thresholds.trade_dates(*p7_final.TEST_MBO) - p7_final.BURN_IN
    lib["T_disc_from_calendar"] = p7_thresholds.trade_dates(*p7_final.DISCOVERY) - p7_final.BURN_IN
    mine = {}
    mine["SR0"] = my_sr0(N_REG, V_DISC)
    mine["G3"] = bisect(lambda s: (my_dsr(s, T_DISC, N_REG, V_DISC, 0.0, 3.0) or 0.0) >= DSR_TARGET)
    mine["t_bar"] = 3.0 / math.sqrt(T_TEST)
    mine["dsr_test"] = bisect(lambda s: (my_dsr(s, T_TEST, N_REG, V_TEST, 0.0, 3.0) or 0.0) >= DSR_TARGET)
    mine["b_test"] = max(mine["t_bar"], mine["dsr_test"])
    mine["G4"] = bisect(lambda s: s - my_se(s, T_DISC) >= mine["b_test"])
    mine["binding"] = max(mine["G3"], mine["G4"])
    mine["SR80_test"] = mine["b_test"] + Z.inv_cdf(0.8) * my_se(mine["b_test"], T_TEST)
    mine["SR80_disc"] = mine["binding"] + Z.inv_cdf(0.8) * my_se(mine["binding"], T_DISC)
    return {"N": N_REG, "T_disc": T_DISC, "T_test": T_TEST, "V_disc": V_DISC, "V_test": V_TEST,
            "library": lib, "formula": mine,
            "protocol_P7_2": {"G3": 0.1746, "b_test": 0.166967, "G4": 0.2028, "SR80_test": 0.1957, "SR80_disc": 0.2330}}


# ---- per-configuration gates ------------------------------------------------------------------------------
def lomo_t(x: list[float], months: list[str]) -> dict[str, float | None]:
    out = {}
    for m in sorted(set(months)):
        rest = [v for v, mm in zip(x, months) if mm != m]
        n = len(rest)
        mean = statistics.fmean(rest)
        sd = statistics.pstdev(rest)
        out[m] = None if sd <= 0 or n < 2 else mean / (sd / math.sqrt(n))
    return out


def gates(cid: str, st: dict, x: list[float], dates: list[str], thr: dict) -> dict:
    mom = st["moments"]
    sr, skew, kurt = mom["sharpe"], mom["skew"], mom["kurtosis"]
    b_test = thr["library"]["b_test"]
    g1 = {"trade_count": st["trade_count"], "trades_per_date": st["trades_per_date"],
          "share_dates_with_trade": st["share_dates_with_trade"],
          "pass": st["trade_count"] >= G1_TRADES and st["share_dates_with_trade"] >= G1_SHARE}
    g2 = {"mean_net_per_trade": st["mean_net_per_trade"],
          "pass": st["mean_net_per_trade"] is not None and st["mean_net_per_trade"] >= G2_EDGE}
    dsr_lib, dsr_reason = None, None
    if mom["sd"] <= 0:
        dsr_reason = "sd = 0"
    else:
        try:
            dsr_lib = deflated_sharpe_ratio(sr, mom["n"], N_REG, V_DISC, skew, kurt)["deflated_sharpe_ratio"]
        except ValueError as exc:
            dsr_reason = str(exc)
    dsr_mine = None if mom["sd"] <= 0 else my_dsr(sr, mom["n"], N_REG, V_DISC, skew, kurt)
    g3 = {"DSR_library": dsr_lib, "DSR_formula": dsr_mine, "reason": dsr_reason,
          "pass": dsr_lib is not None and dsr_lib > DSR_TARGET}
    se = my_se(sr, T_DISC, skew, kurt)
    g4 = {"se": se, "lower": (sr - se) if se is not None else None, "b_test": b_test,
          "pass": se is not None and (sr - se) >= b_test}
    quarters = st["per_quarter"]
    q_pos = sum(1 for v in quarters.values() if v > 0)
    total = st["total_net"]
    months = st["per_month"]
    max_month = max(months.values()) if months else 0.0
    max_month_share = (max_month / total) if total > 0 else None
    months_of_dates = [d[:7] for d in dates]
    lomo = lomo_t(x, months_of_dates)
    lomo_min = min((v for v in lomo.values() if v is not None), default=None)
    lomo_pass = all(v is not None and v >= G5_LOMO_T for v in lomo.values()) and len(lomo) == 39
    terc = st["vol_terciles"]
    g5 = {"a_quarters_positive": q_pos, "a_n_quarters": len(quarters), "a_pass": q_pos >= G5_QUARTERS and len(quarters) == 13,
          "b_total_net": total, "b_max_month_net": max_month, "b_max_month_share": max_month_share,
          "b_pass": total > 0 and max_month <= G5_MONTH_SHARE * total,
          "c_lomo_t_min": lomo_min, "c_n_months": len(lomo), "c_lomo_t": lomo, "c_pass": lomo_pass,
          "d_tercile_means": terc, "d_pass": all(v is not None and v > 0 for v in terc.values())}
    g5["pass"] = g5["a_pass"] and g5["b_pass"] and g5["c_pass"] and g5["d_pass"]
    return {"G1": g1, "G2": g2, "G3": g3, "G4": g4, "G5": g5,
            "pass_all": g1["pass"] and g2["pass"] and g3["pass"] and g4["pass"] and g5["pass"]}


def rank_key(cid: str, st: dict) -> tuple:
    label = cid[5:8]
    return (-round(st["moments"]["sharpe"], 4), st["trades_per_date"], 0 if cid[8] == "L" else 1,
            SET_INDEX[cid[4]], HORIZON[label], 0 if label[0] == "F" else 1, GRIDS.index(cid[8:]))


def pearson(a: np.ndarray, b: np.ndarray) -> float | None:
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def near_threshold(cid: str, g: dict, thr: dict) -> list[dict]:
    """Within 10% of a gate threshold (relative to the threshold; for the zero thresholds of G5 (a) count +-1,
    G5 (d) |mean| <= 10% of the tercile SD / sqrt(n) is not available here, so |mean| <= 0.1 tick is used)."""
    out = []
    checks = [("G1 trade_count", g["G1"]["trade_count"], G1_TRADES),
              ("G1 share_dates_with_trade", g["G1"]["share_dates_with_trade"], G1_SHARE),
              ("G2 mean_net_per_trade", g["G2"]["mean_net_per_trade"], G2_EDGE),
              ("G3 DSR", g["G3"]["DSR_library"], DSR_TARGET),
              ("G4 SR_d - se vs b_test", g["G4"]["lower"], thr["library"]["b_test"]),
              ("G5b max_month_share", g["G5"]["b_max_month_share"], G5_MONTH_SHARE),
              ("G5c lomo_t_min", g["G5"]["c_lomo_t_min"], G5_LOMO_T)]
    for name, v, t in checks:
        if v is not None and abs(v - t) <= 0.10 * abs(t):
            out.append({"config": cid, "item": name, "value": v, "threshold": t})
    if abs(g["G5"]["a_quarters_positive"] - G5_QUARTERS) <= 1:
        out.append({"config": cid, "item": "G5a quarters_positive", "value": g["G5"]["a_quarters_positive"], "threshold": G5_QUARTERS})
    for k, v in g["G5"]["d_tercile_means"].items():
        if v is not None and abs(v) <= 0.1:
            out.append({"config": cid, "item": f"G5d tercile {k} mean", "value": v, "threshold": 0.0})
    return out


def bh_holm(p: dict[str, float], q: float) -> dict:
    items = sorted(p.items(), key=lambda kv: kv[1])
    m = len(items)
    bh_k = 0
    for r, (_, pv) in enumerate(items, 1):
        if pv <= q * r / m:
            bh_k = r
    holm = []
    for r, (cid, pv) in enumerate(items, 1):
        if pv <= q / (m - r + 1):
            holm.append(cid)
        else:
            break
    return {"q": q, "m": m, "bh_rejects": [cid for cid, _ in items[:bh_k]], "holm_rejects": holm}


def main() -> int:
    cids = all_config_ids()
    thr = thresholds()
    stats, series = {}, {}
    dates = None
    for cid in cids:
        with open(OUT / cid / "my_stats.json") as fh:
            stats[cid] = json.load(fh)
        t = pq.read_table(OUT / cid / "my_daily.parquet")
        d = t.column("date").to_pylist()
        if dates is None:
            dates = d
        elif d != dates:
            raise ValueError(f"{cid}: date list differs")
        series[cid] = np.asarray(t.column("X_D").to_numpy(zero_copy_only=False), dtype=float)
        # cross-check the moments against the program's function
        lm = lib_moments(series[cid].tolist())
        for k in ("n", "mean", "sd", "skew", "kurtosis", "sharpe"):
            a, b = lm[k], stats[cid]["moments"][k]
            if not (a == b or abs(a - b) <= 1e-12 + 1e-9 * abs(b)):
                raise ValueError(f"{cid}: moments {k} differ from stage_e_verdict.moments: {a} vs {b}")
        lt = lib_t_stat(lm)
        if not ((lt is None and stats[cid]["t_stat"] is None) or (lt is not None and stats[cid]["t_stat"] is not None and abs(lt - stats[cid]["t_stat"]) <= 1e-12 + 1e-9 * abs(lt))):
            raise ValueError(f"{cid}: t_stat differs from stage_e_verdict.t_stat")
    per = {cid: gates(cid, stats[cid], series[cid].tolist(), dates, thr) for cid in cids}
    funnel_alone = {g: sum(1 for cid in cids if per[cid][g]["pass"]) for g in ("G1", "G2", "G3", "G4", "G5")}
    funnel_order, alive = {}, list(cids)
    for g in ("G1", "G2", "G3", "G4", "G5"):
        alive = [cid for cid in alive if per[cid][g]["pass"]]
        funnel_order[g] = len(alive)
    passers = [cid for cid in cids if per[cid]["pass_all"]]
    order = sorted(cids, key=lambda c: rank_key(c, stats[c]))
    keys = {c: rank_key(c, stats[c]) for c in cids}
    if len(set(keys.values())) != len(cids):
        raise ValueError("ranking key is not a total order")
    rank_of = {c: r + 1 for r, c in enumerate(order)}
    # Tier A walk over the passers in key order
    tier_a, tier_a_detail, last_examined_pos = [], [], None
    for c in order:
        if c not in passers:
            continue
        if len(tier_a) >= TIER_A_MAX:
            break
        last_examined_pos = rank_of[c]
        rhos = {t: pearson(series[c], series[t]) for t in tier_a}
        ok = all(r is not None and r <= RHO_MAX for r in rhos.values())
        tier_a_detail.append({"config": c, "rank": rank_of[c], "rhos": rhos, "taken": ok})
        if ok:
            tier_a.append(c)

    def walk_b(start_pos: int) -> tuple[list, list, list]:
        taken = list(tier_a)
        tier_b, detail, fill = [], [], []
        for c in order[start_pos:]:
            if len(tier_b) >= TIER_B_SIZE:
                break
            if c in taken:
                continue
            if stats[c]["moments"]["sd"] <= 0:
                detail.append({"config": c, "rank": rank_of[c], "skipped": "constant series"})
                continue
            rhos = {t: pearson(series[c], series[t]) for t in taken}
            ok = all(r is not None and r <= RHO_MAX for r in rhos.values())
            detail.append({"config": c, "rank": rank_of[c], "rhos": rhos, "taken": ok})
            if ok:
                tier_b.append(c)
                taken.append(c)
        if len(tier_b) < TIER_B_SIZE:
            for c in order:
                if len(tier_b) >= TIER_B_SIZE:
                    break
                if c in taken or stats[c]["moments"]["sd"] <= 0:
                    continue
                rhos = {t: pearson(series[c], series[t]) for t in taken}
                fill.append({"config": c, "rank": rank_of[c], "rhos": rhos})
                tier_b.append(c)
                taken.append(c)
        return tier_b, detail, fill

    start_continue = (last_examined_pos if last_examined_pos is not None else 0)
    tier_b_cont, detail_cont, fill_cont = walk_b(start_continue)
    tier_b_top, detail_top, fill_top = walk_b(0)
    # 10 best by SR_d (key order = round(SR_d, 4) desc with tie-breaks) and by raw SR_d
    best10_key = order[:10]
    best10_raw = sorted(cids, key=lambda c: -stats[c]["moments"]["sharpe"])[:10]
    near = [row for cid in cids for row in near_threshold(cid, per[cid], thr)]
    # reports (never gates): BH/Holm on one-sided p from the daily t; PBO over the 200 series
    pvals = {c: (1.0 - Z.cdf(stats[c]["t_stat"]) if stats[c]["t_stat"] is not None else 1.0) for c in cids}
    reports = {"bh_q010": bh_holm(pvals, 0.10), "bh_q005": bh_holm(pvals, 0.05)}
    try:
        reports["pbo"] = lib_pbo({c: series[c] for c in cids})
    except Exception as exc:  # report only
        reports["pbo"] = {"error": str(exc)}
    table = []
    for c in order:
        st, g = stats[c], per[c]
        table.append({"rank": rank_of[c], "config": c, "SR_d": st["moments"]["sharpe"], "SR_d_round4": round(st["moments"]["sharpe"], 4),
                      "mean": st["moments"]["mean"], "sd": st["moments"]["sd"], "skew": st["moments"]["skew"], "kurtosis": st["moments"]["kurtosis"],
                      "t": st["t_stat"], "trades": st["trade_count"], "trades_per_date": st["trades_per_date"],
                      "mean_net": st["mean_net_per_trade"], "hit_rate": st["hit_rate"], "share_dates": st["share_dates_with_trade"],
                      "DSR": g["G3"]["DSR_library"], "DSR_formula": g["G3"]["DSR_formula"], "SR_lower": g["G4"]["lower"],
                      "G1": g["G1"]["pass"], "G2": g["G2"]["pass"], "G3": g["G3"]["pass"], "G4": g["G4"]["pass"], "G5": g["G5"]["pass"],
                      "G5a": g["G5"]["a_pass"], "G5b": g["G5"]["b_pass"], "G5c": g["G5"]["c_pass"], "G5d": g["G5"]["d_pass"],
                      "quarters_pos": g["G5"]["a_quarters_positive"], "max_month_share": g["G5"]["b_max_month_share"],
                      "lomo_t_min": g["G5"]["c_lomo_t_min"], "terciles": g["G5"]["d_tercile_means"], "pass_all": g["pass_all"],
                      "per_fold": st["per_fold"], "per_quarter": st["per_quarter"], "per_month": st["per_month"], "counts": st["counts"]})
    result = {
        "written": dt.datetime.now().isoformat(timespec="seconds"),
        "thresholds": thr,
        "funnel_alone": funnel_alone, "funnel_in_order": funnel_order,
        "n_pass_all": len(passers), "passers": passers,
        "tier_a": tier_a, "tier_a_detail": tier_a_detail, "tier_a_last_examined_rank": last_examined_pos,
        "tier_b_reading": "continue", "tier_b_start_position": start_continue,
        "tier_b": tier_b_cont, "tier_b_detail": detail_cont, "tier_b_fill": fill_cont,
        "tier_b_restart_variant": {"tier_b": tier_b_top, "detail": detail_top, "fill": fill_top},
        "tier_b_rho": {f"{a}|{b}": pearson(series[a], series[b]) for a in tier_b_cont for b in tier_b_cont if a < b},
        "decision": "Tier A empty: no test list, no purchase (K1)" if not tier_a else f"Tier A {tier_a}",
        "best10_by_key": best10_key, "best10_by_raw_SR_d": best10_raw,
        "near_threshold": near,
        "reports_not_gates": reports,
        "ranking": table,
        "per_config": per,
    }
    with open(OUT / "my_select.json", "w") as fh:
        json.dump(result, fh, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print("thresholds (library):", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in thr["library"].items()})
    print("thresholds (formula):", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in thr["formula"].items()})
    print("funnel alone:", funnel_alone, " in order:", funnel_order, " pass all:", len(passers))
    print("Tier A:", tier_a, " Tier B (continue):", tier_b_cont, " Tier B (restart):", tier_b_top, " fill:", [f["config"] for f in fill_cont])
    print("Tier B rho:", result["tier_b_rho"])
    print("top 10 by key:")
    for row in table[:10]:
        print(f"  {row['rank']:3d} {row['config']} SR_d {row['SR_d']:+.5f} t {row['t']:+.3f} trades {row['trades']} "
              f"mean_net {row['mean_net']:+.4f} DSR {row['DSR']:.4f} G1-5 {int(row['G1'])}{int(row['G2'])}{int(row['G3'])}{int(row['G4'])}{int(row['G5'])}")
    print("near-threshold rows:", len(near))
    print("BH q=0.10 rejects:", len(reports["bh_q010"]["bh_rejects"]), " Holm:", len(reports["bh_q010"]["holm_rejects"]),
          " BH q=0.05:", len(reports["bh_q005"]["bh_rejects"]))
    print("PBO:", {k: v for k, v in reports["pbo"].items() if k != "logits"} if isinstance(reports["pbo"], dict) else reports["pbo"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
