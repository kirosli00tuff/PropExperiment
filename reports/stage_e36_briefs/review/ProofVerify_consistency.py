import json, glob, collections, statistics, math
from pathlib import Path
P=Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/proofs")
sm=json.load(open(P/"summary.json")); eng=sm["engine_pipeline_sha"]; sel_sha=sm["code_sha256"]["select36.py"]
seeds=list(range(1,21))+list(range(101,121))
bad=[]; attempts=collections.Counter(); status=collections.Counter(); n_cfg=0; sel_ok=0; oracle_diff=[]
for s in seeds:
    r=P/f"seed{s}"
    d=json.loads((r/"selection.DONE").read_text())
    if d["select36_sha256"]==sel_sha: sel_ok+=1
    else: bad.append((s,"selection.DONE sha",d["select36_sha256"]))
    o=json.loads((r/"synth"/"oracle.json").read_text())["sharpe"]
    if not math.isclose(o, sm["seeds"][str(s)]["oracle_sharpe"], rel_tol=1e-12, abs_tol=1e-15): oracle_diff.append((s,o,sm["seeds"][str(s)]["oracle_sharpe"]))
    for c in sorted((r/"search").iterdir()):
        if not c.is_dir() or c.name.startswith("_"): continue
        n_cfg+=1
        dn=json.loads((c/"DONE").read_text()); status[dn["status"]]+=1
        if dn["pipeline_sha"]!=eng: bad.append((s,c.name,"pipeline_sha",dn["pipeline_sha"]))
        for k in range(1,7):
            a=(c/f"fold{k}.attempts").read_text().strip().splitlines(); attempts[len(a)]+=1
            fd=json.loads((c/f"fold{k}.DONE").read_text())
            if fd["pipeline_sha"]!=eng: bad.append((s,c.name,k,"fold pipeline_sha"))
print("configs:",n_cfg,"status:",dict(status),"attempt-line counts:",dict(attempts),"selection.DONE sha ok:",sel_ok,"/40")
print("bad:",bad[:10], "oracle diffs:", oracle_diff[:5])
# per-config live centred SD and T30 diagnostics from my output
V=json.load(open("/tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/097af3ad-56a0-45a4-90a5-cce4d82a4486/scratchpad/verify36_out.json"))
ps=V["per_seed"]
per=collections.defaultdict(list)
for s in range(1,21):
    for r in ps[str(s)]["results"]:
        if not r["constant"]: per[r["config"]].append(r["sharpe"])
print("per-config live centred SD (n live):")
for cid,v in per.items():
    m=statistics.fmean(v); print(f"  {cid} n={len(v):2d} sd={statistics.pstdev(v):.4f} mean={m:+.4f} mean_tpd=n/a")
# by family / label
fam={"F15":[], "T30":[]}; 
for cid,v in per.items():
    m=statistics.fmean(v); fam["F15" if "F15" in cid else "T30"] += [x-m for x in v]
print("live centred SD by label:", {k:(len(v), round(statistics.pstdev(v),4)) for k,v in fam.items()})
fam={"LOGIT":[], "LGBM":[]}
for cid,v in per.items():
    m=statistics.fmean(v); fam["LOGIT" if cid[-5]=="L" else "LGBM"] += [x-m for x in v]
print("live centred SD by family:", {k:(len(v), round(statistics.pstdev(v),4)) for k,v in fam.items()})
# T30 in planted seeds
print("[quote removed: 16 words]")
for s in range(101,121):
    t30=[r for r in ps[str(s)]["results"] if "T30" in r["config"]]
    b=max(t30,key=lambda r:r["sharpe"])
    g12=sum(1 for r in t30 if r["gates"]["G1"] and r["gates"]["G2"])
    print(f"[quote removed: 21 words]")
# F15 best per planted seed: gates & G5 detail
print("planted best F15 (top of ranking_pass) G5 detail:")
for s in (101,106,110,116):
    top=ps[str(s)]["ranking_pass"][0]; r=[r for r in ps[str(s)]["results"] if r["config"]==top][0]
    print(f"[quote removed: 23 words]")
# Tier A walk logs for seeds whose Tier A < 3 among >= 3 passers
print("Tier A walks with fewer than 3 taken though >= 3 passed:")
for s in range(101,121):
    p=ps[str(s)]
    if len(p["tier_a"])<3 and len(p["ranking_pass"])>=3:
        rej=[(e["config"], {k:round(v,3) for k,v in e["corr_with_taken"].items()}) for e in p["tier_a_log"] if not e["taken"]]
        print(f"  {s} tierA={p['tier_a']} pass={len(p['ranking_pass'])} rejected={rej[:4]} ...")
