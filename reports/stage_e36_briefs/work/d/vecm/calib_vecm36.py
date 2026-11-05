"""calib_vecm36: how the estimator and the tests behave on synthetic data at the real data's scale.

A statement of the report's limits, nothing more: it fits synthetic windows only, and the one thing
it takes from the real data is one date's fitted parameters as the simulation's truth. The date is the
one at the median lambda_1 among the dates whose beta is near physical. A first rule, the median
lambda_1 over all dates, gave [removed] with beta_M 0.09, where scenario R2 was explosive (companion
root 1.0011) and the run stopped; the rule changed for that reason and the run guards against it.
Writes D/vecm/calibration.json.
"""
from __future__ import annotations

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_vecm36 as run  # noqa: E402
import test_vecm36 as tv  # noqa: E402  (bar builders only)
import vecm36 as v  # noqa: E402

N_WINDOWS = 500
BATCH = 100
N_DATES = 20
GAP_MIN = 1130  # 13:20 to the next 08:30: the unobserved minutes between two sessions
BURN = 300
MISSING_P = 0.0007  # per root and stamp: about the 1.5% of rows lost to missing bars on real dates
RELEASE_DATES = (4, 14)  # about the 86 release dates in 816
ROLL_AT = 10  # two constants, the median of the real windows
P0 = np.array([1300.0, 6000.0, 3800.0])
BOOT_B = 99
BOOT_WINDOWS_REAL = 100
BOOT_WINDOWS_M2 = 400
BETA_S_NEAR = (-12.0, -6.0)  # around the physical -9.09
BETA_M_NEAR = (1.0, 3.0)  # around the physical 2
# Measured on the real rows (anchors_vecm36.py, D/vecm/anchors.json): excess kurtosis of dP after the
# session scale and the minute shape 1.33 to 1.57, so t(8); within 20 dates the SD of the log session
# SD 0.14 to 0.16; shape c0 + c1 q^2 with c1/c0 0.29 to 0.44. The night scale is assumed: this
# program reads day-session bars only here.
MEASURED = {"df": 8.0, "log_sd": 0.15, "quad": 0.37, "night": 0.3}
STRESS = {"df": 4.0, "log_sd": 0.40, "quad": 0.80, "night": 0.3}  # the first guess, kept as a stress
PLACEBO_SHIFTS = tuple(20 * m for m in range(1, 11))  # sessions between the legs


def median_lam_date() -> str:
    per = pd.read_parquet(run.OUT / "per_date.parquet", columns=["date", "lam1", "beta_S", "beta_M"])
    near = per[per["beta_S"].between(*BETA_S_NEAR) & per["beta_M"].between(*BETA_M_NEAR)]
    near = near.sort_values(["lam1", "date"]).reset_index(drop=True)
    return str(near.loc[(len(near) - 1) // 2, "date"])


def largest_root(alpha: np.ndarray, beta: np.ndarray, gammas: np.ndarray) -> float:
    """The largest companion root of the VAR in levels: above 1 the system explodes."""
    lag = gammas.shape[0]
    coef = [np.eye(3) + np.outer(alpha, beta) + gammas[0]]
    coef += [gammas[j] - gammas[j - 1] for j in range(1, lag)]
    coef.append(-gammas[lag - 1])
    m = np.zeros((3 * (lag + 1), 3 * (lag + 1)))
    m[:3, :] = np.hstack(coef)
    m[3:, :-3] = np.eye(3 * lag)
    return float(np.abs(np.linalg.eigvals(m)).max())


def truth_at(day: str) -> dict:
    """The fit of one real date: alpha, beta, Gamma and the residual covariance."""
    cal = run.calendar()
    grids, _ = run.load_grids()
    names = [d.isoformat() for d in cal.previous_trade_dates(day, v.WINDOW_DATES)]
    blocks = [v.rows_from_grid(grids[d]) for d in names]
    design = v.design_from_blocks(blocks, [cal.segment_id(d) for d in names])
    fit = v.fit_vecm(design)
    r0, r1 = v.residual_matrices(design)
    u = r0 - np.outer(r1 @ fit.beta, fit.alpha)
    return {"date": day, "alpha": fit.alpha, "beta": fit.beta, "gammas": fit.gammas, "sigma": u.T @ u / len(u),
            "lam1": fit.lam1, "phi": fit.adj["phi"], "hl": fit.adj["hl"], "st_L": fit.adj["st"][1], "T": fit.T}  # fmt: skip


def innovations(seeds: list[int], n_steps: int, chol: np.ndarray, heavy: dict | None) -> np.ndarray:
    """Gaussian, or (heavy) unit-variance t with a session scale, a U shape and a quiet night; the
    scale and the shape are normalised so that a session's variance stays at Sigma on average."""
    period = v.N_STAMPS + GAP_MIN
    out = []
    for s in seeds:
        rng = np.random.default_rng(s)
        if heavy is None:
            eps = rng.standard_normal((n_steps, 3))
        else:
            df = heavy["df"]
            eps = rng.standard_t(df, size=(n_steps, 3)) / math.sqrt(df / (df - 2.0))
            minute = (np.arange(n_steps) - BURN) % period
            day = (np.arange(n_steps) - BURN) // period
            u_shape = 1.0 + heavy["quad"] * ((np.arange(v.N_STAMPS) - 145.0) / 145.0) ** 2
            u_shape = u_shape / math.sqrt(float(np.mean(u_shape**2)))
            shape = np.where(minute < v.N_STAMPS, u_shape[np.clip(minute, 0, v.N_STAMPS - 1)], heavy["night"])
            log_sd = heavy["log_sd"]
            scale = np.exp(rng.normal(-log_sd**2, log_sd, size=N_DATES + 2))[np.clip(day, -1, N_DATES) + 1]
            eps = eps * (shape * scale)[:, None]
        out.append(eps)
    return np.stack(out) @ chol.T


def simulate(u: np.ndarray, alpha: np.ndarray, beta: np.ndarray, gammas: np.ndarray, const: np.ndarray) -> np.ndarray:
    lag = gammas.shape[0]
    level = np.empty_like(u)
    diff = np.zeros_like(u)
    level[:, 0, :] = P0
    for t in range(1, u.shape[1]):
        d = np.outer(level[:, t - 1, :] @ beta, alpha) + const + u[:, t, :]
        for j in range(min(lag, t - 1)):
            d += diff[:, t - 1 - j, :] @ gammas[j].T
        diff[:, t, :] = d
        level[:, t, :] = level[:, t - 1, :] + d
    return level


def window_blocks(levels: np.ndarray, seed: int) -> tuple[list[v.RowBlock], list[int]]:
    rng = np.random.default_rng(10_000_000 + seed)
    blocks, segs = [], []
    for k in range(N_DATES):
        a = BURN + k * (v.N_STAMPS + GAP_MIN)
        bars = tv._bars_of(levels[a : a + v.N_STAMPS], tv._open_ns(k), (101, 201, 301))
        for root in v.ROOTS:
            bars = tv._drop_minutes(bars, root, np.flatnonzero(rng.random(v.N_STAMPS) < MISSING_P))
        rel = [tv._open_ns(k) + 150 * v.MIN_NS] if k in RELEASE_DATES else []
        blocks.append(v.rows_from_grid(v.make_grid(f"d{k:02d}", bars, tv._open_ns(k), rel)))
        segs.append(0 if k < ROLL_AT else 1)
    return blocks, segs


def run_scenario(name: str, alpha: np.ndarray, truth: dict, first_seed: int, heavy: dict | None = None) -> dict:
    root = largest_root(alpha, truth["beta"], truth["gammas"])
    if root > 1.0 + 1e-9:
        raise RuntimeError(f"{name}: the system explodes, companion root {root:.5f}")
    chol = np.linalg.cholesky(truth["sigma"])
    const = -alpha * float(truth["beta"] @ P0)
    n_steps = BURN + N_DATES * v.N_STAMPS + (N_DATES - 1) * GAP_MIN
    stat: dict[str, list[float]] = {k: [] for k in ("lam1", "lr", "t", "alpha_L", "st_L", "hl", "phi", "beta_S", "beta_M", "T")}
    extra: dict[str, dict[str, list[float]]] = {m: {k: [] for k in ("lr", "alpha_L", "st_L", "hl")} for m in ("a", "d")}
    for start in range(0, N_WINDOWS, BATCH):
        seeds = [first_seed + start + i for i in range(BATCH)]
        u = innovations(seeds, n_steps, chol, heavy)
        levels = simulate(u, alpha, truth["beta"], truth["gammas"], const)
        for i, seed in enumerate(seeds):
            blocks, segs = window_blocks(levels[i], seed)
            design = v.design_from_blocks(blocks, segs)
            f = v.fit_vecm(design)
            fits = {"a": v.fit_vecm(design, beta_fixed=truth["beta"]), "d": v.fit_vecm(v.design_from_blocks(blocks, segs, mode="session"))}
            for m, g in fits.items():
                for key, val in (("lr", g.lr), ("alpha_L", g.alpha[1]), ("st_L", g.adj["st"][1]), ("hl", g.adj["hl"])):
                    extra[m][key].append(float(val))
            for key, val in (("lam1", f.lam1), ("lr", f.lr), ("t", f.t_alpha_l), ("alpha_L", f.alpha[1]), ("st_L", f.adj["st"][1]),
                             ("hl", f.adj["hl"]), ("phi", f.adj["phi"]), ("beta_S", f.beta[0]), ("beta_M", f.beta[2]), ("T", f.T)):  # fmt: skip
                stat[key].append(float(val))
    a = {k: np.array(x) for k, x in stat.items()}
    true_adj = None
    if float(truth["beta"] @ alpha) != 0.0:
        true_adj = v.adjustment(alpha, truth["beta"], truth["gammas"].sum(axis=0), 5600)
    out = {
        "name": name,
        "n_windows": N_WINDOWS,
        "companion_root": root,
        "fit_a": {"lr_reject": float((np.array(extra["a"]["lr"]) > v.CHI2_1_95).mean()), "hl": v.summarise(np.array(extra["a"]["hl"])), "st_L": v.summarise(np.array(extra["a"]["st_L"])), "alpha_L": v.summarise(np.array(extra["a"]["alpha_L"]))},
        "fit_d": {"lr_reject": float((np.array(extra["d"]["lr"]) > v.CHI2_1_95).mean()), "hl": v.summarise(np.array(extra["d"]["hl"])), "st_L": v.summarise(np.array(extra["d"]["st_L"])), "alpha_L": v.summarise(np.array(extra["d"]["alpha_L"]))},
        "heavy": heavy,
        "true_alpha": alpha.tolist(),
        "true_st_L": None if true_adj is None else float(true_adj["st"][1]),
        "true_hl": None if true_adj is None else float(true_adj["hl"]),
        "lr_reject": float((a["lr"] > v.CHI2_1_95).mean()),
        "t_reject": float((np.abs(a["t"]) > v.T_19_975).mean()),
        "alpha_neg": float((a["alpha_L"] < 0).mean()),
        "median_T": float(np.median(a["T"])),
        "median_lam1": float(np.median(a["lam1"])),
        "st_L": v.summarise(a["st_L"]),
        "hl": v.summarise(a["hl"]),
        "beta_S": v.summarise(a["beta_S"]),
        "beta_M": v.summarise(a["beta_M"]),
    }
    print(name, "LR", out["lr_reject"], "t", out["t_reject"], "lam1", out["median_lam1"], "st_L", out["st_L"]["median"], "hl", out["hl"]["median"], flush=True)
    return out


def boot_coverage(alpha: np.ndarray, truth: dict, first_seed: int, n_windows: int) -> dict:
    """Coverage of the percentile CI at BOOT_B replicates, at the real data's scale."""
    chol = np.linalg.cholesky(truth["sigma"])
    const = -alpha * float(truth["beta"] @ P0)
    n_steps = BURN + N_DATES * v.N_STAMPS + (N_DATES - 1) * GAP_MIN
    target = float(v.adjustment(alpha, truth["beta"], truth["gammas"].sum(axis=0), 5600)["st"][1])
    cover = excl = 0
    seeds = [first_seed + i for i in range(n_windows)]
    for start in range(0, n_windows, BATCH):
        chunk = seeds[start : start + BATCH]
        levels = simulate(innovations(chunk, n_steps, chol, None), alpha, truth["beta"], truth["gammas"], const)
        for i, seed in enumerate(chunk):
            blocks, segs = window_blocks(levels[i], seed)
            ci = v.bootstrap_st_l(blocks, segs, seed=seed, n_boot=BOOT_B)
            cover += int(ci["q025"] <= target <= ci["q975"])
            excl += int(ci["excludes_zero"])
    print("coverage at scale", cover, "of", n_windows, flush=True)
    return {"truth_st_L": target, "windows": n_windows, "b": BOOT_B, "covers": cover, "excludes_zero": excl}


def m2_coverage(first_seeds: tuple[int, ...], per_range: int) -> dict:
    """[quote removed: 16 words]"""
    truth = tv._truth_adj()["st"][1]
    out = {"truth_st_L": float(truth), "b": BOOT_B, "ranges": {}}
    for first in first_seeds:
        seeds = list(range(first, first + per_range))
        levels = tv._levels_batch(seeds)
        cover = 0
        for i, seed in enumerate(seeds):
            grids, segs = tv._grids_from_levels(levels[i], seed, roll=False)
            ci = v.bootstrap_st_l([v.rows_from_grid(g) for g in grids], segs, seed=seed, n_boot=BOOT_B)
            cover += int(ci["q025"] <= truth <= ci["q975"])
        out["ranges"][str(first)] = {"windows": per_range, "covers": cover}
        print("M2 coverage", first, cover, "of", per_range, flush=True)
    return out


def m2_size_power() -> dict:
    """The numbers behind the test's bounds: the same seeds as test_vecm36."""
    out = {}
    for name, alpha, first in (("H0", np.array([0.02, 0.0, -0.06]), 200_000), ("large", np.array([0.02, -0.5, -0.06]), 300_000)):
        lr, t = tv._lr_rejections(alpha, 500, first)
        out[name] = {"lr_reject": lr, "t_reject": t, "windows": 500}
    print("M2 size and power", out, flush=True)
    return out


def shifted_grid(a: v.SessionGrid, b: v.SessionGrid) -> v.SessionGrid:
    """[quote removed: 19 words]"""
    levels, ids = a.levels.copy(), a.ids.copy()
    levels[:, v.ZL], ids[:, v.ZL] = b.levels[:, v.ZL], b.ids[:, v.ZL]
    return v.SessionGrid(a.date, a.stamps, levels, ids, a.marked | b.marked, a.counts)


def placebo() -> dict:
    """Real-data null: each of the 40 windows' ZS and ZM against the ZL of a window k sessions away
    (wrapping inside the 816 list). Real tails, scales and clustering, and no cointegration between
    ZL and the other two by construction; ZS and ZM keep whatever they share."""
    cal = run.calendar()
    grids, _ = run.load_grids()
    names = [d.isoformat() for d in cal.trade_dates()]
    seg = {d: cal.segment_id(d) for d in names}
    keys = ("lam1", "lr", "t", "alpha_L", "st_L", "hl", "a_lr", "a_hl", "d_lr", "d_hl", "a_alpha_L", "a_st_L", "beta_S", "beta_M")
    out: dict[str, list[float]] = {k: [] for k in keys}
    for i in v.non_overlap_indices(796):
        for k in PLACEBO_SHIFTS:
            pairs = [(names[i + j], names[(i + j + k) % len(names)]) for j in range(v.WINDOW_DATES)]
            blocks = [v.rows_from_grid(shifted_grid(grids[a], grids[b])) for a, b in pairs]
            segs = [seg[a] * 1000 + seg[b] for a, b in pairs]
            d = v.design_from_blocks(blocks, segs)
            f, fa = v.fit_vecm(d), v.fit_vecm(d, beta_fixed=v.BETA_PHYS)
            fd = v.fit_vecm(v.design_from_blocks(blocks, segs, mode="session"))
            for key, val in zip(keys, (f.lam1, f.lr, f.t_alpha_l, f.alpha[1], f.adj["st"][1], f.adj["hl"], fa.lr, fa.adj["hl"], fd.lr, fd.adj["hl"], fa.alpha[1], fa.adj["st"][1], f.beta[0], f.beta[2])):
                out[key].append(float(val))
    a = {k: np.array(x) for k, x in out.items()}
    res = {
        "n_fits": int(len(a["lr"])),
        "shifts": list(PLACEBO_SHIFTS),
        "lr_reject": float((a["lr"] > v.CHI2_1_95).mean()),
        "t_reject": float((np.abs(a["t"]) > v.T_19_975).mean()),
        "alpha_neg": float((a["alpha_L"] < 0).mean()),
        "median_lam1": float(np.median(a["lam1"])),
        "st_L": v.summarise(a["st_L"]),
        "hl": v.summarise(a["hl"]),
        "alpha_L": v.summarise(a["alpha_L"]),
        "lam1": v.summarise(a["lam1"]),
        "beta_S": v.summarise(a["beta_S"]),
        "beta_M": v.summarise(a["beta_M"]),
        "physical_signs": float(((a["beta_S"] < 0) & (a["beta_M"] > 0)).mean()),
        "within_10pct": float(((np.abs(a["beta_S"] / v.BETA_PHYS[0] - 1) < 0.10) & (np.abs(a["beta_M"] / v.BETA_PHYS[2] - 1) < 0.10)).mean()),
        "st_L_ge_026": float((a["st_L"] >= 0.26).mean()),
        "st_L_ge_040": float((a["st_L"] >= 0.40).mean()),
        "st_L_in_0_1": float(((a["st_L"] >= 0) & (a["st_L"] <= 1)).mean()),
        "hl_lt_60": float((a["hl"] < 60).mean()),
        "a_lr_reject": float((a["a_lr"] > v.CHI2_1_95).mean()),
        "a_alpha_neg": float((a["a_alpha_L"] < 0).mean()),
        "a_st_L": v.summarise(a["a_st_L"]),
        "a_hl_median": float(np.nanmedian(a["a_hl"])),
        "d_lr_reject": float((a["d_lr"] > v.CHI2_1_95).mean()),
        "d_hl_median": float(np.nanmedian(a["d_hl"])),
    }
    print("placebo", {k: res[k] for k in ("n_fits", "lr_reject", "t_reject", "median_lam1", "a_lr_reject", "d_lr_reject", "d_hl_median")}, "hl", res["hl"]["median"], "st", res["st_L"]["median"], flush=True)
    return res


def table_md(rows: list[dict], real: dict) -> str:
    head = ["scenario", "true s~_L", "true hl", "LR rej", "t rej", "alpha_L<0", "median lambda_1", "s~_L q05", "median", "q95", "hl median", "hl q05", "hl q95", "beta_S q05", "q95"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        cells = [r["name"], r["true_st_L"], r["true_hl"], r["lr_reject"], r["t_reject"], r["alpha_neg"], r["median_lam1"], r["st_L"]["q05"], r["st_L"]["median"], r["st_L"]["q95"],
                 r["hl"]["median"], r["hl"]["q05"], r["hl"]["q95"], r["beta_S"]["q05"], r["beta_S"]["q95"]]  # fmt: skip
        lines.append("| " + " | ".join(c if isinstance(c, str) else ("n/a" if c is None else f"{c:.4g}") for c in cells) + " |")
    cells = ["REAL, all 796 dates", None, None, real["lr_reject"], real["t_reject"], real["alpha_neg"], real["median_lam1"], real["st_q05"], real["st_med"], real["st_q95"],
             real["hl_med"], real["hl_q05"], real["hl_q95"], real["bs_q05"], real["bs_q95"]]  # fmt: skip
    lines.append("| " + " | ".join(c if isinstance(c, str) else ("n/a" if c is None else f"{c:.4g}") for c in cells) + " |")
    return "\n".join(lines)


def table_fits_md(rows: list[dict], real: dict) -> str:
    """Primary, beta known (the synthetic analogue of sensitivity a) and one constant per session (d)."""
    head = ["scenario", "primary: hl median", "LR rej", "beta known: hl median", "LR rej", "one constant per session: hl median", "LR rej"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        cells = [r["name"], r["hl"]["median"], r["lr_reject"], r["fit_a"]["hl"]["median"], r["fit_a"]["lr_reject"], r["fit_d"]["hl"]["median"], r["fit_d"]["lr_reject"]]
        lines.append("| " + " | ".join(c if isinstance(c, str) else f"{c:.4g}" for c in cells) + " |")
    cells = ["REAL, all 796 dates (a: physical beta)", real["hl_med"], real["lr_reject"], real["a_hl_med"], real["a_lr_reject"], real["d_hl_med"], real["d_lr_reject"]]
    lines.append("| " + " | ".join(c if isinstance(c, str) else f"{c:.4g}" for c in cells) + " |")
    return "\n".join(lines)


def real_row() -> dict:
    per = pd.read_parquet(run.OUT / "per_date.parquet", columns=["lr_p", "t_alpha_L", "alpha_L", "lam1", "st_L", "hl", "beta_S", "n_dates", "a_hl", "a_lr_p", "d_hl", "d_lr_p"])
    from scipy import stats

    q = lambda c, p: float(per[c].quantile(p))  # noqa: E731
    return {
        "lr_reject": float((per["lr_p"] < 0.05).mean()),
        "t_reject": float((per["t_alpha_L"].abs() > stats.t.ppf(0.975, per["n_dates"] - 1)).mean()),
        "alpha_neg": float((per["alpha_L"] < 0).mean()),
        "median_lam1": q("lam1", 0.5), "st_q05": q("st_L", 0.05), "st_med": q("st_L", 0.5), "st_q95": q("st_L", 0.95),
        "hl_med": q("hl", 0.5), "hl_q05": q("hl", 0.05), "hl_q95": q("hl", 0.95), "bs_q05": q("beta_S", 0.05), "bs_q95": q("beta_S", 0.95),
        "a_hl_med": q("a_hl", 0.5), "a_lr_reject": float((per["a_lr_p"] < 0.05).mean()), "d_hl_med": q("d_hl", 0.5), "d_lr_reject": float((per["d_lr_p"] < 0.05).mean()),
    }  # fmt: skip


def main() -> None:
    os.nice(10)
    day = median_lam_date()
    truth = truth_at(day)
    print("truth date", day, "alpha", truth["alpha"], "beta", truth["beta"], "lam1", truth["lam1"], "hl", truth["hl"], "st_L", truth["st_L"], flush=True)
    ba = float(truth["beta"] @ truth["alpha"])
    b_s, b_m = truth["beta"][0], truth["beta"][2]
    h0 = np.array([ba / 2 / b_s, 0.0, ba / 2 / b_m])  # ZL does not adjust, the same beta'alpha
    all_l = np.array([0.0, ba, 0.0])  # ZL does all of it, the same beta'alpha
    none = np.zeros(3)
    rows = [
        run_scenario("R1 r = 1, as fitted at the truth date", truth["alpha"], truth, 1_000_000),
        run_scenario("R2 r = 1, ZL does not adjust (H0), same beta'alpha", h0, truth, 2_000_000),
        run_scenario("R3 r = 1, ZL does all of it, same beta'alpha", all_l, truth, 3_000_000),
        run_scenario("R4 r = 0, no cointegration at all", none, truth, 4_000_000),
        run_scenario("R5 as R2 with tails and scales measured on the real rows", h0, truth, 5_000_000, heavy=MEASURED),
        run_scenario("R6 as R4 with tails and scales measured on the real rows", none, truth, 6_000_000, heavy=MEASURED),
        run_scenario("R7 as R2, stress: t(4), session log SD 0.4, shape 0.8", h0, truth, 8_000_000, heavy=STRESS),
        run_scenario("R8 as R4, stress: t(4), session log SD 0.4, shape 0.8", none, truth, 9_000_000, heavy=STRESS),
    ]
    real = real_row()
    plc = placebo()
    report = {
        "placebo": plc,
        "measured_heavy": MEASURED,
        "stress_heavy": STRESS,
        "truth_rule": "[quote removed: 26 words]",
        "truth": {k: (val.tolist() if isinstance(val, np.ndarray) else val) for k, val in truth.items()},
        "scenarios": rows,
        "real": real,
        "m2_size_power": m2_size_power(),
        "boot_at_scale": boot_coverage(truth["alpha"], truth, 7_000_000, BOOT_WINDOWS_REAL),
        "boot_m2": m2_coverage((400_000, 500_000), BOOT_WINDOWS_M2 // 2),
    }
    report["markdown"] = markdown(report)
    (run.OUT / "calibration.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    print("calibration written", flush=True)


def placebo_md(p: dict, real: dict) -> str:
    return (
        f"[quote removed: 58 words]"
        f"[quote removed: 51 words]"
        f"[quote removed: 23 words]"
        f"[quote removed: 27 words]"
        f"[quote removed: 34 words]"
    )


def markdown(r: dict) -> str:
    t = r["truth"]
    m = r["m2_size_power"]
    ba = r["boot_at_scale"]
    b2 = r["boot_m2"]["ranges"]
    covers2 = sum(x["covers"] for x in b2.values())
    n2 = sum(x["windows"] for x in b2.values())
    return "\n".join([
        f"[quote removed: 77 words]",
        "",
        table_md(r["scenarios"], r["real"]),
        "",
        "[quote removed: 20 words]"beta known\"[quote removed: 18 words]",
        "",
        table_fits_md(r["scenarios"], r["real"]),
        "",
        placebo_md(r["placebo"], r["real"]),
        "",
        "[quote removed: 37 words]",
        "",
        f"[quote removed: 40 words]",
        "",
        f"[quote removed: 51 words]",
        "",
        "[quote removed: 83 words]",
        "",
        f"[quote removed: 70 words]",
    ])  # fmt: skip


def fast_scenario(report: dict) -> dict:
    """R9: can the fit see a fast closure at the real data's noise? The truth date's alpha, beta,
    Gamma and Sigma, with alpha scaled so that beta'alpha = -0.0387, M2's hl 17.56 min."""
    t = report["truth"]
    truth = {k: np.array(t[k]) for k in ("alpha", "beta", "gammas", "sigma")}
    alpha = truth["alpha"] * (-0.0387 / float(truth["beta"] @ truth["alpha"]))
    return run_scenario("R9 r = 1, same direction, alpha scaled to M2's hl 17.56 min", alpha, truth, 10_000_000)


def refresh_placebo() -> None:
    """Re-run the placebo and the fast scenario alone (deterministic), keeping the other sections."""
    path = run.OUT / "calibration.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    report["placebo"] = placebo()
    report["scenarios"] = [r for r in report["scenarios"] if not r["name"].startswith("R9")] + [fast_scenario(report)]
    report["markdown"] = markdown(report)
    path.write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["placebo"]:
        os.nice(10)
        refresh_placebo()
    else:
        main()
