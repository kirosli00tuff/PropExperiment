"""run_vecm36: the real-data run of the P6.5 VECM report (Stage E.36, branch N). It selects nothing.

Steps, each restartable (finished pieces carrying this code's sha256 are skipped):
  counts    the unit checks, rows and drops of all 816 dates -> D/vecm/drops.parquet
  fits      the 796 fits and four sensitivities               -> D/vecm/parts/<date>.json
  boot      the session-block bootstrap on the 40 windows     -> D/vecm/boot/w<idx>.json
  assemble  per_date.parquet, boot_windows.parquet, manifest.json, DONE
  one DATE  print one date's fit as JSON (for tracing; writes nothing)

Run from the repo root under nice, with PYTHONPYCACHEPREFIX set; at most 2 worker processes.
"""
from __future__ import annotations

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"

import hashlib
import json
import math
import multiprocessing as mp
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "reports/stage_e36_briefs/work/pipeline"))

import vecm36 as v  # noqa: E402

D_ROOT = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
OUT = D_ROOT / "vecm"
PARTS = OUT / "parts"
BOOT = OUT / "boot"
N_WORKERS = 2  # brief_D_common: VECM worker 2
N_BOOT = 499
SEED0 = 20261105
SESSION_OPEN = "08:30:00"
SESSION_LAST_STAMP = "13:19:00"
SENS = {
    "a": {"beta_fixed": v.BETA_PHYS},  # beta at beta_phys, alpha and Gamma by OLS on the same rows
    "b": {"lag": 4},  # the VAR(5) reading of "lag order 5"
    "c": {"last_segment_only": True},  # only the dates of W(D) in the segment of W(D)'s last date
    "d": {"mode": "session"},  # one constant per session
}
FIT_FIELDS = (
    "T", "n_dates", "n_segments", "lam1", "lam_star", "beta_S", "beta_L", "beta_M",
    "alpha_S", "alpha_L", "alpha_M", "beta_alpha", "s_S", "s_L", "s_M",
    "at_S", "at_L", "at_M", "beta_alphat", "st_S", "st_L", "st_M",
    "phi", "hl", "phi_c", "hl_c", "lr", "lr_p", "t_alpha_L", "se_alpha_L",
    "first_row_ns", "last_row_ns",
)  # fmt: skip

_GRIDS: dict[str, v.SessionGrid] = {}
_DATES: list[str] = []


def code_sha() -> str:
    h = hashlib.sha256()
    for name in ("vecm36.py", "run_vecm36.py"):
        h.update((HERE / name).read_bytes())
    return h.hexdigest()


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json_atomic(path: Path, obj: object) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=0, sort_keys=True), encoding="utf-8")
    tmp.replace(path)


def stamp() -> str:
    return time.strftime("%H:%M:%S")


def calendar():  # noqa: ANN201 - the frozen pipeline's module
    import cal36

    return cal36


def bar_loader():  # noqa: ANN201
    import data36

    return data36


def load_grids() -> tuple[dict[str, v.SessionGrid], list[dict]]:
    """Every date's day-session grid, and one record of its counts and id checks."""
    cal, d36 = calendar(), bar_loader()
    grids, records = {}, []
    for d in cal.trade_dates():
        day = d.isoformat()
        open_ns = cal.ct_ns(d, SESSION_OPEN)
        if cal.ct_ns(d, SESSION_LAST_STAMP) != open_ns + (v.N_STAMPS - 1) * v.MIN_NS:
            raise RuntimeError(f"{day}: the day session is not {v.N_STAMPS} minutes")
        bars = {r: d36.load_bars_raw(r, d) for r in v.ROOTS}
        grid = v.make_grid(day, bars, open_ns, cal.releases(d))
        grids[day] = grid
        records.append(date_record(cal, d, grid))
    return grids, records


def date_record(cal, d: date, grid: v.SessionGrid) -> dict:  # noqa: ANN001
    """One date's counts: R-V2's reasons, the unit checks and the id checks (R-V4)."""
    block = v.rows_from_grid(grid)
    front = int(cal.zl_front(d))
    rec: dict = {"date": d.isoformat(), "segment": int(cal.segment_id(d)), "zl_front": front}
    rec.update({f"rows_{k}": n for k, n in block.counts.items()})
    rec.update(dict(grid.counts))
    rec["n_releases"] = len(cal.releases(d))
    rec["n_marked_stamps"] = int(grid.marked.sum())
    zl_ids = grid.ids[:, v.ZL]
    rec["zl_bars_not_front"] = int(np.count_nonzero((zl_ids >= 0) & (zl_ids != front)))
    for j, root in enumerate(v.ROOTS):
        present = grid.ids[:, j][grid.ids[:, j] >= 0]
        rec[f"n_ids_session_{root}"] = int(len(np.unique(present)))
        rec[f"n_ids_date_{root}"] = int(len(cal.bar_ids(root, d)))
    return rec


def step_counts() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _, records = load_grids()
    df = pd.DataFrame(records)
    path = OUT / "drops.parquet"
    df.to_parquet(path, index=False)
    write_json_atomic(OUT / "drops.json", {"sha256": sha256_of(path), "rows": len(df), "code_sha256": code_sha()})
    print(f"{stamp()} counts: {len(df)} dates, rows kept {int(df.rows_kept.sum())}")


def flat(f: v.VecmFit | None, prefix: str = "", reason: str = "") -> dict:
    """[quote removed: 18 words]"""
    if f is None:
        return {**{prefix + k: float("nan") for k in FIT_FIELDS}, prefix + "undefined": reason}
    a = f.adj
    return {
        prefix + "T": f.T, prefix + "n_dates": f.n_dates, prefix + "n_segments": f.n_groups,
        prefix + "lam1": f.lam1, prefix + "lam_star": f.lam_star,
        prefix + "beta_S": f.beta[0], prefix + "beta_L": f.beta[1], prefix + "beta_M": f.beta[2],
        prefix + "alpha_S": f.alpha[0], prefix + "alpha_L": f.alpha[1], prefix + "alpha_M": f.alpha[2],
        prefix + "beta_alpha": a["beta_alpha"],
        prefix + "s_S": a["s"][0], prefix + "s_L": a["s"][1], prefix + "s_M": a["s"][2],
        prefix + "at_S": a["alpha_t"][0], prefix + "at_L": a["alpha_t"][1], prefix + "at_M": a["alpha_t"][2],
        prefix + "beta_alphat": a["beta_alpha_t"],
        prefix + "st_S": a["st"][0], prefix + "st_L": a["st"][1], prefix + "st_M": a["st"][2],
        prefix + "phi": a["phi"], prefix + "hl": a["hl"], prefix + "phi_c": a["phi_c"], prefix + "hl_c": a["hl_c"],
        prefix + "lr": f.lr, prefix + "lr_p": f.lr_p,
        prefix + "t_alpha_L": f.t_alpha_l, prefix + "se_alpha_L": f.se_alpha_l,
        prefix + "first_row_ns": f.first_row_ns, prefix + "last_row_ns": f.last_row_ns,
        prefix + "undefined": "",
    }  # fmt: skip


def _safe_fit(day: str, prefix: str, **kw: object) -> dict:
    cal = calendar()
    try:
        f = v.fit_for_date(day, _DATES, _GRIDS.__getitem__, cal.segment_id, **kw)
    except v.UndefinedFit as exc:
        return flat(None, prefix, str(exc))
    return flat(f, prefix)


def fit_row(day: str) -> dict:
    row = {"date": day, "year": int(day[:4])}
    row.update(_safe_fit(day, ""))
    for name, kw in SENS.items():
        row.update(_safe_fit(day, f"{name}_", **kw))
    return row


def _init_worker() -> None:
    os.nice(10)


def _fit_task(args: tuple[str, str]) -> str:
    day, sha = args
    row = {**fit_row(day), "code_sha256": sha}
    write_json_atomic(PARTS / f"{day}.json", row)
    return day


def _finished(path: Path, sha: str) -> bool:
    if not path.is_file():
        return False
    return json.loads(path.read_text(encoding="utf-8")).get("code_sha256") == sha


def _ready() -> list[str]:
    """Load the grids once in the parent, so that forked workers share them read-only."""
    global _DATES
    cal = calendar()
    grids, _ = load_grids()
    _GRIDS.update(grids)
    _DATES = [d.isoformat() for d in cal.trade_dates()]
    cal.segment_count()
    return [d.isoformat() for d in cal.oof_dates()]


def step_fits() -> None:
    PARTS.mkdir(parents=True, exist_ok=True)
    sha = code_sha()
    oof = _ready()
    todo = [d for d in oof if not _finished(PARTS / f"{d}.json", sha)]
    print(f"{stamp()} fits: {len(oof) - len(todo)} done, {len(todo)} to do", flush=True)
    with mp.get_context("fork").Pool(N_WORKERS, initializer=_init_worker) as pool:
        for k, _ in enumerate(pool.imap_unordered(_fit_task, [(d, sha) for d in todo], chunksize=4)):
            if (k + 1) % 100 == 0:
                print(f"{stamp()} fits: {k + 1}/{len(todo)}", flush=True)
    print(f"{stamp()} fits: finished", flush=True)


def _boot_task(args: tuple[int, str, str]) -> int:
    w, day, sha = args
    cal = calendar()
    window = cal.previous_trade_dates(day, v.WINDOW_DATES)
    names = [d.isoformat() for d in window]
    blocks = [v.rows_from_grid(_GRIDS[d]) for d in names]
    segs = [cal.segment_id(d) for d in names]
    res = v.bootstrap_st_l(blocks, segs, seed=SEED0 + w, n_boot=N_BOOT)
    point = v.fit_vecm(v.design_from_blocks(blocks, segs)).adj["st"][1]
    write_json_atomic(BOOT / f"w{w:02d}.json", {**res, "window": w, "date": day, "st_L": float(point), "code_sha256": sha})
    return w


def step_boot() -> None:
    BOOT.mkdir(parents=True, exist_ok=True)
    sha = code_sha()
    oof = _ready()
    tasks = [(w, oof[i], sha) for w, i in enumerate(v.non_overlap_indices(len(oof)))]
    todo = [t for t in tasks if not _finished(BOOT / f"w{t[0]:02d}.json", sha)]
    print(f"{stamp()} boot: {len(tasks) - len(todo)} done, {len(todo)} to do", flush=True)
    with mp.get_context("fork").Pool(N_WORKERS, initializer=_init_worker) as pool:
        for k, _ in enumerate(pool.imap_unordered(_boot_task, todo)):
            print(f"{stamp()} boot: {k + 1}/{len(todo)}", flush=True)


def step_assemble() -> None:
    cal = calendar()
    sha = code_sha()
    oof = [d.isoformat() for d in cal.oof_dates()]
    rows = [json.loads((PARTS / f"{d}.json").read_text(encoding="utf-8")) for d in oof]
    bad = [r["date"] for r in rows if r["code_sha256"] != sha]
    if bad:
        raise RuntimeError(f"{len(bad)} parts come from another code version, first {bad[0]}")
    df = pd.DataFrame(rows).drop(columns="code_sha256")
    df.insert(1, "oof_index", np.arange(len(df)))
    check_causal(cal, df)
    path = OUT / "per_date.parquet"
    df.to_parquet(path, index=False)
    boot_rows = []
    for w in range(len(v.non_overlap_indices(len(oof)))):
        rec = json.loads((BOOT / f"w{w:02d}.json").read_text(encoding="utf-8"))
        if rec["code_sha256"] != sha:
            raise RuntimeError(f"bootstrap window {w} comes from another code version")
        boot_rows.append(rec)
    boot_path = OUT / "boot_windows.parquet"
    pd.DataFrame(boot_rows).drop(columns="code_sha256").to_parquet(boot_path, index=False)
    drops = OUT / "drops.parquet"
    manifest = {
        "code_sha256": sha,
        "code_files": {n: sha256_of(HERE / n) for n in ("vecm36.py", "run_vecm36.py", "test_vecm36.py")},
        "per_date": {"path": str(path), "sha256": sha256_of(path), "rows": len(df), "columns": len(df.columns)},
        "boot_windows": {"path": str(boot_path), "sha256": sha256_of(boot_path), "rows": len(boot_rows), "n_boot": N_BOOT, "seed0": SEED0},
        "drops": {"path": str(drops), "sha256": sha256_of(drops), "rows": len(pd.read_parquet(drops, columns=["date"]))},
        "undefined_primary": int((df["undefined"] != "").sum()),
        "undefined_sensitivity": {k: int((df[f"{k}_undefined"] != "").sum()) for k in SENS},
        "finished_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "DONE": True,
    }
    write_json_atomic(OUT / "manifest.json", manifest)
    (OUT / "DONE").write_text(manifest["per_date"]["sha256"] + "\n", encoding="utf-8")
    print(f"{stamp()} assemble: {len(df)} dates, {len(boot_rows)} windows, undefined {manifest['undefined_primary']}")


def check_causal(cal, df: pd.DataFrame) -> None:  # noqa: ANN001
    """[quote removed: 16 words]"""
    for prefix in ("", "a_", "b_", "c_", "d_"):
        col = df[f"{prefix}last_row_ns"]
        for day, last in zip(df["date"], col):
            if isinstance(last, float) and math.isnan(last):
                continue
            if int(last) >= cal.day_bounds(day)[0]:
                raise RuntimeError(f"{day}: a row of {prefix or 'primary'} at or after D's window")


def step_one(day: str) -> None:
    _ready()
    row = fit_row(day)
    print(json.dumps(row, indent=0, sort_keys=True, default=float))


def main(argv: list[str]) -> int:
    os.nice(10)
    if not argv:
        print(__doc__)
        return 2
    step = argv[0]
    if step == "one":
        step_one(argv[1])
    else:
        {"counts": step_counts, "fits": step_fits, "boot": step_boot, "assemble": step_assemble}[step]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
