"""B4 record-level synthetic feature run (protocol v1.1 P4.2 / E.32 P4.2 first bullet): feed the synthetic source of
synth_source36 (seed folder DERIVED/b4/synth/<seed>/, built by run_synth_labels36 --stage gen) through BOTH feature
builders with only data36's raw loaders replaced, compare the 43 features and the day statistics within G7
(1e-9 relative, 1e-12 absolute near 0), build the TB labels of both implementations with each one's OWN sigma_ZL from
its own run on this stream (A: build_labels36.sigma_from_features on A's _day folder, passed as build_date's task
sigma; B: a fixture:<json> of B's own _day sigma_zl, build_labB36's own sigma spec), compare them exactly, and check
the planted F09c / F09p / F10 minutes against the hand values of oracle_feat36. Synthetic data only.

Usage (repo root): nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_features36.py
    [--seed 3602] [--procs 2] [--stage feat,compare,tb,plants]
Outputs under DERIVED/b4/synth/<seed>/: features_A/<sha12>/, features_B/{dayraw,features}/<sha12>/,
features_summary.json, feature_mismatches.parquet, labels_tb_A/, labels_tb_B/, tb_summary.json, plants_features.json,
code_used.json (sha256 of every builder file at each stage)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(PIPE), str(HERE), str(IMPLB)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402  (first)
import synth_source36 as src  # noqa: E402
import synth_streams36 as ss  # noqa: E402

TB_LABELS = ("T15", "T30")
A_FILES = ("feat36.py", "build_features36.py", "data36.py", "cal36.py", "guard36.py", "lab36.py", "build_labels36.py")
B_FILES = ("featB36.py", "dayB36.py", "bookB36.py", "barsB36.py", "calB36.py", "dropsB36.py", "build_featB36.py",
           "labB36.py", "labB36_book.py", "labB36_cal.py", "build_labB36.py", "lt2_labB36.py")
REL, ABS = 1e-9, 1e-12


def code_used() -> dict[str, str]:
    out = {f"A/{f}": hashlib.sha256((PIPE / f).read_bytes()).hexdigest() for f in A_FILES}
    out.update({f"B/{f}": hashlib.sha256((IMPLB / f).read_bytes()).hexdigest() for f in B_FILES})
    return out


def log_code(folder: Path, stage: str) -> None:
    p = folder / "code_used.json"
    old = json.loads(p.read_text()) if p.is_file() else {}
    old[f"{stage} {datetime.now(UTC).isoformat()}"] = code_used()
    p.write_text(json.dumps(old, indent=1))


def targets() -> list[date]:
    return [date.fromisoformat(d) for d in ss.TARGETS]


def single_dir(root: Path) -> Path:
    dirs = [p for p in root.iterdir() if p.is_dir() and not p.name.startswith("_")]
    if len(dirs) != 1:
        raise RuntimeError(f"{root}: expected one code folder, found {[p.name for p in dirs]}")
    return dirs[0]


# ------------------------------------------------------------------ builders ----
def stage_feat(folder: Path, procs: int, tag: str = "") -> dict:
    src.patch(folder)
    import build_features36 as bfa  # noqa: PLC0415
    import build_featB36 as bfb  # noqa: PLC0415

    t0 = time.time()
    res_a = bfa.build(targets(), min(procs, 2), root=folder / f"features_A{tag}")
    ta = time.time() - t0
    t1 = time.time()
    argv = sys.argv
    try:
        dates_file = folder / "targets.txt"  # B's --dates takes a file (a 30-date comma list is too long a
        dates_file.write_text("\n".join(ss.TARGETS) + "\n")  # path name for its is_file() probe)
        sys.argv = ["build_featB36.py", "--dates", str(dates_file), "--workers", str(min(procs, 2)),
                    "--out", str(folder / f"features_B{tag}"), "--max-seconds", "1800"]
        bfb.main()
    finally:
        sys.argv = argv
    tb = time.time() - t1
    out = {"A_folder": res_a["folder"], "A_pass1_dates": res_a["pass1_dates"], "A_seconds": round(ta, 1),
           "B_seconds": round(tb, 1)}
    (folder / f"features_run{tag}.json").write_text(json.dumps(out, indent=1))
    return out


# ------------------------------------------------------------------ comparison ----
def g7_equal(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = a.astype(np.float64), b.astype(np.float64)
    both_nan = np.isnan(a) & np.isnan(b)
    diff = np.abs(a - b)
    scale = np.maximum(np.abs(a), np.abs(b))
    return both_nan | (diff <= ABS) | (diff <= REL * scale)


def _num(x: object) -> float:
    return np.nan if x is None else float(x)


def stage_compare(folder: Path, tag: str = "") -> dict:
    import pandas as pd  # noqa: PLC0415
    import feat36 as F  # noqa: PLC0415

    fa = single_dir(folder / f"features_A{tag}")
    fb = single_dir(folder / f"features_B{tag}" / "features")
    cols = list(F.FEATURES)
    per_col = {c: 0 for c in cols}
    cells, missing, bad_t = [], [], 0
    rows = 0
    flag0 = {"A": {}, "B": {}}
    for d in ss.TARGETS:
        pa, pb = fa / f"{d}.parquet", fb / f"{d}.parquet"
        if not (pa.is_file() and pb.is_file()):
            missing.append([d, pa.is_file(), pb.is_file()])
            continue
        a, b = pd.read_parquet(pa), pd.read_parquet(pb)
        want_t = ss.ct_ns(d, 8, 35) + np.arange(263, dtype=np.int64) * ss.MIN_NS
        for x in (a, b):
            bad_t += int(len(x) != 263 or not np.array_equal(x["t_ns"].to_numpy(np.int64), want_t)
                         or list(x.columns) != ["date", "i", "t_ns", *cols])
        rows += len(a)
        for c in cols:
            ok = g7_equal(a[c].to_numpy(), b[c].to_numpy())
            badj = np.flatnonzero(~ok)
            per_col[c] += int(len(badj))
            for j in badj[:20]:
                cells.append([d, int(a["i"].iloc[j]), c, float(a[c].iloc[j]), float(b[c].iloc[j])])
        for impl, x in (("A", a), ("B", b)):
            for fl in ("C_11", "C_12", "C_13"):
                flag0[impl][fl] = flag0[impl].get(fl, 0) + int((x[fl] == 0).sum())
    day_cmp = {"sigma_zl": 0, "sigma_zs": 0, "sigma_zm": 0, "segment": 0, "fronts": 0, "l13": 0}
    day_bad = []
    for d in ss.TARGETS:
        ja = json.loads((fa / "_day" / f"{d}.json").read_text())
        jb = json.loads((fb / "_day" / f"{d}.json").read_text())
        for k in ("sigma_zl", "sigma_zs", "sigma_zm"):
            if not g7_equal(np.array([_num(ja[k])]), np.array([_num(jb[k])]))[0]:
                day_cmp[k] += 1
                day_bad.append([d, k, ja[k], jb[k]])
        if ja["segment"] != jb["segment"]:
            day_cmp["segment"] += 1
            day_bad.append([d, "segment", ja["segment"], jb["segment"]])
        if ja["fronts"] != jb["fronts"]:
            day_cmp["fronts"] += 1
            day_bad.append([d, "fronts", ja["fronts"], jb["fronts"]])
        la, lb = ja["l13"], jb["l13"]
        if (la is None) != (lb is None) or (la is not None and not all(
                g7_equal(np.array([_num(la[k])]), np.array([_num(lb[k])]))[0] for k in ("a", "b_S", "b_M", "sd_e"))
                or la is not None and la.get("n_dates") != lb.get("n_dates")):
            day_cmp["l13"] += 1
            day_bad.append([d, "l13", la, lb])
    pd.DataFrame(cells, columns=["date", "i", "column", "a", "b"]).to_parquet(
        folder / f"feature_mismatches{tag}.parquet", index=False)
    summary = {"code_A": fa.name, "code_B": fb.name, "dates": len(ss.TARGETS), "rows": rows,
               "columns": len(cols), "disagreeing_cells_by_column": {c: n for c, n in per_col.items() if n},
               "columns_disagreeing": sum(1 for n in per_col.values() if n),
               "dates_with_mismatch": sorted({c[0] for c in cells}), "missing": missing,
               "t_ns_or_schema_violations": bad_t, "day_stat_disagreements": day_cmp,
               "day_stat_first": day_bad[:30], "flag_zero_rows": flag0,
               "written": datetime.now(UTC).isoformat()}
    (folder / f"features_summary{tag}.json").write_text(json.dumps(summary, indent=1, default=str))
    return summary


# ------------------------------------------------------------------ TB with each one's own sigma ----
def stage_tb(folder: Path, procs: int, tag: str = "") -> dict:
    import pandas as pd  # noqa: PLC0415

    src.patch(folder)
    import build_labels36 as bl  # noqa: PLC0415
    import build_labB36 as bb  # noqa: PLC0415

    fa = single_dir(folder / f"features_A{tag}")
    fb = single_dir(folder / f"features_B{tag}" / "features")
    sha_a, _ = bl.code_identity()
    sha_b = bb.code_manifest()["code_sha12"]
    sig_b = {d: json.loads((fb / "_day" / f"{d}.json").read_text())["sigma_zl"] for d in ss.TARGETS}
    fixture = folder / f"sigma_fixture_B_own{tag}.json"
    fixture.write_text(json.dumps(sig_b, indent=1))
    sig_a = {}
    for d in ss.TARGETS:
        s = bl.sigma_from_features(fa / "_day", d)
        sig_a[d] = s
        bl.build_date({"date": d, "labels": list(TB_LABELS), "out": str(folder / f"labels_tb_A{tag}" / sha_a),
                       "sigma": s, "code_sha12": sha_a, "sigma_source": f"features_A{tag}/{fa.name}/_day"})
        bb.date_task(d, str(folder / f"labels_tb_B{tag}" / sha_b), TB_LABELS, f"fixture:{fixture}",
                     code_sha12=sha_b)
    per_col: dict = {lab: {} for lab in TB_LABELS}
    rows = {lab: 0 for lab in TB_LABELS}
    first = []
    for lab in TB_LABELS:
        for d in ss.TARGETS:
            a = pd.read_parquet(folder / f"labels_tb_A{tag}" / sha_a / lab / f"{d}.parquet")
            b = pd.read_parquet(folder / f"labels_tb_B{tag}" / sha_b / lab / f"{d}.parquet")
            rows[lab] += len(a)
            for c in a.columns:
                x, y = a[c].to_numpy(), b[c].to_numpy()
                if x.dtype.kind == "f" or y.dtype.kind == "f":
                    ok = (x.astype(float) == y.astype(float)) | (np.isnan(x.astype(float)) & np.isnan(y.astype(float)))
                else:
                    ok = x.astype(np.int64) == y.astype(np.int64)
                n = int((~ok).sum())
                if n:
                    per_col[lab][c] = per_col[lab].get(c, 0) + n
                    j = int(np.flatnonzero(~ok)[0])
                    first.append([lab, d, int(a["i"].iloc[j]), c, str(x[j]), str(y[j])])
    sig_eq = {d: bool(g7_equal(np.array([_num(sig_a[d])]), np.array([_num(sig_b[d])]))[0]) for d in ss.TARGETS}
    out = {"code_A": sha_a, "code_B": sha_b, "rows": rows, "disagreeing_cells_by_column": per_col,
           "first_mismatches": first[:30], "sigma_A_equals_sigma_B_G7": sum(sig_eq.values()),
           "sigma_dates": len(sig_eq), "sigma_null_A": sum(v is None for v in sig_a.values()),
           "sigma_null_B": sum(v is None for v in sig_b.values()),
           "written": datetime.now(UTC).isoformat()}
    (folder / f"tb_summary{tag}.json").write_text(json.dumps(out, indent=1))
    return out


def stage_plants(folder: Path, tag: str = "") -> dict:
    import oracle_feat36 as of  # noqa: PLC0415

    src.patch(folder)
    res = of.check_all(folder, single_dir(folder / f"features_A{tag}"),
                       single_dir(folder / f"features_B{tag}" / "features"))
    (folder / f"plants_features{tag}.json").write_text(json.dumps(res, indent=1, default=str))
    return res["totals"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3602)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--stage", default="feat,compare,tb,plants")
    ap.add_argument("--tag", default="", help="output-folder suffix (a rerun on the same code with a new source)")
    args = ap.parse_args(argv)
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.nice(10 - os.getpriority(os.PRIO_PROCESS, 0))
    folder = g.check_path(src.OUT / str(args.seed))
    if not (folder / "meta.json").is_file():
        raise SystemExit(f"{folder}: no synthetic source; run run_synth_labels36.py --stage gen first")
    stages = args.stage.split(",")
    log_code(folder, "start " + args.stage)
    if "feat" in stages:
        r = stage_feat(folder, args.procs, args.tag)
        print(f"feat: {json.dumps(r)}", flush=True)
    if "compare" in stages:
        s = stage_compare(folder, args.tag)
        print(json.dumps({k: s[k] for k in ("code_A", "code_B", "rows", "columns_disagreeing",
                                             "disagreeing_cells_by_column", "missing", "t_ns_or_schema_violations",
                                             "day_stat_disagreements", "flag_zero_rows")}), flush=True)
        print(f"dates with mismatch: {s['dates_with_mismatch']}", flush=True)
    if "tb" in stages:
        r = stage_tb(folder, args.procs, args.tag)
        print(f"tb: {json.dumps({k: r[k] for k in r if k != 'first_mismatches'})}", flush=True)
    if "plants" in stages:
        r = stage_plants(folder, args.tag)
        print(f"plants: {json.dumps(r)}", flush=True)
    log_code(folder, "end " + args.stage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
