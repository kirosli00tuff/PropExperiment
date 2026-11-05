"""Lead check (session 14): per-date trade counts over the 200 configurations.
Reads daily.parquet of every configuration; prints only counts."""
import glob, json, os, sys
import pyarrow.parquet as pq
import collections
D = "/mnt/large-storage/market_data/PropExperiment/derived/e36"
dirs = sorted(d for d in glob.glob(D + "/search/E36-*") if os.path.isdir(d))
print("configs", len(dirs))
tot = collections.Counter(); nconf = collections.Counter(); dates = None
per_cfg_dates = {}
for d in dirs:
    t = pq.read_table(d + "/daily.parquet", columns=["date", "n_trades"]).to_pylist()
    ds = [r["date"] for r in t]
    if dates is None: dates = ds
    assert ds == dates, d
    per_cfg_dates[os.path.basename(d)] = sum(1 for r in t if r["n_trades"] > 0)
    for r in t:
        tot[r["date"]] += r["n_trades"]
        if r["n_trades"] > 0: nconf[r["date"]] += 1
zero = [x for x in dates if tot[x] == 0]
print("oof dates", len(dates), "dates with a trade anywhere", len(dates) - len(zero), "dates with none", len(zero))
print("first/last", dates[0], dates[-1])
json.dump({"zero_dates": zero, "tot": dict(tot), "nconf": dict(nconf)}, open(sys.argv[1], "w"))
vals = sorted(per_cfg_dates.values())
print("per-config dates with trades: min", vals[0], "median", vals[len(vals)//2], "max", vals[-1])
c = collections.Counter(z[:4] for z in zero); print("zero dates by year", dict(sorted(c.items())))
print("zero sample", zero[:12])
