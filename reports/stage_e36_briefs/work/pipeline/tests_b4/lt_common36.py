"""Shared helpers of the E.36 B4 cross-run drivers (LT1, LT8): running a builder from a command template, finding its
output table, and comparing one feature row with production within G7 (compare_b3's rule)."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
REPO = PIPE.parents[3]
for _p in (str(PIPE), str(PIPE / "tests_b3")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import compare_b3 as cb  # noqa: E402

FEATURE_COLS = cb.FEATURE_COLS
BAR_COLS = tuple(c for c in FEATURE_COLS if c.startswith(("L1_", "L2_"))) + ("C_11", "C_12")
NON_BAR_COLS = tuple(c for c in FEATURE_COLS if c not in BAR_COLS)
READ_GUARD: Callable[[Path], Path] = cb.READ_GUARD


def thread_env() -> dict[str, str]:
    env = dict(os.environ)
    env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    return env


def run_cmd(argv: list[str], log_path: Path, timeout_s: int = 600) -> tuple[int, float]:
    """[quote removed: 17 words]"""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(log_path, "w", encoding="utf-8") as fh:
        try:
            rc = subprocess.run(["nice", "-n", "10", *argv], cwd=REPO, env=thread_env(), stdout=fh,
                                stderr=subprocess.STDOUT, timeout=timeout_s, check=False).returncode
        except subprocess.TimeoutExpired:
            rc = -9
    return rc, time.time() - t0


def fill(template: str, **kw: Any) -> list[str]:
    """shlex-split a command template after str.format with the given placeholders ({date}, {cutoff_ns}, {out})."""
    return shlex.split(template.format(**kw))


def find_table(out: Path, d: str) -> Path | None:
    """out/<D>.parquet, or the single <D>.parquet anywhere under out (A writes <root>/<sha>/_lt1/<cutoff>/,
    B writes <out>/lt1/<cutoff>/features/<sha>/ or <out>/features/<sha>/); None when absent or not unique."""
    p = out / f"{d}.parquet"
    if p.exists():
        return p
    hits = sorted(x for x in out.rglob(f"{d}.parquet") if not any(part.startswith(".") for part in x.parts))
    return hits[0] if len(hits) == 1 else None


def read_row(path: Path, i: int) -> pd.DataFrame | None:
    df = pd.read_parquet(READ_GUARD(path))
    r = df[df["i"].astype(int) == int(i)]
    return r.reset_index(drop=True) if len(r) == 1 else None


def compare_row(prod: pd.DataFrame, new: pd.DataFrame, cols: tuple[str, ...]) -> list[dict]:
    """[quote removed: 16 words]"""
    out = []
    if int(prod["t_ns"].iloc[0]) != int(new["t_ns"].iloc[0]):
        out.append({"column": "t_ns", "prod": int(prod["t_ns"].iloc[0]), "new": int(new["t_ns"].iloc[0])})
    for c in cols:
        if c not in prod.columns or c not in new.columns:
            out.append({"column": c, "prod": "missing" if c not in prod.columns else "",
                        "new": "missing" if c not in new.columns else ""})
            continue
        a = prod[c].to_numpy(np.float64)
        b = new[c].to_numpy(np.float64)
        if not bool(cb.eq_g7(a, b)[0]):
            out.append({"column": c, "prod": float(a[0]), "new": float(b[0])})
    return out


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    tmp.replace(path)
