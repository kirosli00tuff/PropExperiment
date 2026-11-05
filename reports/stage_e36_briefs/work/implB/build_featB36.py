"""Implementation B feature builder (Stage E.36 B2, FeatureCoder2): day raws, then the INTERFACE36 3.1 tables.

Usage (repo root; real data at nice 10, RULES36 rule 6). --workers 1 (default) runs in one process;
--workers 2 starts two pool processes while the parent only waits (three processes in all): use 1 while
coding, and leave larger runs to the lead (RULES36 rule 6).
  nice -n 10 uv run python reports/stage_e36_briefs/work/implB/build_featB36.py \
      --dates b3|all|2021-08-04,2021-08-12|<file> [--workers 2] [--cutoff-ns N] [--out DIR] \
      [--max-seconds S]

Outputs (DIR defaults to DERIVED/implB = derived/e36/implB):
  dayraw/<code_sha12>/<D>.npz             the per-date pass (resumable: an existing file is kept)
  features/<code_sha12>/<D>.parquet       OOF target dates: date, i, t_ns, the 43 features (INTERFACE36 3.1)
  features/<code_sha12>/_day/<D>.json     sigma_zl, sigma_zs, sigma_zm (ticks; null if undefined), fronts,
                                          segment, l13 (a, b_S, b_M, sd_e, n_dates or null), refs, counts
  features/<code_sha12>/manifest.json     code files and sha256, dates, counts, timings
Targets are the dates given; their 20 previous trade dates get day raws (history for sigma, references
and the L1.3 fit). With --cutoff-ns (LT1, P4.1): every input of a date whose ts_recv window ends after
cutoff - 2 min is truncated at the cutoff (ZL records and definitions at ts_recv <= cutoff; bars usable at
the cutoff under rule B) and its day raw is rebuilt under DIR/lt1/<cutoff>/; earlier dates hold no record
after the cutoff, so their production day raws are reused (READING E33:F26, R-L9).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
for _p in (str(HERE), str(HERE.parent / "pipeline")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36  # noqa: E402  (blocks any later `import databento`)
import calB36 as cal  # noqa: E402
import dayB36 as day  # noqa: E402
import featB36 as feat  # noqa: E402

CODE_FILES = ("calB36.py", "dropsB36.py", "bookB36.py", "barsB36.py", "dayB36.py", "featB36.py",
              "build_featB36.py")
OUT_DEFAULT = Path(guard36.DERIVED) / "implB"
MAX_WORKERS = 2  # RULES36 rule 6
MIN_AVAILABLE_MB = 2048  # RULES36 rule 6: stop below 2 GB
B3_FILE = REPO / "reports" / "stage_e36_briefs" / "b3_dates.json"
N_HIST = feat.N_HIST


def code_sha() -> tuple[str, dict[str, str]]:
    files, digest = {}, hashlib.sha256()
    for name in CODE_FILES:
        data = (HERE / name).read_bytes()
        files[name] = hashlib.sha256(data).hexdigest()
        digest.update(data)
    return digest.hexdigest()[:12], files


def available_mb() -> int:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return 0


def parse_dates(spec: str) -> list[date]:
    if spec == "b3":
        return sorted(date.fromisoformat(x) for x in json.loads(B3_FILE.read_text())["dates"])
    if spec == "all":
        return list(cal.trade_dates())
    path = Path(spec)
    if path.is_file():
        return sorted({date.fromisoformat(x.strip()) for x in path.read_text().split() if x.strip()})
    return sorted({date.fromisoformat(x.strip()) for x in spec.split(",") if x.strip()})


# ------------------------------------------------------------------ segments (P4 G2) ----
def segment_table(cutoff_ns: int | None) -> tuple[dict[date, int], dict[date, dict]]:
    """Segment ids over the 816 dates from 0 at 2020-12-01 (READING E33:D18), keyed by the ZL front and
    the instrument_ids carried by D's ZS.v.0 and ZM.v.0 bars (truncated at the cutoff under LT1)."""
    import data36  # noqa: PLC0415

    days = list(cal.trade_dates())
    fronts, ids = {}, {}
    for d in days:
        fronts[d] = cal.zl_front(d)
        ids[d] = {}
        for root in ("ZS", "ZM"):
            b = data36.load_bars_raw(root, d, cutoff_ns)
            if cutoff_ns is not None:
                b = b[b["ts_event"].astype(np.int64) <= cutoff_ns - day.MIN_NS]
            ids[d][root] = tuple(sorted(int(v) for v in np.unique(b["instrument_id"])))
    seg = cal.segment_keys(fronts, ids, days)
    info = {d: {"ZL": fronts[d], "ZS": list(ids[d]["ZS"]), "ZM": list(ids[d]["ZM"])} for d in days}
    return seg, info


# ------------------------------------------------------------------ day raws ----
_DEFS: dict = {}


def _defs(cutoff_ns: int | None) -> day.Defs:
    import data36  # noqa: PLC0415

    key = cutoff_ns
    if key not in _DEFS:
        _DEFS[key] = day.Defs(data36.zl_definitions(cutoff_ns))
    return _DEFS[key]


def _init_worker() -> None:
    try:
        os.nice(10)
    except OSError:
        pass


def build_one(args: tuple[str, str, int | None]) -> tuple[str, float]:
    d_iso, path, cutoff_ns = args
    t0 = time.time()
    d = date.fromisoformat(d_iso)
    inp = day.load_inputs(d, _defs(cutoff_ns), cutoff_ns)
    raw = day.compute_day(inp)
    day.save_raw(Path(path), raw)
    return d_iso, time.time() - t0


def cut_applies(d: date, cutoff_ns: int | None) -> bool:
    """LT1: D's inputs are truncated when its ts_recv window ends after cutoff - 2 min."""
    return cutoff_ns is not None and cal.day_bounds(d)[1] > cutoff_ns - 2 * day.MIN_NS


def raw_path(out: Path, sha: str, d: date, cutoff_ns: int | None) -> Path:
    if cut_applies(d, cutoff_ns):
        return out / "lt1" / str(cutoff_ns) / "dayraw" / sha / f"{d.isoformat()}.npz"
    return out / "dayraw" / sha / f"{d.isoformat()}.npz"


def ensure_raws(out: Path, sha: str, days: list[date], cutoff_ns: int | None, workers: int,
                deadline: float) -> dict[str, float]:
    todo = []
    for d in days:
        p = raw_path(out, sha, d, cutoff_ns)
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            todo.append((d.isoformat(), str(p), cutoff_ns if cut_applies(d, cutoff_ns) else None))
    timings: dict[str, float] = {}
    if not todo:
        return timings
    if available_mb() < MIN_AVAILABLE_MB:
        raise SystemExit(f"available memory {available_mb()} MB < {MIN_AVAILABLE_MB} MB: not starting")
    if workers <= 1:
        for a in todo:
            if time.time() > deadline:
                break
            k, sec = build_one(a)
            timings[k] = sec
        return timings
    with ProcessPoolExecutor(max_workers=min(workers, MAX_WORKERS), initializer=_init_worker) as ex:
        pending = list(todo)
        futs = []
        while pending or futs:
            while pending and len(futs) < 2 * workers and time.time() <= deadline:
                futs.append(ex.submit(build_one, pending.pop(0)))
            if not futs:
                break
            done = [f for f in futs if f.done()]
            if not done:
                time.sleep(0.05)
                continue
            for f in done:
                futs.remove(f)
                k, sec = f.result()
                timings[k] = sec
            if available_mb() < MIN_AVAILABLE_MB:
                pending.clear()
    return timings


def load_raw(path: Path) -> dict:
    guard36.check_path(path)
    return day.load_raw(path)


# ------------------------------------------------------------------ targets ----
def write_parquet(path: Path, d: date, table: np.ndarray) -> None:
    import pyarrow as pa  # noqa: PLC0415
    import pyarrow.parquet as pq  # noqa: PLC0415

    n = table.shape[0]
    g = cal.grid_ns(d, n)
    cols = {"date": pa.array([d.isoformat()] * n, pa.string()),
            "i": pa.array(np.arange(n, dtype=np.int16)), "t_ns": pa.array(g.astype(np.int64))}
    for j, name in enumerate(feat.NAMES):
        cols[name] = pa.array(table[:, j].astype(np.float64))
    tmp = path.with_name(f".{path.name}.tmp")
    pq.write_table(pa.table(cols), tmp)
    tmp.replace(path)


def build_target(out: Path, sha: str, d: date, seg: dict[date, int], info: dict[date, dict],
                 cutoff_ns: int | None) -> dict:
    t0 = time.time()
    prev = cal.previous_trade_dates(d, N_HIST)
    raw = load_raw(raw_path(out, sha, d, cutoff_ns))
    loaded = {x: load_raw(raw_path(out, sha, x, cutoff_ns)) for x in prev}
    hist20 = [loaded[x] for x in prev] if len(prev) == N_HIST else []  # P0.3: all 20 or none
    hist_seg = [loaded[x] for x in prev[-feat.N_FIT:] if seg[x] == seg[d]]  # L1.3 (READING E33:F17)
    seg_of = {x.toordinal(): seg[x] for x in seg}
    table, stats, oks = feat.features(d, raw, hist20, hist_seg, seg[d], seg_of)
    base = out / "lt1" / str(cutoff_ns) if cutoff_ns is not None else out
    fdir = base / "features" / sha
    (fdir / "_day").mkdir(parents=True, exist_ok=True)
    is_oof = d in set(cal.oof_dates())
    if is_oof:
        write_parquet(fdir / f"{d.isoformat()}.parquet", d, table)
    excl, why = cal.excluded(d)
    l13 = stats["l13"]
    doc = {"date": d.isoformat(), "sigma_zl": stats["sigma_zl"], "sigma_zs": stats["sigma_zs"],
           "sigma_zm": stats["sigma_zm"],
           "fronts": {"ZL": info[d]["ZL"], "ZS": raw["bar_ids"]["ZS"], "ZM": raw["bar_ids"]["ZM"]},
           "segment": int(seg[d]),
           "l13": None if l13 is None else {k: l13[k] for k in ("a", "b_S", "b_M", "sd_e", "n_dates",
                                                                "n_samples")},
           "refs": stats["refs"], "excluded": bool(excl), "exclusion_reasons": list(why),
           "oof": is_oof, "counts": raw["counts"], "f10_counts": raw["f10_counts"],
           "invalid_rows": {k: int((~v).sum()) for k, v in oks.items()},
           "code_sha12": sha, "cutoff_ns": cutoff_ns}
    cal.dump_json(fdir / "_day" / f"{d.isoformat()}.json", doc)
    return {"date": d.isoformat(), "seconds": round(time.time() - t0, 3), "oof": is_oof}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dates", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--cutoff-ns", type=int, default=None)
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--max-seconds", type=float, default=540.0)  # RULES36 rule 6: at most 10 minutes
    a = ap.parse_args()
    t_start = time.time()
    deadline = t_start + a.max_seconds
    out = Path(a.out)
    guard36.check_path(out / "x")
    sha, files = code_sha()
    targets = parse_dates(a.dates)
    need: set[date] = set(targets)
    for d in targets:
        need.update(cal.previous_trade_dates(d, N_HIST))
    days = sorted(need)
    seg, info = segment_table(a.cutoff_ns)
    raw_t = ensure_raws(out, sha, days, a.cutoff_ns, max(1, a.workers), deadline)
    missing = [d for d in days if not raw_path(out, sha, d, a.cutoff_ns).exists()]
    built, skipped = [], []
    if not missing:
        base = out / "lt1" / str(a.cutoff_ns) if a.cutoff_ns is not None else out
        fdir = base / "features" / sha
        for d in targets:
            if time.time() > deadline:
                skipped.append(d.isoformat())
                continue
            jpath = fdir / "_day" / f"{d.isoformat()}.json"
            ppath = fdir / f"{d.isoformat()}.parquet"
            if jpath.exists() and (ppath.exists() or d not in set(cal.oof_dates())):
                continue
            built.append(build_target(out, sha, d, seg, info, a.cutoff_ns))
    manifest_dir = (out / "lt1" / str(a.cutoff_ns) if a.cutoff_ns is not None else out) / "features" / sha
    manifest_dir.mkdir(parents=True, exist_ok=True)
    mpath = manifest_dir / "manifest.json"
    old = json.loads(mpath.read_text()) if mpath.exists() else {"runs": []}
    run = {"utc": datetime.now(UTC).isoformat(), "dates_arg": a.dates, "targets": len(targets),
           "history_and_targets": len(days), "dayraws_built": len(raw_t),
           "dayraw_seconds": round(sum(raw_t.values()), 2), "dayraw_max_s": round(max(raw_t.values()), 3)
           if raw_t else None, "targets_built": len(built), "target_seconds": round(sum(
               b["seconds"] for b in built), 2), "missing_dayraws": len(missing),
           "targets_skipped_deadline": skipped, "wall_seconds": round(time.time() - t_start, 2),
           "workers": a.workers, "cutoff_ns": a.cutoff_ns, "segments": len(set(seg.values()))}
    old["runs"].append(run)
    old.update({"code_sha12": sha, "code_files": files, "columns": ["date", "i", "t_ns", *feat.NAMES]})
    cal.dump_json(mpath, old)
    print(json.dumps({k: v for k, v in run.items() if k != "targets_skipped_deadline"}))
    print(f"features dir: {manifest_dir}")
    if missing or skipped:
        print(f"UNFINISHED: {len(missing)} day raws missing, {len(skipped)} targets skipped; rerun to resume")


if __name__ == "__main__":
    main()
