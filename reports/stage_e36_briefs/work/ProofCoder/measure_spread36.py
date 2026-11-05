"""Stage E.36 B5 (ProofCoder): ZL touch-spread distribution on the 20 B3 dates, a BOOK STATE only (RULES36 rule 4).

For every B3 date not excluded by P1.4, the ZL front's book (lab36.replay_mbp1 on data36.load_zl's kept records, the
production replay) is read as of u = t and u = t + L for every minute mark t = 08:35 + i min, i = 0..277 (the marks of
G_h(D) and its exits). Counted: the spread s(u) = ask_1 - bid_1 in ticks where M_ZL(u) is defined (protocol 0.3), and
the states where it is not (no update yet, a side empty, bad update, locked or crossed). Also the joint counts of (s(t), s(t + L)),
(s(t + L), s(t + 2L)) and (s(t), s(t + 60 s)) (persistence of the spread). No mid change, no forward return, no label
is computed. Output: work/ProofCoder/zl_spread_b3.json (counts only).

  nice -n 10 uv run python reports/stage_e36_briefs/work/ProofCoder/measure_spread36.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent / "pipeline"
sys.path.insert(0, str(PIPE))

import cal36  # noqa: E402  (imports guard36 first: databento blocked)
import data36  # noqa: E402
import lab36  # noqa: E402

NS = 1_000_000_000
L_NS = NS
OUT = HERE / "zl_spread_b3.json"


def main() -> int:
    if os.nice(0) < 10:
        os.nice(10 - os.nice(0))
    t_start = time.time()
    b3 = json.loads((HERE.parent.parent / "b3_dates.json").read_text())["dates"]
    tick = cal36.TICK_ZL
    if tick != 10_000_000:
        raise RuntimeError(f"ZL tick {tick}")
    per_point = {"t": Counter(), "t+L": Counter()}
    undefined = {"t": Counter(), "t+L": Counter()}
    joint = {"t|t+L": Counter(), "t+L|t+2L": Counter(), "t|t+60s": Counter()}
    used, skipped = [], []
    for day in b3:
        exc, why = cal36.excluded(day)
        if exc:
            skipped.append({"date": day, "reasons": list(why)})
            continue
        kept, _ = data36.load_zl(day)
        hist = lab36.replay_mbp1(kept, cal36.zl_front(day), tick)
        marks = cal36.ct_ns(day, "08:35:00") + np.arange(278, dtype=np.int64) * (60 * NS)   # 08:35 .. 13:12
        if not np.array_equal(marks[:277], cal36.grid_ns(day, 1)):
            raise RuntimeError(f"{day}: minute marks differ from cal36.grid_ns")
        for tag, off in (("t", 0), ("t+L", L_NS)):
            for u in marks + off:
                k = hist.asof(int(u))
                if k < 0:
                    undefined[tag]["no_update"] += 1
                elif not hist.good[k]:
                    undefined[tag]["bad_update"] += 1
                elif not hist.both_ok[k]:
                    undefined[tag]["one_sided"] += 1
                elif not hist.mid_ok[k]:
                    undefined[tag]["locked_or_crossed"] += 1
                else:
                    per_point[tag][int(hist.ask[k] - hist.bid[k])] += 1
        for tag, a_off, b_off in (("t|t+L", 0, L_NS), ("t+L|t+2L", L_NS, 2 * L_NS), ("t|t+60s", 0, 60 * NS)):
            for u in marks:
                ka, kb = hist.asof(int(u + a_off)), hist.asof(int(u + b_off))
                if ka >= 0 and kb >= 0 and hist.mid_ok[ka] and hist.mid_ok[kb]:
                    joint[tag][(int(hist.ask[ka] - hist.bid[ka]), int(hist.ask[kb] - hist.bid[kb]))] += 1
        used.append(day)
    out = {"what": "[quote removed: 23 words]"
                   "non-excluded B3 dates (book states only; RULES36 rule 4)",
           "dates_used": used, "dates_skipped_p14": skipped,
           "spread_counts": {tag: {str(k): v for k, v in sorted(c.items())} for tag, c in per_point.items()},
           "undefined_counts": {tag: dict(c) for tag, c in undefined.items()},
           "joint_counts": {tag: {f"{a},{b}": v for (a, b), v in sorted(c.items())} for tag, c in joint.items()},
           "share_equal": {tag: sum(v for (a, b), v in c.items() if a == b) / max(1, sum(c.values()))
                           for tag, c in joint.items()},
           "seconds": round(time.time() - t_start, 1)}
    tot = sum(per_point["t"].values()) + sum(per_point["t+L"].values())
    pooled = per_point["t"] + per_point["t+L"]
    out["pooled_shares"] = {str(k): v / tot for k, v in sorted(pooled.items())}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({"dates_used": len(used), "skipped": len(skipped), "pooled_shares": out["pooled_shares"],
                      "undefined": out["undefined_counts"], "share_equal": out["share_equal"], "seconds": out["seconds"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
