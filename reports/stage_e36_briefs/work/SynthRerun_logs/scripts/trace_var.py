import os, sys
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
import data36, dayB36 as dB
NS, TICK = 1_000_000_000, 10_000_000
def ct(x): return pd.Timestamp(int(x), tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f")
defs = dB.Defs(data36.zl_definitions())
for d_s, hm in (("2023-02-22",(10,12,1)),("2023-02-22",(10,30,2))):
    d = pd.Timestamp(d_s).date(); inp = dB.load_inputs(d, defs); r = inp.rec
    m = int(pd.Timestamp(f"{d_s} {hm[0]:02d}:{hm[1]:02d}:{hm[2]:02d}", tz="America/Chicago").value)
    w = np.flatnonzero((r["ts_recv"] > m-1200_000_000) & (r["ts_recv"] <= m))
    print(d_s, "mark", ct(m))
    for j in w[-12:]:
        x = r[j]; bp, ap = int(x["bid_px_00"]), int(x["ask_px_00"])
        print(f"  {ct(x['ts_recv'])} {chr(int(x['action']))}/{chr(int(x['side']))} fl={int(x['flags'])} bid {bp//TICK if bp<2**62 else 'U'}x{int(x['bid_sz_00'])} ask {ap//TICK if ap<2**62 else 'U'}x{int(x['ask_sz_00'])}")
