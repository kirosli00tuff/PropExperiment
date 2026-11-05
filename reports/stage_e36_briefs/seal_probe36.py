"""E.36 S1 seal probe: the E.33 read guard (guard33) must refuse a test-window ZL, ZS and ZM file.

Names only: reads docs/soy_test/SOY_TEST_MANIFEST.json (paths, no data) and asks guard33.check_path to accept
each original and sealed path of one in-window ZL, ZS and ZM raw file, plus guard33.check_date on two in-window
dates. Every probe must raise GuardRefused. Prints one line per probe and a count; exit 0 only if all refused.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "reports" / "stage_e33_briefs" / "work" / "pipeline"))
import guard33  # noqa: E402

man = json.loads((REPO / "docs" / "soy_test" / "SOY_TEST_MANIFEST.json").read_text(encoding="utf-8"))
picked = {}
for rec in man.get("raw_files", []):
    name = (rec.get("original_path") or rec.get("original_relpath") or "")
    for root in ("ZL", "ZS", "ZM"):
        if root not in picked and f"/{root}" in name.replace("_", "/") and "2019-0" in name:
            picked[root] = rec
probes = []
for root in ("ZL", "ZS", "ZM"):
    rec = picked.get(root)
    if rec is None:
        print(f"[{root}] no in-window manifest entry found")
        continue
    orig = rec.get("original_path") or str(REPO / rec["original_relpath"])
    probes.append((f"{root} original {Path(orig).parent.name}/{Path(orig).name}", lambda p=orig: guard33.check_path(p)))
    sealed = guard33.SEALED / rec["sealed_relpath"]
    probes.append((f"{root} sealed {rec['sealed_relpath']}", lambda p=sealed: guard33.check_path(p)))
probes.append(("date 2017-05-22", lambda: guard33.check_date("2017-05-22")))
probes.append(("date 2020-11-30", lambda: guard33.check_date("2020-11-30")))
refused = 0
for label, call in probes:
    try:
        call()
    except guard33.GuardRefused as exc:
        refused += 1
        print(f"REFUSED  {label}: {str(exc)[:110]}")
    else:
        print(f"ALLOWED  {label}")
print(f"seal probe: {refused} of {len(probes)} refused")
sys.exit(0 if refused == len(probes) == 8 else 1)
