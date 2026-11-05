"""Stage E.36 final table (CLAUDE.md, ETA tables): one row per task, session and spawn, from W/cost/ret_cost_tokens.md
and the STATE times typed below. Writes W/e/final_table.md. Run after make_cost.py at the very end. Lead script."""
import re, sys
from datetime import datetime
from pathlib import Path
W = Path("reports/stage_e36_briefs/work")
txt = (W / "cost/ret_cost_tokens.md").read_text().splitlines()
def section(h):
    i = next(k for k, x in enumerate(txt) if x.startswith(h))
    out = []
    for x in txt[i + 1:]:
        if x.startswith("## "): break
        if x.startswith("|") and not x.startswith("|---"): out.append([c.strip() for c in x.strip("|").split("|")])
    return out[1:]
def mins(a, b):
    y = 2026
    f = lambda s: datetime.strptime(f"{y}-{s}", "%Y-%m-%d %H:%M:%S")
    return (f(b) - f(a)).total_seconds() / 60
def fmt(m):
    return f"{int(m // 60)} h {int(round(m % 60)):02d} m" if m >= 60 else f"{m:.1f} m"
STATUS = {
 (1,"FeatureCoder-OpusMax"):"stopped at usage limit; re-spawned", (1,"LabelCoder-OpusMax"):"stopped at usage limit; re-spawned",
 (1,"FeatureCoder2-OpusMax"):"stopped at usage limit; re-spawned", (1,"LabelCoder2-OpusMax"):"stopped at usage limit; re-spawned",
 (1,"ProofCoder-OpusXHigh"):"stopped at usage limit; re-spawned", (1,"StatsCostCoder-OpusXHigh"):"stopped at usage limit, just started; re-spawned",
 (2,"FeatureCoder-OpusMax"):"done; two fix resumes", (2,"FeatureCoder2-OpusMax"):"done; one fix resume", (2,"DataCounts-SonnetHigh"):"done; DC3 resumed",
 (2,"TestCoder-OpusXHigh"):"phase 1 done; started before feature coders finished", (2,"SynthTestCoder-OpusXHigh"):"done; started before feature coders finished",
 (3,"FixCoderA-OpusXHigh"):"lost at weekly limit; re-spawned", (3,"FixCoderB-OpusXHigh"):"lost at weekly limit; re-spawned",
 (3,"WatchCoder-OpusHigh"):"lost at weekly limit; re-spawned", (3,"FreezeCoder-OpusXHigh"):"lost at weekly limit; re-spawned",
 (6,"FixCoderA2-OpusXHigh"):"stopped by user pause; re-spawned", (6,"FixCoderB2-OpusXHigh"):"stopped by user pause; readings completed by lead",
 (7,"FixCoderA2-OpusXHigh"):"done; deviations logged", (9,"CodeReadLab-FableXHigh"):"cut by usage limit; report on disk",
 (9,"TestFix-OpusHigh"):"done; one follow-up", (10,"FixCoderB4-OpusXHigh"):"return lost with session; verified from disk", (12,"TestRunner-SonnetHigh"):"no final return; lead read its logs",
}
FIRST_SEARCH = True
LEAD = {1:"S1 gates, S2, B1 and B2 spawns; usage limit",2:"B1-B6 first pass, proof launch, readings sheet; planned wipe",3:"rulings, fix wave; weekly limit",
 4:"B5 verdict, fix wave; planned wipe",5:"fix-round rulings; planned wipe",6:"fix round 2; user pause",7:"fix round 2 close, full builds; planned wipe",
 8:"B3 r3 and synthetic rerun; planned wipe",9:"B7 reviews, FD2 trace; usage limit",10:"fix round 3; lost at pause and reboot",11:"rebuilds, r5, rechecks; planned wipe",
 12:"LT runs, suites, freeze, C1, C2, C3 launch and end; planned wipe",13:"P8, D1, D3, D4, VECM; planned wipe",14:"date check, reports, D5, return, end checks, commit"}
JOBS = [("S1 gates","lead","10-29 16:43:51","10-29 16:51:00","all pass"),("S2 v1.1 written and hashed","lead","10-29 16:51:00","10-29 17:04:58","GO"),
 ("Readings FINAL, freeze, C1","lead","11-05 04:09:46","11-05 04:13:12","r010-E36, N 838 -> 1038"),
 ("Date check, reports drafted","lead","11-05 06:02:50","11-05 06:10:50","K1 finding; drafts for D5"),("Main suite, Part D tests","job","11-05 06:10:50","11-05 06:32:56","1 known failure; 121 passed"),
 ("D5 fixes, re-tests, end checks","lead","11-05 06:31:01","11-05 06:41:30","3 SHOULD FIX applied, S2 ruled; all checks pass"),
 ("Proof run, 40 seeds","job","10-29 20:06:12","10-29 22:16:28","rc 0; ran on through the weekly-limit pause"),
 ("Full A build","job","11-04 14:20:05","11-04 14:28:19","rc 0"),("Rebuilds r5","job","11-05 00:23:18","11-05 00:43:15","rc 0"),
 ("LT8 A","job","11-05 00:54:41","11-05 04:03:07","rc 0"),("LT1 A","job",None,"11-05 02:37:00","rc 0; start not recorded in STATE"),("LT1 B","job","11-05 02:37:51","11-05 03:02:39","rc 0"),
 ("Suites before C1","job","11-05 03:04:25","11-05 03:32:48","1 known failure"),("LT2 r5full","job","11-05 04:04:23","11-05 04:08:46","rc 0"),
 ("C3 search, 200 configurations","job","11-05 04:14:33","11-05 04:59:43","rc 0; 200 of 200; 3,752.9 s measured"),("P8 select36","lead script","11-05 05:03:39","11-05 05:03:43","rc 0; K1")]
PAUSES = [("Usage limit, session 1","10-29 17:26:41","10-29 18:55:00"),("Weekly limit, then reboot","10-29 21:09:55","11-04 03:05:00"),
 ("Wipe to restart","11-04 03:44:01","11-04 08:13:00"),("User pause","11-04 08:53:00","11-04 13:56:00"),("Usage limit, session 9","11-04 16:28:00","11-04 18:10:00"),("User pause and reboot","11-04 18:44:00","11-05 00:20:00")]
end = sys.argv[1]  # stage end, "MM-DD HH:MM:SS" local
START = "10-29 16:43:51"
sess = section("## 2. Tokens per session"); sp = section("## 3. One row per worker spawn")
rows = ["[quote removed: 21 words]", "|---|---|---|---|---|---|---|---|"]
for s in sess:
    n = int(s[0]); last = s[3] if n != 14 else end
    rows.append(f"[quote removed: 21 words]")
seen_search = 0
for r in sp:
    n = int(r[0]); d = r[1]; st = STATUS.get((n, d), "done")
    if (n, d) == (1, "SearchCoder-OpusXHigh"):
        seen_search += 1
        st = "stopped within a minute: 7 workers, cap 6" if seen_search == 1 else "done; second launch"
    m = "; ".join(x for x in r[3].split(", ") if "synthetic" not in x)
    m = re.sub(r" x\d+", "", m)
    rows.append(f"[quote removed: 18 words]")
for t, o, a, b, st in JOBS:
    rows.append(f"[quote removed: 24 words]")
pz = 0.0
for t, a, b in PAUSES:
    m = mins(a, b); pz += m
    rows.append(f"[quote removed: 20 words]")
tot = mins(START, end); work = tot - pz
share = {x.split("|")[1].strip(): x.split("|")[2].strip() for x in txt if re.match(r"^\| (lead \(14 sessions\)|workers \(all spawns\)) \|", x)}
allrow = next(x for x in txt if x.startswith("| all |")).split("|")[7].strip()
rows.append(f"[quote removed: 38 words]")
(W / "e/final_table.md").write_text("[quote removed: 52 words]" + "\n".join(rows) + "\n")
# section 4 of the return: the delegation record
dl = ["[quote removed: 22 words]", "|---|---|---|---|---|---|---|---|"]
seen_search = 0
for r in sp:
    n = int(r[0]); d = r[1]; st = STATUS.get((n, d), "done")
    if (n, d) == (1, "SearchCoder-OpusXHigh"):
        seen_search += 1
        st = "stopped within a minute: 7 workers, cap 6" if seen_search == 1 else "done; second launch"
    m = "; ".join(x for x in r[3].split(", ") if "synthetic" not in x)
    dl.append(f"[quote removed: 17 words]")
(W / "e/return_deleg.md").write_text("[quote removed: 26 words]"
    "[quote removed: 83 words]"
    + "\n".join(dl) + "[quote removed: 32 words]")
# section 8 of the return
def sec_text(h):
    i = next(k for k, x in enumerate(txt) if x.startswith(h))
    out = []
    for x in txt[i + 1:]:
        if x.startswith("## "): break
        out.append(x)
    return "\n".join(out).strip()
head = next(x for x in txt if x.startswith("Window:"))
(W / "e/return_cost.md").write_text("From the transcripts' usage fields (W/cost/make_cost.py; W/cost/cost_raw.txt), never estimated. " + head + "[quote removed: 24 words]" + sec_text("## 1. Tokens per model") + "\n\n### Tokens per session\n\n" + sec_text("## 2. Tokens per session") + "\n\n### Delegation share\n\n" + sec_text("## 4. Delegation share") + "\n\nOne row per worker spawn with all token fields: W/cost/ret_cost_tokens.md section 3.\n\n### Final table\n\n" + (W / "e/final_table.md").read_text())
print("rows", len(rows), "work", fmt(work), "paused", fmt(pz), "elapsed", fmt(tot))
