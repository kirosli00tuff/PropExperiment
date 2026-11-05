"""A stand-in feature builder for the LT1/LT8 driver tests (test fixture; not a feature definition). It writes an
INTERFACE36 3.1-shaped table for one date: F10_1 counts synthetic book events with time <= t (mode "leak": <= t +
30 s), L1_1 is the close of the last ZS bar stamped <= t - 1 min read through data36.load_bars_raw (mode "leak": the
bar stamped t), F10_2 is 0 (mode "nonbar_dep": the number of ZS bars loaded, so a non-bar column reads bars).
--cutoff-ns truncates the events at <= cutoff and the bars at rule B (ts_event <= cutoff - 1 min)."""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from datetime import time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import data36  # noqa: E402  (the LT8 patch replaces data36.load_bars_raw before this import binds anything)
from data36 import load_bars_raw  # noqa: E402  (bound late on purpose: the patch must still reach it)

NS, MIN = 1_000_000_000, 60_000_000_000
COLS = ([f"C_{k}" for k in (*range(1, 14), 15)] + [f"L1_{k}" for k in range(1, 9)] + [f"L2_{k}" for k in range(1, 10)]
        + [f"F10_{k}" for k in range(1, 13)])


def t0_of(d: str) -> int:
    return int(datetime.combine(date.fromisoformat(d), dtime(8, 35), tzinfo=ZoneInfo("America/Chicago")).timestamp()) * NS


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dates", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cutoff-ns", type=int, default=None)
    ap.add_argument("--mode", default="causal", choices=("causal", "leak", "nonbar_dep"))
    args = ap.parse_args(argv)
    d = args.dates
    t0 = t0_of(d)
    ev = t0 - 3600 * NS + np.arange(0, 6 * 3600 * 10) * (73 * NS // 10)  # an event every 7.3 s
    bars = load_bars_raw("ZS", d)
    if args.cutoff_ns is not None:
        ev = ev[ev <= args.cutoff_ns]
        bars = bars[bars["ts_event"] <= args.cutoff_ns - MIN]
    i = np.arange(263)
    t = t0 + i * MIN
    df = pd.DataFrame({"date": d, "i": i.astype(np.int16), "t_ns": t.astype(np.int64)})
    for c in COLS:
        df[c] = 0.0
    reach = 30 * NS if args.mode == "leak" else 0
    df["F10_1"] = np.searchsorted(ev, t + reach, side="right").astype(np.float64)
    bt, bc = bars["ts_event"].astype(np.int64), bars["close"].astype(np.float64) / 1e9
    lag = 0 if args.mode == "leak" else MIN
    k = np.searchsorted(bt, t - lag, side="right") - 1
    df["L1_1"] = np.where(k >= 0, bc[np.clip(k, 0, None)], 0.0) if len(bt) else 0.0
    if args.mode == "nonbar_dep":
        df["F10_2"] = np.searchsorted(bt, t, side="left").astype(np.float64)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / f"{d}.parquet", index=False)
    _ = data36  # keep the module import explicit
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
