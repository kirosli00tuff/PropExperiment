"""LT1 and LT8 decision-time draws (lead rule R-B4-1, STATE 16:52 PDT: "numpy.random.default_rng(seed): date index
uniform over the 796 OOF dates (with replacement), then a minute uniform over that date's G_15 grid (0..262); a draw
on an excluded date is kept"; LT1 seed 20261027, LT8 seed 20261029).

READING TestCoder-2: drawn vectorised, all 200 date indices first, then all 200 minutes:
    rng = default_rng(seed); d_idx = rng.integers(0, 796, size=200); i = rng.integers(0, 263, size=200)
(the alternative, interleaving a date and a minute per draw, gives other times; the lead decides). Integer draws use
Generator.integers, which equals Generator.choice(796, size) with replacement for this generator.

Usage: uv run python .../tests_b4/draws36.py [--write]   (writes work/LT1_draw.json and work/LT8_draw.json)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
WORK = PIPE.parent
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

N_DRAWS = 200
N_OOF = 796
G15 = 263
SEEDS = {"LT1": 20261027, "LT8": 20261029}
MIN_NS = 60_000_000_000


def draw_indices(seed: int, n: int = N_DRAWS, n_dates: int = N_OOF, n_minutes: int = G15) -> list[tuple[int, int]]:
    rng = np.random.default_rng(seed)
    d_idx = rng.integers(0, n_dates, size=n)
    i = rng.integers(0, n_minutes, size=n)
    return [(int(a), int(b)) for a, b in zip(d_idx, i)]


def draw_times(seed: int, oof: list[str], t0_of) -> list[dict]:
    """[quote removed: 16 words]"""
    if len(oof) != N_OOF or oof != sorted(oof):
        raise ValueError("need the 796 OOF dates sorted")
    return [{"draw": k, "date": oof[a], "i": b, "t_ns": int(t0_of(oof[a])) + b * MIN_NS}
            for k, (a, b) in enumerate(draw_indices(seed))]


def write_draws(out_dir: Path = WORK) -> dict[str, Path]:
    import cal36  # noqa: PLC0415

    oof = sorted(d.isoformat() for d in cal36.oof_dates())
    paths = {}
    for name, seed in SEEDS.items():
        times = draw_times(seed, oof, lambda d: cal36.ct_ns(d, "08:35:00"))
        excl = sum(bool(cal36.excluded(x["date"])[0]) for x in times)
        obj = {"rule": "R-B4-1 (STATE 16:52 PDT) read as READING TestCoder-2: rng = default_rng(seed); "
                       "d_idx = rng.integers(0, 796, 200); i = rng.integers(0, 263, 200); date = OOF_sorted[d_idx]",
               "seed": seed, "n": len(times), "distinct_dates": len({x["date"] for x in times}),
               "on_excluded_dates": excl, "times": times}
        p = out_dir / f"{name}_draw.json"
        p.write_text(json.dumps(obj, indent=1), encoding="utf-8")
        paths[name] = p
    return paths


def load_draw(path: Path) -> list[dict]:
    return list(json.loads(Path(path).read_text(encoding="utf-8"))["times"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    if args.write:
        for name, p in write_draws().items():
            obj = json.loads(p.read_text())
            print(f"{name}: {p} n {obj['n']} distinct dates {obj['distinct_dates']} on excluded dates "
                  f"{obj['on_excluded_dates']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
