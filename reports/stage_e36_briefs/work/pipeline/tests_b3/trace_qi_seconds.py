"""Second-level trace of the r2 F10_8 disagreements: QI1s at the one-second marks from both implementations' own code
(A: feat36.stream_zl on build_features36.day_axis; B: bookB36.qi1s on dayB36.load_inputs), the marks where they
differ, and the book states (F_LAST records: ts_recv, prices in ticks, sizes, action, flags) in the 2 s before each.
Features and book states only (RULES36 rule 4). Prints to stdout; the caller saves the log."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(PIPE), str(IMPLB)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402
import build_features36 as BA  # noqa: E402
import data36  # noqa: E402
import feat36 as FA  # noqa: E402
import bookB36 as bk  # noqa: E402
import dayB36 as dB  # noqa: E402

NS, MIN, TICK = 1_000_000_000, 60_000_000_000, 10_000_000


def ct(ns: int) -> str:
    return pd.Timestamp(int(ns), tz="UTC").tz_convert("America/Chicago").strftime("%H:%M:%S.%f")


def a_qi(d) -> tuple[np.ndarray, np.ndarray]:
    ax, prev = BA.day_axis(d)
    days = [d] if prev is None else [prev, d]
    zl = np.concatenate([data36.load_zl(x)[0] for x in days])
    p1, _ = FA.stream_zl(zl, ax)
    return ax.secs, p1["qi"]


def main() -> int:
    mm = pd.read_parquet(g.DERIVED / "b3" / "r2_feature_mismatches.parquet")
    mm = mm[mm["column"] == "F10_8"]
    defs = dB.Defs(data36.zl_definitions())
    summary = {"dates": 0, "marks_compared": 0, "marks_differ": 0, "i0_marks_differ": 0}
    for d_s, grp in mm.groupby("date"):
        d = pd.Timestamp(d_s).date()
        secs, qa_ = a_qi(d)
        inp = dB.load_inputs(d, defs)
        st = bk.build_stream(inp.rec)
        s = bk.AsOfStates.of(st)
        t0 = int(BA.cal36.ct_ns(d_s, "08:35:00"))
        want = sorted({t0 + i * MIN - k * NS for i in grp["i"].astype(int) for k in range(300)})
        q = np.array(want, dtype=np.int64)
        pos = np.searchsorted(secs, q)
        ok_pos = (pos < len(secs)) & (secs[np.clip(pos, 0, len(secs) - 1)] == q)
        a_val = np.where(ok_pos, qa_[np.clip(pos, 0, len(secs) - 1)], np.nan)
        b_val, b_ok = bk.qi1s(s, q, inp.axis.is_open, int(inp.front))
        b_val = np.where(b_ok, b_val, np.nan)
        diff = ~(((np.isnan(a_val)) & (np.isnan(b_val))) | (np.abs(a_val - b_val) <= 1e-12))
        summary["dates"] += 1
        summary["marks_compared"] += len(q)
        summary["marks_differ"] += int(diff.sum())
        p830 = int(BA.cal36.ct_ns(d_s, "08:30:00"))
        i0 = diff & (q <= p830 + 300 * NS)
        summary["i0_marks_differ"] += int(i0.sum())
        print(f"{d_s}: marks {len(q)} differ {int(diff.sum())} (in 08:30:01-08:35:00: {int(i0.sum())}; A NaN there "
              f"{int(np.isnan(a_val[i0]).sum())}, B invalid there {int(np.isnan(b_val[i0]).sum())})", flush=True)
        recs = inp.rec[(inp.rec["flags"].astype(np.int64) & 128) != 0]
        for m, av, bv in zip(q[diff & ~i0][:3], a_val[diff & ~i0][:3], b_val[diff & ~i0][:3]):
            w = recs[(recs["ts_recv"] > m - 2 * NS) & (recs["ts_recv"] <= m)]
            print(f"  mark {ct(m)}: A {av:.6g} B {bv:.6g}; F_LAST states in the 2 s before ({len(w)}):", flush=True)
            for r in w[-12:]:
                print(f"    {ct(r['ts_recv'])} {chr(int(r['action']))} fl={int(r['flags'])} "
                      f"bid {int(r['bid_px_00']) // TICK}x{int(r['bid_sz_00'])} "
                      f"ask {int(r['ask_px_00']) // TICK}x{int(r['ask_sz_00'])}", flush=True)
        if i0.any():
            m = int(q[i0][0])
            print(f"  first differing open mark {ct(m)}: A {a_val[i0][0]} B {b_val[i0][0]}", flush=True)
    print(summary, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
