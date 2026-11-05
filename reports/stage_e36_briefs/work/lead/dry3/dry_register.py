"""[quote removed: 20 words]"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

from screening import harness_freeze as hf
from screening import trial_registry as tr

DRY = Path("reports/stage_e36_briefs/work/lead/dry3")
HARNESS = "2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1"
scratch = DRY / "trial_registrations_scratch.jsonl"
shutil.copy2(tr.REGISTRY_PATH, scratch)
real_before = hashlib.sha256(tr.REGISTRY_PATH.read_bytes()).hexdigest()
doc = json.loads((DRY / "c1.json").read_text())
ids = [r["id"] for r in doc["configurations"]]
sys.path.insert(0, "reports/stage_e36_briefs/work/pipeline")
import search36 as s  # noqa: E402
print("c1 ids == search36.all_config_ids in order:", ids == list(s.all_config_ids()))
print("prefixes:", sorted({s.parse_config_id(c).prefix for c in ids}))
print("registry N now:", tr.current_n())
frz = DRY / "c1.json"
sha = hashlib.sha256(frz.read_bytes()).hexdigest()
try:
    print("harness preflight:", hf.preflight(HARNESS)[:12])
except Exception as exc:
    print("HARNESS PREFLIGHT REFUSED:", str(exc)[:600])
entry = tr.register("E36", ids, frz, sha, HARNESS, path=scratch, preflight=None, note="DRY RUN (scratch)")
print({k: entry[k] for k in ("entry_id", "test", "n_before", "n_after", "freeze_path")}, len(entry["test_ids"]))
print("require_registered:", tr.require_registered(ids, test="E36", path=scratch)["entry_id"])
print("scratch N:", tr.current_n(scratch))
try:
    tr.register("E36", ids, frz, sha, HARNESS, path=scratch, preflight=None)
    print("SECOND REGISTRATION ACCEPTED (bad)")
except tr.TrialRegistryError as exc:
    print("second registration refused:", str(exc)[:90])
try:
    tr.require_registered(ids[:1], test="E36")
    print("REAL REGISTRY ALREADY HOLDS E36 (bad)")
except tr.TrialRegistryError as exc:
    print("real registry refuses (not yet registered):", str(exc)[:70])
print("real registry unchanged:", real_before == hashlib.sha256(tr.REGISTRY_PATH.read_bytes()).hexdigest())
import select36  # noqa: E402
print("b_test_at(1038) =", repr(select36.b_test_at(1038)))
