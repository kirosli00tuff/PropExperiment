"""All QI1s second marks, all 30 synthetic targets: A's stream vs B's qi1s, and B with the bad-state part of its `clean`
check removed (a scratch variant by source transform; bookB36.py is not edited). Then the 10 F10_8 cells recomputed from the
variant's marks. Bad updates in open time and how each implementation treats the marks they reach. Synthetic only."""
import inspect, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
os.nice(10)
WORK = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work")
PIPE = WORK/"pipeline"; IMPLB = WORK/"implB"; T4 = PIPE/"tests_b4"
for p in (str(PIPE), str(T4), str(IMPLB)):
    sys.path.insert(0, p)
import guard36 as g
import synth_source36 as src, synth_streams36 as ss
FOLDER = src.OUT/"3602"
src.patch(FOLDER)
import build_features36 as BA, data36, feat36 as FA, bookB36 as bk, dayB36 as dB
NS, MIN = 1_000_000_000, 60_000_000_000
code = inspect.getsource(bk.qi1s)
old = "[quote removed: 17 words]"
assert code.count(old) == 1
ns = dict(vars(bk))
exec(code.replace(old, "clean = ((closed_c[kk + 1] - closed_c[lo_chk]) == 0)").replace("def qi1s(", "def qi1s_nobad("), ns)
qi_var = ns["qi1s_nobad"]
def ct(x): return pd.Timestamp(int(x), tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f")
defs = dB.Defs(data36.zl_definitions())
tot = dict(marks=0, both_invalid=0, both_valid_equal=0, both_valid_differ=0, A_valid_B_invalid=0, B_valid_A_invalid=0,
           var_A_valid_B_invalid=0, var_B_valid_A_invalid=0, var_both_valid_differ=0, open_bad_updates=0, a_stats_b2_invalid=0)
rows = []
mm = pd.read_parquet(FOLDER/"feature_mismatches_r3.parquet"); mm = mm[mm["column"]=="F10_8"]
fa = next((FOLDER/"features_A_r3").iterdir()); fb = next((FOLDER/"features_B_r3"/"features").iterdir())
cellchk = []
for d_s in ss.TARGETS:
    d = pd.Timestamp(d_s).date()
    ax, prev = BA.day_axis(d)
    days = [d] if prev is None else [prev, d]
    zl = np.concatenate([data36.load_zl(x)[0] for x in days])
    p1, sta = FA.stream_zl(zl, ax)
    q = ax.secs.astype(np.int64); a_val = p1["qi"]
    tot["a_stats_b2_invalid"] += int(sta.get("qi_b2_invalid", 0))
    inp = dB.load_inputs(d, defs); st = bk.build_stream(inp.rec); s = bk.AsOfStates.every_update(st)
    ok_q = q > 0
    # the marks of F10.8 are inside open time (positions on the open axis); keep open instants only
    q = q[ok_q]; a_val = a_val[ok_q]
    b_val, b_ok = bk.qi1s(s, q, inp.axis.is_open, int(inp.front)); v_val, v_ok = qi_var(s, q, inp.axis.is_open, int(inp.front))
    a_ok = ~np.isnan(a_val)
    tot["marks"] += len(q)
    tot["both_invalid"] += int((~a_ok & ~b_ok).sum())
    eq = a_ok & b_ok & (np.abs(np.nan_to_num(a_val) - b_val) <= 1e-12)
    tot["both_valid_equal"] += int(eq.sum())
    dif = a_ok & b_ok & ~eq
    tot["both_valid_differ"] += int(dif.sum())
    ab = a_ok & ~b_ok; ba = b_ok & ~a_ok
    tot["A_valid_B_invalid"] += int(ab.sum()); tot["B_valid_A_invalid"] += int(ba.sum())
    tot["var_A_valid_B_invalid"] += int((a_ok & ~v_ok).sum()); tot["var_B_valid_A_invalid"] += int((v_ok & ~a_ok).sum())
    tot["var_both_valid_differ"] += int((a_ok & v_ok & (np.abs(np.nan_to_num(a_val) - v_val) > 1e-12)).sum())
    openbad = s.bad & inp.axis.is_open(s.ts) & (s.iid == int(inp.front))
    tot["open_bad_updates"] += int(openbad.sum())
    for m in np.flatnonzero(ab | ba | dif)[:20]:
        rows.append([d_s, ct(q[m]), None if not a_ok[m] else float(a_val[m]), None if not b_ok[m] else float(b_val[m]), None if not v_ok[m] else float(v_val[m])])
    for m in np.flatnonzero((v_ok & ~a_ok) | (a_ok & ~v_ok) | (a_ok & v_ok & (np.abs(np.nan_to_num(a_val) - v_val) > 1e-12)))[:20]:
        rows.append(["VARIANT", d_s, ct(q[m]), None if not a_ok[m] else float(a_val[m]), None if not v_ok[m] else float(v_val[m]), int(bk.np.searchsorted(s.ts, q[m], side='right')-1)])
    g_ = mm[mm["date"]==d_s]
    if len(g_):
        a_t = pd.read_parquet(fa/f"{d_s}.parquet").set_index("i"); b_t = pd.read_parquet(fb/f"{d_s}.parquet").set_index("i")
        t0 = ss.ct_ns(d_s, 8, 35)
        for i in g_["i"].astype(int):
            t = t0 + i*MIN
            qq = np.array([t - k*NS for k in range(300)], dtype=np.int64)
            bv, bo = bk.qi1s(s, qq, inp.axis.is_open, int(inp.front)); vv, vo = qi_var(s, qq, inp.axis.is_open, int(inp.front))
            cellchk.append([d_s, i, float(a_t.at[i,"F10_8"]), float(b_t.at[i,"F10_8"]), float(bv[bo].mean()), int(bo.sum()), float(vv[vo].mean()), int(vo.sum())])
print(json.dumps(tot))
for r in rows: print(r)
print("cell check: date i A B mean(B marks) n mean(variant marks) n")
for r in cellchk:
    print(r, "B ok", abs(r[3]-r[4])<1e-9, "variant equals A", abs(r[2]-r[6])<1e-9)
