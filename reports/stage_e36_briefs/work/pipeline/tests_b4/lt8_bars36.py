"""E.36 B4 LT8 bar timing (protocol v1.1 P4.1 LT8; 0.3 rule B; lead reading R-S1-3).

recompute: for each of the 200 draws (work/LT8_draw.json, seed 20261029) and each implementation, the builder rebuilds
D twice through lt_patch36.py (book and definitions untouched): run 1 with every bar stamped t or later deleted (every
bar stamped t - 1 min or later except the rule-B bar, which is stamped t - 1 min), run 2 with the rule-B bar deleted
too (every bar stamped t - 1 min or later). Run 1: the row at i equals production within G7 in all 43 columns. Run 2:
the columns that read no bar (C_1..C_10, C_13, C_15, F10_*) equal production; the F09 columns and their flags C_11,
C_12 may differ (counted: the test's power). A run whose patch saw no bar-loader call is "not_exercised".
  --a-builder "reports/stage_e36_briefs/work/pipeline/build_features36.py --dates {date} --out {out}"  (to confirm)

count: the P4.1 count report (no outcome). For every grid minute t of G_15 on the given dates, the rule-B bar stamped
t - 1 min: (a) by ts_event membership (protocol text: T records of D's ZL front with ts_event in [t - 1 min, t)),
whether the last of them by ts_event has ts_recv > t (READING TestCoder-3: among T records sharing the last
ts_event, the largest ts_recv); (b) by ts_recv membership (R-S1-3, Databento's schema page: ts_recv in [t - 1 min,
t)), the same test (0 by construction; computed as a check of the code path). Shares over all grid minutes and over
the minutes whose bar holds a T record. ZL records after the P1.2 drops (data36.load_zl).

Usage (repo root, nice 10):
  uv run python .../tests_b4/lt8_bars36.py count --dates oof|b3|D1,D2 --out JSON [--procs 2]
  uv run python .../tests_b4/lt8_bars36.py recompute --run r1 --a-builder T --a-prod DIR [--b-builder T --b-prod DIR]
      [--limit N]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt_common36 as lc  # noqa: E402
from lt_common36 import BAR_COLS, FEATURE_COLS, NON_BAR_COLS  # noqa: E402

WORK = HERE.parents[1]
MIN = 60_000_000_000
ACTION_T = ord("T")


# ---------------------------------------------------------------- count report (pure part) --
def count_minutes(ts_event: np.ndarray, ts_recv: np.ndarray, grid: np.ndarray) -> dict[str, int]:
    """Counts for one date's T records (any order) and grid minutes t (UTC ns)."""
    te = np.asarray(ts_event, dtype=np.int64)
    tr = np.asarray(ts_recv, dtype=np.int64)
    out = {"minutes": int(len(grid)), "event_bar_minutes": 0, "event_last_after_t": 0, "recv_bar_minutes": 0,
           "recv_last_after_t": 0, "t_records": int(len(te))}
    if len(te) == 0:
        return out
    o = np.lexsort((tr, te))  # by ts_event, then ts_recv: the last of a ts_event tie has the largest ts_recv
    te_s, tr_s = te[o], tr[o]
    o2 = np.argsort(tr, kind="stable")
    tr2, te2 = tr[o2], te[o2]
    for t in np.asarray(grid, dtype=np.int64):
        k = int(np.searchsorted(te_s, t, side="left")) - 1
        if k >= 0 and te_s[k] >= t - MIN:
            out["event_bar_minutes"] += 1
            out["event_last_after_t"] += int(tr_s[k] > t)
        a, b = int(np.searchsorted(tr2, t - MIN, side="left")), int(np.searchsorted(tr2, t, side="left"))
        if b > a:
            out["recv_bar_minutes"] += 1
            seg_te, seg_tr = te2[a:b], tr2[a:b]
            last = np.flatnonzero(seg_te == seg_te.max())
            out["recv_last_after_t"] += int(seg_tr[last].max() > t)
    return out


def _count_date(d: str) -> dict:
    import cal36  # noqa: PLC0415
    import data36  # noqa: PLC0415

    kept, _ = data36.load_zl(d)  # forked workers inherit the parent's nice 10
    t = kept[kept["action"] == ACTION_T]
    res = count_minutes(t["ts_event"], t["ts_recv"], np.asarray(cal36.grid_ns(d, 15), dtype=np.int64))
    res["date"] = d
    return res


def run_count(dates: list[str], out_dir: Path, procs: int = 1) -> dict:
    """Resumable: one JSON line per date in out_dir/count_lines.jsonl."""
    out_dir.mkdir(parents=True, exist_ok=True)
    lines_p = out_dir / "count_lines.jsonl"
    done: dict[str, dict] = {}
    if lines_p.exists():
        for line in lines_p.read_text().splitlines():
            r = json.loads(line)
            done[r["date"]] = r
    todo = [d for d in dates if d not in done]
    with open(lines_p, "a", encoding="utf-8") as fh:
        if procs <= 1:
            it = map(_count_date, todo)
        else:
            import multiprocessing as mp  # noqa: PLC0415

            pool = mp.get_context("fork").Pool(processes=min(procs, 2))
            it = pool.imap_unordered(_count_date, todo)
        for r in it:
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            done[r["date"]] = r
        if procs > 1:
            pool.close()
            pool.join()
    tot = {k: sum(done[d][k] for d in dates) for k in ("minutes", "event_bar_minutes", "event_last_after_t",
                                                        "recv_bar_minutes", "recv_last_after_t", "t_records")}
    tot["dates"] = len(dates)
    for m in ("event", "recv"):
        tot[f"{m}_share_of_minutes"] = tot[f"{m}_last_after_t"] / tot["minutes"] if tot["minutes"] else None
        tot[f"{m}_share_of_bar_minutes"] = (tot[f"{m}_last_after_t"] / tot[f"{m}_bar_minutes"]
                                            if tot[f"{m}_bar_minutes"] else None)
    tot["dates_with_event_after_t"] = sorted(d for d in dates if done[d]["event_last_after_t"])
    return tot


# ---------------------------------------------------------------- recompute (cross-run) --
def patched_argv(builder: str, drop_from: int, hits: Path, **kw: object) -> list[str]:
    return [sys.executable, str(HERE / "lt_patch36.py"), "--drop-bars-from", str(drop_from), "--hits", str(hits),
            "--", *lc.fill(builder, **kw)]


def judge(prod, run1, run2) -> dict:
    """[quote removed: 18 words]"""
    m1 = lc.compare_row(prod, run1, FEATURE_COLS)
    m2_non = lc.compare_row(prod, run2, NON_BAR_COLS)
    m2_bar = lc.compare_row(prod, run2, BAR_COLS)
    return {"run1_mismatch": m1, "run2_nonbar_mismatch": m2_non, "run2_bar_changed": [m["column"] for m in m2_bar],
            "status": "fail" if (m1 or m2_non) else "pass"}


def check_draw(x: dict, impl: str, builder: str, prod_dir: Path, work: Path, timeout_s: int = 600) -> dict:
    d, i, t, k = x["date"], int(x["i"]), int(x["t_ns"]), int(x["draw"])
    res: dict = {"draw": k, "date": d, "i": i, "t_ns": t, "impl": impl}
    rows = {}
    for run, drop in (("run1", t), ("run2", t - MIN)):
        out = work / impl / f"{k:03d}" / run
        hits = out / "patch_hits.json"
        rc, sec = lc.run_cmd(patched_argv(builder, drop, hits, date=d, out=str(out)), out / "build.log", timeout_s)
        h = json.loads(hits.read_text()) if hits.exists() else {"calls": 0, "deleted": {}}
        res[run] = {"rc": rc, "seconds": round(sec, 2), "patch_calls": h["calls"], "deleted": h["deleted"]}
        if rc != 0:
            res["status"] = f"{run}_build_failed"
            return res
        if h["calls"] == 0:
            res["status"] = f"{run}_not_exercised"
            return res
        p = lc.find_table(out, d)
        rows[run] = lc.read_row(p, i) if p is not None else None
    p_prod = lc.find_table(prod_dir, d)
    prod = lc.read_row(p_prod, i) if p_prod is not None else None
    if prod is None or rows["run1"] is None or rows["run2"] is None:
        res["status"] = "missing_table_or_row"
        return res
    res.update(judge(prod, rows["run1"], rows["run2"]))
    return res


def run_recompute(draw: list[dict], impls: dict[str, tuple[str, Path]], work: Path, limit: int | None = None,
                  timeout_s: int = 600) -> dict:
    summ: dict = {"impls": {}}
    for impl, (builder, prod_dir) in impls.items():
        results = []
        for x in draw[:limit] if limit else draw:
            rp = work / impl / f"{int(x['draw']):03d}" / "result.json"
            if rp.exists():
                results.append(json.loads(rp.read_text()))
                continue
            r = check_draw(x, impl, builder, prod_dir, work, timeout_s)
            lc.write_json(rp, r)
            results.append(r)
        status: dict[str, int] = {}
        for r in results:
            status[r["status"]] = status.get(r["status"], 0) + 1
        changed: dict[str, int] = {}
        for r in results:
            for c in r.get("run2_bar_changed", []):
                changed[c] = changed.get(c, 0) + 1
        secs = [r[run]["seconds"] for r in results for run in ("run1", "run2") if run in r]
        summ["impls"][impl] = {"draws": len(results), "status": status, "run2_bar_columns_changed": changed,
                               "fail_draws": [f"{r['draw']} {r['date']} i={r['i']}" for r in results
                                              if r["status"] == "fail"],
                               "projection_200_minutes": round(200 * 2 * (sum(secs) / len(secs)) / 60, 1)
                               if secs else None}
    return summ


def resolve_dates(spec: str) -> list[str]:
    if spec == "b3":
        return list(json.loads((HERE.parents[1].parent / "b3_dates.json").read_text())["dates"])
    if spec == "oof":
        import cal36  # noqa: PLC0415

        return [x.isoformat() for x in cal36.oof_dates()]
    return [x for x in spec.split(",") if x]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("count")
    c.add_argument("--dates", default="oof")
    c.add_argument("--out", required=True)
    c.add_argument("--procs", type=int, default=1)
    r = sub.add_parser("recompute")
    r.add_argument("--run", required=True)
    r.add_argument("--a-builder")
    r.add_argument("--a-prod")
    r.add_argument("--b-builder")
    r.add_argument("--b-prod")
    r.add_argument("--draw", default=str(WORK / "LT8_draw.json"))
    r.add_argument("--limit", type=int, default=None)
    r.add_argument("--work", default=None)
    r.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    sys.path.insert(0, str(HERE.parent))
    import guard36  # noqa: PLC0415

    t0 = time.time()
    if args.cmd == "count":
        out = Path(args.out)
        tot = run_count(resolve_dates(args.dates), out.parent / (out.stem + "_parts"), args.procs)
        tot["seconds"] = round(time.time() - t0, 1)
        lc.write_json(out, tot)
        print(f"LT8 count dates {tot['dates']} minutes {tot['minutes']} event: bar minutes {tot['event_bar_minutes']} "
              f"last T after t {tot['event_last_after_t']}; recv: bar minutes {tot['recv_bar_minutes']} last after t "
              f"{tot['recv_last_after_t']}; seconds {tot['seconds']}", flush=True)
        return 0
    impls = {}
    if args.a_builder and args.a_prod:
        impls["A"] = (args.a_builder, Path(args.a_prod))
    if args.b_builder and args.b_prod:
        impls["B"] = (args.b_builder, Path(args.b_prod))
    if not impls:
        raise SystemExit("give --a-builder/--a-prod and/or --b-builder/--b-prod")
    work = Path(args.work) if args.work else guard36.DERIVED / "b4" / "lt8" / args.run
    draw = json.loads(Path(args.draw).read_text())["times"]
    summ = run_recompute(draw, impls, work, args.limit, args.timeout)
    summ.update(run=args.run, seconds=round(time.time() - t0, 1))
    lc.write_json(work / "summary.json", summ)
    for impl, s in summ["impls"].items():
        print(f"LT8 {impl}: draws {s['draws']} status {s['status']} run2 bar columns changed "
              f"{sum(s['run2_bar_columns_changed'].values())} projection_200_min {s['projection_200_minutes']}",
              flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
