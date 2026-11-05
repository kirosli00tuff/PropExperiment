"""E.36 pipeline A label builder (Coder-A, LabelCoder): writes the INTERFACE36 3.2 tables.

Output: <out-root>/<code_sha12>/<LABEL>/<YYYY-MM-DD>.parquet, <LABEL>/_excl/<YYYY-MM-DD>.json and
<LABEL>/_done/<YYYY-MM-DD>.DONE per (label, OOF date), plus <out-root>/<code_sha12>/manifest.json (the code files
and their sha256s; <code_sha12> = the first 12 hex of the sha256 of their bytes concatenated in CODE_FILES order) and
<out-root>/<code_sha12>/_runs/<stamp>.json (counts only). Default out-root: DERIVED/labels (DERIVED =
guard36.DERIVED). Resumable per (label, date): a (label, date) whose DONE marker carries this code_sha12 and sigma
source is skipped. --processes workers (default 2), nice 10, free memory checked first (stop below 2 GB).

Every real-data read goes through data36 / cal36 (guard36, imported first: it blocks ``import databento``). The
builder prints and saves COUNTS only (rows, entry minutes, exclusions by rule, flags by bit, timings): RULES36 rule 4,
no statistic of label values, nets or classes is computed, printed or saved.

Usage (from the repo root; real-data runs at nice 10):
  nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/build_labels36.py --features-sha <sha12> \\
      [--dates all|b3|YYYY-MM-DD,...] [--labels F15,F30,F60,T15,T30] [--processes 2]
  FH labels need no sigma: --labels F15,F30,F60 runs without --features-sha.
  probe (timing, schema and counts; writes under DERIVED/probes/lab36_probe/, never DERIVED/labels):
  nice -n 10 uv run python .../build_labels36.py --probe --dates b3 --labels T15,T30 --sigma-override 5.0
"""

# ruff: noqa: I001 - guard36 must be imported before data36 and cal36
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import guard36 as g  # noqa: E402  (first: blocks `import databento`, puts REPO and the E.31 pilot on sys.path)
import data36  # noqa: E402
import cal36  # noqa: E402
import lab36 as lb  # noqa: E402

REPO = g.REPO
PILOT = g.PILOT
CODE_FILES = (
    HERE / "lab36.py",
    HERE / "build_labels36.py",
    HERE / "cal36.py",
    HERE / "data36.py",
    HERE / "guard36.py",
    PILOT / "mbo_book31.py",
    PILOT / "measure31.py",
    PILOT / "measure31_core.py",
)
DERIVED = g.DERIVED
LABEL_ROOT = DERIVED / "labels"
PROBE_ROOT = DERIVED / "probes" / "lab36_probe"
FEATURE_ROOT = DERIVED / "features"
B3_DATES = REPO / "reports" / "stage_e36_briefs" / "b3_dates.json"
PROTOCOL = REPO / "reports" / "stage_e34_zl_protocol_v1.1.md"
PROTOCOL_SHA256 = "4c37e4b793eb822830b884fb7bf386e3837a02a6205502332aa972c80b45012c"
E32_PROTOCOL_SHA256 = "c4ffb9d79af4bbbf10574ac138668aa49a80b22a8f5fba5879184d357d2c7e05"
E33_READINGS_SHA256 = "da58c77f1edc4b1615d37a3e56d851205ab1efe4128e6faf4ddea063ed00fd80"
DEFAULT_PROCESSES = 2
MAX_PROCESSES = min(8, max(1, (os.cpu_count() or 2) // 2))  # CLAUDE.md compute limit
MIN_FREE_MB = 2048
TARGET_NICE = 10
VANCOUVER = ZoneInfo("America/Vancouver")


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def code_identity(files: tuple[Path, ...] = CODE_FILES) -> tuple[str, dict[str, str]]:
    """(code_sha12, {repo-relative file: sha256}); sha12 over the concatenated bytes in CODE_FILES order."""
    h = hashlib.sha256()
    shas = {}
    for p in files:
        data = p.read_bytes()
        h.update(data)
        shas[str(p.relative_to(REPO))] = hashlib.sha256(data).hexdigest()
    return h.hexdigest()[:12], shas


def available_mb() -> int:
    with open("/proc/meminfo") as fh:
        for line in fh:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    raise RuntimeError("MemAvailable not found in /proc/meminfo")


def lower_priority(target: int = TARGET_NICE) -> int:
    """Raise this process's niceness to at least ``target`` (never lowers it); returns the new niceness."""
    cur = os.nice(0)
    return os.nice(target - cur) if cur < target else cur


def sigma_from_features(day_dir: Path, d: str) -> float | None:
    """sigma_ZL(D) in ZL ticks from DERIVED/features/<sha>/_day/<D>.json (INTERFACE36 3.1); None if null.
    READING LabelCoder-6: the label builder never computes sigma itself (FeatureCoder owns it)."""
    path = g.check_path(day_dir / f"{d}.json")
    with open(path, encoding="utf-8") as fh:
        val = json.load(fh).get("sigma_zl")
    return None if val is None else float(val)


def day_inputs(d: str, sigma: float | None) -> lb.DayInputs:
    excl, _ = cal36.excluded(d)
    return lb.DayInputs(
        date=d,
        t0_ns=cal36.ct_ns(d, "08:35:00"),
        close_ns=cal36.ct_ns(d, "13:13:00"),
        session_end_ns=cal36.ct_ns(d, "13:20:00"),
        releases=tuple(int(r) for r in cal36.releases(d)),
        limits=cal36.limits(d),
        tick=int(cal36.tick("ZL")),
        excluded=bool(excl),
        sigma_zl=sigma,
    )


def check_grid(d: str, day: lb.DayInputs, h: int) -> None:
    """[quote removed: 19 words]"""
    want = day.t0_ns + lb.grid(h) * lb.MIN_NS
    got = np.asarray(cal36.grid_ns(d, h), dtype=np.int64)
    if not np.array_equal(got, want):
        raise lb.LabelError(f"{d}: cal36.grid_ns(D, {h}) differs from 08:35 CT + i min, i = 0..{277 - h}")


def drop_report(d: str, cutoff: int, front: int, day: lb.DayInputs) -> dict[str, int]:
    """READING LabelCoder-1 count report (counts only): D's front records dropped by P1.2 rules 1-2 that carried
    F_LAST or F_MAYBE_BAD_BOOK, i.e. records whose drop changes how the kept records batch into book updates.
    Reads ts_event only through data36.drop_masks (P1.2 allows it for drop rules and count reports)."""
    raw = data36.load_zl_raw(d, cutoff_ns=cutoff)
    m = data36.drop_masks(raw, front)
    fl = raw["flags"].astype(np.int64)
    ts = raw["ts_recv"].astype(np.int64)
    front_drop = (m["rule1"] | m["rule2"]) & ~m["rule3"]
    day_win = (ts >= cal36.ct_ns(d, "08:30:00")) & (ts < day.session_end_ns)
    last = (fl & lb.mb.F_LAST) != 0
    bad = (fl & lb.mb.F_MAYBE_BAD_BOOK) != 0
    return {
        "front_records_dropped_rule1_or_2": int(np.count_nonzero(front_drop)),
        "of_which_f_last": int(np.count_nonzero(front_drop & last)),
        "of_which_maybe_bad_book": int(np.count_nonzero(front_drop & bad)),
        "of_which_in_0830_1320": int(np.count_nonzero(front_drop & day_win)),
        "of_which_f_last_in_0830_1320": int(np.count_nonzero(front_drop & last & day_win)),
        "of_which_maybe_bad_book_in_0830_1320": int(np.count_nonzero(front_drop & bad & day_win)),
    }


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def write_outputs(folder: Path, d: str, cols: dict[str, np.ndarray], excl: dict, marker: dict) -> None:
    import pandas as pd  # local: each worker imports it once

    (folder / "_excl").mkdir(parents=True, exist_ok=True)
    (folder / "_done").mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame({k: np.asarray(cols[k], dtype=lb.DTYPES[k]) for k in lb.COLUMNS})
    tmp = folder / f"{d}.parquet.tmp"
    frame.to_parquet(tmp, index=False, engine="pyarrow")
    os.replace(tmp, folder / f"{d}.parquet")
    _atomic_write_bytes(folder / "_excl" / f"{d}.json", json.dumps(excl, indent=1, sort_keys=True).encode())
    _atomic_write_bytes(folder / "_done" / f"{d}.DONE", json.dumps(marker, sort_keys=True).encode())


def is_done(folder: Path, d: str, expect: dict[str, Any]) -> bool:
    path = folder / "_done" / f"{d}.DONE"
    if not path.exists():
        return False
    got = json.loads(path.read_text(encoding="utf-8"))
    for k, v in expect.items():
        if got.get(k) != v:
            raise RuntimeError(f"{path}: DONE marker {k}={got.get(k)!r} differs from this run's {v!r}")
    return (folder / f"{d}.parquet").exists() and (folder / "_excl" / f"{d}.json").exists()


def build_date(task: dict[str, Any]) -> dict[str, Any]:
    """Worker: one trade date, every requested label not yet DONE. Returns counts and seconds only."""
    started = time.perf_counter()
    d: str = task["date"]
    out = Path(task["out"])
    day = day_inputs(d, task["sigma"])
    _, reasons = cal36.excluded(d)
    cutoff = day.session_end_ns - 1  # READING E33:L16 (REPLAY-END): records with ts_recv < 13:20:00 CT
    kept, load_counts = data36.load_zl(d, cutoff_ns=cutoff)
    front = int(cal36.zl_front(d))
    t0 = time.perf_counter()
    hist = lb.replay_mbp1(kept, front, day.tick, end_ns=cutoff)
    t_replay = time.perf_counter() - t0
    drops = drop_report(d, cutoff, front, day)
    del kept
    res: dict[str, Any] = {
        "date": d,
        "excluded": day.excluded,
        "labels": {},
        "replay_s": round(t_replay, 3),
        "updates": int(hist.n),
        "order_log": dict(data36.ORDER_LOG),
    }
    for label in task["labels"]:
        t1 = time.perf_counter()
        kind, h = lb.LABELS[label]
        check_grid(d, day, h)
        cols, excl = lb.compute_label(hist, day, label)
        excl.update(
            {
                "exclusion_reasons": list(reasons),
                "front_iid": front,
                "load_counts": dict(load_counts),
                "drop_report": drops,
                "order_log": dict(data36.ORDER_LOG),
            }
        )
        marker = {
            "code_sha12": task["code_sha12"],
            "label": label,
            "date": d,
            "sigma_source": task["sigma_source"] if kind == "TB" else None,
            "rows_kept": excl["rows_kept"],
            "seconds": round(time.perf_counter() - t1, 3),
        }
        write_outputs(out / label, d, cols, excl, marker)
        res["labels"][label] = {
            "grid": excl["grid_minutes"],
            "entry_ok": excl["entry_ok_minutes"],
            "rows": excl["rows_kept"],
            "removed_first": {k: v for k, v in excl["rows_removed_first_rule"].items() if v},
            "flags": {s: {k: v for k, v in excl["flag_counts"][s].items() if v} for s in ("long", "short")},
            "made": excl["made_counts"],
            "seconds": marker["seconds"],
        }
    res["drop_report"] = drops
    res["seconds"] = round(time.perf_counter() - started, 2)
    return res


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dates", default="all", help="'all' (the 796 OOF dates), 'b3' or a comma list of OOF dates")
    ap.add_argument("--labels", default=",".join(lb.LABELS))
    ap.add_argument("--features-sha", default=None, help="DERIVED/features/<sha> holding _day/<D>.json (TB)")
    ap.add_argument("--processes", type=int, default=DEFAULT_PROCESSES)
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--probe", action="store_true", help="write under DERIVED/probes/lab36_probe")
    ap.add_argument(
        "--sigma-override",
        type=float,
        default=None,
        help="[quote removed: 16 words]",
    )
    return ap.parse_args(argv)


def resolve_dates(spec: str) -> list[str]:
    oof = [x.isoformat() for x in cal36.oof_dates()]
    if spec == "all":
        return oof
    if spec == "b3":
        wanted = list(json.loads(B3_DATES.read_text(encoding="utf-8"))["dates"])
    else:
        wanted = [x.strip() for x in spec.split(",") if x.strip()]
    bad = [x for x in wanted if x not in set(oof)]
    if bad:
        raise SystemExit(f"not OOF dates (P1.4): {bad}")
    return wanted


def _sigma_source(args: argparse.Namespace, need_tb: bool) -> tuple[str | None, Path | None]:
    if args.sigma_override is not None:
        if not args.probe:
            raise SystemExit("--sigma-override is for probes only")
        return f"override:{args.sigma_override!r}", None
    if not need_tb:
        return None, None
    if not args.features_sha:
        raise SystemExit("TB labels need --features-sha (sigma_ZL from DERIVED/features/<sha>/_day)")
    day_dir = g.check_path(FEATURE_ROOT / args.features_sha / "_day")
    return f"features/{args.features_sha}/_day", day_dir


def _manifest(out: Path, sha12: str, shas: dict[str, str], sigma_source: str | None, need_tb: bool) -> None:
    if file_sha256(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{PROTOCOL}: sha256 differs from the frozen protocol v1.1")
    manifest = {
        "code_sha12": sha12,
        "code_files": shas,
        "protocol_v1_1_sha256": PROTOCOL_SHA256,
        "e32_protocol_sha256": E32_PROTOCOL_SHA256,
        "e33_readings_sha256": E33_READINGS_SHA256,
        "L_ns": lb.L_NS,
        "fee_ticks": lb.FEE_TICKS,
        "kappa": lb.KAPPA,
        "sigma_source": sigma_source,
        "columns": list(lb.COLUMNS),
        "dtypes": {k: np.dtype(v).name for k, v in lb.DTYPES.items()},
        "labels": {k: list(v) for k, v in lb.LABELS.items()},
        "note": "data/ harness modules imported by cal36 (data.session, data.group_session, data.holdout) are "
        "pinned by harness v14 and not hashed here",
    }
    mpath = out / "manifest.json"
    if mpath.exists():
        old = json.loads(mpath.read_text(encoding="utf-8"))
        if old.get("code_files") != shas:
            raise SystemExit(f"{mpath}: code files differ from this run")
        if need_tb and old.get("sigma_source") not in (None, sigma_source):
            raise SystemExit(f"{mpath}: sigma source {old.get('sigma_source')} differs from {sigma_source}")
        if old.get("sigma_source") is not None and (sigma_source is None or not need_tb):
            manifest["sigma_source"] = old["sigma_source"]
    _atomic_write_bytes(mpath, json.dumps(manifest, indent=1, sort_keys=True).encode())


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    nice_now = lower_priority()
    free = available_mb()
    if free < MIN_FREE_MB:
        raise SystemExit(f"available memory {free} MB < {MIN_FREE_MB} MB: not started")
    labels = [x.strip() for x in args.labels.split(",") if x.strip()]
    unknown = [x for x in labels if x not in lb.LABELS]
    if unknown or not labels:
        raise SystemExit(f"unknown or no labels {unknown}")
    if not 1 <= args.processes <= MAX_PROCESSES:
        raise SystemExit(f"--processes must be in 1..{MAX_PROCESSES}")
    dates = resolve_dates(args.dates)
    need_tb = any(lb.LABELS[x][0] == "TB" for x in labels)
    sigma_source, day_dir = _sigma_source(args, need_tb)
    sha12, shas = code_identity()
    root = Path(args.out_root) if args.out_root else (PROBE_ROOT if args.probe else LABEL_ROOT)
    out = root / sha12
    out.mkdir(parents=True, exist_ok=True)
    _manifest(out, sha12, shas, sigma_source, need_tb)
    tasks = []
    for d in dates:
        todo = []
        for label in labels:
            src = sigma_source if lb.LABELS[label][0] == "TB" else None
            if not is_done(out / label, d, {"code_sha12": sha12, "sigma_source": src}):
                todo.append(label)
        if not todo:
            continue
        sigma = None
        if any(lb.LABELS[x][0] == "TB" for x in todo):
            sigma = args.sigma_override if args.sigma_override is not None else sigma_from_features(day_dir, d)
        tasks.append(
            {
                "date": d,
                "labels": todo,
                "out": str(out),
                "sigma": sigma,
                "code_sha12": sha12,
                "sigma_source": sigma_source,
            }
        )
    print(
        f"labels {labels} code_sha12 {sha12} out {out} dates {len(dates)} to_do {len(tasks)} "
        f"processes {args.processes} nice {nice_now} free_mb {free} sigma_source {sigma_source}",
        flush=True,
    )
    results = []
    if args.processes == 1 or len(tasks) <= 1:
        for task in tasks:
            results.append(_report(build_date(task)))
    else:
        with ProcessPoolExecutor(max_workers=args.processes) as pool:
            for res in pool.map(build_date, tasks):
                results.append(_report(res))
    stamp = datetime.now(VANCOUVER).strftime("%Y%m%dT%H%M%S_%f")
    (out / "_runs").mkdir(exist_ok=True)
    _atomic_write_bytes(
        out / "_runs" / f"run_{stamp}.json",
        json.dumps({"labels": labels, "sigma_source": sigma_source, "results": results}, indent=1).encode(),
    )
    print(f"done {len(results)} dates; run file {out / '_runs' / f'run_{stamp}.json'}", flush=True)
    return 0


def _report(res: dict[str, Any]) -> dict[str, Any]:
    """Counts only (rows, entry minutes, exclusions, flags, timings)."""
    per = " ".join(
        f"{k}:grid={v['grid']},entry_ok={v['entry_ok']},rows={v['rows']}" for k, v in res["labels"].items()
    )
    print(
        f"{res['date']} excluded={res['excluded']} seconds={res['seconds']} replay_s={res['replay_s']} "
        f"updates={res['updates']} {per}",
        flush=True,
    )
    return res


if __name__ == "__main__":
    raise SystemExit(main())
