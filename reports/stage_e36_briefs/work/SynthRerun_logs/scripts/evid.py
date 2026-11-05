import json, sys
from pathlib import Path
import numpy as np, pandas as pd
WORK = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work")
sys.path[:0] = [str(WORK/"pipeline"), str(WORK/"pipeline/tests_b4")]
import synth_streams36 as ss
F = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/b4/synth/3602")
m2 = pd.read_parquet(F/"feature_mismatches_r2.parquet")
x = m2[m2.column=="F10_8"]
print("r2 F10_8 saved rows", len(x), "i==0", int((x.i==0).sum()))
for d,g in x.groupby("date"):
    print("  ", d, sorted(g.i.astype(int).tolist()))
s2 = json.load(open(F/"features_summary_r2.json")); print("r2 cols", s2["disagreeing_cells_by_column"]); print("r2 flag zero", s2["flag_zero_rows"])
one=lambda r: next(p for p in r.iterdir() if p.is_dir() and not p.name.startswith("_"))
fa3,fb3,fa2,fb2=one(F/"features_A_r3"),one(F/"features_B_r3"/"features"),one(F/"features_A_r2"),one(F/"features_B_r2"/"features")
def g7(a,b):
    a,b=a.astype(float),b.astype(float); n=np.isnan(a)&np.isnan(b); d=np.abs(a-b)
    return n|(d<=1e-12)|(d<=1e-9*np.maximum(np.abs(a),np.abs(b)))
F09=[f"L1_{k}" for k in range(1,9)]+[f"L2_{k}" for k in range(1,8)]
cols=None
mv={"A":{},"B":{}}; mis={}
for d in ss.TARGETS:
    a3,b3,a2,b2=[pd.read_parquet(p/f"{d}.parquet") for p in (fa3,fb3,fa2,fb2)]
    cols=[c for c in a3.columns if c[:2] in("L1","L2")]
    for c in cols:
        n=int((~g7(a3[c].to_numpy(),a2[c].to_numpy())).sum()); 
        if n: mv["A"].setdefault(c,{})[d]=n
        n=int((~g7(b3[c].to_numpy(),b2[c].to_numpy())).sum())
        if n: mv["B"].setdefault(c,{})[d]=n
        n=int((~g7(a2[c].to_numpy(),b2[c].to_numpy())).sum())
        if n: mis.setdefault(c,{})[d]=n
print("F09 cols",cols); print("F09 r2 mismatches by date",{k:v for k,v in list(mis.items())}); print("A moved",mv["A"]); print("B moved",mv["B"])
d="2023-03-16"; i=190
for nm,p in (("A r2",fa2),("B r2",fb2),("A r3",fa3),("B r3",fb3)):
    t=pd.read_parquet(p/f"{d}.parquet").set_index("i"); print(nm,"03-16 11:45 F10_7",float(t.at[i,"F10_7"]))
ja=json.load(open(fa3/"_day"/"2023-03-20.json")); jb=json.load(open(fb3/"_day"/"2023-03-20.json"))
print("A keys",list(ja.keys())); print("B keys",list(jb.keys())); print("B f10_counts keys", list(jb["f10_counts"].keys()))
