"""StatsReviewer item 13: which OOF dates carry no trade in any configuration, and why.

Reads the label store (entry_ok, row_ok per row) for the 5 labels on the 796 OOF dates, cal36's
P1.4 exclusions, and the 200 daily.parquet series. Writes scan_dates.json beside this script.
Independent of W/e/rule_counts.py (not read before this ran).
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.nice(10)
import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reports/stage_e36_briefs/work/pipeline"))
import cal36  # noqa: E402

D = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
LAB = D / "labels/04a866e75225"
LABELS = ["F15", "F30", "F60", "T15", "T30"]
OUT = Path(__file__).with_name("scan_dates.json")

oof = [d.isoformat() for d in cal36.oof_dates()]
assert len(oof) == 796, len(oof)

# 1. dates traded by any configuration, from daily.parquet (n_trades)
traded = Counter()
cids = sorted(p.name for p in (D / "search").iterdir() if p.name.startswith("E36-"))
assert len(cids) == 200, len(cids)
for cid in cids:
    t = pq.read_table(D / "search" / cid / "daily.parquet", columns=["date", "n_trades"]).to_pandas()
    for dd, n in zip(t["date"].astype(str), t["n_trades"]):
        if n > 0:
            traded[dd] += 1
dates_traded = sorted(traded)

# 2. label store per date
per_date = {}
for dd in oof:
    rec = {"excluded": cal36.excluded(dd)[0], "reasons": list(cal36.excluded(dd)[1]), "limits_none": cal36.limits(dd) is None}
    for lab in LABELS:
        t = pq.read_table(LAB / lab / f"{dd}.parquet", columns=["entry_ok", "row_ok"])
        eo = t["entry_ok"].to_numpy()
        ro = t["row_ok"].to_numpy()
        rec[lab] = {"rows": len(eo), "entry_ok": int(eo.sum()), "row_ok": int(ro.sum())}
    per_date[dd] = rec

excluded = [d for d in oof if per_date[d]["excluded"]]
no_entry_any = [d for d in oof if all(per_date[d][l]["entry_ok"] == 0 for l in LABELS)]
no_row_any = [d for d in oof if all(per_date[d][l]["row_ok"] == 0 for l in LABELS)]
not_traded = [d for d in oof if d not in traded]
not_traded_not_excl = [d for d in not_traded if not per_date[d]["excluded"]]
traded_with_no_entry = [d for d in dates_traded if d in no_entry_any]
entry_but_not_traded = [d for d in not_traded_not_excl if d not in no_entry_any]

# 3. the _excl json of the non-excluded no-trade dates: which rule removes the entry minutes
excl_rules = defaultdict(Counter)
whole_by_rule = Counter()
sample = {}
for dd in not_traded_not_excl:
    j = json.load(open(LAB / "F15" / "_excl" / f"{dd}.json"))
    em = j.get("entry_minutes_removed_by_rule", {})
    for k, v in em.items():
        excl_rules["F15"][k] += int(v) if isinstance(v, (int, float)) else 0
    if not sample:
        sample = {k: j[k] for k in j if k not in ("book_stats", "drop_report")}
    # a 'whole date' marker, if any field says so
    for k, v in j.items():
        if isinstance(v, dict):
            for kk, vv in v.items():
                if "whole" in kk or "date" in kk and isinstance(vv, bool) and vv:
                    whole_by_rule[f"{k}.{kk}"] += 1

reasons_excl = Counter(tuple(per_date[d]["reasons"]) for d in excluded)
res = {
    "n_oof": len(oof),
    "n_dates_traded_any_config": len(dates_traded),
    "n_excluded_P1_4": len(excluded),
    "excluded_reasons": {" | ".join(k): v for k, v in reasons_excl.items()},
    "n_not_traded": len(not_traded),
    "n_not_traded_not_excluded": len(not_traded_not_excl),
    "not_traded_not_excluded_first_last": [not_traded_not_excl[0], not_traded_not_excl[-1]] if not_traded_not_excl else None,
    "n_no_entry_ok_in_any_label": len(no_entry_any),
    "n_no_row_ok_in_any_label": len(no_row_any),
    "no_entry_any_minus_excluded": len([d for d in no_entry_any if not per_date[d]["excluded"]]),
    "not_traded_not_excl_all_have_zero_entry_ok": all(d in no_entry_any for d in not_traded_not_excl),
    "entry_ok_but_not_traded": entry_but_not_traded,
    "traded_with_no_entry_ok": traded_with_no_entry,
    "limits_none_among_not_traded_not_excl": sum(per_date[d]["limits_none"] for d in not_traded_not_excl),
    "limits_none_among_all_oof": sum(per_date[d]["limits_none"] for d in oof),
    "row_ok_on_not_traded_not_excl": {lab: sum(per_date[d][lab]["row_ok"] for d in not_traded_not_excl) for lab in LABELS},
    "rows_on_not_traded_not_excl": {lab: sum(per_date[d][lab]["rows"] for d in not_traded_not_excl) for lab in LABELS},
    "entry_ok_total_by_label": {lab: sum(per_date[d][lab]["entry_ok"] for d in oof) for lab in LABELS},
    "row_ok_total_by_label": {lab: sum(per_date[d][lab]["row_ok"] for d in oof) for lab in LABELS},
    "F15_excl_entry_minutes_removed_by_rule_summed_over_not_traded_not_excl": dict(excl_rules["F15"]),
    "excl_json_sample_keys": sample,
    "weekday_of_not_traded_not_excl": dict(Counter(__import__("datetime").date.fromisoformat(d).weekday() for d in not_traded_not_excl)),
    "not_traded_not_excl_dates": not_traded_not_excl,
    "per_date_no_trade": {d: per_date[d] for d in not_traded_not_excl},
}
OUT.write_text(json.dumps(res, indent=1, default=str))
for k, v in res.items():
    if k in ("not_traded_not_excl_dates", "per_date_no_trade", "excl_json_sample_keys"):
        continue
    print(k, "=", v)
print("sample _excl keys:", list(sample.keys()))
