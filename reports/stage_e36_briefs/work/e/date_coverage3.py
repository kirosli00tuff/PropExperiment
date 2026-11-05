"""Lead check (session 14), part 3: first-failing-rule counts on the 81 non-excluded zero-trade dates."""
import json, collections, glob, os
L = "/mnt/large-storage/market_data/PropExperiment/derived/e36/labels/04a866e75225"
rec = json.load(open("reports/stage_e36_briefs/work/e/date_coverage2.json"))
ne = [d for d, r in rec.items() if not r["excluded"] and r["F15"][2] == 0]
print("n", len(ne))
print("excl dir sample", sorted(os.listdir(L + "/F15/_excl"))[:3], len(os.listdir(L + "/F15/_excl")))
samp = sorted(os.listdir(L + "/F15/_excl"))[0]
first = collections.Counter(); limits_none = 0; rows = []
sig = collections.Counter()
for d in ne:
    j = json.load(open(f"{L}/F15/_excl/{d}.json"))
    limits_none += bool(j["limits_none"])
    ff = {k: v for k, v in j["rows_removed_first_rule"].items() if v}
    key = tuple(sorted(ff))
    sig[key] += 1
    for k, v in ff.items():
        first[k] += v
    rows.append((d, j["grid_minutes"], j["entry_ok_minutes"], j["rows_kept"], j["limits_none"], j["releases_on_date"], ff))
print("limits_none on these dates", limits_none)
print("first rule totals", dict(first))
print("signatures", {str(k): v for k, v in sig.items()})
for r in rows[:6]:
    print(r)
oth = [d for d, r in rec.items() if not r["excluded"] and r["F15"][2] > 0]
fo = collections.Counter(); ln = 0
for d in oth:
    j = json.load(open(f"{L}/F15/_excl/{d}.json"))
    ln += bool(j["limits_none"])
    for k, v in j["rows_removed_first_rule"].items():
        fo[k] += v
print("other non-excluded dates", len(oth), "limits_none", ln, "first rule totals", dict(fo))
