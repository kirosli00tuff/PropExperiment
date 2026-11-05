"""Stage E.36 Part D statistics (StatsCoder): pure functions, no file I/O.

Adapted from reports/stage_e33c_briefs/work/stats/dstats_lib.py (sha256 in SOURCES.sha256); every constant is E.36's.
Independent of select36.py (frozen pipeline): the gates of P8 are written here from the protocol text (protocol v1.1
P7.2, P8, and E.32 P6.2, P8 through the mirror rule 0.4). Statistics of daily series use the program's moments() and
t_stat(), passed in by the caller, so this module imports nothing from the repo and is testable alone.
"""
from __future__ import annotations

import math
from statistics import NormalDist, fmean, pstdev
from typing import Callable, Sequence

Z = NormalDist()

# ---------------------------------------------------------------- declared numbers (protocol v1.1)
T_DISC = 796
FOLD_SIZES = (133, 133, 133, 133, 132, 132)          # E.32 P6.1
F_TOPSTEP = 0.880                                    # 0.5, INTERFACE36 section 2: ZL ticks per round trip
G1_MIN_PER_DATE, G1_MIN_SHARE = 1.0, 0.5             # P8 G1
G2_MIN_NET = 0.50                                    # P8 G2: ZL ticks
G3_DSR = 0.95                                        # P8 G3
G5A_MIN_Q, G5B_MAX_SHARE, G5C_MIN_T = 9, 0.25, 2.5   # P8 G5 through E.32 lines 758-763
SIGMA_H = {15: 20.37, 30: 28.10, 60: 38.21}          # 0.5, standard numbers (power only)
FH_GRID_CAPS = {15: 17, 30: 8, 60: 4}                # 0.5 and P7.2
SET_INDEX = {"C": 1, "P": 2, "B": 3, "L": 4}         # P8: S_crush 1, S_prop 2, S_book 3, S_pool 4
SET_NAME = {"C": "S_crush", "P": "S_prop", "B": "S_book", "L": "S_pool"}
RUN_ORDER_SETS = ("L", "C", "B", "P")                # P7.1
LABEL_KEY = {"F15": (15, 0), "F30": (30, 0), "F60": (60, 0), "T15": (15, 1), "T30": (30, 1)}
GRID_ORDER = ("L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200")


def all_ids() -> list:
    """The 200 E36 ids in the P7.1 run order."""
    return [f"E36-{s}{lab}{g}" for s in RUN_ORDER_SETS for lab in LABEL_KEY for g in GRID_ORDER]


def parse_id(cid: str) -> dict:
    """Split an id of INTERFACE36 3.4: E36-<set><label><grid>."""
    body = cid.split("-", 1)[1]
    st, lab, grid = body[:1], body[1:4], body[4:]
    if st not in SET_INDEX or lab not in LABEL_KEY or grid not in GRID_ORDER:
        raise ValueError(f"not a P7.1 id: {cid!r}")
    return {"set": st, "set_name": SET_NAME[st], "label": lab, "grid": grid, "h": LABEL_KEY[lab][0],
            "family": "LOGIT" if grid[0] == "L" else "LGBM"}


# ---------------------------------------------------------------- calendar groupings
def quarter_key(d: str) -> str:
    """P8 G5 (a): calendar quarters Dec-Feb, Mar-May, Jun-Aug, Sep-Nov, named by their first month."""
    y, m = int(d[:4]), int(d[5:7])
    if m == 12:
        return f"{y:04d}-12"
    if m <= 2:
        return f"{y - 1:04d}-12"
    return f"{y:04d}-{3 * (m // 3):02d}"


def group_indices(dates: Sequence[str], keyf: Callable[[str], str]) -> dict:
    """Positions of the dates under each key, keys in first-seen order."""
    out: dict = {}
    for j, d in enumerate(dates):
        out.setdefault(keyf(d), []).append(j)
    return out


def fold_slices(n: int = T_DISC) -> list:
    """E.32 P6.1 contiguous blocks of 133, 133, 133, 133, 132, 132 dates."""
    if sum(FOLD_SIZES) != n:
        raise ValueError(f"fold sizes sum to {sum(FOLD_SIZES)}, not {n}")
    out, start = [], 0
    for size in FOLD_SIZES:
        out.append(list(range(start, start + size)))
        start += size
    return out


def tercile_slices(dates: Sequence[str], sigma: Sequence[float]) -> list:
    """P8 G5 (d): dates sorted by sigma_ZL(D) ascending, ties by date; ranks 1-265, 266-530, 531-796."""
    order = sorted(range(len(dates)), key=lambda j: (float(sigma[j]), dates[j]))
    n3 = len(dates) // 3
    return [order[:n3], order[n3:2 * n3], order[2 * n3:]]


# ---------------------------------------------------------------- gates (P8)
def se_sharpe_g4(sr: float, skew: float, kurt: float, t: int) -> float | None:
    """P8 G4 se; None when the radicand is not positive (G4 then fails)."""
    rad = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr
    return math.sqrt(rad / (t - 1)) if rad > 0 else None


def largest_month(x: Sequence[float], dates: Sequence[str]) -> dict:
    """[quote removed: 18 words]"""
    sums = {k: math.fsum(x[j] for j in idx) for k, idx in group_indices(dates, lambda d: d[:7]).items()}
    k_max = max(sums, key=lambda k: (sums[k], k))
    total = math.fsum(x)
    return {"month": k_max, "max_month_sum": sums[k_max], "total": total,
            "share": sums[k_max] / total if total > 0 else None}


def g5_parts(x: Sequence[float], dates: Sequence[str], sigma: Sequence[float],
             moments: Callable, t_stat: Callable) -> dict:
    """P8 G5 (a)-(d) with every value used (an undefined leave-one-month-out t fails (c))."""
    quarters = group_indices(dates, quarter_key)
    months = group_indices(dates, lambda d: d[:7])
    q_means = {k: math.fsum(x[j] for j in idx) / len(idx) for k, idx in quarters.items()}
    q_pos = sum(1 for v in q_means.values() if v > 0)
    lm = largest_month(x, dates)
    lomo = {}
    for k, idx in months.items():
        drop = set(idx)
        rest = [x[j] for j in range(len(x)) if j not in drop]
        lomo[k] = t_stat(moments(rest)) if len(rest) >= 2 else None
    lomo_def = [v for v in lomo.values() if v is not None]
    terc = [math.fsum(x[j] for j in s) / len(s) for s in tercile_slices(dates, sigma)]
    a = q_pos >= G5A_MIN_Q
    b = lm["total"] > 0 and lm["max_month_sum"] <= G5B_MAX_SHARE * lm["total"]
    c = all(v is not None and v >= G5C_MIN_T for v in lomo.values())
    d = all(v > 0 for v in terc)
    return {"a": a, "quarters_positive": q_pos, "n_quarters": len(quarters), "quarter_means": q_means, "b": b,
            "total": lm["total"], "max_month": lm["month"], "max_month_sum": lm["max_month_sum"],
            "max_month_share": lm["share"], "c": c, "min_lomo_t": min(lomo_def) if lomo_def else None,
            "lomo_undefined": sum(1 for v in lomo.values() if v is None), "d": d, "tercile_means": terc,
            "pass": a and b and c and d}


def evaluate(x: Sequence[float], n_trades: Sequence[int], dates: Sequence[str], sigma: Sequence[float],
             n_trials: int, b_test: float, moments: Callable, t_stat: Callable, dsr_fn: Callable) -> dict:
    """Every P8 gate for one configuration with a series. dsr_fn = funnel's deflated_sharpe_ratio."""
    t = len(dates)
    x = [float(v) for v in x]
    nt = [int(v) for v in n_trades]
    mom = moments(x)
    count, with_trade, total = sum(nt), sum(1 for k in nt if k > 0), math.fsum(x)
    mnpt = total / count if count else None
    dsr = None
    if mom["sd"] > 0:
        try:
            dsr = dsr_fn(mom["sharpe"], t, n_trials, 1.0 / (t - 1), mom["skew"],
                         mom["kurtosis"])["deflated_sharpe_ratio"]
        except ValueError:
            dsr = None
    se = se_sharpe_g4(mom["sharpe"], mom["skew"], mom["kurtosis"], t) if mom["sd"] > 0 else None
    g5 = g5_parts(x, dates, sigma, moments, t_stat)
    gates = {"G1": count >= G1_MIN_PER_DATE * t and with_trade >= G1_MIN_SHARE * t,
             "G2": mnpt is not None and mnpt >= G2_MIN_NET,
             "G3": dsr is not None and dsr > G3_DSR,
             "G4": se is not None and mom["sharpe"] - se >= b_test,
             "G5": g5["pass"]}
    return {"moments": mom, "sharpe": mom["sharpe"], "t": t_stat(mom), "constant": mom["sd"] == 0,
            "trade_count": count, "trades_per_date": count / t, "dates_with_trade": with_trade,
            "share_dates_with_trade": with_trade / t, "total_net": total, "mean_net_per_trade": mnpt,
            "dsr": dsr, "se": se, "sr_lower": None if se is None else mom["sharpe"] - se, "g5": g5,
            "gates": gates}


def funnel(gate_rows: Sequence[dict]) -> dict:
    """Counts passing each gate alone and in order G1..G5."""
    names = ("G1", "G2", "G3", "G4", "G5")
    alone = {g: sum(1 for r in gate_rows if r[g]) for g in names}
    in_order, alive = {}, list(gate_rows)
    for g in names:
        alive = [r for r in alive if r[g]]
        in_order["G1" if g == "G1" else f"G1..{g}"] = len(alive)
    return {"alone": alone, "in_order": in_order}


def rank_key(cid: str, sharpe: float, trade_count: int) -> tuple:
    """P8 total order: round(SR_d, 4) descending (Python round); fewer trades; LOGIT first; lower set; shorter h, FH
    before TB at equal h; earlier grid point."""
    p = parse_id(cid)
    lab = LABEL_KEY[p["label"]]
    return (-round(sharpe, 4), trade_count, 0 if p["family"] == "LOGIT" else 1, SET_INDEX[p["set"]],
            lab[0], lab[1], GRID_ORDER.index(p["grid"]))


# ---------------------------------------------------------------- reports (never gates)
def one_sided_p(t: float | None) -> float:
    """[quote removed: 26 words]"""
    return 1.0 if t is None else 1.0 - Z.cdf(t)


def bh_count(pvals: Sequence[float], q: float) -> int:
    """Benjamini-Hochberg step-up: the largest rank k with p_(k) <= k q / m."""
    ps, m, k_max = sorted(pvals), len(pvals), 0
    for k, p in enumerate(ps, 1):
        if p <= k * q / m:
            k_max = k
    return k_max


def bh_closest(pvals: Sequence[float], q: float) -> dict:
    """[quote removed: 27 words]"""
    ps, m = sorted(pvals), len(pvals)
    k_best, ratio = min(((k, p / (k * q / m)) for k, p in enumerate(ps, 1)), key=lambda v: (v[1], v[0]))
    return {"rank": k_best, "p": ps[k_best - 1], "line": k_best * q / m, "ratio_p_to_line": ratio}


def holm_count(pvals: Sequence[float], alpha: float) -> int:
    """Holm step-down: reject while p_(k) <= alpha / (m - k + 1)."""
    ps, m, n = sorted(pvals), len(pvals), 0
    for k, p in enumerate(ps, 1):
        if p <= alpha / (m - k + 1):
            n += 1
        else:
            break
    return n


def se_normal(sr: float, t: int) -> float:
    """se of a daily Sharpe at normal moments (skew 0, kurtosis 3)."""
    return math.sqrt((1 + 0.5 * sr * sr) / (t - 1))


def s80_at_bar(bar: float, t: int, power: float = 0.80) -> float:
    """P7.2's convention, se taken at the bar: bar + z_power se(bar)."""
    return bar + Z.inv_cdf(power) * se_normal(bar, t)


def e80_formula(sr80: float, sigma_h: float, n_per_date: float) -> float:
    """[quote removed: 19 words]"""
    return sr80 * sigma_h / math.sqrt(n_per_date)


def e80_measured(sr80: float, sd_daily: float, trades_per_date: float) -> float | None:
    """[quote removed: 19 words]"""
    if trades_per_date <= 0 or not sd_daily > 0:
        return None
    return sr80 * sd_daily / trades_per_date


def quantiles(xs: Sequence[float], qs: Sequence[float] = (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)) -> dict:
    """Linear-interpolation quantiles (numpy's default method), stdlib only."""
    s = sorted(float(v) for v in xs)
    if not s:
        return {}
    out = {}
    for q in qs:
        pos = q * (len(s) - 1)
        lo = int(math.floor(pos))
        hi = min(lo + 1, len(s) - 1)
        out[f"q{q:g}"] = s[lo] + (s[hi] - s[lo]) * (pos - lo)
    return out


def summary(xs: Sequence[float]) -> dict:
    """[quote removed: 16 words]"""
    v = [float(a) for a in xs]
    if not v:
        return {"n": 0}
    return {"n": len(v), "mean": fmean(v), "sd": pstdev(v), **quantiles(v)}


def diff_num(a, b) -> float | None:
    """Absolute difference; inf when exactly one side is undefined; None when both are."""
    if a is None and b is None:
        return None
    if a is None or b is None:
        return math.inf
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a == b else math.inf
    return abs(float(a) - float(b))


def max_diffs(rows: dict) -> dict:
    """Field-wise maximum over the per-configuration difference rows."""
    out: dict = {}
    for r in rows.values():
        for k, v in r.items():
            if v is not None:
                out[k] = max(out.get(k, 0.0), v)
    return out


def centred_spread(by_cfg: dict) -> dict:
    """P4.2's statistic on {config: [SR_d over seeds, None for a no-trade series]}: the SD of the null daily Sharpes,
    each centred on its configuration's mean. 'all' counts no-trade series as 0; 'nonconstant' leaves them out."""
    all_vals = {c: [0.0 if v is None else v for v in vs] for c, vs in by_cfg.items()}
    nc_vals = {c: [v for v in vs if v is not None] for c, vs in by_cfg.items()}
    nc_vals = {c: vs for c, vs in nc_vals.items() if vs}

    def spread(groups: dict) -> tuple:
        means = {c: math.fsum(vs) / len(vs) for c, vs in groups.items()}
        res = [v - means[c] for c, vs in groups.items() for v in vs]
        n = len(res)
        sd = math.sqrt(math.fsum(r * r for r in res) / n)
        return n, len(groups), sd, sd * math.sqrt(n / (n - len(groups)))

    n_a, k_a, sd_a, df_a = spread(all_vals)
    n_n, k_n, sd_n, df_n = spread(nc_vals)
    return {"all": {"n": n_a, "k": k_a, "sd": sd_a, "sd_df": df_a},
            "nonconstant": {"n": n_n, "k": k_n, "sd": sd_n, "sd_df": df_n}}
