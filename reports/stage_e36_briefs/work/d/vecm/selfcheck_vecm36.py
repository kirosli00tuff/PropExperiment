"""[quote removed: 19 words]"""
import os, sys, json
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, pandas as pd, scipy.linalg as sl
os.nice(10)
W = "/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm"
sys.path.insert(0, W)
import run_vecm36 as run, vecm36 as v, report_vecm36 as rep
cal = run.calendar()
grids, _ = run.load_grids()
per = pd.read_parquet(run.OUT/"per_date.parquet")
drops = pd.read_parquet(run.OUT/"drops.parquet").set_index("date")
names = [d.isoformat() for d in cal.trade_dates()]
# 1. T = sum of rows_kept over W(D), n_segments = distinct segments among W(D) dates with rows
bad_t = bad_s = 0
for r in per.itertuples():
    pos = names.index(r.date); win = names[pos-20:pos]
    bad_t += int(drops.loc[win,"rows_kept"].sum() != r.T)
    bad_s += int(drops.loc[win,"segment"].nunique() != r.n_segments)
print("T mismatch", bad_t, "segment count mismatch", bad_s, "dates used != 20:", int((per.n_dates!=20).sum()))
# 2. brute force on 4 dates: dummies by lstsq, S matrices, scipy generalised eigen, compare with the parquet
for day in ("2021-01-29","2021-09-14","2022-07-06","2023-11-21"):
    pos = names.index(day); win = names[pos-20:pos]
    b = [v.rows_from_grid(grids[d]) for d in win]; seg = [cal.segment_id(d) for d in win]
    dP = np.concatenate([x.dP for x in b]); P1=np.concatenate([x.P1 for x in b]); L=np.concatenate([x.lags for x in b])
    sg = np.repeat(seg, [len(x.stamps) for x in b]); dum = (sg[:,None]==np.unique(sg)[None,:]).astype(float)
    Z=np.column_stack([L,dum]); proj=lambda y: y - Z@np.linalg.lstsq(Z,y,rcond=None)[0]
    R0,R1=proj(dP),proj(P1); T=len(R0)
    S00,S01,S11=R0.T@R0/T,R0.T@R1/T,R1.T@R1/T
    w,V=sl.eigh(S01.T@np.linalg.solve(S00,S01),S11); lam=w[-1]; beta=V[:,-1]/V[1,-1]
    alpha=S01@beta/(beta@S11@beta)
    rb=R0[:,1]; ra=R0[:,[0,2]]-np.outer(rb,rb@R0[:,[0,2]]/(rb@rb)); r1b=R1-np.outer(rb,rb@R1/(rb@rb))
    A=ra.T@r1b/T; w2,_=sl.eigh(A.T@np.linalg.solve(ra.T@ra/T,A),r1b.T@r1b/T); lr=T*(np.log(1-w2[-1])-np.log(1-lam))
    r=per[per.date==day].iloc[0]
    print(day,"dlam %.1e dbeta %.1e dalpha %.1e dLR %.1e"%(abs(lam-r.lam1),max(abs(beta[0]-r.beta_S),abs(beta[2]-r.beta_M)),np.abs(alpha-np.array([r.alpha_S,r.alpha_L,r.alpha_M])).max(),abs(lr-r.lr)))
# 3. re-fit through the public path equals the stored row; scrambling D and later on the real grids changes nothing
seg_of = cal.segment_id
for day in ("2021-03-10","2022-12-30","2024-02-29"):
    k = names.index(day)
    f0 = v.fit_for_date(day,names,grids.__getitem__,seg_of)
    rng=np.random.default_rng(5); g2=dict(grids)
    for d in names[k:]:
        g=grids[d]; g2[d]=v.SessionGrid(g.date,g.stamps,g.levels+rng.normal(scale=100.0,size=g.levels.shape),g.ids*0+7,~g.marked,g.counts)
    f1=v.fit_for_date(day,names,g2.__getitem__,seg_of)
    r=per[per.date==day].iloc[0]
    print(day,"scramble equal",bool(f0.lam1==f1.lam1 and np.array_equal(f0.beta,f1.beta) and np.array_equal(f0.alpha,f1.alpha) and np.array_equal(f0.gammas,f1.gammas) and f0.lr==f1.lr),"parquet equal",bool(f0.lam1==r.lam1 and f0.lr==r.lr and f0.adj["st"][1]==r.st_L),"last row before D",f0.last_row_ns<cal.day_bounds(day)[0])
# 4. the set date lists
info = rep.set_dates()
lists = {n: tuple(i["dates"]) for n,i in info.items()}
print({n:(info[n]["n_configs"],len(l)) for n,l in lists.items()}, "all equal", len(set(lists.values()))==1)
oof=[d.isoformat() for d in cal.oof_dates()]
excl={d for d in oof if cal.excluded(d)[0]}
print("OOF", len(oof),"excluded",len(excl),"traded set == not excluded:", set(lists["S_pool"])==set(oof)-excl, "traded in excluded", len(set(lists["S_pool"])&excl))
