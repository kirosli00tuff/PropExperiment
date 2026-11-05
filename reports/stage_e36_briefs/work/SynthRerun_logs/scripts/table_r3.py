"""Per-column table of run r3: features (A vs B, A and B vs hand oracle, each side r2 -> r3 moves, NaN cells), day refs,
labels (A vs B, A and B vs hand oracle per column, r3 vs the earlier label output). Synthetic only. Writes one JSON."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
os.nice(10)
WORK = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work")
sys.path[:0] = [str(WORK/"pipeline"), str(WORK/"pipeline/tests_b4")]
import synth_source36 as src, synth_streams36 as ss, oracle_labels36 as ol
FOLDER = src.OUT/"3602"
LABELS = ("F15","F30","F60","T15","T30")
def g7(a,b):
    a,b=a.astype(float),b.astype(float); n=np.isnan(a)&np.isnan(b); d=np.abs(a-b)
    return n|(d<=1e-12)|(d<=1e-9*np.maximum(np.abs(a),np.abs(b)))
one=lambda r: next(p for p in r.iterdir() if p.is_dir() and not p.name.startswith("_"))
fa3,fb3=one(FOLDER/"features_A_r3"),one(FOLDER/"features_B_r3"/"features")
fa2,fb2=one(FOLDER/"features_A_r2"),one(FOLDER/"features_B_r2"/"features")
s3=json.load(open(FOLDER/"features_summary_r3.json")); s2=json.load(open(FOLDER/"features_summary_r2.json"))
p3=json.load(open(FOLDER/"plants_features_r3.json"))
cols=[c for c in pd.read_parquet(fa3/f"{ss.TARGETS[0]}.parquet").columns if c not in("date","i","t_ns")]
T={c:dict(cells=0,AvsB=0,AvsB_r2=s2["disagreeing_cells_by_column"].get(c,0),A_r2_to_r3=0,B_r2_to_r3=0,nan_A=0,nan_B=0,hand_cells_A=0,hand_bad_A=0,hand_cells_B=0,hand_bad_B=0) for c in cols}
for d in ss.TARGETS:
    a3,b3,a2,b2=[pd.read_parquet(x/f"{d}.parquet") for x in (fa3,fb3,fa2,fb2)]
    for c in cols:
        x=a3[c].to_numpy();y=b3[c].to_numpy()
        T[c]["cells"]+=len(x);T[c]["AvsB"]+=int((~g7(x,y)).sum())
        T[c]["A_r2_to_r3"]+=int((~g7(x,a2[c].to_numpy())).sum());T[c]["B_r2_to_r3"]+=int((~g7(y,b2[c].to_numpy())).sum())
        T[c]["nan_A"]+=int(np.isnan(x.astype(float)).sum());T[c]["nan_B"]+=int(np.isnan(y.astype(float)).sum())
for fam in ("F09p","F09c","F10"):
    for k,row in p3[fam].items():
        for key,v in row.items():
            if key=="raw":continue
            c,impl=key.rsplit(" ",1)
            T[c][f"hand_cells_{impl}"]+=1;T[c][f"hand_bad_{impl}"]+=int(not v[2])
refs_bad=[];n=0
for d in ss.TARGETS:
    ra=json.load(open(fa3/"_day"/f"{d}.json"))["refs"];rb=json.load(open(fb3/"_day"/f"{d}.json"))["refs"]
    pairs=[("obar5",ra["obar"]["5"],rb["obar5"]),("obar15",ra["obar"]["15"],rb["obar15"]),("obar30",ra["obar"]["30"],rb["obar30"]),("sbar15",ra["sbar15"],rb["sbar15"]),("rbar15",ra["rbar15"],rb["rbar15"]),("lam_med",ra.get("lam_med"),rb.get("lam_med"))]
    for nm,x,y in pairs:
        n+=1
        xx=np.array([np.nan if x is None else x],float);yy=np.array([np.nan if y is None else y],float)
        if not g7(xx,yy)[0]:refs_bad.append([d,nm,x,y])
# labels
LC=("i","t_ns","entry_ok","row_ok","y","n_long","n_short","w","span_end_ns","long_made","long_net","long_entry_ns","long_exit_ns","long_flags","short_made","short_net","short_entry_ns","short_exit_ns","short_flags","mid_move")
LT={f"{l} {c}":dict(cells=0,AvsB=0,hand_cells_A=0,hand_bad_A=0,hand_cells_B=0,hand_bad_B=0,vs_before_A=0,vs_before_B=0) for l in LABELS for c in LC}
la,lb=one(FOLDER/"labels_A"),one(FOLDER/"labels_B"); oa,ob=one(FOLDER/"superseded/labels_A"),one(FOLDER/"superseded/labels_B")
def eq(x,y):
    if x.dtype.kind=="f" or y.dtype.kind=="f":
        x,y=x.astype(float),y.astype(float);return (x==y)|(np.isnan(x)&np.isnan(y))
    return x.astype(np.int64)==y.astype(np.int64)
for l in LABELS:
    for d in ss.TARGETS:
        A,B,OA,OB=[pd.read_parquet(r/l/f"{d}.parquet") for r in (la,lb,oa,ob)]
        for c in LC:
            k=f"{l} {c}";LT[k]["cells"]+=len(A);LT[k]["AvsB"]+=int((~eq(A[c].to_numpy(),B[c].to_numpy())).sum())
            LT[k]["vs_before_A"]+=int((~eq(A[c].to_numpy(),OA[c].to_numpy())).sum());LT[k]["vs_before_B"]+=int((~eq(B[c].to_numpy(),OB[c].to_numpy())).sum())
def cmp_val(want,got):
    import math
    if isinstance(want,float) and math.isnan(want):return isinstance(got,float) and math.isnan(got)
    if isinstance(want,bool):return bool(got)==want
    if isinstance(want,float):return float(got)==want
    return int(got)==int(want)
tot=0
for d in ss.TARGETS:
    info=json.load(open(FOLDER/"info"/f"{d}.json"));lim=info["summary"]["limits_ticks"];lim=None if lim is None else (int(lim[0]),int(lim[1]))
    t0,end=ss.ct_ns(d,8,35),ss.ct_ns(d,13,20)
    for w in info["plants"]:
        if w["kind"]!="label":continue
        path=ol.Path(w["steps"])
        for l in LABELS:
            h=ol.LABELS[l][1]
            a=pd.read_parquet(la/l/f"{d}.parquet").set_index("i");b=pd.read_parquet(lb/l/f"{d}.parquet").set_index("i")
            for i in ol.rows_in_window(w,l,t0,278-h):
                want=ol.hand_row(path,l,t0+i*ss.MIN_NS,sigma=ss.SIGMA_TB,limits=lim,session_end=end)
                for c,v in want.items():
                    if v is None or (c.startswith(("long_","short_")) and want.get(c.split("_")[0]+"_made") is None):continue
                    for impl,tab in (("A",a),("B",b)):
                        got=tab.at[i,c];got=float(got) if isinstance(v,float) else got
                        k=f"{l} {c}";LT[k][f"hand_cells_{impl}"]+=1;LT[k][f"hand_bad_{impl}"]+=int(not cmp_val(v,got));tot+=1
            for i in w["meta"].get("entry_false_i",[]):
                for impl,tab in (("A",a),("B",b)):
                    for c in("entry_ok","row_ok"):
                        k=f"{l} {c}";LT[k][f"hand_cells_{impl}"]+=1;LT[k][f"hand_bad_{impl}"]+=int(bool(tab.at[i,c]));tot+=1
out=dict(features=T,refs_compared=n,refs_disagree=refs_bad,labels=LT,labels_hand_cells_total=tot)
Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/SynthRerun_logs/column_table_r3.json").write_text(json.dumps(out,indent=0))
print("features", sum(v["cells"] for v in T.values()), "AvsB", sum(v["AvsB"] for v in T.values()), "A moved", sum(v["A_r2_to_r3"] for v in T.values()), "B moved", sum(v["B_r2_to_r3"] for v in T.values()), "nan", sum(v["nan_A"]+v["nan_B"] for v in T.values()))
print("hand features", sum(v["hand_cells_A"]+v["hand_cells_B"] for v in T.values()), sum(v["hand_bad_A"]+v["hand_bad_B"] for v in T.values()))
print("refs compared",n,"disagree",len(refs_bad),refs_bad[:5])
print("labels cells",sum(v["cells"] for v in LT.values()),"AvsB",sum(v["AvsB"] for v in LT.values()),"hand",tot,"hand bad",sum(v["hand_bad_A"]+v["hand_bad_B"] for v in LT.values()),"vs before A",sum(v["vs_before_A"] for v in LT.values()),"B",sum(v["vs_before_B"] for v in LT.values()))
