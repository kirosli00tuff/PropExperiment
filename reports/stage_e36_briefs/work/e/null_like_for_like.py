"""Lead check (session 14): real S_pool x {F15, T30} against B5's null, grid point by grid point (20 configurations
x 20 seeds). Same statistic (moments() sharpe of X_D), same 796 dates. Writes W/e/null_like_for_like.json. A report."""
import json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from screening.stage_e_verdict import moments
W = Path("reports/stage_e36_briefs/work"); D = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
J = json.loads((W / "d/D_stats.json").read_text())
ids = J["null"]["ids"]
def one(p):
    t = pq.read_table(p / "daily.parquet", columns=["X_D", "n_trades"]).to_pydict()
    x = np.array(t["X_D"], float); tr = int(sum(t["n_trades"]))
    sr = float(moments(x)["sharpe"]) if x.std() > 0 else 0.0
    return sr, tr, float(x.sum())
rows = []
for cid in ids:
    rs, rt, rn = one(D / "search" / cid)
    ns = [one(D / "proofs" / f"seed{s}" / "search" / cid) for s in range(1, 21)]
    sr = np.array([a[0] for a in ns]); tr = np.array([a[1] for a in ns]); net = np.array([a[2] for a in ns])
    rows.append(dict(id=cid, label=cid[5:8], real_sr=rs, real_trades=rt, real_net_per_trade=(rn / rt if rt else None),
                     null_sr_mean=float(sr.mean()), null_sr_sd=float(sr.std()), null_trades_mean=float(tr.mean()),
                     null_net_per_trade=(float(net.sum() / tr.sum()) if tr.sum() else None), seeds_at_or_above_real=int((sr >= rs).sum())))
sumr = {}
for lab in ("F15", "T30"):
    r = [x for x in rows if x["label"] == lab]
    sumr[lab] = dict(real_mean_sr=float(np.mean([x["real_sr"] for x in r])), null_mean_sr=float(np.mean([x["null_sr_mean"] for x in r])),
                     real_above_null_mean=sum(x["real_sr"] > x["null_sr_mean"] for x in r), n=len(r),
                     real_better_net=sum(1 for x in r if x["real_net_per_trade"] is not None and x["null_net_per_trade"] is not None and x["real_net_per_trade"] > x["null_net_per_trade"]),
                     real_fewer_trades=sum(x["real_trades"] < x["null_trades_mean"] for x in r))
json.dump({"rows": rows, "summary": sumr}, open(W / "e/null_like_for_like.json", "w"), indent=1)
print(json.dumps(sumr))
for x in rows:
    f = lambda v: "-" if v is None else f"{v:.3f}"
    print(x["id"], f"{x['real_sr']:.4f} {x['real_trades']} {f(x['real_net_per_trade'])} | {x['null_sr_mean']:.4f} {x['null_sr_sd']:.4f} {x['null_trades_mean']:.0f} {f(x['null_net_per_trade'])} {x['seeds_at_or_above_real']}")
