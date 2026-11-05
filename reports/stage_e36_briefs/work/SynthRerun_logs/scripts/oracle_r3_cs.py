"""Hand F10.10 / F10.11 under R-S5-A3's count times (scratch copy of oracle_feat36.sweeps_refills logic; imports no
builder; oracle_feat36 itself stays unchanged). 2023-03-20 plant minutes. Prints, per minute: oracle raw (batch-end time),
R-S5-A3 raw, implied hand F10_10 / F10_11, builder values, and the sets that straddle a window edge. Synthetic only."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
os.nice(10)
WORK = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work")
sys.path[:0] = [str(WORK/"pipeline"), str(WORK/"pipeline/tests_b4")]
import synth_source36 as src, synth_streams36 as ss, oracle_feat36 as of
FOLDER = src.OUT/"3602"; NS, MIN = ss.NS, ss.MIN_NS; MS = ss.MS
TAG = "_r3"
fa = next((FOLDER/f"features_A{TAG}").iterdir()); fb = next((FOLDER/f"features_B{TAG}"/"features").iterdir())
s = of.Source(FOLDER)
d, mins = of.F10
bk = s.book(d); rec = bk.rec
te = rec["ts_event"].astype(np.int64); tr = rec["ts_recv"].astype(np.int64)
tidx = np.flatnonzero(rec["action"] == ss.T_)
sets = []
seen = set(); last_rec = bk.last
for x in tidx:
    ev = int(te[x])
    if ev in seen: continue
    seen.add(ev)
    mem = tidx[te[tidx] == ev]
    first, lastT = int(mem.min()), int(mem.max())
    end = int(last_rec[np.searchsorted(last_rec, lastT)])
    tend = int(tr[end])
    nx = np.flatnonzero(te[lastT+1:] != ev)
    close = lastT+1+int(nx[0]) if len(nx) else None
    cS = None if close is None else max(tend, int(tr[close]))
    pre = first-1
    a0,a1 = int(rec["ask_px_00"][pre]),int(rec["ask_px_00"][end]); b0,b1=int(rec["bid_px_00"][pre]),int(rec["bid_px_00"][end])
    sets.append(dict(ev=ev,first=first,end=end,tend=tend,close=close,cS=cS,buy=(a1==ss.UNDEF or a1>a0),a0=a0,sell=(b1==ss.UNDEF or b1<b0),b0=b0))
print("sets", len(sets), "close later than batch end", sum(1 for x in sets if x["cS"] and x["cS"]>x["tend"]))
tends = np.array([x["tend"] for x in sets]); css = np.array([x["cS"] if x["cS"] else -1 for x in sets])
def counts(t):
    lo = t-15*MIN
    sw_b=sw_s=rf_b=rf_a=0
    rfo_b=rfo_a=0
    for x in sets:
        if x["cS"] is None: continue
        inwin_sw = lo < x["cS"] <= t
        if x["buy"]: sw_b += inwin_sw
        if x["sell"]: sw_s += inwin_sw
        for flag, p, sidecode, col, isb in ((x["buy"],x["a0"],ss.SA,"ask_px_00",False),(x["sell"],x["b0"],ss.SB,"bid_px_00",True)):
            if not flag: continue
            nxt = np.flatnonzero((tr > x["tend"]) & (tr <= x["tend"]+100*MS))
            for y in nxt:
                if rec["action"][y]==ss.A_ and rec["side"][y]==sidecode and int(rec["price"][y])==p and int(rec[col][y])==p:
                    be = int(last_rec[np.searchsorted(last_rec, y)])
                    ty = int(tr[y])
                    near = [v["cS"] for v in sets if ty-100*MS <= v["tend"] < ty]
                    if any(c is None for c in near):
                        break
                    cnt = max([int(tr[be])]+near)
                    if lo < cnt <= t:
                        if isb: rf_b+=1
                        else: rf_a+=1
                    break
    return sw_b-sw_s, rf_b-rf_a
a = pd.read_parquet(fa/f"{d}.parquet").set_index("i"); b = pd.read_parquet(fb/f"{d}.parquet").set_index("i")
ra = json.loads((fa/"_day"/f"{d}.json").read_text())["refs"]; rb = json.loads((fb/"_day"/f"{d}.json").read_text())["refs"]
print("refs sbar15", ra["sbar15"], rb["sbar15"], "rbar15", ra["rbar15"], rb["rbar15"])
t0 = ss.ct_ns(d,8,35)
tot=bad=0
for hm in mins:
    t = ss.ct_ns(d,*hm); i = int((t-t0)//MIN)
    so,ro_ = of.sweeps_refills(bk,t)[:2], None
    o = of.sweeps_refills(bk,t); oraw=(o[0]-o[1], o[2]-o[3])
    sw,rf = counts(t)
    hand10 = of.clip5(sw/ra["sbar15"]); hand11 = of.clip5(rf/ra["rbar15"])
    v=(float(a.at[i,"F10_10"]),float(b.at[i,"F10_10"]),float(a.at[i,"F10_11"]),float(b.at[i,"F10_11"]))
    lo_ok = t-15*MIN >= ss.ct_ns(d,10,48)
    ok = all(of.g7(hand10,x) for x in v[:2]) and all(of.g7(hand11,x) for x in v[2:])
    if lo_ok:
        tot+=4; bad+=sum(not of.g7(hand10,x) for x in v[:2])+sum(not of.g7(hand11,x) for x in v[2:])
    edges=[(pd.Timestamp(x["tend"],tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f"),pd.Timestamp(x["cS"],tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f")) for x in sets if x["cS"] and (x["buy"] or x["sell"]) and ((x["tend"]<=t<x["cS"]) or (x["tend"]<=t-15*MIN<x["cS"]))]
    print(f"[quote removed: 18 words]")
print("cells checked (window in plant, A and B, F10_10 and F10_11):",tot,"mismatches:",bad)
