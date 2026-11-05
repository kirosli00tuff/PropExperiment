"""Lead, session 12: run search36.load_tables (with its guard36 and row checks) over the final stores.
Prints pass or fail, shapes and fingerprints only: no class share, mean or any other label statistic."""
import os
import sys
import time
from pathlib import Path

os.nice(10)
sys.path.insert(0, "reports/stage_e36_briefs/work/pipeline")
import search36 as s  # noqa: E402

ROOT = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
rc = 0
for label in ("F15", "F30", "F60", "T15", "T30"):
    t0 = time.time()
    try:
        t = s.load_tables(ROOT, label, "bf1ff5ecb006", "04a866e75225", 796)
        folds = s.make_folds(t.dates)
        print(label, "PASS", "dates", len(t.dates), "X", t.X.shape, "h", t.h, "folds", len(folds),
              "fingerprint", t.fingerprint[:12], f"{time.time() - t0:.0f}s", flush=True)
    except Exception as exc:  # report the refusal; its text names a date or a rule, not a statistic
        rc = 1
        print(label, "FAIL", type(exc).__name__, str(exc)[:300], flush=True)
print("pipeline sha", s.PIPELINE_SHA[:12], "rc", rc)
sys.exit(rc)
