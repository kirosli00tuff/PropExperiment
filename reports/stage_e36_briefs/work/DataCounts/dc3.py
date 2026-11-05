"""DC3: sweeps (F10.10) and refills (F10.11) per 15-minute bucket of the day session on the first 5
B3 dates. Calls pipeline A's code unchanged: build_features36.day_axis, data36.load_zl,
feat36.stream_zl (its cumulative counters swb, sws, rfb, rfa at the axis minute marks). Counts only.

READING R6: the counters are cumulative over open-time records with ts_recv <= the instant, a
sweep/refill timed at its batch end (F_LAST record). Bucket [t0, t1) of the day session is
cum(t1) - cum(t0) with cum(t) read at the last axis mark <= t, so an event at exactly t1 falls in
the earlier bucket (the axis is (lo, hi]). The last bucket, 13:15-13:20, is 5 minutes long.
"""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
import numpy as np
import build_features36 as BF
import cal36, data36
import feat36 as F

os.nice(10)
B3 = HERE.parent.parent / "b3_dates.json"
CI = F.CI
EDGES = [8 * 60 + 30 + 15 * i for i in range(20)] + [13 * 60 + 20]  # minutes of day, 20 buckets


def hhmm(m): return f"{m // 60:02d}:{m % 60:02d}"


def main():
    dates = json.loads(B3.read_text())["dates"][:5]
    out = {"dates": dates, "buckets": [f"{hhmm(a)}-{hhmm(b)}" for a, b in zip(EDGES[:-1], EDGES[1:])], "per_date": {}}
    for ds in dates:
        d = cal36.as_date(ds) if hasattr(cal36, "as_date") else __import__("datetime").date.fromisoformat(ds)
        ax, prev = BF.day_axis(d)
        days = [d] if prev is None else [prev, d]
        zl = np.concatenate([data36.load_zl(x)[0] for x in days])
        t, stats = F.stream_zl(zl, ax)
        cnt = t["zl_cnt"]
        idx = [int(np.searchsorted(ax.marks, cal36.ct_ns(d, f"{m // 60:02d}:{m % 60:02d}:00"), side="right") - 1) for m in EDGES]
        def per(name):
            c = cnt[CI[name]][idx]
            return [int(x) for x in np.diff(c)]
        rec = {k: per(k) for k in ("swb", "sws", "rfb", "rfa", "sw_bad", "rf_bad")}
        rec["stream_totals_whole_day"] = {k: int(stats[k]) for k in ("sweeps_buy", "sweeps_sell", "refills", "sw_bad", "rf_bad", "refill_windows")}
        rec["prev_day_records_used"] = prev.isoformat() if prev else None
        out["per_date"][ds] = rec
    (HERE / "dc3_counts.json").write_text(json.dumps(out, indent=1))
    print("ok", len(out["per_date"]))

main()
