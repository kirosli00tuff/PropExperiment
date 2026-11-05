"""[quote removed: 20 words]"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

W = Path("reports/stage_e36_briefs/work")
sys.path[:0] = [str(W / "lead")]
import p10_watch36 as w  # noqa: E402

log = (W / "c3/search_real.log").read_text()
done = re.findall(r"INFO (E36-(\w)(\w\d\d)(\w{5})) fold (\d) done ([\d.]+) s", log)
start = len(re.findall(r"INFO start E36", log))
failed = len(re.findall(r"FAILED|failed", log))
per = defaultdict(list)
for cid, st, lab, grid, k, s in done:
    fam = "LOGIT" if grid.startswith("L") else "LGBM"
    per[(st, fam)].append(float(s))
status = json.loads((W / "c3/p10_status.json").read_text())
fits = status["fits_net_s"]
print(f"[quote removed: 16 words]")
for key, vals in sorted(per.items()):
    print(f"[quote removed: 16 words]")
by_fold = defaultdict(list)
for cid, st, lab, grid, k, s in done:
    fam = "LOGIT" if grid.startswith("L") else "LGBM"
    by_fold[(fam, k)].append(float(s))
for key, vals in sorted(by_fold.items()):
    print(f"  {key[0]} fold {key[1]}: {len(vals)} done, mean {sum(vals) / len(vals):.1f} s")
