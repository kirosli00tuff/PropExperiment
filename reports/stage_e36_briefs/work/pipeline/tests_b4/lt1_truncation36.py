"""E.36 B4 LT1 truncation (protocol v1.1 P4.1: "LT1's input streams are the ZL MBP-1 records, the three roots' bars and
the ZL definitions; LT1 truncates the book at ts_recv <= t and the bars at rule B"; E.32 P4.1 LT1: 200 times, seed
20261027, every feature equals production within G7; "Any mismatch stops ... until fixed").

For each draw (work/LT1_draw.json, draws36) and each implementation, the implementation's own builder rebuilds D with
cutoff_ns = t (INTERFACE36 3.1: the builder truncates ALL inputs at that instant) into a scratch folder, and the row at
i is compared with the same implementation's production row: 43 columns within G7, t_ns exactly. Rows after t in the
rebuilt table are counted (reported; only the row at t is tested). Resumable: one result JSON per (implementation,
draw). The rebuilt rows of each implementation are gathered into <work>/<impl>_rows.parquet (LT7 reads A's).

Builders are called through command templates, since their CLIs are not frozen yet; placeholders {date}, {cutoff_ns},
{out}. Example (to be confirmed against the frozen builders):
  --a-cmd "uv run python reports/stage_e36_briefs/work/pipeline/build_features36.py --dates {date} --cutoff-ns {cutoff_ns} --out {out}"
Run 3 draws first (--limit 3) for the timing projection (brief, Compute).

Usage (repo root): uv run python .../tests_b4/lt1_truncation36.py --run r1 --a-cmd T --a-prod DIR [--b-cmd T --b-prod DIR]
       [--draw work/LT1_draw.json] [--limit N] [--work DIR]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt_common36 as lc  # noqa: E402
from lt_common36 import FEATURE_COLS  # noqa: E402

WORK = HERE.parents[1]


def check_draw(x: dict, impl: str, template: str, prod_dir: Path, work: Path, timeout_s: int = 600) -> dict:
    """[quote removed: 17 words]"""
    d, i, t, k = x["date"], int(x["i"]), int(x["t_ns"]), int(x["draw"])
    out = work / impl / f"{k:03d}"
    res = {"draw": k, "date": d, "i": i, "t_ns": t, "impl": impl}
    rc, sec = lc.run_cmd(lc.fill(template, date=d, cutoff_ns=t, out=str(out)), out / "build.log", timeout_s)
    res.update(rc=rc, seconds=round(sec, 2))
    if rc != 0:
        res["status"] = "build_failed"
        return res
    p_new, p_prod = lc.find_table(out, d), lc.find_table(prod_dir, d)
    if p_new is None or p_prod is None:
        res["status"] = "no_rebuilt_table" if p_new is None else "no_production_table"
        return res
    new_all = pd.read_parquet(lc.READ_GUARD(p_new))
    res["rows_after_t"] = int((new_all["t_ns"].astype("int64") > t).sum())
    new, prod = lc.read_row(p_new, i), lc.read_row(p_prod, i)
    if new is None or prod is None:
        res["status"] = "no_row_at_i"
        return res
    res["mismatches"] = lc.compare_row(prod, new, FEATURE_COLS)
    res["status"] = "fail" if res["mismatches"] else "pass"
    res["row"] = {c: (float(new[c].iloc[0]) if c in new.columns else None) for c in FEATURE_COLS}
    return res


def run_lt1(draw: list[dict], impls: dict[str, tuple[str, Path]], work: Path, limit: int | None = None,
            timeout_s: int = 600) -> dict:
    summ: dict = {"impls": {}}
    for impl, (template, prod_dir) in impls.items():
        results = []
        for x in draw[:limit] if limit else draw:
            rp = work / impl / f"{int(x['draw']):03d}" / "result.json"
            if rp.exists():
                results.append(json.loads(rp.read_text()))
                continue
            r = check_draw(x, impl, template, prod_dir, work, timeout_s)
            lc.write_json(rp, r)
            results.append(r)
        status: dict[str, int] = {}
        for r in results:
            status[r["status"]] = status.get(r["status"], 0) + 1
        cols: dict[str, int] = {}
        for r in results:
            for m in r.get("mismatches", []):
                cols[m["column"]] = cols.get(m["column"], 0) + 1
        secs = [r["seconds"] for r in results if "seconds" in r]
        rows = [{"draw": r["draw"], "date": r["date"], "i": r["i"], "t_ns": r["t_ns"], **r["row"]}
                for r in results if "row" in r]
        if rows:
            pd.DataFrame(rows).to_parquet(work / f"{impl}_rows.parquet", index=False)
        summ["impls"][impl] = {
            "draws": len(results), "status": status, "columns_outside_g7": cols,
            "rows_after_t_draws": sum(1 for r in results if r.get("rows_after_t", 0) > 0),
            "fail_draws": [f"{r['draw']} {r['date']} i={r['i']}" for r in results if r["status"] == "fail"],
            "mean_seconds": round(sum(secs) / len(secs), 2) if secs else None,
            "projection_200_minutes": round(200 * sum(secs) / len(secs) / 60, 1) if secs else None,
        }
    return summ


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--a-cmd")
    ap.add_argument("--a-prod")
    ap.add_argument("--b-cmd")
    ap.add_argument("--b-prod")
    ap.add_argument("--draw", default=str(WORK / "LT1_draw.json"))
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--work", default=None, help="default DERIVED/b4/lt1/<run>")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    impls = {}
    if args.a_cmd and args.a_prod:
        impls["A"] = (args.a_cmd, Path(args.a_prod))
    if args.b_cmd and args.b_prod:
        impls["B"] = (args.b_cmd, Path(args.b_prod))
    if not impls:
        raise SystemExit("give --a-cmd/--a-prod and/or --b-cmd/--b-prod")
    import guard36  # noqa: PLC0415

    work = Path(args.work) if args.work else guard36.DERIVED / "b4" / "lt1" / args.run
    t0 = time.time()
    draw = json.loads(Path(args.draw).read_text())["times"]
    summ = run_lt1(draw, impls, work, args.limit, args.timeout)
    summ.update(run=args.run, draw=args.draw, limit=args.limit, seconds=round(time.time() - t0, 1))
    lc.write_json(work / "summary.json", summ)
    for impl, s in summ["impls"].items():
        print(f"LT1 {impl}: draws {s['draws']} status {s['status']} columns_outside_g7 {len(s['columns_outside_g7'])} "
              f"rows_after_t_draws {s['rows_after_t_draws']} mean_s {s['mean_seconds']} "
              f"projection_200_min {s['projection_200_minutes']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
