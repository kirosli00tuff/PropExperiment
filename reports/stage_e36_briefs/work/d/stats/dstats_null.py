"""[quote removed: 19 words]"""
from __future__ import annotations

import math
import statistics
from typing import Callable

import numpy as np

import dstats_io as IO
import dstats_lib as L

MC_SEED = 20261105
MC_CHECK_DRAWS = 100_000
MC_COSTED_DRAWS = 20_000


def _seed_rows(null: dict, moments: Callable, b5_rows: dict) -> tuple:
    """[quote removed: 16 words]"""
    per_seed, by_cfg, stats_diff, trade_counts = {}, {}, 0.0, {}
    for s, seed in null.items():
        srs = {}
        for cid, c in seed.items():
            m = moments(c["x"])
            stats_diff = max(stats_diff, abs(m["sharpe"] - c["stats"]["moments"]["sharpe"]))
            srs[cid] = {"sharpe": m["sharpe"], "constant": m["sd"] == 0, "trade_count": int(sum(c["nt"]))}
            by_cfg.setdefault(cid, []).append(None if m["sd"] == 0 else m["sharpe"])
            trade_counts.setdefault(cid, []).append(srs[cid]["trade_count"])
        traded = {k: v for k, v in srs.items() if not v["constant"]}
        best = min(traded, key=lambda k: L.rank_key(k, traded[k]["sharpe"], traded[k]["trade_count"]))
        b5 = b5_rows[s]
        per_seed[s] = {"best_p8_order": best, "best_sharpe": traded[best]["sharpe"],
                       "max_with_trades": max(v["sharpe"] for v in traded.values()),
                       "max_all_constants_at_0": max(v["sharpe"] for v in srs.values()),
                       "n_constant": sum(1 for v in srs.values() if v["constant"]),
                       "b5_best": b5[0], "b5_best_sr": b5[1],
                       "agree_b5": best.endswith(b5[0]) and round(traded[best]["sharpe"], 4) == b5[1]}
    return per_seed, by_cfg, stats_diff, trade_counts


def _mc_max(mu: np.ndarray, sd, draws: int, rng: np.random.Generator, chunk: int = 2_000) -> float:
    """E[max_c (mu_c + sd_c eps_c)] with independent normal errors, in chunks to bound memory."""
    total, done = 0.0, 0
    while done < draws:
        k = min(chunk, draws - done)
        total += float((mu[None, :] + sd * rng.standard_normal((k, len(mu)))).max(axis=1).sum())
        done += k
    return total / draws


def _expected_max(by_cfg: dict, per_seed: dict, spread: dict, expected_max_sharpe: Callable) -> dict:
    """[quote removed: 17 words]"""
    rng = np.random.default_rng(MC_SEED)
    sig, sig_df = spread["all"]["sd"], spread["all"]["sd_df"]
    filled = {c: [0.0 if v is None else v for v in vs] for c, vs in by_cfg.items()}
    never = [c for c, vs in by_cfg.items() if all(v is None for v in vs)]
    keep = [c for c in filled if c not in never]
    mu_all = np.asarray([statistics.fmean(filled[c]) for c in filled])
    mu_keep = np.asarray([statistics.fmean(filled[c]) for c in keep])
    sd_keep = np.asarray([statistics.stdev(filled[c]) for c in keep])
    maxima = [v["max_with_trades"] for v in per_seed.values()]
    obs_mean, obs_se = statistics.fmean(maxima), statistics.stdev(maxima) / math.sqrt(len(maxima))
    check_a = _mc_max(mu_all, sig_df, MC_CHECK_DRAWS, rng)
    check_b = _mc_max(mu_keep, sig_df, MC_CHECK_DRAWS, rng)
    check_c = _mc_max(mu_keep, sd_keep, MC_CHECK_DRAWS, rng)
    dev = np.asarray([[v - statistics.fmean(filled[c]) for v in filled[c]] for c in keep])
    corr = np.corrcoef(dev)
    off = corr[~np.eye(len(corr), dtype=bool)]
    costed = {str(n): _mc_max(np.resize(mu_keep, n), sig_df, MC_COSTED_DRAWS, rng) for n in (200, 1038)}
    return {
        "label": "REPORT, not a gate",
        "method": ("[quote removed: 17 words]"
                   "configuration's mean over the 20 seeds, no-trade series at 0 (sigma_c,df = sigma_c x sqrt(20/19)). "
                   "Zero-edge rows: every configuration's true daily Sharpe 0, independent errors of SD sigma_c: "
                   "E[max over n] = funnel.multiple_comparisons.expected_max_sharpe(n, sigma_c^2). Costed rows: the "
                   f"null configurations' own means (the never-trading one left out) recycled to length n, errors "
                   f"N(0, sigma_c,df^2), Monte Carlo "
                   f"{MC_COSTED_DRAWS} draws, seed {MC_SEED}."),
        "check_method": ("[quote removed: 18 words]"
                         "observed per-seed maxima (among configurations that traded). A: all 20 mu_c, common "
                         "[quote removed: 17 words]"
                         f"each configuration's own SD over the seeds. Monte Carlo {MC_CHECK_DRAWS} draws, seed "
                         f"{MC_SEED}."),
        "sigma_c": sig, "sigma_c_df": sig_df, "never_traded_configs": never,
        "E_max_zero_edge": {str(n): expected_max_sharpe(n, sig ** 2) for n in (20, 200, 1038)},
        "E_max_zero_edge_df": {str(n): expected_max_sharpe(n, sig_df ** 2) for n in (20, 200, 1038)},
        "E_max_costed_df": costed,
        "check_n20": {"A_all_common_sd": check_a, "B_traded_common_sd": check_b, "C_traded_own_sd": check_c,
                      "observed_mean_of_seed_maxima": obs_mean, "observed_se": obs_se,
                      "B_minus_observed_in_se": (check_b - obs_mean) / obs_se,
                      "C_minus_observed_in_se": (check_c - obs_mean) / obs_se},
        "null_mean_pairwise_corr_of_sharpe_errors": float(off.mean()),
        "null_corr_pairs": int(off.size // 2),
        "caveats": ["independent errors overstate the maximum of correlated configurations",
                    "the zero-edge rows ignore costs; the null's own means are at or below 0",
                    "the null covers S_pool x {F15, T30} only, not all 4 sets and 5 labels"],
    }


def null_block(dates: list, moments: Callable, expected_max_sharpe: Callable) -> dict:
    """D3's null: 400 per-configuration SR_d and 20 per-seed maxima, checked against the files and B5_proofs.md."""
    b5 = IO.b5_null()
    null = IO.load_null(dates)
    per_seed, by_cfg, stats_diff, trade_counts = _seed_rows(null, moments, b5["rows"])
    ids = sorted(by_cfg)
    grid_ok = all(L.parse_id(c)["set"] == "L" and L.parse_id(c)["label"] in ("F15", "T30") for c in ids)
    spread = L.centred_spread(by_cfg)
    all_vals = [0.0 if v is None else v for vs in by_cfg.values() for v in vs]
    nc_vals = [v for vs in by_cfg.values() for v in vs if v is not None]
    by_label = {lab: {"all": L.summary([0.0 if v is None else v for c, vs in by_cfg.items()
                                        if L.parse_id(c)["label"] == lab for v in vs]),
                      "with_trades": L.summary([v for c, vs in by_cfg.items() if L.parse_id(c)["label"] == lab
                                                for v in vs if v is not None])} for lab in ("F15", "T30")}
    printed = b5["spreads"]
    spread_ok = (len(printed) == 2
                 and round(spread["all"]["sd"], 4) == printed[0][0] and round(spread["all"]["sd_df"], 4) == printed[0][1]
                 and spread["all"]["n"] == printed[0][2]
                 and round(spread["nonconstant"]["sd"], 4) == printed[1][0]
                 and round(spread["nonconstant"]["sd_df"], 4) == printed[1][1]
                 and spread["nonconstant"]["n"] == printed[1][2])
    trades_nc = [t for vs in trade_counts.values() for t in vs if t > 0]
    return {
        "verify": {"n_seeds": len(null), "n_configs": len(ids), "n_series": len(all_vals), "n_dates_each": len(dates),
                   "dates_equal_real_oof": True, "configs_are_S_pool_x_F15_T30": grid_ok,
                   "n_constant": len(all_vals) - len(nc_vals), "n_with_trades": len(nc_vals),
                   "b5_best_agree_seeds": sum(1 for v in per_seed.values() if v["agree_b5"]),
                   "b5_spreads_printed": printed, "b5_spreads_reproduced": spread_ok,
                   "max_abs_diff_sharpe_vs_stats_json": stats_diff,
                   "statistic": "screening.stage_e_verdict.moments() sharpe on X_D of daily.parquet, 796 dates"},
        "ids": ids, "sharpe_all": all_vals, "sharpe_with_trades": nc_vals,
        "per_config": {c: {"values": by_cfg[c], "mean_all": statistics.fmean([0.0 if v is None else v for v in by_cfg[c]]),
                           "n_constant": sum(1 for v in by_cfg[c] if v is None),
                           "median_trades": statistics.median(trade_counts[c])} for c in ids},
        "per_seed": per_seed,
        "seed_maxima_with_trades": [per_seed[s]["max_with_trades"] for s in per_seed],
        "seed_maxima_all_constants_at_0": [per_seed[s]["max_all_constants_at_0"] for s in per_seed],
        "summary": {"per_config_all": L.summary(all_vals), "per_config_with_trades": L.summary(nc_vals),
                    "per_label": by_label,
                    "seed_maxima_with_trades": L.summary([per_seed[s]["max_with_trades"] for s in per_seed]),
                    "seed_maxima_all_constants_at_0": L.summary([per_seed[s]["max_all_constants_at_0"]
                                                                  for s in per_seed]),
                    "trades_per_series_with_trades": L.summary(trades_nc)},
        "spread_p42": spread,
        "expected_max_report": _expected_max(by_cfg, per_seed, spread, expected_max_sharpe),
        "source": "derived/e36/proofs/seed1..seed20/search/<cid>/daily.parquet; reports/stage_e36_briefs/work/B5_proofs.md",
    }


def real_block(per: dict, null: dict, p7: dict) -> dict:
    """[quote removed: 16 words]"""
    allv = [r["sharpe"] for r in per.values()]
    nc = [r["sharpe"] for r in per.values() if not r["constant"]]
    lfl = {c: r for c, r in per.items() if r["set"] == "L" and r["label"] in ("F15", "T30")}
    q95, nmax = null["summary"]["per_config_all"]["q0.95"], max(null["sharpe_all"])
    q95_nc = null["summary"]["per_config_with_trades"]["q0.95"]
    maxima = null["seed_maxima_with_trades"]
    real_max = max(allv)
    by_label = {lab: {"all": L.summary([r["sharpe"] for r in per.values() if r["label"] == lab]),
                      "with_trades": L.summary([r["sharpe"] for r in per.values()
                                                if r["label"] == lab and not r["constant"]])}
                for lab in L.LABEL_KEY}
    lines = {"SR0": p7["sr0_disc"], "G3": p7["g3"], "binding": p7["binding"]}
    return {"lines": lines, "real_max": real_max,
            "summary_all": L.summary(allv), "summary_with_trades": L.summary(nc),
            "summary_like_for_like_all": L.summary([r["sharpe"] for r in lfl.values()]),
            "summary_like_for_like_with_trades": L.summary([r["sharpe"] for r in lfl.values() if not r["constant"]]),
            "summary_per_label": by_label,
            "n_at_or_above": {k: sum(v >= thr for v in allv) for k, thr in lines.items()},
            "n_above_zero": sum(v > 0 for v in allv),
            "n_above_null_q95_all": sum(v > q95 for v in allv), "null_q95_all": q95,
            "n_above_null_q95_with_trades": sum(v > q95_nc for v in nc), "null_q95_with_trades": q95_nc,
            "n_above_null_max_of_400": sum(v > nmax for v in allv), "null_max_of_400": nmax,
            "seed_maxima_at_or_above_real_max": sum(v >= real_max for v in maxima),
            "seed_maxima_n": len(maxima)}


def correlation_block(per: dict, real: dict) -> dict:
    """Mean pairwise Pearson correlation of the non-constant real OOF daily series (descriptive)."""
    ids = [c for c in per if not per[c]["constant"]]
    cm = np.corrcoef(np.asarray([real[c]["x"] for c in ids]))
    off = cm[np.triu_indices(len(ids), k=1)]
    i, j = np.unravel_index(np.argmax(np.triu(cm, k=1)), cm.shape)
    return {"n_series": len(ids), "n_pairs": int(off.size), "mean_pairwise_corr": float(off.mean()),
            "share_pairs_above_0.70": float(np.mean(off > 0.70)), "n_pairs_above_0.70": int(np.sum(off > 0.70)),
            "max_pair": [ids[int(i)], ids[int(j)]], "max_corr": float(cm[int(i), int(j)])}
