"""E.36 feature builder, Coder-A (brief_FeatureCoder deliverable 1; INTERFACE36 3.1).

Resumable per-date builder of the P4 features (feat36). Pass 1 per trade date streams D's records
(data36, through guard36) and writes DERIVED/features/<code_sha12>/_p1/<D>.npz; pass 2 per date
reads the pass-1 tables of D and of the 20 trade dates before it and writes _day/<D>.json
(sigma_zl, sigma_zs, sigma_zm in ticks or null; fronts; segment; l13) for every date it covers and
<D>.parquet (date, i, t_ns, the 43 features) for OOF dates. A DONE marker per date and pass;
nice 10; at most --processes processes (default 2).

Usage (repo root):
  uv run python reports/stage_e36_briefs/work/pipeline/build_features36.py --dates b3
  ... --dates 2022-02-15,2022-07-27      ... --dates all       ... --dates oof
  ... --cutoff-ns <ns> [--prior production|recompute]   (P4.1 LT1: every input stream truncated
      at the cutoff; output under _lt1/<cutoff>/, rows with t_ns <= cutoff only)

RULES36 rule 4: this builder computes features only; it prints counts and timings, never a
statistic of labels or returns.
"""

# ruff: noqa: I001 - guard36 blocks databento and sets sys.path before the repo imports
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"  # RULES36 rule 6: one BLAS thread for every fit (lam60, L1.3)

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import guard36 as g  # noqa: E402  (first: blocks `import databento`, sets sys.path)
import cal36  # noqa: E402
import data36  # noqa: E402
import feat36 as F  # noqa: E402
from data.group_session import session_intervals  # noqa: E402

# READING E33:FA-28: the code_sha12 files are the feature code; the data layer is listed with its
# sha256 in manifest.json
FEATURE_CODE = (HERE / "feat36.py", HERE / "build_features36.py")
DEPENDENCIES = (HERE / "data36.py", HERE / "cal36.py", HERE / "guard36.py")
PROTOCOL = g.REPO / "reports" / "stage_e34_zl_protocol_v1.1.md"
B3_FILE = g.REPO / "reports" / "stage_e36_briefs" / "b3_dates.json"
OUT_ROOT = g.DERIVED / "features"
MAX_PROCS = 2  # RULES36 rule 6: at most 2 processes per worker
ROOTS = ("ZL", "ZS", "ZM")


# ------------------------------------------------------------------ identity ----
def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def code_sha12() -> str:
    """First 12 hex of the sha256 of the concatenated feature code files (INTERFACE36 3.1)."""
    h = hashlib.sha256()
    for p in FEATURE_CODE:
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def out_dir(root: Path = OUT_ROOT) -> Path:
    return root / code_sha12()


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def write_manifest(folder: Path) -> None:
    man = {"code_sha12": code_sha12(),
           "feature_code": {str(p.relative_to(g.REPO)): file_sha(p) for p in FEATURE_CODE},
           "dependencies": {str(p.relative_to(g.REPO)): file_sha(p) for p in DEPENDENCIES},
           "protocol_sha256": file_sha(PROTOCOL),
           "columns": ["date", "i", "t_ns", *F.FEATURES]}
    _atomic_text(folder / "manifest.json", json.dumps(man, indent=1))


# ------------------------------------------------------------------ dates ----
def b3_dates() -> list[date]:
    """The 20 B3 dates fixed by rule before any computation (INTERFACE36 1)."""
    d = json.loads(B3_FILE.read_text(encoding="utf-8"))
    return [data36.as_date(x) for x in d["dates"]]


def parse_dates(spec: str) -> list[date]:
    if spec == "b3":
        return b3_dates()
    if spec == "all":
        return list(cal36.trade_dates())
    if spec == "oof":
        return list(cal36.oof_dates())
    return sorted(data36.as_date(x.strip()) for x in spec.split(",") if x.strip())


def history(day: date) -> list[date | None]:
    """The N_HIST = 20 trade dates before D from the 816-date list (P1.5 rule 9), oldest first,
    None-padded at the start of the data."""
    prev = cal36.previous_trade_dates(day, F.N_HIST)
    return [None] * (F.N_HIST - len(prev)) + list(prev)


def day_info(day: date) -> F.DayInfo:
    """D's calendar facts. D's zs_ids, zm_ids and seg (whole-day) are reports; the features read
    only the previous trade date's complete facts (READING R-B3-F5)."""
    prev = cal36.previous_trade_dates(day, 1)
    p = prev[0] if prev else None
    return F.DayInfo(day=day, zl_front=int(cal36.zl_front(day)),
                     zs_ids=tuple(int(x) for x in cal36.bar_ids("ZS", day)),
                     zm_ids=tuple(int(x) for x in cal36.bar_ids("ZM", day)),
                     seg=int(cal36.segment_id(day)),
                     releases=tuple(int(r) for r in cal36.releases(day)),
                     expiry_dates=cal36.expiry_trade_dates(day),
                     monday_or_after_closure=bool(cal36.monday_or_after_closure(day)),
                     jja=bool(cal36.jja(day)),
                     prev_zl_front=None if p is None else int(cal36.zl_front(p)),
                     prev_bar_ids=None if p is None else tuple(
                         tuple(int(x) for x in cal36.bar_ids(r, p)) for r in ("ZS", "ZM", "ZL")),
                     prev_seg=None if p is None else int(cal36.segment_id(p)))


def day_axis(day: date) -> tuple[F.Axis, date | None]:
    """Rulings R-B3-FD1/FD2 (READING E33:FA-30): D's actual open intervals from the grains calendar
    (data.group_session.session_intervals: early halts, scheduled late opens); when D has no
    overnight session, the previous trade date's day session (its last open interval) comes first.
    Returns the axis and the previous date whose records it needs (or None)."""
    cal = cal36._calendar()
    ivs = session_intervals(cal, day)
    if not ivs:
        raise RuntimeError(f"{day}: no open interval")
    if len(ivs) >= 2:
        return F.build_axis(day, ivs), None
    prev = cal36.previous_trade_dates(day, 1)
    if not prev:
        raise RuntimeError(f"{day}: no overnight session and no previous trade date")
    return F.build_axis(day, ivs, session_intervals(cal, prev[0])[-1]), prev[0]


# ------------------------------------------------------------------ pass 1 ----
def p1_path(folder: Path, day: date) -> Path:
    return folder / "_p1" / f"{day.isoformat()}.npz"


def _stats_json(stats: dict) -> dict:
    return {k: int(v) for k, v in stats.items()}


def pass1(day: date, folder: Path, cutoff_ns: int | None = None) -> dict:
    """Stream D once and store its pass-1 tables (resumable: skipped when DONE)."""
    path = p1_path(folder, day)
    done = path.with_suffix(".DONE")
    if done.is_file():
        return json.loads(done.read_text(encoding="utf-8"))
    t0 = time.time()
    ax, prev = day_axis(day)
    days = [day] if prev is None else [prev, day]  # the previous day's records first (FD2)
    zl_parts, drops = [], {}
    for d in days:
        kept, counts = data36.load_zl(d, cutoff_ns)
        zl_parts.append(kept)
        drops[d.isoformat()] = {k: int(v) for k, v in counts.items()}
    zl = np.concatenate(zl_parts)
    bars = {r: np.concatenate([data36.load_bars_raw(r, d, cutoff_ns) for d in days])
            for r in ROOTS}
    t_load = time.time() - t0
    p1, stats = F.stream_day(zl, bars, ax)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.npz")
    np.savez(tmp, **p1)
    tmp.replace(path)
    info = {"date": day.isoformat(), "axis_marks": int(len(ax.marks)),
            "prev_date": None if prev is None else prev.isoformat(),
            "records_zl": int(len(zl)), "bars": {r: int(len(b)) for r, b in bars.items()},
            "drops": drops, "stream": _stats_json(stats),
            "load_s": round(t_load, 3), "stream_s": round(time.time() - t0 - t_load, 3),
            "maxrss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            "cutoff_ns": cutoff_ns, "order_log": {str(k): v for k, v in data36.ORDER_LOG.items()}}
    _atomic_text(done, json.dumps(info))
    return info


def load_p1(folder: Path, day: date) -> dict:
    path = p1_path(folder, day)
    if not path.with_suffix(".DONE").is_file():
        raise FileNotFoundError(f"pass 1 of {day} not done: {path}")
    with np.load(g.check_path(path)) as z:
        return {k: z[k] for k in z.files}


# ------------------------------------------------------------------ pass 2 ----
def day_json(day: date, info: F.DayInfo, ref: F.Refs, n_hist: int,
             cutoff_ns: int | None, l13_at_0835: bool = True) -> dict:
    """INTERFACE36 3.1 _day/<D>.json. l13 is null unless the fit exists and applies at 08:35 (D
    continues the previous date's segment then; READING R-B3-F5)."""
    return {"date": day.isoformat(),
            "sigma_zl": ref.sigma["zl"], "sigma_zs": ref.sigma["zs"], "sigma_zm": ref.sigma["zm"],
            "fronts": {"ZL": info.zl_front, "ZS": list(info.zs_ids), "ZM": list(info.zm_ids)},
            "segment": info.seg, "l13": ref.l13 if l13_at_0835 else None, "n_history": n_hist,
            "refs": {"obar": {str(k): v for k, v in ref.obar.items()}, "sbar15": ref.sbar15,
                     "rbar15": ref.rbar15, "lam_med": ref.lam_med},
            "cutoff_ns": cutoff_ns}


def pass2(day: date, folder: Path, p1_folders: dict[date, Path] | None = None,
          cutoff_ns: int | None = None) -> dict:
    """[quote removed: 17 words]"""
    done = folder / f"{day.isoformat()}.DONE"
    if done.is_file():
        return json.loads(done.read_text(encoding="utf-8"))
    t0 = time.time()
    src = p1_folders or {}
    info_d = day_info(day)
    cur = load_p1(src.get(day, folder), day)
    hist = [None if h is None else (load_p1(src.get(h, folder), h), day_info(h))
            for h in history(day)]
    ref = F.build_refs(info_d, hist)
    n_hist = sum(h is not None for h in hist)
    at_0835 = bool(F.seg_cont(cur, info_d)[int(cur["map_pos"][0])])
    _atomic_text(folder / "_day" / f"{day.isoformat()}.json",
                 json.dumps(day_json(day, info_d, ref, n_hist, cutoff_ns, at_0835), indent=1))
    out = {"date": day.isoformat(), "rows": 0, "invalid": {}, "flag0": {}}
    if day in set(cal36.oof_dates()):
        vals, oks = F.features_day(cur, info_d, ref)
        t_ns = cur["wall_ns"][:F.N_GRID].astype(np.int64)  # t = 08:35 + i min on D (wall)
        keep = np.ones(F.N_GRID, bool) if cutoff_ns is None else t_ns <= cutoff_ns
        _write_parquet(folder / f"{day.isoformat()}.parquet", day, vals[keep], t_ns[keep],
                       np.arange(F.N_GRID)[keep])
        out["rows"] = int(keep.sum())
        out["invalid"] = {f: int((~oks[keep, k]).sum()) for k, f in enumerate(F.FEATURES)
                          if (~oks[keep, k]).any()}
        out["flag0"] = {fl: int((vals[keep, F.FI[fl]] == 0).sum()) for fl in F.FLAG_OF.values()}
    out["pass2_s"] = round(time.time() - t0, 3)
    _atomic_text(done, json.dumps(out))
    return out


def _write_parquet(path: Path, day: date, vals: np.ndarray, t_ns: np.ndarray,
                   ii: np.ndarray) -> None:
    import pandas as pd

    df = pd.DataFrame(vals.astype(np.float64), columns=list(F.FEATURES))
    df.insert(0, "t_ns", t_ns.astype(np.int64))
    df.insert(0, "i", ii.astype(np.int16))
    df.insert(0, "date", day.isoformat())
    tmp = path.with_name(f".{path.name}.tmp")
    df.to_parquet(tmp, index=False)
    tmp.replace(path)


# ------------------------------------------------------------------ orchestration ----
def set_nice(target: int = 10) -> None:
    """RULES36 rule 6: real-data runs at niceness 10 (os.nice adds; pool workers inherit it)."""
    cur = os.nice(0)
    if cur < target:
        os.nice(target - cur)


def _run_pool(fn, items: list, procs: int) -> list:  # noqa: ANN001
    if procs <= 1 or len(items) <= 1:
        return [fn(*it) for it in items]
    with ProcessPoolExecutor(max_workers=procs) as ex:
        return list(ex.map(fn, *zip(*items, strict=True)))


def needed_pass1(targets: list[date]) -> list[date]:
    need = set(targets)
    for d in targets:
        need.update(h for h in history(d) if h is not None)
    return sorted(need)


def build(targets: list[date], procs: int, root: Path = OUT_ROOT) -> dict:
    folder = out_dir(root)
    folder.mkdir(parents=True, exist_ok=True)
    write_manifest(folder)
    t0 = time.time()
    p1_dates = needed_pass1(targets)
    p1_info = _run_pool(pass1, [(d, folder) for d in p1_dates], procs)
    t1 = time.time()
    p2_info = _run_pool(pass2, [(d, folder) for d in targets], procs)
    return {"folder": str(folder), "pass1_dates": len(p1_dates), "pass2_dates": len(targets),
            "pass1_wall_s": round(t1 - t0, 1), "pass2_wall_s": round(time.time() - t1, 1),
            "pass1": p1_info, "pass2": p2_info}


def build_cutoff(cutoff_ns: int, prior: str, root: Path = OUT_ROOT) -> dict:
    """P4.1 LT1: every input stream truncated at the cutoff (ZL MBP-1 at ts_recv <= cutoff, bars to
    those usable at the cutoff under rule B). The trade date D holding the cutoff is re-streamed
    from truncated records; the 20 dates before D are re-streamed too (prior="recompute"; their
    records all precede D's window, so the truncation leaves them whole) or read from the
    production pass 1 (prior="production"; READING E33:FA-26, ruling R-L9). cal36's C.7 and limit
    reads take the definitions with ts_recv <= 08:30:00 CT on D and the fronts come from the
    symbology, so a cutoff before 08:30:00 on D is refused (definitions read would exceed it).
    No feature reads D's whole-day bar ids or segment (READING R-B3-F5: G2 per window, with the
    previous date's complete facts); they enter the _day report fields only."""
    day = next((d for d in cal36.trade_dates()
                if cal36.day_bounds(d)[0] <= cutoff_ns < cal36.day_bounds(d)[1]), None)
    if day is None:
        raise ValueError(f"cutoff {cutoff_ns} is not inside a trade date")
    if cutoff_ns < cal36.ct_ns(day, "08:30:00"):
        raise ValueError("cutoff before 08:30:00 CT: C.7's definitions would exceed it")
    prod = out_dir(root)
    folder = prod / "_lt1" / str(cutoff_ns)
    folder.mkdir(parents=True, exist_ok=True)
    pass1(day, folder, cutoff_ns)
    src = {day: folder}
    for h in history(day):
        if h is None:
            continue
        if prior == "recompute":
            pass1(h, folder, cutoff_ns)
            src[h] = folder
        else:
            src[h] = prod
    return pass2(day, folder, src, cutoff_ns)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dates", default="b3", help="b3 | all | oof | comma list of YYYY-MM-DD")
    ap.add_argument("--processes", type=int, default=2)
    ap.add_argument("--cutoff-ns", type=int, default=None)
    ap.add_argument("--prior", choices=("production", "recompute"), default="recompute")
    ap.add_argument("--root", default=str(OUT_ROOT))
    ap.add_argument("--summary", default=None, help="write the run summary JSON here")
    args = ap.parse_args(argv)
    set_nice(10)
    if not 1 <= args.processes <= MAX_PROCS:
        raise SystemExit(f"--processes must be 1..{MAX_PROCS}")
    root = Path(args.root)
    g.check_path(root)
    if args.cutoff_ns is not None:
        res = build_cutoff(args.cutoff_ns, args.prior, root)
        print(json.dumps({"cutoff_ns": args.cutoff_ns, "rows": res.get("rows")}))
        return 0
    targets = parse_dates(args.dates)
    res = build(targets, args.processes, root)
    if args.summary:
        _atomic_text(Path(args.summary), json.dumps(res, indent=1))
    inv_tot: dict[str, int] = {}
    flag0: dict[str, int] = {}
    for it in res["pass2"]:
        for k, v in it.get("invalid", {}).items():
            inv_tot[k] = inv_tot.get(k, 0) + v
        for k, v in it.get("flag0", {}).items():
            flag0[k] = flag0.get(k, 0) + v
    print(json.dumps({"folder": res["folder"], "pass1_dates": res["pass1_dates"],
                      "pass2_dates": res["pass2_dates"], "pass1_wall_s": res["pass1_wall_s"],
                      "pass2_wall_s": res["pass2_wall_s"],
                      "rows": sum(it["rows"] for it in res["pass2"]), "invalid": inv_tot,
                      "flag0_rows": flag0}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
