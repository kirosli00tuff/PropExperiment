"""B4 record-level synthetic label run (protocol v1.1 P4.2 / E.32 P4.2 first bullet): generate the synthetic
source (synth_source36), feed the 30 target dates through BOTH label builders with only data36's raw loaders
replaced, compare every label column exactly (G7: labels and classes exactly equal) and check the planted price
paths against hand values (oracle_labels36). Synthetic data only.

TB sigma: until the feature builders are final, both builders get the same fixed sigma_ZL = 5.5 ticks
(synth_streams36.SIGMA_TB) by the narrowest means each allows: A through build_labels36.build_date's task
"sigma" (the value its --sigma-override path passes), B through build_labB36.date_task's
"fixture:<json>" sigma spec (a {date: sigma} file written under the run folder).

Usage (repo root): nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_labels36.py
    [--seed 3601] [--procs 2] [--stage gen,labels,compare]
Outputs: DERIVED/b4/synth/<seed>/labels_A/<code_sha12>/..., labels_B/<code_sha12>/..., label_mismatches.parquet,
labels_summary.json, plants_labels.json (hand checks)."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(PIPE), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402  (first)
import synth_source36 as src  # noqa: E402
import synth_streams36 as ss  # noqa: E402
import oracle_labels36 as ol  # noqa: E402

LABELS = ("F15", "F30", "F60", "T15", "T30")
COLUMNS = ("i", "t_ns", "entry_ok", "row_ok", "y", "n_long", "n_short", "w", "span_end_ns", "long_made",
           "long_net", "long_entry_ns", "long_exit_ns", "long_flags", "short_made", "short_net",
           "short_entry_ns", "short_exit_ns", "short_flags", "mid_move")
SIGMA_SOURCE_A = f"synthetic-fixed:{ss.SIGMA_TB!r}"


def _import_b():  # noqa: ANN202
    if str(IMPLB) not in sys.path:
        sys.path.insert(0, str(IMPLB))
    import build_labB36 as bb  # noqa: PLC0415

    return bb


def _init(folder: str) -> None:
    src.patch(Path(folder))


def run_a(task: tuple) -> dict:
    day, folder, out = task
    import build_labels36 as bl  # noqa: PLC0415

    sha12, _ = bl.code_identity()
    t0 = time.time()
    res = bl.build_date({"date": day, "labels": list(LABELS), "out": str(Path(out) / sha12),
                         "sigma": ss.SIGMA_TB, "code_sha12": sha12, "sigma_source": SIGMA_SOURCE_A})
    return {"impl": "A", "date": day, "sha12": sha12, "seconds": round(time.time() - t0, 2),
            "updates": res.get("updates"), "rows": {k: v["rows"] for k, v in res["labels"].items()}}


def run_b(task: tuple) -> dict:
    day, folder, out = task
    bb = _import_b()
    sha12 = bb.code_manifest()["code_sha12"]
    fixture = Path(folder) / "sigma_fixture.json"
    t0 = time.time()
    info = bb.date_task(day, str(Path(out) / sha12), LABELS, f"fixture:{fixture}", code_sha12=sha12)
    return {"impl": "B", "date": day, "sha12": sha12, "seconds": round(time.time() - t0, 2),
            "updates": (info.get("book") or {}).get("updates"),
            "rows": {k: v["rows"] for k, v in (info.get("labels") or {}).items()},
            "pending": info.get("labels_pending_sigma")}


def stage_labels(seed: int, procs: int) -> dict:
    folder = src.OUT / str(seed)
    (folder / "sigma_fixture.json").write_text(json.dumps({d: ss.SIGMA_TB for d in ss.TARGETS}, indent=1))
    tasks = [(fn, (d, str(folder), str(folder / f"labels_{impl}"))) for d in ss.TARGETS
             for impl, fn in (("A", run_a), ("B", run_b))]
    out = []
    with ProcessPoolExecutor(max_workers=min(procs, 2), initializer=_init, initargs=(str(folder),)) as pool:
        futs = [pool.submit(fn, t) for fn, t in tasks]
        for f in futs:
            out.append(f.result())
    (folder / "labels_runs.json").write_text(json.dumps(out, indent=1))
    return {"runs": len(out)}


# ------------------------------------------------------------------ comparison ----
def _eq(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if a.dtype.kind == "f" or b.dtype.kind == "f":
        a64, b64 = a.astype(np.float64), b.astype(np.float64)
        return (a64 == b64) | (np.isnan(a64) & np.isnan(b64))
    return a.astype(np.int64) == b.astype(np.int64)


def latest_sha(root: Path) -> str:
    dirs = [p for p in root.iterdir() if p.is_dir()]
    if len(dirs) != 1:
        raise RuntimeError(f"{root}: expected one code folder, found {[p.name for p in dirs]}")
    return dirs[0].name


def stage_compare(seed: int) -> dict:
    import pandas as pd  # noqa: PLC0415

    folder = src.OUT / str(seed)
    sa, sb = latest_sha(folder / "labels_A"), latest_sha(folder / "labels_B")
    ra, rb = folder / "labels_A" / sa, folder / "labels_B" / sb
    per_col = {lab: {c: 0 for c in COLUMNS} for lab in LABELS}
    rows = {lab: 0 for lab in LABELS}
    row_ok = {lab: [0, 0] for lab in LABELS}
    cells, missing, schema = [], [], []
    tgrid_bad = 0
    for lab in LABELS:
        for d in ss.TARGETS:
            fa, fb = ra / lab / f"{d}.parquet", rb / lab / f"{d}.parquet"
            if not (fa.is_file() and fb.is_file()):
                missing.append([lab, d, fa.is_file(), fb.is_file()])
                continue
            a, b = pd.read_parquet(fa), pd.read_parquet(fb)
            if tuple(a.columns) != COLUMNS or tuple(b.columns) != COLUMNS:
                schema.append([lab, d, list(a.columns), list(b.columns)])
            h = ol.LABELS[lab][1]
            t0 = ss.ct_ns(d, 8, 35)
            want_t = t0 + np.arange(278 - h, dtype=np.int64) * ss.MIN_NS
            for x in (a, b):
                tgrid_bad += int(len(x) != 278 - h or not np.array_equal(x["t_ns"].to_numpy(), want_t))
            if len(a) != len(b):
                missing.append([lab, d, "rows", len(a), len(b)])
                continue
            rows[lab] += len(a)
            row_ok[lab][0] += int(a["row_ok"].sum())
            row_ok[lab][1] += int(b["row_ok"].sum())
            for c in COLUMNS:
                if c not in a.columns or c not in b.columns:
                    continue
                ok = _eq(a[c].to_numpy(), b[c].to_numpy())
                bad = np.flatnonzero(~ok)
                per_col[lab][c] += int(len(bad))
                for j in bad[:50]:
                    cells.append([lab, d, int(a["i"].iloc[j]), c, float(a[c].iloc[j]), float(b[c].iloc[j])])
    pd.DataFrame(cells, columns=["label", "date", "i", "column", "a", "b"]).to_parquet(
        folder / "label_mismatches.parquet", index=False)
    summary = {"seed": seed, "code_A": sa, "code_B": sb, "dates": len(ss.TARGETS), "rows": rows,
               "row_ok_A_B": row_ok, "disagreeing_cells_by_column": {k: {c: n for c, n in v.items() if n}
                                                                     for k, v in per_col.items()},
               "dates_with_mismatch": sorted({(c[0], c[1]) for c in cells}), "missing": missing,
               "schema_differences": schema, "t_ns_grid_violations": tgrid_bad,
               "written": datetime.now(UTC).isoformat()}
    (folder / "labels_summary.json").write_text(json.dumps(summary, indent=1, default=list))
    return summary


# ------------------------------------------------------------------ hand checks ----
def _cal_facts(days: list[str]) -> dict:
    """Release instants and exclusions of the plant dates from BOTH calendars (reference data; must agree)."""
    import cal36  # noqa: PLC0415

    if str(IMPLB) not in sys.path:
        sys.path.insert(0, str(IMPLB))
    import labB36_cal as cb  # noqa: PLC0415
    from datetime import date as _date  # noqa: PLC0415

    rel_b, _ = cb.releases()
    excl_b = cb.exclusions()
    out = {}
    for d in days:
        ra = [int(x) for x in cal36.releases(d)]
        rb = [int(x) for x in rel_b.get(_date.fromisoformat(d), ())]
        ea = bool(cal36.excluded(d)[0])
        eb = _date.fromisoformat(d) in excl_b
        out[d] = {"releases": ra, "releases_agree": ra == rb, "excluded": ea, "excluded_agree": ea == eb}
    return out


def _cmp_val(want: object, got: object) -> bool:
    if isinstance(want, float) and math.isnan(want):
        return isinstance(got, float) and math.isnan(got)
    if isinstance(want, bool):
        return bool(got) == want
    if isinstance(want, float):
        return float(got) == want
    return int(got) == int(want)


def stage_plants(seed: int) -> dict:
    import pandas as pd  # noqa: PLC0415

    folder = src.OUT / str(seed)
    ra = folder / "labels_A" / latest_sha(folder / "labels_A")
    rb = folder / "labels_B" / latest_sha(folder / "labels_B")
    facts = _cal_facts(list(ss.TARGETS))
    report: dict = {"windows": {}, "release_dates": {}, "excluded_dates": {}, "calendar_facts": facts}
    for d in ss.TARGETS:
        info = json.loads((folder / "info" / f"{d}.json").read_text())
        lim = info["summary"]["limits_ticks"]
        lim = None if lim is None else (int(lim[0]), int(lim[1]))
        t0, end = ss.ct_ns(d, 8, 35), ss.ct_ns(d, 13, 20)
        for w in info["plants"]:
            if w["kind"] != "label":
                continue
            if facts[d]["releases"] or facts[d]["excluded"]:
                raise RuntimeError(f"plant date {d} has a release or is excluded: hand values need a plain date")
            path = ol.Path(w["steps"])
            res = {}
            for lab in LABELS:
                h = ol.LABELS[lab][1]
                a = pd.read_parquet(ra / lab / f"{d}.parquet").set_index("i")
                b = pd.read_parquet(rb / lab / f"{d}.parquet").set_index("i")
                idx = ol.rows_in_window(w, lab, t0, 278 - h)
                n_cells = 0
                bad: list = []
                for i in idx:
                    want = ol.hand_row(path, lab, t0 + i * ss.MIN_NS, sigma=ss.SIGMA_TB, limits=lim,
                                       session_end=end)
                    for c, v in want.items():
                        if v is None or (c.startswith(("long_", "short_")) and want.get(c.split("_")[0] + "_made")
                                         is None):
                            continue
                        for impl, tab in (("A", a), ("B", b)):
                            n_cells += 1
                            got = tab.at[i, c]
                            got = float(got) if isinstance(v, float) else got
                            if not _cmp_val(v, got):
                                bad.append([impl, i, c, v if not isinstance(v, float) else float(v), str(got)])
                res[lab] = {"rows": len(idx), "cells_checked": n_cells, "mismatches": len(bad),
                            "first_mismatches": bad[:12],
                            "classes": sorted({int(ol.hand_row(path, lab, t0 + i * ss.MIN_NS, sigma=ss.SIGMA_TB,
                                                               limits=lim, session_end=end)["y"]) for i in idx})}
            for i in w["meta"].get("entry_false_i", []):
                for lab in LABELS:
                    for impl, root in (("A", ra), ("B", rb)):
                        tab = pd.read_parquet(root / lab / f"{d}.parquet").set_index("i")
                        n_cells = 2
                        got = (bool(tab.at[i, "entry_ok"]), bool(tab.at[i, "row_ok"]))
                        res.setdefault(f"entry_false {lab}", {"rows": 0, "cells_checked": 0, "mismatches": 0,
                                                              "first_mismatches": [], "classes": []})
                        r_ = res[f"entry_false {lab}"]
                        r_["rows"] += 1
                        r_["cells_checked"] += n_cells
                        if got != (False, False):
                            r_["mismatches"] += 1
                            r_["first_mismatches"].append([impl, i, got])
            report["windows"][f"{d} {w['name']}"] = res
        # release rule hand check (rule 3, both edges closed): entry_ok must be False where the possible span
        # [t, t + L + h] meets [R - 2 min, R + 30 min]
        for r in facts[d]["releases"]:
            res = {}
            for lab in LABELS:
                h = ol.LABELS[lab][1]
                for impl, root in (("A", ra), ("B", rb)):
                    tab = pd.read_parquet(root / lab / f"{d}.parquet")
                    t = tab["t_ns"].to_numpy()
                    hit = (t <= r + 30 * ss.MIN_NS) & (t + ss.NS + h * ss.MIN_NS >= r - 2 * ss.MIN_NS)
                    res[f"{lab} {impl}"] = {"hit_minutes": int(hit.sum()),
                                            "hit_but_entry_ok": int((hit & tab["entry_ok"].to_numpy()).sum()),
                                            "hit_but_row_ok": int((hit & tab["row_ok"].to_numpy()).sum())}
            report["release_dates"][d] = res
        if facts[d]["excluded"]:
            res = {}
            for lab in LABELS:
                for impl, root in (("A", ra), ("B", rb)):
                    tab = pd.read_parquet(root / lab / f"{d}.parquet")
                    res[f"{lab} {impl}"] = int(tab["entry_ok"].sum() + tab["row_ok"].sum() + tab["long_made"].sum()
                                               + tab["short_made"].sum())
            report["excluded_dates"][d] = res
    (folder / "plants_labels.json").write_text(json.dumps(report, indent=1, default=str))
    tot = sum(v["mismatches"] for w in report["windows"].values() for v in w.values())
    cells = sum(v["cells_checked"] for w in report["windows"].values() for v in w.values())
    return {"windows": len(report["windows"]), "cells_checked": cells, "mismatches": tot}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3601)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--stage", default="gen,labels,compare,plants")
    args = ap.parse_args(argv)
    os.nice(10)
    stages = set(args.stage.split(","))
    if "gen" in stages:
        t0 = time.time()
        res = src.generate(args.seed, args.procs)
        print(f"gen: {res['dates']} dates in {time.time() - t0:.0f} s", flush=True)
    if "labels" in stages:
        t0 = time.time()
        res = stage_labels(args.seed, args.procs)
        print(f"labels: {res['runs']} builder runs in {time.time() - t0:.0f} s", flush=True)
    if "compare" in stages:
        s = stage_compare(args.seed)
        print(json.dumps({k: s[k] for k in ("code_A", "code_B", "rows", "row_ok_A_B",
                                             "disagreeing_cells_by_column", "missing", "schema_differences",
                                             "t_ns_grid_violations")}), flush=True)
        print(f"dates with mismatch: {s['dates_with_mismatch'][:20]}", flush=True)
    if "plants" in stages:
        src.patch(src.OUT / str(args.seed))
        p = stage_plants(args.seed)
        print(f"plants: {json.dumps(p)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
