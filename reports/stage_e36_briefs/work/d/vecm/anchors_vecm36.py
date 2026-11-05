"""[quote removed: 16 words]"""
import os, sys, json
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
os.nice(10)
W = "/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm"
sys.path.insert(0, W)
import run_vecm36 as run, vecm36 as v
grids, _ = run.load_grids()
names = sorted(grids)
rows = {}
out = {}
for j, root in enumerate(v.ROOTS):
    sd_sess, recs = [], []
    for d in names:
        b = v.rows_from_grid(grids[d])
        if len(b.stamps) < 100: 
            sd_sess.append(np.nan); continue
        x = b.dP[:, j]; minute = ((b.stamps - grids[d].stamps[0]) // v.MIN_NS).astype(int)
        s = x.std(); sd_sess.append(s)
        recs.append(np.column_stack([minute, x / s]))
    sd_sess = np.array(sd_sess); log_sd = np.log(sd_sess)
    within = [np.nanstd(log_sd[i:i+20], ddof=1) for i in range(0, len(names)-19, 20)]
    a = np.vstack(recs); m, z = a[:,0], a[:,1]
    by = np.array([np.sqrt(np.mean(z[m==i]**2)) if (m==i).any() else np.nan for i in range(290)])
    mid = np.nanmedian(by[120:170])
    q = np.array([(i-145)/145 for i in range(290)])
    ok = np.isfinite(by)
    coef = np.polyfit(q[ok]**2, by[ok], 1)   # by = c0 + c1 q^2
    zz = z / np.interp(m, np.arange(290)[ok], by[ok])
    k = float(np.mean(zz**4)/np.mean(zz**2)**2) - 3.0
    k_trim = float(np.mean(np.clip(zz,-8,8)**4)/np.mean(np.clip(zz,-8,8)**2)**2) - 3.0
    out[root] = dict(session_log_sd_within20_median=float(np.nanmedian(within)), minute_rms_first10=float(np.nanmean(by[6:16])/mid), minute_rms_last10=float(np.nanmean(by[-10:])/mid), quad_ratio=float(coef[0]/coef[1]), quad_c0=float(coef[1]), quad_c1=float(coef[0]), excess_kurt=k, excess_kurt_clip8=k_trim, implied_t_df=4+6/k if k>0 else None)
print(json.dumps(out, indent=0))
