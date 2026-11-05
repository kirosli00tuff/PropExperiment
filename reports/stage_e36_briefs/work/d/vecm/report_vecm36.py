"""report_vecm36: summaries of D/vecm/per_date.parquet into W/d/VECM_report.json and .md.

Reads finished numbers only. Nothing here fits, selects, gates or re-ranks. The hand-written
paragraphs live in report_plain.md (same folder) and are placed in the report as they stand.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import vecm36 as v  # noqa: E402

W_D = HERE.parent
D_ROOT = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = D_ROOT / "vecm"
SEARCH = D_ROOT / "search"
SETS = {"C": "S_crush", "P": "S_prop", "B": "S_book", "L": "S_pool"}
HOLDS = (15, 30, 60)
KILL_FULL = 0.26  # M2 line 971-972, printed values; exact 0.2618 and 0.405
KILL_HL20_H30 = 0.40
ITEMS = (
    "T", "n_dates", "n_segments", "lam1", "lam_star", "beta_S", "beta_M",
    "alpha_S", "alpha_L", "alpha_M", "beta_alpha", "s_S", "s_L", "s_M",
    "at_S", "at_L", "at_M", "beta_alphat", "st_S", "st_L", "st_M",
    "phi", "hl", "phi_c", "hl_c", "lr", "lr_p", "t_alpha_L", "se_alpha_L",
)  # fmt: skip
LABELS = {
    "T": "T, rows", "n_dates": "dates used", "n_segments": "segments used (constants)",
    "lam1": "lambda_1", "lam_star": "lambda*_1 (alpha_L = 0)", "beta_S": "beta_S (beta_L = 1)",
    "beta_M": "beta_M", "alpha_S": "alpha_S, c/bu per tick of z", "alpha_L": "alpha_L, ticks per tick of z",
    "alpha_M": "alpha_M, ticks per tick of z", "beta_alpha": "beta'alpha",
    "s_S": "s_S (plain)", "s_L": "s_L (plain)", "s_M": "s_M (plain)",
    "at_S": "alpha~_S", "at_L": "alpha~_L", "at_M": "alpha~_M", "beta_alphat": "beta'alpha~",
    "st_S": "s~_S", "st_L": "s~_L (headline s_L)", "st_M": "s~_M", "phi": "phi", "hl": "hl, min",
    "phi_c": "phi_c", "hl_c": "hl_c, min", "lr": "LR (alpha_L = 0)", "lr_p": "LR p-value",
    "t_alpha_L": "t of alpha_L (CR1)", "se_alpha_L": "CR1 SE of alpha_L",
}  # fmt: skip


def fmt(x: object) -> str:
    if x is None:
        return "undefined"
    if isinstance(x, (bool, np.bool_)):
        return str(bool(x))
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    val = float(x)
    if not np.isfinite(val):
        return "undefined"
    if val == 0.0:
        return "0"
    if abs(val) >= 1000 or abs(val) < 0.001:
        return f"{val:.4g}"
    return f"{val:.4f}" if abs(val) < 10 else f"{val:.2f}"


def table(rows: list[list[object]], head: list[str]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(fmt(c) if not isinstance(c, str) else c for c in r) + " |" for r in rows]
    return "\n".join(lines)


def clean(obj: object) -> object:
    """JSON with null for undefined numbers."""
    if isinstance(obj, dict):
        return {str(k): clean(val) for k, val in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(val) for val in obj]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        return float(obj) if np.isfinite(obj) else None
    return obj


# ------------------------------------------------------------------ blocks
def items_block(df: pd.DataFrame) -> dict:
    return {k: v.summarise(df[k].to_numpy(dtype=float)) for k in ITEMS}


def reject_block(df: pd.DataFrame, prefix: str = "") -> dict:
    p = df[prefix + "lr_p"].to_numpy(dtype=float)
    a = df[prefix + "alpha_L"].to_numpy(dtype=float)
    t = df[prefix + "t_alpha_L"].to_numpy(dtype=float)
    g = df[prefix + "n_dates"].to_numpy(dtype=float)
    n_def = int(np.isfinite(p).sum())
    lr = np.isfinite(p) & (p < 0.05)
    crit = stats.t.ppf(0.975, np.where(g > 1, g - 1, np.nan))
    with np.errstate(invalid="ignore"):
        t_rej = np.isfinite(t) & (np.abs(t) > crit)
    share = lambda m: float(m.sum()) / n_def if n_def else float("nan")  # noqa: E731
    return {
        "n_dates": int(len(df)),
        "n_defined": n_def,
        "lr_reject_n": int(lr.sum()),
        "lr_reject_share": share(lr),
        "lr_reject_alpha_neg": int((lr & (a < 0)).sum()),
        "lr_reject_alpha_pos": int((lr & (a > 0)).sum()),
        "t_reject_n": int(t_rej.sum()),
        "t_reject_share": share(t_rej),
        "t_reject_alpha_neg": int((t_rej & (a < 0)).sum()),
        "t_reject_alpha_pos": int((t_rej & (a > 0)).sum()),
        "both_reject_n": int((lr & t_rej).sum()),
        "alpha_neg_n": int((a < 0).sum()),
        "alpha_neg_share": share(a < 0),
    }


def kill_block(df: pd.DataFrame, prefix: str = "") -> dict:
    """Kill lines for reference, never a gate. The joint line uses each date's own hl in M2's
    s_L* = 2.38 x 0.11 / (D (1 - 2^-(h/hl))) at D = 1 c/bu."""
    st = df[prefix + "st_L"].to_numpy(dtype=float)
    hl = df[prefix + "hl"].to_numpy(dtype=float)
    hl_c = df[prefix + "hl_c"].to_numpy(dtype=float)
    a = df[prefix + "alpha_L"].to_numpy(dtype=float)
    p = df[prefix + "lr_p"].to_numpy(dtype=float)
    n = len(df)
    n_st = int(np.isfinite(st).sum())
    out: dict = {
        "n_dates": n,
        "st_L_defined": n_st,
        "st_L_ge_026_n": int((st >= KILL_FULL).sum()),
        "st_L_ge_026_share": float((st >= KILL_FULL).sum()) / n_st if n_st else float("nan"),
        "st_L_ge_040_n": int((st >= KILL_HL20_H30).sum()),
        "st_L_ge_040_share": float((st >= KILL_HL20_H30).sum()) / n_st if n_st else float("nan"),
        "st_L_in_0_1_n": int(((st >= 0) & (st <= 1)).sum()),
        "st_L_lt_0_n": int((st < 0).sum()),
        "st_L_gt_1_n": int((st > 1).sum()),
        "beta_alpha_neg_n": int((df[prefix + "beta_alpha"].to_numpy(dtype=float) < 0).sum()),
        "beta_alphat_neg_n": int((df[prefix + "beta_alphat"].to_numpy(dtype=float) < 0).sum()),
        "hl_undefined_n": int((~np.isfinite(hl)).sum()),
        "hl_c_undefined_n": int((~np.isfinite(hl_c)).sum()),
    }
    for h in HOLDS:
        out[f"hl_lt_{h}_n"] = int((hl < h).sum())
        out[f"hl_lt_{h}_share_of_all"] = float((hl < h).sum()) / n if n else float("nan")
        out[f"hl_c_lt_{h}_n"] = int((hl_c < h).sum())
        out[f"hl_c_lt_{h}_share_of_all"] = float((hl_c < h).sum()) / n if n else float("nan")
        with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
            star = v.COST_TICKS * v.ZL_TICK_IN_CRUSH / (1.0 - 2.0 ** (-(h / hl)))
            joint = (a < 0) & (p < 0.05) & (st >= star) & (hl < h)
        out[f"joint_closing_h{h}_n"] = int(joint.sum())
    return out


def beta_block(df: pd.DataFrame) -> dict:
    bs, bm = df["beta_S"].to_numpy(dtype=float), df["beta_M"].to_numpy(dtype=float)
    near = (np.abs(bs / v.BETA_PHYS[0] - 1) < 0.10) & (np.abs(bm / v.BETA_PHYS[2] - 1) < 0.10)
    return {
        "physical_signs_n": int(((bs < 0) & (bm > 0)).sum()),
        "within_10pct_of_phys_n": int(near.sum()),
        "n": int(len(df)),
    }


def window_block(df: pd.DataFrame, boot: pd.DataFrame) -> dict:
    """The 40 non-overlapping windows: their summary, and the t-based CI of each item's mean."""
    w = df[df["oof_index"] % v.WINDOW_DATES == 0]
    items = {}
    for k in ITEMS:
        x = w[k].to_numpy(dtype=float)
        lo, hi = v.t_ci(x)
        items[k] = {**v.summarise(x), "ci95_lo": lo, "ci95_hi": hi}
    b = boot[boot["date"].isin(w["date"])]
    return {
        "n_windows": int(len(w)),
        "items": items,
        "reject": reject_block(w),
        "kill": kill_block(w),
        "boot": {
            "n_windows": int(len(b)),
            "n_boot": int(b["n_boot"].max()) if len(b) else 0,
            "excludes_zero_n": int(b["excludes_zero"].sum()),
            "excludes_zero_share": float(b["excludes_zero"].mean()) if len(b) else float("nan"),
            "ci_above_zero_n": int((b["q025"] > 0).sum()),
            "ci_below_zero_n": int((b["q975"] < 0).sum()),
            "ci_above_026_n": int((b["q025"] >= KILL_FULL).sum()),
            "ci_below_026_n": int((b["q975"] < KILL_FULL).sum()),
            "min_n_defined": int(b["n_defined"].min()) if len(b) else 0,
        },
    }


def summary(df: pd.DataFrame, boot: pd.DataFrame) -> dict:
    by_year = {
        int(y): {"items": items_block(g), "reject": reject_block(g), "kill": kill_block(g)}
        for y, g in df.groupby("year")
    }
    return {
        "n_dates": int(len(df)),
        "items": items_block(df),
        "reject": reject_block(df),
        "kill": kill_block(df),
        "beta": beta_block(df),
        "by_year": by_year,
        "windows_40": window_block(df, boot),
    }


def sensitivity_lines(df: pd.DataFrame) -> dict:
    out = {}
    for name, prefix in (("primary", ""), ("a", "a_"), ("b", "b_"), ("c", "c_"), ("d", "d_")):
        r = reject_block(df, prefix)
        out[name] = {
            "n_defined": r["n_defined"],
            "median_st_L": float(np.nanmedian(df[prefix + "st_L"].to_numpy(dtype=float))),
            "median_hl": float(np.nanmedian(df[prefix + "hl"].to_numpy(dtype=float))),
            "hl_undefined_n": int((~np.isfinite(df[prefix + "hl"].to_numpy(dtype=float))).sum()),
            "median_alpha_L": float(np.nanmedian(df[prefix + "alpha_L"].to_numpy(dtype=float))),
            "lr_reject_share": r["lr_reject_share"],
            "t_reject_share": r["t_reject_share"],
            "alpha_neg_share": r["alpha_neg_share"],
            "kill": kill_block(df, prefix),
        }
    return out


def untraded_note(traded: list[str], oof: list[str]) -> str:
    """How the dates with no trade split, by P1.4's exclusion."""
    import run_vecm36 as run

    cal = run.calendar()
    excluded = {d for d in oof if cal.excluded(d)[0]}
    traded_set = set(traded)
    other = [d for d in oof if d not in traded_set and d not in excluded]
    return (
        f"[quote removed: 22 words]"
        f"[quote removed: 17 words]"
    )


def file_hashes() -> str:
    import hashlib

    rows = []
    for path in (*[HERE / n for n in ("vecm36.py", "run_vecm36.py", "report_vecm36.py", "calib_vecm36.py", "anchors_vecm36.py", "selfcheck_vecm36.py", "test_vecm36.py", "test_vecm36.log", "selfcheck_vecm36.log")],
                 *[OUT / n for n in ("per_date.parquet", "boot_windows.parquet", "drops.parquet", "calibration.json", "anchors.json", "manifest.json")]):  # fmt: skip
        rows.append([str(path), hashlib.sha256(path.read_bytes()).hexdigest()])
    return table(rows, ["file", "sha256"])


def set_dates() -> dict[str, dict]:
    """For each set, the dates on which at least one of its configurations traded."""
    out: dict[str, dict] = {}
    for letter, name in SETS.items():
        cids = sorted(p for p in SEARCH.glob(f"E36-{letter}*") if (p / "daily.parquet").is_file())
        traded: set[str] = set()
        for cid in cids:
            daily = pd.read_parquet(cid / "daily.parquet", columns=["date", "n_trades"])
            traded |= set(daily.loc[daily["n_trades"] > 0, "date"].astype(str))
        out[name] = {"n_configs": len(cids), "dates": sorted(traded)}
    return out


# ------------------------------------------------------------------ markdown
def items_table(items: dict, with_ci: bool = False) -> str:
    head = ["item", "n def", "undef", "q05", "q25", "median", "q75", "q95", "mean"]
    if with_ci:
        head += ["95% CI of mean, lo", "hi"]
    rows = []
    for k in ITEMS:
        s = items[k]
        row = [LABELS[k], s["n_defined"], s["n_undefined"], s["q05"], s["q25"], s["median"], s["q75"], s["q95"], s["mean"]]
        if with_ci:
            row += [s["ci95_lo"], s["ci95_hi"]]
        rows.append(row)
    return table(rows, head)


def reject_table(blocks: dict[str, dict]) -> str:
    rows = [
        [name, r["n_defined"], r["lr_reject_n"], r["lr_reject_share"], r["lr_reject_alpha_neg"],
         r["lr_reject_alpha_pos"], r["t_reject_n"], r["t_reject_share"], r["t_reject_alpha_neg"],
         r["t_reject_alpha_pos"], r["alpha_neg_n"], r["alpha_neg_share"]]
        for name, r in blocks.items()
    ]  # fmt: skip
    return table(rows, ["scope", "n def", "LR rej n", "LR rej share", "LR rej alpha_L<0", "LR rej alpha_L>0",
                        "t rej n", "t rej share", "t rej alpha_L<0", "t rej alpha_L>0", "alpha_L<0 n", "alpha_L<0 share"])  # fmt: skip


def kill_table(blocks: dict[str, dict]) -> str:
    rows = []
    for name, k in blocks.items():
        rows.append(
            [name, k["n_dates"], k["st_L_ge_026_share"], k["st_L_ge_040_share"], k["hl_undefined_n"],
             k["hl_lt_15_share_of_all"], k["hl_lt_30_share_of_all"], k["hl_lt_60_share_of_all"],
             k["hl_c_lt_15_share_of_all"], k["hl_c_lt_30_share_of_all"], k["hl_c_lt_60_share_of_all"],
             k["joint_closing_h15_n"], k["joint_closing_h30_n"], k["joint_closing_h60_n"]]
        )  # fmt: skip
    return table(rows, ["scope", "dates", "s~_L >= 0.26", "s~_L >= 0.40", "hl undef", "hl<15", "hl<30", "hl<60",
                        "hl_c<15", "hl_c<30", "hl_c<60", "joint h15", "joint h30", "joint h60"])  # fmt: skip


def sens_table(sens: dict) -> str:
    names = {
        "primary": "primary (R-V1 to R-V5)",
        "a": "(a) beta fixed at beta_phys, alpha and Gamma by OLS on the same rows",
        "b": "(b) lag 4 (VAR(5) reading), stack of 6 stamps",
        "c": "[quote removed: 16 words]",
        "d": "(d) one constant per session",
    }
    rows = [
        [names[k], s["n_defined"], s["median_st_L"], s["median_hl"], s["hl_undefined_n"], s["median_alpha_L"],
         s["lr_reject_share"], s["t_reject_share"], s["alpha_neg_share"]]
        for k, s in sens.items()
    ]  # fmt: skip
    return table(rows, ["line", "n def", "median s~_L", "median hl", "hl undef", "median alpha_L",
                        "share rejecting (LR)", "share rejecting (t)", "alpha_L<0 share"])  # fmt: skip


def checks_section(drops: pd.DataFrame, per: pd.DataFrame) -> tuple[dict, str]:
    roots = v.ROOTS
    c = {
        "n_dates": int(len(drops)),
        "off_tick": {r: int(drops[f"off_tick_{r}"].sum()) for r in roots},
        "off_tick_exact": {r: int(drops[f"off_tick_exact_{r}"].sum()) for r in roots},
        "bars_in_session": {r: int(drops[f"bars_{r}"].sum()) for r in roots},
        "undef_close": {r: int(drops[f"undef_close_{r}"].sum()) for r in roots},
        "zero_volume": {r: int(drops[f"zero_volume_{r}"].sum()) for r in roots},
        "dup_stamps": {r: int(drops[f"dup_stamps_{r}"].sum()) for r in roots},
        "dates_two_ids_session": {r: int((drops[f"n_ids_session_{r}"] > 1).sum()) for r in roots},
        "dates_two_ids_trade_date": {r: int((drops[f"n_ids_date_{r}"] > 1).sum()) for r in roots},
        "zl_bars_not_front": int(drops["zl_bars_not_front"].sum()),
        "dates_zl_bars_not_front": int((drops["zl_bars_not_front"] > 0).sum()),
        "segments_816": int(drops["segment"].max() + 1),
        "rows": {k: int(drops[f"rows_{k}"].sum()) for k in ("candidates", "kept", "dropped", "no_stack", "missing", "marked", "id_change")},
        "rows_kept_per_date": v.summarise(drops["rows_kept"].to_numpy(dtype=float)),
        "dates_with_no_row": int((drops["rows_kept"] == 0).sum()),
        "dates_with_release": int((drops["n_releases"] > 0).sum()),
    }
    rows = [[r, c["bars_in_session"][r], c["off_tick"][r], c["off_tick_exact"][r], c["undef_close"][r], c["zero_volume"][r],
             c["dup_stamps"][r], c["dates_two_ids_session"][r], c["dates_two_ids_trade_date"][r]] for r in roots]  # fmt: skip
    t1 = table(rows, ["root", "bars in session, 816 dates", "off tick (float tol 1e-6)", "off tick (exact)", "undefined close",
                      "zero volume", "two bars on a stamp", "dates, two ids in session", "dates, two ids in the trade date"])  # fmt: skip
    r2 = c["rows"]
    t2 = table([[r2["candidates"], r2["kept"], r2["dropped"], r2["no_stack"], r2["missing"], r2["marked"], r2["id_change"]]],
               ["stamps", "rows kept", "dropped", "no stack (first 6 of a session)", "missing bar in stack", "marked stamp in stack", "two ids in stack"])  # fmt: skip
    q = c["rows_kept_per_date"]
    text = (
        f"[quote removed: 18 words]"
        f"Rows kept per date: q05 {fmt(q['q05'])}, median {fmt(q['median'])}, q95 {fmt(q['q95'])}, of at most 284. "
        f"Dates with no row: {c['dates_with_no_row']}. Dates with a release mark: {c['dates_with_release']}.\n\n"
        f"ZL bars whose instrument_id differs from the 0.3 front: {c['zl_bars_not_front']} bars on "
        f"{c['dates_zl_bars_not_front']} dates. Segments over the 816 dates (cal36.segment_id): {c['segments_816']}."
    )
    return c, text


def set_section(name: str, info: dict, s: dict) -> str:
    return (
        f"### {name}: {info['n_configs']} configurations, {s['n_dates']} dates with at least one trade\n\n"
        f"{items_table(s['items'])}\n\n"
        f"Non-overlapping windows whose D traded: {s['windows_40']['n_windows']}; CI of s~_L excludes 0 on "
        f"{s['windows_40']['boot']['excludes_zero_n']} of {s['windows_40']['boot']['n_windows']}.\n"
    )


def build() -> None:
    per = pd.read_parquet(OUT / "per_date.parquet")
    boot = pd.read_parquet(OUT / "boot_windows.parquet")
    drops = pd.read_parquet(OUT / "drops.parquet")
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    calib_path = OUT / "calibration.json"
    calib = json.loads(calib_path.read_text(encoding="utf-8")) if calib_path.is_file() else None
    checks, checks_md = checks_section(drops, per)
    allsum = summary(per, boot)
    sens = sensitivity_lines(per)
    sets_info = set_dates()
    sets = {}
    for name, info in sets_info.items():
        sub = per[per["date"].isin(info["dates"])]
        sets[name] = summary(sub, boot)
    report = {
        "manifest": manifest,
        "checks": checks,
        "all_dates": allsum,
        "sensitivities": sens,
        "sets": {n: {"n_configs": sets_info[n]["n_configs"], **sets[n]} for n in sets},
        "boot_windows": boot.to_dict(orient="records"),
        "calibration": calib,
        "built_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }
    (W_D / "VECM_report.json").write_text(json.dumps(clean(report), indent=1, sort_keys=True), encoding="utf-8")
    plain = (HERE / "report_plain.md").read_text(encoding="utf-8") if (HERE / "report_plain.md").is_file() else "[quote removed: 53 words]"
    (W_D / "VECM_report.md").write_text(markdown(allsum, sens, sets, sets_info, boot, checks_md, plain, calib, manifest, per["date"].astype(str).tolist()), encoding="utf-8")
    print("report written:", len(per), "dates;", {n: sets[n]["n_dates"] for n in sets})


def markdown(allsum: dict, sens: dict, sets: dict, sets_info: dict, boot: pd.DataFrame, checks_md: str, plain: str,
             calib: dict | None, manifest: dict, allsum_dates: list[str]) -> str:  # fmt: skip
    wnd = allsum["windows_40"]
    b = wnd["boot"]
    year_blocks = allsum["by_year"]
    year_tables = "\n\n".join(f"### {y} ({s['reject']['n_dates']} dates)\n\n{items_table(s['items'])}" for y, s in year_blocks.items())
    reject_rows = {"all 796 dates": allsum["reject"], "40 windows": wnd["reject"], **{str(y): s["reject"] for y, s in year_blocks.items()}}
    kill_rows = {"all 796 dates": allsum["kill"], "40 windows": wnd["kill"], **{str(y): s["kill"] for y, s in year_blocks.items()},
                 "(a) physical beta, all dates": sens["a"]["kill"]}  # fmt: skip
    groups: dict[tuple, list[str]] = {}
    for n, info in sets_info.items():
        groups.setdefault(tuple(info["dates"]), []).append(n)
    named = {" = ".join(names): names[0] for names in groups.values()}
    set_rej = {label: sets[n]["reject"] for label, n in named.items()}
    set_kill = {label: sets[n]["kill"] for label, n in named.items()}
    same_note = (
        f"[quote removed: 29 words]"
        if len(groups) == 1
        else "The sets' date lists differ, so each has its own table."
    )
    boot_rows = [[int(r.window), str(r.date), r.st_L, r.q025, r.q975, bool(r.excludes_zero), int(r.n_defined)] for r in boot.itertuples()]
    calib_md = calibration_md(calib)
    return "\n".join([
        "# Stage E.36 P6.5 VECM report (branch N): which leg adjusts",
        "",
        "A report only. Protocol v1.1 lines 494-498: \"the VECM report (M2 d): for every set, after P8's result is written and hashed, "
        "whether or not anything passes ... It selects nothing.\" Nothing here selects, gates or re-ranks anything, and Tier A stays empty whatever these numbers say.",
        "",
        f"Code sha256 (vecm36.py + run_vecm36.py): {manifest['code_sha256']}. Per-date file: {manifest['per_date']['path']}, sha256 {manifest['per_date']['sha256']}, {manifest['per_date']['rows']} rows.",
        "",
        "## 1. What the numbers say",
        "",
        plain.strip(),
        "",
        "## 2. The lead's readings, quoted from the brief",
        "",
        READINGS,
        "",
        "## 3. Data checks over the 816 dates",
        "",
        checks_md,
        "",
        "## 4. All 796 OOF dates (this table applies to all four sets)",
        "",
        "[quote removed: 35 words]",
        "[quote removed: 59 words]",
        "[quote removed: 25 words]",
        "",
        items_table(allsum["items"]),
        "",
        f"[quote removed: 25 words]",
        f"[quote removed: 28 words]",
        "",
        "## 5. By calendar year (year of D)",
        "",
        year_tables,
        "",
        "## 6. The 40 non-overlapping windows (D at OOF index 0, 20, ..., 780)",
        "",
        "[quote removed: 17 words]",
        "",
        items_table(wnd["items"], with_ci=True),
        "",
        "[quote removed: 37 words]",
        f"[quote removed: 70 words]",
        "",
        table(boot_rows, ["window", "D", "s~_L", "CI lo", "CI hi", "excludes 0", "replicates defined"]),
        "",
        "## 7. Weak exogeneity, H0 alpha_L = 0 (primary LR; beside it the CR1 t)",
        "",
        "[quote removed: 37 words]",
        "",
        reject_table(reject_rows),
        "",
        "## 8. Kill lines, for reference and never a gate",
        "",
        KILL_TEXT,
        "",
        kill_table(kill_rows),
        "",
        "## 9. For every set",
        "",
        "[quote removed: 51 words]",
        "",
        same_note,
        "",
        untraded_note(next(iter(groups)), [str(d) for d in allsum_dates]),
        "",
        reject_table(set_rej),
        "",
        kill_table(set_kill),
        "",
        *[set_section(label, sets_info[n], sets[n]) for label, n in named.items()],
        "## 10. Sensitivities",
        "",
        "[quote removed: 59 words]",
        "",
        sens_table(sens),
        "",
        "## 11. Size and coverage on synthetic data",
        "",
        calib_md,
        "",
        f"[quote removed: 24 words]",
        "",
        "## 12. Tracing a number",
        "",
        TRACE_TEXT,
        "",
        "## 13. Files",
        "",
        file_hashes(),
        "",
    ])  # fmt: skip


def calibration_md(calib: dict | None) -> str:
    if not calib:
        return "No calibration file."
    return calib.get("markdown", "") or json.dumps(calib)[:2000]


READINGS = """- R-V1: "Day session 08:30:00-13:20:00 CT (0.3): stamps 08:30 to 13:19, at most 290 a date (READING R-V1: 0.3's day session, not the 08:35-13:13 label span)."
- R-V2: "Rows (READING R-V2, \"clean\"[quote removed: 98 words]"
- R-V3: "[quote removed: 29 words]"
- R-V4: "[quote removed: 74 words]"
- R-V5: "[quote removed: 75 words]"

How the code applies R-V4 where the text leaves a choice: a row's constant group is (cal36.segment_id of its date, the row's three instrument_ids). The ids make a date whose bars carry two ids break exactly where they change; when no day session holds two ids this equals plain cal36.segment_id. cal36's segment key also holds the ZL bar ids (its READING DataCoder36-4)."""

KILL_TEXT = """M2's conditions. Line 938-939: "ZL is tradable on the crush only if it is a closing leg (alpha_L != 0, with the right sign and a large enough share) and the closure is fast against the hold (hl < h)." Line 711: "expected gross G = s_L x D x (1 - 2^-m) / 0.11 ZL ticks; break-even share s_L* = 2.38 x 0.11 / (D (1 - 2^-m))", with D the dislocation in c/bu and m = h / hl. Lines 971-972: "The kill line is s_L* from (a): 0.26 at full reversion, 0.40 at hl 20 and h 30" (exactly 0.2618 and 0.405, at D = 1 c/bu).

These lines take z as the physical crush in c/bu. Off physical beta they are only approximate, so line (a) is given as well. hl shares below are of all dates in the scope, an undefined hl counting as not below. "joint h" counts dates with alpha_L < 0, LR rejecting at 5%, hl < h, and s~_L at or above s_L* at D = 1 c/bu for that date's own hl and that h."""

TRACE_TEXT = """Every per-date number is a column of D/vecm/per_date.parquet: T, n_dates, n_segments, lam1, lam_star, beta_S, beta_L, beta_M, alpha_S/L/M, beta_alpha, s_S/L/M (plain), at_S/L/M (alpha~), beta_alphat, st_S/L/M (s~; st_L is the headline s_L), phi, hl, phi_c, hl_c, lr, lr_p, t_alpha_L, se_alpha_L, first_row_ns, last_row_ns; the same fields with prefix a_, b_, c_, d_ for the sensitivities. Rows and drop reasons per date: D/vecm/drops.parquet (all 816 dates). Bootstrap: D/vecm/boot_windows.parquet. To reprint one date's fit: `nice -n 10 uv run python reports/stage_e36_briefs/work/d/vecm/run_vecm36.py one YYYY-MM-DD`. Every table above is computed by report_vecm36.py from those files, and VECM_report.json holds the unrounded values and each set's by-year and window detail.

Conventions an independent re-implementation needs: S_ij = R_i'R_j / T with T the row count; lambda_1 is the largest root; beta = v / v_L; CR1 factor G/(G - 1) x (N - 1)/(N - K) with K = 1 + 3 lag + constants; hl in minutes; p-value erfc(sqrt(LR / 2))."""


if __name__ == "__main__":
    build()
