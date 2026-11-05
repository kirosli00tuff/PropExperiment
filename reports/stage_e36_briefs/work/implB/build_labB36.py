"""Build implementation B's label and outcome tables (INTERFACE36 3.2) for chosen OOF dates.

Usage (repo root):
  nice -n 10 uv run python reports/stage_e36_briefs/work/implB/build_labB36.py --dates b3 \
      [--labels F15,F30,F60,T15,T30] [--workers 2] [--out DIR] \
      [--sigma auto|features:<sha12>|fixture:<json>|none]

--dates: "b3" (reports/stage_e36_briefs/b3_dates.json), a comma list of YYYY-MM-DD, or a file
with one date per line; only OOF dates. Output under DIR (default DERIVED/implB/labels/
<code_sha12>/): <LABEL>/<D>.parquet, <LABEL>/_excl/<D>.json (written last: the done marker of the
(label, date) pair), _info/<D>.json (front, drop and book counts, limits, sigma source, timings),
manifest.json. Resumable per (label, date): a pair with its _excl json is skipped unless the TB
sigma it used differs from the current one. sigma_ZL(D) comes from implementation B's feature
_day json (FeatureCoder2); a date without one gets no TB tables (reported as pending).
Real data: nice 10, at most 2 processes, counts and timings only (RULES36 rules 4 and 6).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date, datetime
from datetime import time as dtime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import labB36 as lb  # noqa: E402
import labB36_book as bk  # noqa: E402
import labB36_cal as cal  # noqa: E402
from lt2_labB36 import lt2_violations  # noqa: E402

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT_ROOT = DERIVED / "implB" / "labels"
FEATURES_ROOT = DERIVED / "implB" / "features"
CODE_FILES = ("labB36.py", "labB36_book.py", "labB36_cal.py", "build_labB36.py",
              "lt2_labB36.py")
PROTOCOL = cal.REPO / "reports" / "stage_e34_zl_protocol_v1.1.md"
PROTOCOL_SHA = "4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c"
MAX_WORKERS = 2  # RULES36 rule 6
MIN_AVAILABLE_MB = 2048
REPLAY_STOP = dtime(13, 20)  # records with ts_recv < 13:20:00 CT: all a label or fill can use
AITRADER = (dtime(15, 30), dtime(16, 0))  # Vancouver local; no heavy run (RULES36 rule 6)


def available_mb() -> int:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    raise RuntimeError("MemAvailable not found")


def memory_guard() -> None:
    mb = available_mb()
    if mb < MIN_AVAILABLE_MB:
        raise SystemExit(f"stopped: available memory {mb} MB < {MIN_AVAILABLE_MB} MB")


def _nice() -> None:
    try:
        cur = os.nice(0)
        if cur < 10:
            os.nice(10 - cur)
    except OSError:
        pass


def code_manifest() -> dict:
    shas = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in CODE_FILES}
    joined = hashlib.sha256(b"".join((HERE / f).read_bytes() for f in CODE_FILES)).hexdigest()
    proto = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
    if proto != PROTOCOL_SHA:
        raise SystemExit(f"protocol v1.1 sha256 {proto} differs from {PROTOCOL_SHA}")
    return {"files": shas, "code_sha12": joined[:12], "protocol_v1_1_sha256": proto}


def write_parquet(cols: dict[str, np.ndarray], path: Path) -> None:
    import pyarrow as pa  # noqa: PLC0415
    import pyarrow.parquet as pq  # noqa: PLC0415
    table = pa.table({k: pa.array(v) for k, v in cols.items()})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.parquet")
    pq.write_table(table, tmp)
    tmp.replace(path)


def write_json(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(path)


# ------------------------------------------------------------------ sigma ----
def _feature_day_dirs(spec: str) -> list[Path]:
    """features:<sha12> names one folder; auto lists every implB feature _day folder (sorted)."""
    if spec.startswith("features:"):
        return [FEATURES_ROOT / spec.split(":", 1)[1] / "_day"]
    if spec != "auto":
        raise ValueError(f"unknown --sigma spec {spec!r}")
    if not FEATURES_ROOT.is_dir():
        return []
    return sorted(p for p in FEATURES_ROOT.glob("*/_day") if p.is_dir())


def sigma_for(day: date, spec: str) -> tuple[float | None, dict] | None:
    """sigma_ZL(D) and its source, or None when no source holds D (TB pending). auto takes the
    one implB feature _day json that holds D and refuses when several do (name the folder with
    features:<sha12>). READING LabelCoder2-4."""
    if spec == "none":
        return None
    if spec.startswith("fixture:"):
        path = Path(spec.split(":", 1)[1])
        data = json.loads(path.read_text(encoding="utf-8"))
        if day.isoformat() not in data:
            return None
        v = data[day.isoformat()]
        return (None if v is None else float(v)), {"kind": "fixture", "path": str(path)}
    hits = [f / f"{day.isoformat()}.json" for f in _feature_day_dirs(spec)
            if (f / f"{day.isoformat()}.json").is_file()]
    if not hits:
        return None
    if len(hits) > 1:
        raise RuntimeError(f"{day}: sigma_ZL found in {len(hits)} feature folders "
                           f"{[str(p.parent.parent.name) for p in hits]}; pass --sigma features:<sha12>")
    path = hits[0]
    raw = Path(cal.guard().check_path(path)).read_bytes()
    v = json.loads(raw)["sigma_zl"]
    return (None if v is None else float(v)), {
        "kind": "implB_features_day", "path": str(path),
        "sha256": hashlib.sha256(raw).hexdigest()}


# ------------------------------------------------------------------ one date ----
def _done(out: Path, label: str, day_s: str, sigma: float | None, src: dict | None) -> bool:
    ex_path = out / label / "_excl" / f"{day_s}.json"
    if not (ex_path.is_file() and (out / label / f"{day_s}.parquet").is_file()):
        return False
    if lb.LABELS[label][0] != "TB":
        return True
    ex = json.loads(ex_path.read_text(encoding="utf-8"))
    return ex.get("sigma_zl") == sigma and ex.get("sigma_source") == src


def date_task(day_s: str, out_s: str, labels: tuple[str, ...], sigma_spec: str,
              dry: bool = False, code_sha12: str | None = None) -> dict:
    """All requested label tables of one date from one book build; _info json last. dry: build
    and check every table, keep counts only (no table, _excl or _info file; a code-path run).
    code_sha12: the label code's hash (computed here when not given; never the folder name)."""
    _nice()
    if code_sha12 is None:
        code_sha12 = code_manifest()["code_sha12"]
    out = Path(out_s)
    day = date.fromisoformat(day_s)
    t0 = time.time()
    iid = cal.zl_front(day)
    if iid is None:
        raise RuntimeError(f"{day}: no ZL.v.0 mapping")
    sig = sigma_for(day, sigma_spec) if any(lb.LABELS[x][0] == "TB" for x in labels) else None
    sigma, src = (sig if sig is not None else (None, None))
    todo = [x for x in labels if not (lb.LABELS[x][0] == "TB" and sig is None)]
    pending = [x for x in labels if x not in todo]
    if not dry:
        todo = [x for x in todo if not _done(out, x, day_s, sigma, src)]
    info: dict = {"date": day_s, "front_instrument_id": int(iid), "labels_pending_sigma": pending}
    if not todo:
        info["skipped_all_done"] = True
        return info
    rec = cal.data36().load_zl_raw(day, cutoff_ns=lb.ct_ns(day, REPLAY_STOP) - 1)
    t_load = time.time() - t0
    kept, drops = bk.drop_records(rec, iid)
    tick, tick_how = cal.zl_tick()
    upd, book = bk.book_updates(kept, tick, day)
    t_book = time.time() - t0 - t_load
    excl = cal.exclusions()
    rel, _found = cal.releases()
    limits, limit_skip = cal.limits(day, iid)
    ctx = lb.DayContext(day=day, excluded=day in excl, exclusion_reasons=excl.get(day, ()),
                        releases_ns=rel.get(day, ()), limits=limits, limit_skip=limit_skip,
                        sigma_ticks=sigma)
    per_label = {}
    for label in todo:
        t1 = time.time()
        cols, ex = lb.label_table(upd, ctx, label)
        t2 = time.time()
        ex.update({"code_sha12": code_sha12, "front_instrument_id": int(iid),
                   "lt2_violations": lt2_violations(upd, ctx, label, cols)})
        if lb.LABELS[label][0] == "TB":
            ex.update({"sigma_zl": sigma, "sigma_source": src})
        if not dry:
            write_parquet(cols, out / label / f"{day_s}.parquet")
            write_json(ex, out / label / "_excl" / f"{day_s}.json")
        per_label[label] = {"rows": ex["rows"], "entry_minutes": ex["entry_minutes"],
                            "lt2_violations": sum(ex["lt2_violations"].values()),
                            "seconds_label": round(t2 - t1, 3),
                            "seconds_lt2": round(time.time() - t2, 3),
                            **({"counts": ex} if dry else {})}
    info.update({
        "excluded": ctx.excluded, "exclusion_reasons": list(ctx.exclusion_reasons),
        "limits_present": limits is not None, "limit_skip_reason": limit_skip,
        "n_releases": len(ctx.releases_ns), "tick": int(tick), "tick_check": tick_how,
        "sigma_zl": sigma, "sigma_source": src, "drops": drops, "book": book,
        "records_loaded": int(len(rec)), "seconds_load": round(t_load, 3),
        "seconds_book": round(t_book, 3), "seconds_total": round(time.time() - t0, 3),
        "labels": per_label, "guard": cal.guard_name(), "dry": dry})
    if not dry:
        write_json(info, out / "_info" / f"{day_s}.json")
    return info


# ------------------------------------------------------------------ main ----
def parse_dates(arg: str) -> list[date]:
    if arg == "b3":
        return cal.b3_dates()
    p = Path(arg)
    items = p.read_text().split() if p.is_file() else arg.split(",")
    return sorted(date.fromisoformat(x.strip()) for x in items if x.strip())


def _aitrader_window() -> bool:
    now = datetime.now().time()
    return AITRADER[0] <= now < AITRADER[1]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dates", required=True)
    ap.add_argument("--labels", default=",".join(lb.LABELS))
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=MAX_WORKERS)
    ap.add_argument("--sigma", default="auto")
    ap.add_argument("--dry", action="store_true",
                    help="build and check, keep counts only; summary json to --summary")
    ap.add_argument("--summary", default=None, help="write the per-date counts json here")
    args = ap.parse_args(argv)
    _nice()
    if _aitrader_window():
        raise SystemExit("stopped: 15:30-16:00 is the AiTrader window (RULES36 rule 6)")
    memory_guard()
    labels = tuple(x.strip() for x in args.labels.split(",") if x.strip())
    if any(x not in lb.LABELS for x in labels):
        raise SystemExit(f"unknown label in {labels}")
    workers = max(1, min(args.workers, MAX_WORKERS))
    manifest = code_manifest()
    out = Path(args.out) if args.out else OUT_ROOT / manifest["code_sha12"]
    if cal.guard_name() != "guard36":
        raise SystemExit("real-data builds need guard36")
    cal.guard().check_path(out)
    days = parse_dates(args.dates)
    oof = set(cal.oof_dates())
    if any(d not in oof for d in days):
        raise SystemExit("a requested date is not one of the 796 OOF dates")
    _rel, found = cal.releases()
    print("release counts (P3.6 rule 3, asserted):", json.dumps(found, sort_keys=True))
    print(f"code_sha12 {manifest['code_sha12']} out {out} workers {workers} sigma {args.sigma}")
    t0 = time.time()
    results = []
    # a date that stops (LabelStop, a guard refusal, ...) gets no table, is reported, and the run
    # exits 1; the other dates finish. READING LabelCoder2-3
    errors = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = {}
        for d in days:
            memory_guard()
            futs[pool.submit(date_task, d.isoformat(), str(out), labels, args.sigma,
                             args.dry, manifest["code_sha12"])] = d
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception as exc:  # noqa: BLE001 - recorded with its type, run exits 1
                errors.append({"date": futs[fut].isoformat(),
                               "error": f"{type(exc).__name__}: {exc}"})
    for e in sorted(errors, key=lambda x: x["date"]):
        print(e["date"], "STOPPED", e["error"])
    for r in sorted(results, key=lambda x: x["date"]):
        if r.get("skipped_all_done"):
            print(r["date"], "all requested labels done", "pending sigma:", r["labels_pending_sigma"])
            continue
        lab = " ".join(f"{k}:{v['rows']}/{v['entry_minutes']}/lt2={v['lt2_violations']}"
                       for k, v in r["labels"].items())
        print(r["date"], "EXCL" if r["excluded"] else "-", f"rec {r['records_loaded']}",
              f"kept {r['drops']['kept']}", f"upd {r['book']['updates']}",
              f"t {r['seconds_total']}s", "rows/entries", lab,
              ("pending sigma " + ",".join(r["labels_pending_sigma"]))
              if r["labels_pending_sigma"] else "")
    if args.summary:
        write_json({"dry": args.dry, "code_sha12": manifest["code_sha12"], "errors": errors,
                    "results": sorted(results, key=lambda x: x["date"])}, Path(args.summary))
    if args.dry:
        print(f"dry run done: {len(results)} dates, {len(errors)} stopped, "
              f"{time.time() - t0:.1f} s (no tables)")
        return 1 if errors else 0
    run = {"dates": [d.isoformat() for d in days], "labels": list(labels),
           "sigma_spec": args.sigma, "built_at": datetime.now().isoformat(" ", "seconds"),
           "seconds_wall": round(time.time() - t0, 1), "workers": workers, "errors": errors}
    old = out / "manifest.json"
    runs = json.loads(old.read_text(encoding="utf-8")).get("runs", []) if old.is_file() else []
    manifest["runs"] = [*runs, run]
    write_json(manifest, out / "manifest.json")
    print(f"done: {len(results)} dates, {len(errors)} stopped, {time.time() - t0:.1f} s")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
