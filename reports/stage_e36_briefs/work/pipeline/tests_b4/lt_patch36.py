"""Run a feature builder with every ohlcv-1m bar stamped at or after --drop-bars-from deleted (LT8). Test code only:
it replaces data36.load_bars_raw in this process before the builder is imported, so a builder that binds the name
later (`from data36 import load_bars_raw`) gets the filtered loader too; the builder's files are never edited. Every
call and every deleted bar is counted into the --hits JSON, so a builder that reads bars some other way shows 0 calls
and the LT8 driver reports the run as not exercised instead of passing it.

Usage: python lt_patch36.py --drop-bars-from NS --hits PATH -- <builder script> [builder args...]
"""

from __future__ import annotations

import argparse
import json
import runpy
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"


def filtered_loader(orig: Callable[..., np.ndarray], drop_from: int, hits: dict[str, Any]) -> Callable[..., np.ndarray]:
    def load_bars_raw(root: str, d: Any, cutoff_ns: int | None = None) -> np.ndarray:
        arr = orig(root, d, cutoff_ns) if cutoff_ns is not None else orig(root, d)
        keep = arr["ts_event"].astype(np.int64) < int(drop_from)
        hits["calls"] += 1
        hits["deleted"][root] = hits["deleted"].get(root, 0) + int(np.count_nonzero(~keep))
        return arr[keep]

    return load_bars_raw


def install(drop_from: int, hits: dict[str, Any], orig: Callable[..., np.ndarray] | None = None) -> None:
    for p in (str(PIPE), str(IMPLB)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import data36  # noqa: PLC0415

    data36.load_bars_raw = filtered_loader(orig or data36.load_bars_raw, drop_from, hits)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--" not in argv:
        raise SystemExit("usage: lt_patch36.py --drop-bars-from NS --hits PATH -- <script> [args]")
    cut = argv.index("--")
    ap = argparse.ArgumentParser()
    ap.add_argument("--drop-bars-from", type=int, required=True)
    ap.add_argument("--hits", required=True)
    args = ap.parse_args(argv[:cut])
    target = argv[cut + 1:]
    hits: dict[str, Any] = {"drop_from": args.drop_bars_from, "calls": 0, "deleted": {}}
    install(args.drop_bars_from, hits)
    sys.argv = target
    rc = 0
    try:
        runpy.run_path(target[0], run_name="__main__")
    except SystemExit as exc:  # the builder's own exit code
        rc = int(exc.code or 0) if not isinstance(exc.code, str) else 1
    finally:
        Path(args.hits).parent.mkdir(parents=True, exist_ok=True)
        Path(args.hits).write_text(json.dumps(hits), encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
