"""VerifyWorker (Stage E.36 Part D4): compare my re-simulation (D/verify_d/<cid>/) with the pipeline's search
outputs (D/search/<cid>/trades.parquet, daily.parquet, not_made.parquet, stats.json), row for row.

Tolerance: floats 1e-9 relative, 1e-12 absolute; integers, strings, flags exactly.
Output: D/verify_d/compare_pipeline.json and a summary to stdout.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.nice(10)

import pyarrow.parquet as pq  # noqa: E402

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
SEARCH = DERIVED / "search"
OUT = DERIVED / "verify_d"
SETS = ["L", "C", "B", "P"]
LABELS = ["F15", "F30", "F60", "T15", "T30"]
GRIDS = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
REL, ABS = 1e-9, 1e-12
STAT_KEYS = ["trade_count", "trades_per_date", "mean_net_per_trade", "hit_rate", "share_dates_with_trade", "t_stat"]
DICT_KEYS = ["moments", "per_fold", "per_quarter", "per_month", "vol_terciles", "counts"]


def all_config_ids() -> list[str]:
    return [f"E36-{s}{l}{g}" for s in SETS for l in LABELS for g in GRIDS]


def close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, float) or isinstance(b, float):
        a, b = float(a), float(b)
        if math.isnan(a) and math.isnan(b):
            return True
        return a == b or abs(a - b) <= ABS + REL * abs(b)
    return a == b


def compare_tables(mine, theirs, float_cols: set[str]) -> dict:
    res = {"rows_mine": mine.num_rows, "rows_pipeline": theirs.num_rows, "row_count_equal": mine.num_rows == theirs.num_rows,
           "columns_pipeline": theirs.schema.names, "mismatches": []}
    if not res["row_count_equal"]:
        # locate the first date where the counts diverge
        md = mine.column("date").to_pylist() if "date" in mine.schema.names else []
        td = theirs.column("date").to_pylist() if "date" in theirs.schema.names and theirs.num_rows else []
        from collections import Counter
        cm, ct = Counter(md), Counter(td)
        diff_dates = sorted(d for d in set(cm) | set(ct) if cm.get(d, 0) != ct.get(d, 0))
        res["first_dates_with_different_counts"] = diff_dates[:5]
        return res
    n_mis = 0
    for col in mine.schema.names:
        if col not in theirs.schema.names:
            res["mismatches"].append({"column": col, "note": "missing in pipeline table"})
            continue
        a = mine.column(col).to_pylist()
        b = theirs.column(col).to_pylist()
        for r, (x, y) in enumerate(zip(a, b)):
            if not close(x, y):
                n_mis += 1
                if len(res["mismatches"]) < 20:
                    res["mismatches"].append({"row": r, "column": col, "mine": x, "pipeline": y,
                                              "date": a[r] if col == "date" else mine.column("date")[r].as_py() if "date" in mine.schema.names and mine.num_rows else None})
    res["n_cell_mismatches"] = n_mis
    res["equal"] = n_mis == 0 and not any("note" in m for m in res["mismatches"])
    return res


def compare_stats(mine: dict, theirs: dict) -> dict:
    out = {"differences": [], "compared": 0}
    for k in STAT_KEYS:
        out["compared"] += 1
        if not close(mine.get(k), theirs.get(k)):
            out["differences"].append({"item": k, "mine": mine.get(k), "pipeline": theirs.get(k)})
    # pipeline nesting: per_fold {n_dates, sum}; per_quarter and per_month {mean, n_dates, sum};
    # vol_terciles {mean, n_dates, sigma_min, sigma_max}; counts ints; moments floats.
    n_dates = theirs.get("n_dates")
    for dk in DICT_KEYS:
        a, b = mine.get(dk, {}), theirs.get(dk, {})
        if set(a) != set(b):
            out["differences"].append({"item": dk, "note": f"key sets differ: mine-only {sorted(set(a) - set(b))}, pipeline-only {sorted(set(b) - set(a))}"})
        for k in sorted(set(a) & set(b)):
            x, y = a[k], b[k]
            if isinstance(y, dict):
                if dk == "vol_terciles":
                    pairs = [("mean", x, y.get("mean")), ("n_dates", mine["vol_tercile_counts"].get(k), y.get("n_dates"))]
                else:
                    pairs = [("sum", x, y.get("sum"))]
                    if "mean" in y and "n_dates" in y and y["n_dates"]:
                        pairs.append(("mean", x / y["n_dates"], y["mean"]))
                for sub, u, v in pairs:
                    out["compared"] += 1
                    if not close(u, v):
                        out["differences"].append({"item": f"{dk}.{k}.{sub}", "mine": u, "pipeline": v})
                continue
            out["compared"] += 1
            if not close(x, y):
                out["differences"].append({"item": f"{dk}.{k}", "mine": x, "pipeline": y})
    out["compared"] += 1
    if n_dates != mine.get("n_dates"):
        out["differences"].append({"item": "n_dates", "mine": mine.get("n_dates"), "pipeline": n_dates})
    out["equal"] = not out["differences"]
    out["pipeline_failed"] = theirs.get("failed")
    return out


def main() -> int:
    results = {}
    agg = {"trades_equal": 0, "daily_equal": 0, "not_made_equal": 0, "stats_equal": 0, "n": 0, "failed_flag_set": []}
    for cid in all_config_ids():
        mine_tr = pq.read_table(OUT / cid / "my_trades.parquet")
        their_tr = pq.read_table(SEARCH / cid / "trades.parquet")
        mine_d = pq.read_table(OUT / cid / "my_daily.parquet")
        their_d = pq.read_table(SEARCH / cid / "daily.parquet")
        mine_nm = pq.read_table(OUT / cid / "my_not_made.parquet")
        their_nm = pq.read_table(SEARCH / cid / "not_made.parquet")
        with open(OUT / cid / "my_stats.json") as fh:
            mine_st = json.load(fh)
        with open(SEARCH / cid / "stats.json") as fh:
            their_st = json.load(fh)
        r = {"trades": compare_tables(mine_tr, their_tr, {"net", "ev_long", "ev_short"}),
             "daily": compare_tables(mine_d, their_d, {"X_D"}),
             "not_made": compare_tables(mine_nm, their_nm, {"ev_long", "ev_short"}),
             "stats": compare_stats(mine_st, their_st)}
        results[cid] = r
        agg["n"] += 1
        agg["trades_equal"] += int(r["trades"].get("equal", False))
        agg["daily_equal"] += int(r["daily"].get("equal", False))
        agg["not_made_equal"] += int(r["not_made"].get("equal", False))
        agg["stats_equal"] += int(r["stats"]["equal"])
        if their_st.get("failed"):
            agg["failed_flag_set"].append(cid)
    with open(OUT / "compare_pipeline.json", "w") as fh:
        json.dump({"summary": agg, "per_config": results}, fh, indent=1, default=str)
    print("summary:", agg)
    for cid, r in results.items():
        bad = [k for k in ("trades", "daily", "not_made") if not r[k].get("equal", False)] + (["stats"] if not r["stats"]["equal"] else [])
        if bad:
            print(cid, "DIFFER:", bad)
            for k in bad:
                if k == "stats":
                    print("   stats:", r["stats"]["differences"][:5])
                else:
                    print(f"   {k}: rows {r[k]['rows_mine']} vs {r[k]['rows_pipeline']}; cells {r[k].get('n_cell_mismatches')}; first {r[k]['mismatches'][:3]} {r[k].get('first_dates_with_different_counts', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
