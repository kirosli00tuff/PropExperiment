"""VerifyWorker (Stage E.36 Part D4): independent re-simulation of the 200 configurations.

Inputs (read only): D/search/<cid>/fold<k>.npz (OOF predictions p, mu_long, mu_short), the label store
D/labels/04a866e75225/<LABEL>/<date>.parquet, D/features/bf1ff5ecb006/_day/<date>.json (sigma_zl), and
pipeline/cal36.py for the OOF date list and the P1.4 exclusions. No pipeline search, select or label code is
read or imported.

Rules implemented (protocol v1.1 P3.5, P3.8, P6.1, P6.2; E.33 readings S03 (a), S04, S06 inherited by R-0):
- EV_long = sum_k p_k mu_long_k, EV_short likewise; long iff EV_long > max(EV_short, 0); short iff
  EV_short > max(EV_long, 0); an exact tie means no trade.
- When flat at grid minute i with entry_ok[i] and fewer than 20 entries made on D, apply the rule. A trade that
  the label store marks "made" for that side realises that side's net, entry and exit fill; the next decision is
  the first grid minute with t_ns >= exit_ns (searchsorted left). An entry not made leaves the account flat, the
  next minute decides, and it is not counted toward the cap (S03 a); it is logged.
- X_D = sum of the nets of the trades entered on D; 0 on OOF dates with no trade (excluded dates included).
- Statistics as P6.2: moments() formulas (population SD, Sharpe = mean / pstdev), t = mean / (sd / sqrt(n)),
  trade count, trades per date, mean net per trade, hit rate (net > 0), share of dates with a trade, per-fold,
  per-quarter (Dec-Feb, Mar-May, Jun-Aug, Sep-Nov keyed by the start month) and per-month sums, means within the
  sigma_ZL terciles (ranks 1-265, 266-530, 531-796 by (sigma_zl, date) ascending).
- mu check (P3.5): mu_long_k recomputed as the w-weighted mean of n_long over row_ok training rows with y = k,
  training dates = the other blocks minus the 21 OOF dates after block k (P6.1), compared with the npz values.

Outputs: D/verify_d/<cid>/my_trades.parquet, my_daily.parquet, my_not_made.parquet, my_stats.json;
D/verify_d/mu_check.json; D/verify_d/sim_summary.json; log lines to stdout.

Usage: uv run python reports/stage_e36_briefs/work/d/verify/verify_sim.py [--only CID[,CID...]] [--limit n]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import statistics
import sys
import time
from pathlib import Path

os.nice(10)

import numpy as np  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e36_briefs/work/pipeline"))
import cal36  # noqa: E402  (calendar only; allowed by the brief)

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
FEAT_DAY = DERIVED / "features/bf1ff5ecb006/_day"
LABELS_ROOT = DERIVED / "labels/04a866e75225"
SEARCH = DERIVED / "search"
OUT = DERIVED / "verify_d"

SETS = ["L", "C", "B", "P"]
LABELS = ["F15", "F30", "F60", "T15", "T30"]
GRIDS = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
HORIZON = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}
ENTRY_CAP = 20
BLOCKS = [133, 133, 133, 133, 132, 132]
EMBARGO = 21
CLASSES = [-1, 0, 1]
T_DISC = 796

LABEL_COLS = ["i", "t_ns", "entry_ok", "row_ok", "y", "n_long", "n_short", "w",
              "long_made", "long_net", "long_entry_ns", "long_exit_ns", "long_flags",
              "short_made", "short_net", "short_entry_ns", "short_exit_ns", "short_flags"]


def all_config_ids() -> list[str]:
    return [f"E36-{s}{l}{g}" for s in SETS for l in LABELS for g in GRIDS]


def oof_dates() -> list[str]:
    dates = [d.isoformat() for d in cal36.oof_dates()]
    if len(dates) != T_DISC:
        raise ValueError(f"expected {T_DISC} OOF dates, got {len(dates)}")
    return dates


def fold_blocks(dates: list[str]) -> list[list[str]]:
    blocks, pos = [], 0
    for n in BLOCKS:
        blocks.append(dates[pos:pos + n])
        pos += n
    if pos != len(dates):
        raise ValueError("blocks do not cover the OOF dates")
    return blocks


def training_dates(dates: list[str], blocks: list[list[str]], k: int) -> list[str]:
    """P6.1: all other blocks minus the 21 OOF dates immediately after block k's last date."""
    block = blocks[k - 1]
    last_idx = dates.index(block[-1])
    embargo = set(dates[last_idx + 1:last_idx + 1 + EMBARGO])
    evaluation = set(block)
    return [d for d in dates if d not in evaluation and d not in embargo]


def load_label_table(label: str, date: str) -> dict[str, np.ndarray]:
    t = pq.read_table(LABELS_ROOT / label / f"{date}.parquet", columns=LABEL_COLS)
    cols = {name: t.column(name).to_numpy(zero_copy_only=False) for name in LABEL_COLS}
    g = 278 - HORIZON[label]
    if len(cols["i"]) != g or not np.array_equal(cols["i"], np.arange(g, dtype=cols["i"].dtype)):
        raise ValueError(f"{label} {date}: grid is not 0..{g - 1} in order")
    if not np.all(np.diff(cols["t_ns"]) == 60_000_000_000):
        raise ValueError(f"{label} {date}: t_ns is not a 1-minute grid")
    return cols


def load_label_store(label: str, dates: list[str]) -> dict[str, dict[str, np.ndarray]]:
    return {d: load_label_table(label, d) for d in dates}


def load_sigma(dates: list[str]) -> dict[str, float]:
    out = {}
    for d in dates:
        with open(FEAT_DAY / f"{d}.json") as fh:
            v = json.load(fh)["sigma_zl"]
        if v is None or not math.isfinite(v) or v <= 0:
            raise ValueError(f"sigma_zl undefined on OOF date {d}")
        out[d] = float(v)
    return out


def terciles(dates: list[str], sigma: dict[str, float]) -> dict[str, int]:
    order = sorted(dates, key=lambda d: (sigma[d], d))
    ranks = {d: r + 1 for r, d in enumerate(order)}
    return {d: (1 if ranks[d] <= 265 else 2 if ranks[d] <= 530 else 3) for d in dates}


def quarter_key(date: str) -> str:
    y, m = int(date[:4]), int(date[5:7])
    if m == 12:
        return f"{y}-12"
    if m <= 2:
        return f"{y - 1}-12"
    start = 3 if m <= 5 else 6 if m <= 8 else 9
    return f"{y}-{start:02d}"


def load_predictions(cid: str, blocks: list[list[str]]) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], dict]:
    """[quote removed: 19 words]"""
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    mus = {}
    for k in range(1, 7):
        z = np.load(SEARCH / cid / f"fold{k}.npz")
        dates = z["date"].astype(str)
        ii = z["i"]
        p = z["p"]
        mu_long = z["mu_long"]
        mu_short = z["mu_short"]
        if p.shape[1] != 3 or mu_long.shape != (3,) or mu_short.shape != (3,):
            raise ValueError(f"{cid} fold {k}: unexpected shapes")
        if not np.all(np.isfinite(p)):
            raise ValueError(f"{cid} fold {k}: non-finite probabilities")
        if np.any(dates[1:] < dates[:-1]):
            raise ValueError(f"{cid} fold {k}: dates not sorted")
        ud, start = np.unique(dates, return_index=True)
        if set(ud.tolist()) != set(blocks[k - 1]):
            raise ValueError(f"{cid} fold {k}: eval dates differ from block {k}")
        ends = list(start[1:]) + [len(dates)]
        ev_long = p @ mu_long
        ev_short = p @ mu_short
        for d, a, b in zip(ud.tolist(), start.tolist(), ends):
            if not np.array_equal(ii[a:b], np.arange(b - a, dtype=ii.dtype)):
                raise ValueError(f"{cid} fold {k} {d}: grid rows not 0..G-1 in order")
            out[d] = (ev_long[a:b], ev_short[a:b])
        mus[k] = {"mu_long": mu_long.tolist(), "mu_short": mu_short.tolist(),
                  "meta": json.loads(str(z["meta"]))}
    return out, mus


def simulate_date(date: str, tab: dict[str, np.ndarray], ev: tuple[np.ndarray, np.ndarray] | None,
                  trades: list, not_made: list) -> tuple[float, int]:
    """P3.8 on one date. Returns (X_D, n_trades)."""
    if ev is None:
        raise ValueError(f"{date}: no prediction rows")
    g = len(tab["i"])
    ev_long, ev_short = ev
    if len(ev_long) != g:
        raise ValueError(f"{date}: prediction rows {len(ev_long)} != grid {g}")
    t_ns = tab["t_ns"]
    entry_ok = tab["entry_ok"].tolist()
    evl = ev_long.tolist()
    evs = ev_short.tolist()
    made = {1: tab["long_made"].tolist(), -1: tab["short_made"].tolist()}
    net = {1: tab["long_net"].tolist(), -1: tab["short_net"].tolist()}
    ent = {1: tab["long_entry_ns"].tolist(), -1: tab["short_entry_ns"].tolist()}
    ext = {1: tab["long_exit_ns"].tolist(), -1: tab["short_exit_ns"].tolist()}
    flg = {1: tab["long_flags"].tolist(), -1: tab["short_flags"].tolist()}
    i, n_entries, x_d = 0, 0, 0.0
    while i < g and n_entries < ENTRY_CAP:
        if entry_ok[i]:
            a, b = evl[i], evs[i]
            side = 1 if (a > b and a > 0.0) else (-1 if (b > a and b > 0.0) else 0)
            if side != 0:
                if made[side][i]:
                    value = net[side][i]
                    if not math.isfinite(value):
                        raise ValueError(f"{date} i {i}: made trade with non-finite net")
                    exit_ns = ext[side][i]
                    trades.append((date, i, side, value, ent[side][i], exit_ns, flg[side][i], a, b))
                    n_entries += 1
                    x_d += value
                    i = int(np.searchsorted(t_ns, exit_ns, side="left"))
                    continue
                not_made.append((date, i, side, flg[side][i], a, b))
        i += 1
    return x_d, n_entries


def my_moments(xs: list[float]) -> dict:
    n = len(xs)
    mean = statistics.fmean(xs)
    sd = statistics.pstdev(xs)
    if sd == 0:
        return {"n": n, "mean": mean, "sd": 0.0, "skew": 0.0, "kurtosis": 3.0, "sharpe": 0.0}
    skew = sum((x - mean) ** 3 for x in xs) / n / sd ** 3
    kurt = sum((x - mean) ** 4 for x in xs) / n / sd ** 4
    return {"n": n, "mean": mean, "sd": sd, "skew": skew, "kurtosis": kurt, "sharpe": mean / sd}


def my_t(mom: dict) -> float | None:
    if mom["sd"] <= 0 or mom["n"] < 2:
        return None
    return mom["mean"] / (mom["sd"] / math.sqrt(mom["n"]))


def stats_of(cid: str, dates: list[str], x: list[float], n_tr: list[int], trades: list, not_made: list,
             fold_of: dict[str, int], terc: dict[str, int]) -> dict:
    mom = my_moments(x)
    nets = [t[3] for t in trades]
    count = len(trades)
    per_fold = {str(k): 0.0 for k in range(1, 7)}
    per_quarter: dict[str, float] = {}
    per_month: dict[str, float] = {}
    terc_vals: dict[int, list[float]] = {1: [], 2: [], 3: []}
    for d, v in zip(dates, x):
        per_fold[str(fold_of[d])] += v
        per_quarter[quarter_key(d)] = per_quarter.get(quarter_key(d), 0.0) + v
        per_month[d[:7]] = per_month.get(d[:7], 0.0) + v
        terc_vals[terc[d]].append(v)
    flags = [t[6] for t in trades]
    nm_flags = [t[3] for t in not_made]
    return {
        "config": cid,
        "set": cid[4], "label": cid[5:8], "grid": cid[8:], "h": HORIZON[cid[5:8]],
        "family": "LOGIT" if cid[8] == "L" else "LGBM",
        "n_dates": len(dates),
        "moments": mom,
        "t_stat": my_t(mom),
        "trade_count": count,
        "trades_per_date": count / len(dates),
        "mean_net_per_trade": (sum(nets) / count) if count else None,
        "hit_rate": (sum(1 for v in nets if v > 0) / count) if count else None,
        "share_dates_with_trade": sum(1 for n in n_tr if n > 0) / len(dates),
        "total_net": sum(x),
        "per_fold": per_fold,
        "per_quarter": dict(sorted(per_quarter.items())),
        "per_month": dict(sorted(per_month.items())),
        "vol_terciles": {str(k): (statistics.fmean(v) if v else None) for k, v in terc_vals.items()},
        "vol_tercile_counts": {str(k): len(v) for k, v in terc_vals.items()},
        "counts": {
            "entries_not_made": len(not_made),
            "not_made_flag16": sum(1 for f in nm_flags if f & 16),
            "not_made_flag32": sum(1 for f in nm_flags if f & 32),
            "entry_fallback_fills": sum(1 for f in flags if f & 1),
            "exit_fallback_fills": sum(1 for f in flags if f & 2),
            "exit_limit_marks": sum(1 for f in flags if f & 4),
            "exit_last_touch_marks": sum(1 for f in flags if f & 8),
        },
        "max_trades_on_a_date": max(n_tr) if n_tr else 0,
        "dates_at_cap": sum(1 for n in n_tr if n >= ENTRY_CAP),
    }


def write_outputs(cid: str, dates: list[str], x: list[float], n_tr: list[int], trades: list,
                  not_made: list, stats: dict) -> dict[str, str]:
    folder = OUT / cid
    folder.mkdir(parents=True, exist_ok=True)
    daily = pa.table({"date": pa.array(dates, pa.string()), "X_D": pa.array(x, pa.float64()),
                      "n_trades": pa.array(n_tr, pa.int64())})
    pq.write_table(daily, folder / "my_daily.parquet")
    tr = pa.table({
        "date": pa.array([t[0] for t in trades], pa.string()),
        "i": pa.array([t[1] for t in trades], pa.int16()),
        "side": pa.array([t[2] for t in trades], pa.int8()),
        "net": pa.array([t[3] for t in trades], pa.float64()),
        "entry_ns": pa.array([t[4] for t in trades], pa.int64()),
        "exit_ns": pa.array([t[5] for t in trades], pa.int64()),
        "flags": pa.array([t[6] for t in trades], pa.int16()),
        "ev_long": pa.array([t[7] for t in trades], pa.float64()),
        "ev_short": pa.array([t[8] for t in trades], pa.float64()),
    })
    pq.write_table(tr, folder / "my_trades.parquet")
    nm = pa.table({
        "date": pa.array([t[0] for t in not_made], pa.string()),
        "i": pa.array([t[1] for t in not_made], pa.int16()),
        "side": pa.array([t[2] for t in not_made], pa.int8()),
        "flags": pa.array([t[3] for t in not_made], pa.int16()),
        "ev_long": pa.array([t[4] for t in not_made], pa.float64()),
        "ev_short": pa.array([t[5] for t in not_made], pa.float64()),
    })
    pq.write_table(nm, folder / "my_not_made.parquet")
    with open(folder / "my_stats.json", "w") as fh:
        json.dump(stats, fh, indent=1, sort_keys=True)
    return {name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
            for name in ["my_daily.parquet", "my_trades.parquet", "my_not_made.parquet", "my_stats.json"]}


def mu_reference(label: str, store: dict[str, dict[str, np.ndarray]], dates: list[str],
                 blocks: list[list[str]]) -> dict[int, dict]:
    """P3.5 class-conditional weighted means from the label store, per fold."""
    out = {}
    for k in range(1, 7):
        tr_dates = training_dates(dates, blocks, k)
        ys, nl, ns, ws = [], [], [], []
        for d in tr_dates:
            tab = store[d]
            ok = tab["row_ok"]
            ys.append(tab["y"][ok]); nl.append(tab["n_long"][ok]); ns.append(tab["n_short"][ok]); ws.append(tab["w"][ok])
        y = np.concatenate(ys); n_long = np.concatenate(nl); n_short = np.concatenate(ns); w = np.concatenate(ws)
        if not (np.all(np.isfinite(n_long)) and np.all(np.isfinite(n_short)) and np.all(np.isfinite(w))):
            raise ValueError(f"{label} fold {k}: non-finite training values")
        mu_long, mu_short, counts = [], [], []
        for c in CLASSES:
            m = y == c
            counts.append(int(m.sum()))
            if m.sum() == 0:
                mu_long.append(None); mu_short.append(None)
                continue
            sw = float(w[m].sum())
            mu_long.append(float((w[m] * n_long[m]).sum() / sw))
            mu_short.append(float((w[m] * n_short[m]).sum() / sw))
        out[k] = {"n_train_dates": len(tr_dates), "n_train_rows": int(len(y)), "class_counts": counts,
                  "mu_long": mu_long, "mu_short": mu_short}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    dates = oof_dates()
    blocks = fold_blocks(dates)
    fold_of = {d: k + 1 for k, b in enumerate(blocks) for d in b}
    sigma = load_sigma(dates)
    terc = terciles(dates, sigma)
    excluded = {d for d in dates if cal36.excluded(d)[0]}
    print(f"[{dt.datetime.now():%H:%M:%S}] OOF dates {len(dates)} ({dates[0]}..{dates[-1]}), excluded {len(excluded)}, "
          f"blocks {[len(b) for b in blocks]}, tercile sizes "
          f"{[sum(1 for d in dates if terc[d] == k) for k in (1, 2, 3)]}", flush=True)
    cids = all_config_ids()
    if args.only:
        cids = [c for c in cids if c in set(args.only.split(","))]
    if args.limit:
        cids = cids[:args.limit]
    stores: dict[str, dict] = {}
    mu_refs: dict[str, dict] = {}
    mu_check: dict[str, dict] = {}
    summary: dict[str, dict] = {}
    for n, cid in enumerate(cids, 1):
        label = cid[5:8]
        if label not in stores:
            stores[label] = load_label_store(label, dates)
            mu_refs[label] = mu_reference(label, stores[label], dates, blocks)
            ex_rows = sum(int(stores[label][d]["entry_ok"].sum()) for d in excluded)
            print(f"[{dt.datetime.now():%H:%M:%S}] label store {label} loaded; entry_ok rows on excluded dates "
                  f"{ex_rows}; mu ref fold1 n_train_rows {mu_refs[label][1]['n_train_rows']}", flush=True)
        store = stores[label]
        ev, mus = load_predictions(cid, blocks)
        diffs = {}
        for k in range(1, 7):
            ref = mu_refs[label][k]
            dl = max(abs(a - b) for a, b in zip(ref["mu_long"], mus[k]["mu_long"]))
            ds = max(abs(a - b) for a, b in zip(ref["mu_short"], mus[k]["mu_short"]))
            diffs[str(k)] = {"max_abs_diff_mu_long": dl, "max_abs_diff_mu_short": ds,
                             "npz_n_train_rows": mus[k]["meta"].get("n_train_rows"),
                             "my_n_train_rows": ref["n_train_rows"],
                             "npz_n_train_dates": mus[k]["meta"].get("n_train_dates"),
                             "my_n_train_dates": ref["n_train_dates"]}
        mu_check[cid] = diffs
        trades: list = []
        not_made: list = []
        x, n_tr = [], []
        for d in dates:
            xd, nt = simulate_date(d, store[d], ev.get(d), trades, not_made)
            x.append(xd)
            n_tr.append(nt)
        stats = stats_of(cid, dates, x, n_tr, trades, not_made, fold_of, terc)
        shas = write_outputs(cid, dates, x, n_tr, trades, not_made, stats)
        summary[cid] = {"trade_count": stats["trade_count"], "sharpe": stats["moments"]["sharpe"],
                        "mean_net_per_trade": stats["mean_net_per_trade"], "not_made": len(not_made),
                        "max_mu_diff": max(max(v["max_abs_diff_mu_long"], v["max_abs_diff_mu_short"]) for v in diffs.values()),
                        "sha256": shas}
        print(f"[{dt.datetime.now():%H:%M:%S}] {n:3d}/{len(cids)} {cid} trades {stats['trade_count']} "
              f"SR_d {stats['moments']['sharpe']:.4f} not_made {len(not_made)} mu_diff {summary[cid]['max_mu_diff']:.2e}",
              flush=True)
    with open(OUT / "mu_check.json", "w") as fh:
        json.dump({"reference": {lab: mu_refs[lab] for lab in mu_refs}, "per_config": mu_check}, fh, indent=1)
    with open(OUT / "sim_summary.json", "w") as fh:
        json.dump({"n_configs": len(cids), "seconds": time.time() - t0, "excluded_dates": sorted(excluded),
                   "tercile_sizes": [sum(1 for d in dates if terc[d] == k) for k in (1, 2, 3)],
                   "configs": summary}, fh, indent=1)
    print(f"[{dt.datetime.now():%H:%M:%S}] done {len(cids)} configs in {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
