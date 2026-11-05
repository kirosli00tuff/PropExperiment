"""Trace of the r2 F10_8 (QIbar5) disagreements (B3_agreement.md): for each run of disagreeing minutes, the one-second
marks whose QI1s can explain it, and whether QI1s at those marks differs between the two state readings:
(i) every book update (F_LAST record) is a state (FeatureCoder-4 (i)); (ii) only the last update at each distinct
ts_recv (FeatureCoder2-7). Also, for the i = 0 cells, the book updates in the 07:45-08:30 pause and in the first
second after 08:30:00. Book states only (features layer; RULES36 rule 4 allows them). Prints counts and times."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
sys.path.insert(0, str(PIPE / "tests_b4"))

import cal36  # noqa: E402
import data36  # noqa: E402
import guard36 as g  # noqa: E402

NS, MIN = 1_000_000_000, 60_000_000_000
F_LAST = 128


def states(rec: np.ndarray, dedupe: bool) -> tuple[np.ndarray, ...]:
    r = rec[(rec["flags"].astype(np.int64) & F_LAST) != 0]
    ts = r["ts_recv"].astype(np.int64)
    if dedupe:
        keep = np.r_[ts[1:] != ts[:-1], True]
        r, ts = r[keep], ts[keep]
    return ts, r["bid_px_00"].astype(np.int64), r["bid_sz_00"].astype(np.int64), r["ask_px_00"].astype(np.int64), \
        r["ask_sz_00"].astype(np.int64)


def qi(st: tuple[np.ndarray, ...], u: int) -> float | None:
    ts, bp, bq, ap, aq = st
    k = int(np.searchsorted(ts, u, side="right")) - 1
    if k < 1:
        return None

    def side(px: np.ndarray, sz: np.ndarray, up_zero: bool) -> int:
        j = k
        while j > 0 and px[j] == px[j - 1]:
            j -= 1  # j = the state that made the last change (or 0)
        if j > 0 and ts[j] > u - NS and ((px[j] > px[j - 1]) == up_zero):
            return 0
        tc = max(u - NS, int(ts[j]))
        # the state as of t_c and every state with ts_recv in [t_c, u] (all of those sharing t_c), never a state
        # before the change j
        a = max(min(int(np.searchsorted(ts, tc, side="right")) - 1, int(np.searchsorted(ts, tc, side="left"))), j)
        return int(sz[a:k + 1].min())

    b, a = side(bp, bq, True), side(ap, aq, False)
    return None if a + b == 0 else (b - a) / (b + a)


def runs(idx: list[int]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for x in sorted(idx):
        if not out or x != out[-1][1] + 1:
            out.append((x, x))
        else:
            out[-1] = (out[-1][0], x)
    return out


def main() -> int:
    mm = pd.read_parquet(g.DERIVED / "b3" / "r2_feature_mismatches.parquet")
    mm = mm[mm["column"] == "F10_8"]
    tot = {"runs": 0, "runs_explained_by_state_reading": 0, "i0_cells": 0}
    for d, grp in mm.groupby("date"):
        kept, _ = data36.load_zl(d)
        st_all, st_last = states(kept, False), states(kept, True)
        t0 = cal36.ct_ns(d, "08:35:00")
        for a, b in runs(grp["i"].astype(int).tolist()):
            if a == 0 and b == 0:
                tot["i0_cells"] += 1
                o, p = cal36.ct_ns(d, "07:45:00"), cal36.ct_ns(d, "08:30:00")
                n_pause = int(np.count_nonzero((st_all[0] > o) & (st_all[0] <= p)))
                n_first = int(np.count_nonzero((st_all[0] > p) & (st_all[0] <= p + NS)))
                diff = [s for s in range(1, 301) if qi(st_all, p + s * NS) != qi(st_last, p + s * NS)]
                print(f"{d} i=0: pause updates {n_pause}, updates in (08:30:00, 08:30:01] {n_first}, "
                      f"marks 08:30:01..08:35:00 where readings (i)/(ii) differ {len(diff)}", flush=True)
                continue
            if a == 0:
                a = 1
            tot["runs"] += 1
            lo, hi = t0 + b * MIN - 300 * NS, t0 + a * MIN  # marks in (lo, hi] lie in every window of the run
            marks = [lo + s * NS for s in range(1, (hi - lo) // NS + 1)]
            diff = [m for m in marks if qi(st_all, m) != qi(st_last, m)]
            same_ts = 0
            for m in diff:
                w = (st_all[0] > m - 2 * NS) & (st_all[0] <= m)
                tsw = st_all[0][w]
                same_ts += int(len(tsw) != len(np.unique(tsw)))
            ok = len(diff) >= 1
            tot["runs_explained_by_state_reading"] += int(ok)
            print(f"{d} i={a}..{b}: candidate marks {len(marks)}, marks where readings differ {len(diff)} "
                  f"(with shared-ts_recv updates in the 2 s before: {same_ts}) "
                  f"{[pd.Timestamp(m, tz='UTC').tz_convert('America/Chicago').strftime('%H:%M:%S') for m in diff]}",
                  flush=True)
    print(tot, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
