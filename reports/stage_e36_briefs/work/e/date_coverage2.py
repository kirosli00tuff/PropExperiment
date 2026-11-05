"""[quote removed: 16 words]"""
import json, sys, collections, os
sys.path.insert(0, "reports/stage_e36_briefs/work/pipeline")
import pyarrow.parquet as pq
import cal36
L = "/mnt/large-storage/market_data/PropExperiment/derived/e36/labels/04a866e75225"
j = json.load(open("reports/stage_e36_briefs/work/e/date_coverage.json"))
zero = j["zero_dates"]; tot = j["tot"]
all_dates = sorted(tot)
rec = {}
for d in all_dates:
    r = {}
    for h in ("F15", "F60"):
        t = pq.read_table(f"{L}/{h}/{d}.parquet", columns=["entry_ok", "row_ok", "long_made", "short_made"]).to_pydict()
        r[h] = (len(t["row_ok"]), sum(t["entry_ok"]), sum(t["row_ok"]), sum(t["long_made"]), sum(t["short_made"]))
    ex, why = cal36.excluded(d)
    rec[d] = dict(excluded=ex, why=why, **r)
zs = [d for d in zero]
print("zero dates", len(zs), "excluded by P1.4", sum(rec[d]["excluded"] for d in zs), "not excluded", sum(not rec[d]["excluded"] for d in zs))
print("excluded dates among all OOF", sum(rec[d]["excluded"] for d in all_dates), "of which carrying a trade", sum(rec[d]["excluded"] and tot[d] > 0 for d in all_dates))
ne = [d for d in zs if not rec[d]["excluded"]]
c = collections.Counter((rec[d]["F15"][2] > 0, rec[d]["F15"][1] > 0, rec[d]["F15"][3] + rec[d]["F15"][4] > 0) for d in ne)
print("non-excluded zero dates by (row_ok>0, entry_ok>0, made>0) F15:", dict(c))
tr = [d for d in all_dates if tot[d] > 0]
c2 = collections.Counter((rec[d]["F15"][2] > 0, rec[d]["F15"][1] > 0, rec[d]["F15"][3] + rec[d]["F15"][4] > 0) for d in tr)
print("trade dates by same key:", dict(c2))
print("non-excluded zero dates, runs:")
idx = {d: i for i, d in enumerate(all_dates)}
runs = []; cur = []
for d in ne:
    if cur and idx[d] == idx[cur[-1]] + 1: cur.append(d)
    else:
        if cur: runs.append(cur)
        cur = [d]
if cur: runs.append(cur)
print("run count", len(runs), "lengths", dict(collections.Counter(len(r) for r in runs)))
print([ (r[0], len(r)) for r in runs][:40])
print("sample rec", {d: rec[d]["F15"] for d in ne[:6]})
json.dump({d: {"excluded": rec[d]["excluded"], "why": list(rec[d]["why"]), "F15": rec[d]["F15"], "F60": rec[d]["F60"]} for d in all_dates}, open("reports/stage_e36_briefs/work/e/date_coverage2.json", "w"))
