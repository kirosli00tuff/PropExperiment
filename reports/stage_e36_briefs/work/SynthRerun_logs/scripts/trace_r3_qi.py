"""Second-level trace of the r3 F10_8 disagreements on the synthetic stream (seed 3602): QI1s at the one-second marks
from both implementations' own code, the marks where they differ, and the book states before each. Synthetic only."""
import sys, os
from pathlib import Path
import numpy as np, pandas as pd
os.nice(10)
WORK = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work")
PIPE = WORK/"pipeline"; IMPLB = WORK/"implB"; T4 = PIPE/"tests_b4"
for p in (str(PIPE), str(T4), str(IMPLB)):
    sys.path.insert(0, p)
import guard36 as g
import synth_source36 as src
FOLDER = src.OUT/"3602"
src.patch(FOLDER)
import build_features36 as BA, data36, feat36 as FA, bookB36 as bk, dayB36 as dB
NS, MIN, TICK = 1_000_000_000, 60_000_000_000, 10_000_000
def ct(ns): return pd.Timestamp(int(ns), tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f")
def a_qi(d):
    ax, prev = BA.day_axis(d)
    days = [d] if prev is None else [prev, d]
    zl = np.concatenate([data36.load_zl(x)[0] for x in days])
    p1, st = FA.stream_zl(zl, ax)
    return ax.secs, p1["qi"], st
mm = pd.read_parquet(FOLDER/"feature_mismatches_r3.parquet")
mm = mm[mm["column"]=="F10_8"]
defs = dB.Defs(data36.zl_definitions())
for d_s, grp in mm.groupby("date"):
    d = pd.Timestamp(d_s).date()
    secs, qa_, sta = a_qi(d)
    inp = dB.load_inputs(d, defs)
    st = bk.build_stream(inp.rec)
    s = bk.AsOfStates.every_update(st)
    t0 = int(BA.cal36.ct_ns(d_s, "08:35:00"))
    want = sorted({t0 + i*MIN - k*NS for i in grp["i"].astype(int) for k in range(300)})
    q = np.array(want, dtype=np.int64)
    pos = np.searchsorted(secs, q)
    okp = (pos < len(secs)) & (secs[np.clip(pos,0,len(secs)-1)] == q)
    a_val = np.where(okp, qa_[np.clip(pos,0,len(secs)-1)], np.nan)
    b_val, b_ok = bk.qi1s(s, q, inp.axis.is_open, int(inp.front))
    b_val = np.where(b_ok, b_val, np.nan)
    diff = ~((np.isnan(a_val)&np.isnan(b_val)) | (np.abs(a_val-b_val)<=1e-12))
    print(f"{d_s}: marks {len(q)} differ {int(diff.sum())}; rows i {grp['i'].tolist()}; A stats qi_b2_invalid {sta.get('qi_b2_invalid')} qi_b2_wide_extra {sta.get('qi_b2_wide_extra')}", flush=True)
    fl = inp.rec["flags"].astype(np.int64)
    recs = inp.rec
    for m, av, bv in zip(q[diff][:12], a_val[diff][:12], b_val[diff][:12]):
        w = np.flatnonzero((recs["ts_recv"] > m-1500_000_000) & (recs["ts_recv"] <= m))
        print(f"  mark {ct(m)}: A {av:.6g} B {bv:.6g}; records in the 1.5 s before ({len(w)}):", flush=True)
        for j in w[-14:]:
            r = recs[j]
            print(f"    {j} {ct(r['ts_recv'])} te={ct(r['ts_event'])} {chr(int(r['action']))}/{chr(int(r['side']))} id={int(r['instrument_id'])} fl={int(r['flags'])} "
                  f"bid {int(r['bid_px_00'])//TICK if int(r['bid_px_00'])<2**62 else 'U'}x{int(r['bid_sz_00'])} ask {int(r['ask_px_00'])//TICK if int(r['ask_px_00'])<2**62 else 'U'}x{int(r['ask_sz_00'])}", flush=True)
