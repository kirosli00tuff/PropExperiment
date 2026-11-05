import json, sys
sys.path.insert(0, ".")
from screening import trial_registry as t
res = json.load(open("reports/stage_e36_briefs/work/select/P8_select36.json"))
ids = [r["config"] for r in res["configs"]]
e = t.require_registered(ids, test="E36")
print("require_registered ok", e["entry_id"], e["n_before"], "->", e["n_after"], "current_n", t.current_n(), "ids", len(ids))
