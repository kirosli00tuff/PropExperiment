"""Probe of the E.36 feature builder (brief_FeatureCoder deliverable 3).

Times build_features36 on the median, p90 and maximum ZL record-count dates, chosen from the per-date record
counts of E.33's ZL split store (DONE markers; never from any outcome). Pass 1 and pass 2 of each probe date run in
fresh processes, so each ru_maxrss is that pass's own peak. Output: DERIVED/probes/feat36_probe/<code_sha12>/ and
reports/stage_e36_briefs/work/probe_features.md (seconds and peak RSS per date; counts only, RULES36 rule 4).

Usage (repo root): nice -n 10 uv run python reports/stage_e36_briefs/work/FeatureCoder_probe.py
"""

# ruff: noqa: I001
from __future__ import annotations

import json
import os
import resource
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE / "pipeline"
sys.path.insert(0, str(PIPE))

import guard36 as g  # noqa: E402
import cal36  # noqa: E402
import data36  # noqa: E402
import build_features36 as B  # noqa: E402

ROOT = g.DERIVED / "probes" / "feat36_probe"
OUT_MD = HERE / "probe_features.md"


def probe_dates() -> dict[str, tuple[date, int]]:
    days = cal36.trade_dates()
    cnt = np.array([int(json.loads(g.check_path(data36.zl_path(d).with_suffix(".DONE")).read_text())
                        ["records"]) for d in days])
    order = np.argsort(cnt, kind="stable")
    n = len(cnt)
    pick = {"median": order[(n - 1) // 2], "p90": order[int(np.ceil(0.9 * n)) - 1], "max": order[-1]}
    return {k: (days[int(i)], int(cnt[int(i)])) for k, i in pick.items()}


def child(mode: str, day: date) -> None:
    folder = B.out_dir(ROOT)
    t0 = time.time()
    info = B.pass1(day, folder) if mode == "p1" else B.pass2(day, folder)
    out = {"mode": mode, "date": day.isoformat(), "wall_s": round(time.time() - t0, 3),
           "maxrss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)}
    if mode == "p1":
        out.update(records_zl=info["records_zl"], load_s=info["load_s"], stream_s=info["stream_s"])
    else:
        out.update(rows=info["rows"], pass2_s=info["pass2_s"])
    print("PROBE " + json.dumps(out))


def run_child(mode: str, day: date) -> dict:
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    res = subprocess.run([sys.executable, __file__, "--child", mode, day.isoformat()], env=env,
                         capture_output=True, text=True, check=True)
    line = next(x for x in res.stdout.splitlines() if x.startswith("PROBE "))
    return json.loads(line[6:])


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        child(sys.argv[2], data36.as_date(sys.argv[3]))
        return 0
    B.set_nice(10)
    folder = B.out_dir(ROOT)
    folder.mkdir(parents=True, exist_ok=True)
    B.write_manifest(folder)
    picks = probe_dates()
    rows = []
    t_all = time.time()
    for label, (day, n_rec) in picks.items():
        for stale in (B.p1_path(folder, day), B.p1_path(folder, day).with_suffix(".DONE"),
                      folder / f"{day.isoformat()}.DONE"):
            if stale.is_file():
                stale.unlink()  # this probe's own earlier output: re-time from scratch
        p1 = run_child("p1", day)
        t_h = time.time()
        hist = [h for h in B.history(day) if h is not None]
        B._run_pool(B.pass1, [(h, folder) for h in hist], 2)
        hist_s = round(time.time() - t_h, 1)
        p2 = run_child("p2", day)
        rows.append({"label": label, "date": day.isoformat(), "records_split": n_rec, "p1": p1,
                     "p2": p2, "history_pass1_s_2procs": hist_s})
    total = round(time.time() - t_all, 1)
    lines = ["# Feature builder probe (FeatureCoder, E.36 B1)", "",
             f"Code: build_features36 / feat36, code_sha12 {B.code_sha12()}; output {folder}.",
             "[quote removed: 17 words]"
             "[quote removed: 16 words]", "",
             "[quote removed: 25 words]"
             "[quote removed: 24 words]",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a, b = r["p1"], r["p2"]
        lines.append(f"| {r['label']} | {r['date']} | {r['records_split']:,} | {a['records_zl']:,} | "
                     f"{a['load_s']} | {a['stream_s']} | {a['wall_s']} | {a['maxrss_mb']} | {b['pass2_s']} | "
                     f"{b['wall_s']} | {b['maxrss_mb']} | {b['rows']} |")
    lines += ["", "Wall s times the child's pass call after its imports; it includes cal36's first-use table "
              "[quote removed: 19 words]"
              "[quote removed: 19 words]"
              "pass-1 tables.",
              "History pass 1 (20 dates per probe date, 2 processes): "
              + ", ".join(f"{r['date']} {r['history_pass1_s_2procs']} s" for r in rows) + ".",
              f"Probe total {total} s."]
    B._atomic_text(OUT_MD, "\n".join(lines) + "\n")
    print(json.dumps({"total_s": total, "dates": [r["date"] for r in rows]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
