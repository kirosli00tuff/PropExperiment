"""Attribution of the A/B disagreements in the normalised F10 features (F10.1-F10.3, F10.10, F10.11) on the synthetic
run: for every disagreeing cell where both values are valid (non-zero) and unclipped, compare the de-normalised window
statistics A x refA and B x refB (each builder's own _day refs). Equal raw statistics mean the cell differs only
through the trailing reference. Usage: uv run python .../attribute_f10_36.py <run folder> [tag]. Synthetic data only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import synth_streams36 as ss  # noqa: E402


def main(folder: Path, tag: str) -> dict:
    fa = next(p for p in (folder / f"features_A{tag}").iterdir() if p.is_dir())
    fb = next(p for p in (folder / f"features_B{tag}" / "features").iterdir() if p.is_dir())
    out = {}
    for col, key_a, key_b in (("F10_1", ("obar", "5"), "obar5"), ("F10_2", ("obar", "15"), "obar15"),
                              ("F10_3", ("obar", "30"), "obar30"), ("F10_10", "sbar15", "sbar15"),
                              ("F10_11", "rbar15", "rbar15")):
        c = {"cells": 0, "A_zero_B_nonzero": 0, "B_zero_A_nonzero": 0, "clipped": 0, "raw_equal": 0, "raw_differ": 0}
        for d in ss.TARGETS:
            a = pd.read_parquet(fa / f"{d}.parquet")[col].to_numpy()
            b = pd.read_parquet(fb / f"{d}.parquet")[col].to_numpy()
            ra = json.loads((fa / "_day" / f"{d}.json").read_text())["refs"]
            rb = json.loads((fb / "_day" / f"{d}.json").read_text())["refs"]
            ref_a = ra[key_a[0]][key_a[1]] if isinstance(key_a, tuple) else ra[key_a]
            ref_b = rb[key_b]
            diff = np.abs(a - b)
            bad = ~((diff <= 1e-12) | (diff <= 1e-9 * np.maximum(np.abs(a), np.abs(b))))
            for x, y in zip(a[bad], b[bad], strict=True):
                c["cells"] += 1
                if x == 0 and y != 0:
                    c["A_zero_B_nonzero"] += 1
                elif y == 0 and x != 0:
                    c["B_zero_A_nonzero"] += 1
                elif abs(x) == 5 or abs(y) == 5:
                    c["clipped"] += 1
                else:
                    u, v = x * ref_a, y * ref_b
                    ok = abs(u - v) <= 1e-9 * max(abs(u), abs(v)) + 1e-9
                    c["raw_equal" if ok else "raw_differ"] += 1
        out[col] = c
    return out


if __name__ == "__main__":
    f = Path(sys.argv[1])
    tag = sys.argv[2] if len(sys.argv) > 2 else ""
    res = main(f, tag)
    (f / f"f10_attribution{tag}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
