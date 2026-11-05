"""E.36 B4 LT11 fronts (protocol v1.1 P4.1 LT11: "no feature window or fit sample spans two instrument ids of a root
it uses; each ZL front change of DF34 section 5 is a P1.4 roll date. The run stage reports, per F09 family, the share
of OOF dates and of rows on which the family flag is 0 by construction (segment starts, stale roots)"; P4 G2, G3).
Written now; the lead runs it on the full feature store. Features and day statistics are not outcomes (RULES36 rule
4): their counts and shares may be printed.

Checks (violations must be 0):
(a) windows: for every OOF row t and every F09 feature, the bars it uses for each root (the latest bar stamped
    <= t - (k + 1) min, which gives X(t - k), and every bar stamped up to t - 1 min; L1.7's volume window: the bars
    stamped t - 15 .. t - 1) must carry one instrument_id, or the feature is 0 (invalid, G3) and its family flag is 0
    (C_11 for F09c, C_12 for F09p). Roots by feature (P4 F09 tables; O is the ZL book of D's front, one id by P1.2
    rule 3): C = 11 O + 2.2 M - S uses ZS and ZM bars; L1.7 and L1.8 also ZL bars (READING DataCoder36-4).
(b) the L1.3 fit sample (_day l13): non-null only with 3 <= n_dates <= 10 and n_dates <= the trade dates before D in
    D's segment; when null, L1_3 and L2_7..L2_9 are 0 and C_11, C_12 are 0 on every row of D.
(c) segments: a change of any front in _day fronts (ZL book front, ZS and ZM bar ids) between consecutive trade dates
    starts a new segment.
(d) every ZL front change between consecutive trade dates (of the 816) is a P1.4 roll date: D and the next trade date
    are excluded.
F10 windows run on D's front book only (P1.2 rule 3 drops every other instrument id), so F10 cannot span two ids; the
F10 trailing references chain across rolls by P4 G2.

Report: per F09 family, rows with the flag 0 and OOF dates with the flag 0 on every row, with each flag-0 row assigned
to its first cause in the order l13_null (segment start or too few fit dates), multi_id_window, stale (ZS or ZM last
usable bar stamped earlier than t - 2 min, 0.3), other.

Usage (repo root; nice 10): uv run python .../tests_b4/lt11_fronts36.py --features DIR --out JSON
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import guard36 as g  # noqa: E402  (blocks any later `import databento`)

MIN = 60_000_000_000
# feature -> (family, ((root, window k in minutes or "v15"), ...))


def _w(k: int, roots: tuple[str, ...] = ("ZS", "ZM")) -> tuple[tuple[str, Any], ...]:
    return tuple((r, k) for r in roots)


V15 = (("ZL", "v15"), ("ZS", "v15"), ("ZM", "v15"))
SPECS: dict[str, tuple[str, tuple[tuple[str, Any], ...]]] = {
    "L1_1": ("F09c", _w(30)), "L1_2": ("F09c", _w(120)), "L1_3": ("F09c", _w(0)), "L1_4": ("F09c", _w(35)),
    "L1_5": ("F09c", _w(30)), "L1_6": ("F09c", _w(30)), "L1_7": ("F09c", V15), "L1_8": ("F09c", _w(30) + V15),
    "L2_1": ("F09p", _w(5, ("ZS",))), "L2_2": ("F09p", _w(15, ("ZS",))), "L2_3": ("F09p", _w(30, ("ZS",))),
    "L2_4": ("F09p", _w(5, ("ZM",))), "L2_5": ("F09p", _w(15, ("ZM",))), "L2_6": ("F09p", _w(30, ("ZM",))),
    "L2_7": ("F09p", _w(5)), "L2_8": ("F09p", _w(15)), "L2_9": ("F09p", _w(30)),
}
FLAG = {"F09c": "C_11", "F09p": "C_12"}
L13_DEPENDENT = ("L1_3", "L2_7", "L2_8", "L2_9")
CAUSES = ("l13_null", "multi_id_window", "stale", "other")


@dataclass
class Env:
    """trade_dates: the 816 ISO dates sorted; oof: the 796; day(D) -> _day dict or None; features(D) -> DataFrame
    or None; bars(root, D) -> structured array (ts_event, instrument_id, volume) in ts_event order; excluded(D) ->
    bool."""

    trade_dates: list[str]
    oof: list[str]
    day: Callable[[str], dict | None]
    features: Callable[[str], pd.DataFrame | None]
    bars: Callable[[str, str], np.ndarray]
    excluded: Callable[[str], bool]


def ids_used(ts: np.ndarray, iid: np.ndarray, t: int, k: Any) -> set[int]:
    """Instrument ids of the bars a window uses at t (see the module text)."""
    hi = int(np.searchsorted(ts, t - MIN, side="right"))
    if k == "v15":
        lo = int(np.searchsorted(ts, t - 15 * MIN, side="left"))
    else:
        lo = max(int(np.searchsorted(ts, t - (int(k) + 1) * MIN, side="right")) - 1, 0)
    return {int(x) for x in iid[lo:hi]}


def stale_at(ts: np.ndarray, vol: np.ndarray, t: int) -> bool:
    """[quote removed: 23 words]"""
    hi = int(np.searchsorted(ts, t - MIN, side="right"))
    live = np.flatnonzero(vol[:hi] > 0)
    return len(live) == 0 or int(ts[live[-1]]) < t - 2 * MIN


def prior_in_segment(trade_dates: list[str], seg: dict[str, Any], d: str, cap: int = 10) -> int:
    k = trade_dates.index(d)
    n = 0
    while k - n - 1 >= 0 and n < cap and seg.get(trade_dates[k - n - 1]) == seg.get(d):
        n += 1
    return n


def _fronts_key(f: dict | None) -> tuple:
    if not isinstance(f, dict):
        return (None,)
    return (f.get("ZL"), tuple(f.get("ZS") or ()), tuple(f.get("ZM") or ()))


def check_date(d: str, env: Env, day: dict, seg: dict[str, Any]) -> dict:
    out = {"rows": 0, "viol_window": [], "viol_l13": [], "flag0": {fam: dict.fromkeys(CAUSES, 0) for fam in FLAG},
           "flag0_all_rows": dict.fromkeys(FLAG, False), "notes": []}
    df = env.features(d)
    if df is None:
        out["notes"].append(f"{d}: no feature table")
        return out
    bars = {r: env.bars(r, d) for r in ("ZL", "ZS", "ZM")}
    multi = {r: len(np.unique(b["instrument_id"])) > 1 for r, b in bars.items()}
    t_all = df["t_ns"].to_numpy(np.int64)
    out["rows"] = len(df)
    l13 = day.get("l13")
    n_prior = prior_in_segment(env.trade_dates, seg, d)
    if l13 is not None:
        n = l13.get("n_dates")
        if n is None or not (3 <= int(n) <= 10) or int(n) > n_prior:
            out["viol_l13"].append(f"{d}: l13 n_dates {n} with {n_prior} prior dates in the segment")
        elif int(n) != min(10, n_prior):
            out["notes"].append(f"{d}: l13 n_dates {n} != min(10, {n_prior})")
    else:
        for c in (*L13_DEPENDENT, *FLAG.values()):
            if c in df.columns and bool(np.any(df[c].to_numpy(np.float64) != 0.0)):
                out["viol_l13"].append(f"{d}: l13 null but {c} nonzero")
        if n_prior >= 3:
            out["notes"].append(f"{d}: l13 null with {n_prior} prior dates in the segment")
    stale = np.array([stale_at(bars["ZS"]["ts_event"], bars["ZS"]["volume"], int(t))
                      or stale_at(bars["ZM"]["ts_event"], bars["ZM"]["volume"], int(t)) for t in t_all])
    must_inv = {fam: np.zeros(len(df), dtype=bool) for fam in FLAG}
    for col, (fam, uses) in SPECS.items():
        roots = [(r, k) for r, k in uses if multi[r]]
        if not roots or col not in df.columns:
            continue
        vals = df[col].to_numpy(np.float64)
        for j, t in enumerate(t_all):
            if any(len(ids_used(bars[r]["ts_event"], bars[r]["instrument_id"], int(t), k)) > 1 for r, k in roots):
                must_inv[fam][j] = True
                if vals[j] != 0.0:
                    out["viol_window"].append(f"{d} i={int(df['i'].iloc[j])} {col}")
    for fam, fcol in FLAG.items():
        if fcol not in df.columns:
            out["notes"].append(f"{d}: no {fcol} column")
            continue
        flag = df[fcol].to_numpy(np.float64)
        bad_flag = must_inv[fam] & (flag != 0.0)
        out["viol_window"] += [f"{d} i={int(df['i'].iloc[j])} {fcol}" for j in np.flatnonzero(bad_flag)]
        zero = flag == 0.0
        out["flag0_all_rows"][fam] = bool(zero.all())
        cause = np.where(l13 is None, "l13_null", np.where(must_inv[fam], "multi_id_window",
                                                            np.where(stale, "stale", "other")))
        for c in CAUSES:
            out["flag0"][fam][c] += int(np.count_nonzero(zero & (cause == c)))
    return out


def run_lt11(env: Env) -> dict:
    days = {d: env.day(d) for d in env.trade_dates}
    seg = {d: (v or {}).get("segment") for d, v in days.items()}
    res: dict = {"oof_dates": 0, "rows": 0, "viol_window": [], "viol_l13": [], "viol_segment": [], "viol_roll": [],
                 "zl_front_changes": [], "flag0_rows": {f: dict.fromkeys(CAUSES, 0) for f in FLAG},
                 "flag0_dates": dict.fromkeys(FLAG, 0), "notes": [], "missing_day": []}
    for a, b in zip(env.trade_dates, env.trade_dates[1:]):
        da, db = days[a], days[b]
        if da is None or db is None:
            continue
        fa, fb = _fronts_key(da.get("fronts")), _fronts_key(db.get("fronts"))
        if fa != fb and seg[a] == seg[b]:
            res["viol_segment"].append(f"{b}: fronts change from {a} inside segment {seg[b]}")
        if fa == fb and seg[a] != seg[b]:
            res["notes"].append(f"{b}: new segment without a change in _day fronts")
        if fa[0] != fb[0]:
            res["zl_front_changes"].append(b)
            nxt = env.trade_dates.index(b) + 1
            for x in [b] + ([env.trade_dates[nxt]] if nxt < len(env.trade_dates) else []):
                if not env.excluded(x):
                    res["viol_roll"].append(f"{x}: ZL front change on {b} but not excluded")
    for d in env.oof:
        if days.get(d) is None:
            res["missing_day"].append(d)
            continue
        r = check_date(d, env, days[d], seg)
        res["oof_dates"] += 1
        res["rows"] += r["rows"]
        res["viol_window"] += r["viol_window"]
        res["viol_l13"] += r["viol_l13"]
        res["notes"] += r["notes"]
        for fam in FLAG:
            for c in CAUSES:
                res["flag0_rows"][fam][c] += r["flag0"][fam][c]
            res["flag0_dates"][fam] += int(r["flag0_all_rows"][fam])
    res["violations"] = sum(len(res[k]) for k in ("viol_window", "viol_l13", "viol_segment", "viol_roll"))
    res["shares"] = {fam: {"rows_flag0": (sum(res["flag0_rows"][fam].values()) / res["rows"]) if res["rows"] else None,
                           "dates_flag0_all_rows": (res["flag0_dates"][fam] / res["oof_dates"])
                           if res["oof_dates"] else None} for fam in FLAG}
    return res


def real_env(features: Path) -> Env:
    import cal36  # noqa: PLC0415
    import data36  # noqa: PLC0415

    def day(d: str) -> dict | None:
        p = features / "_day" / f"{d}.json"
        if not p.exists():
            return None
        with open(g.check_path(p), encoding="utf-8") as fh:
            return json.load(fh)

    def feats(d: str) -> pd.DataFrame | None:
        p = features / f"{d}.parquet"
        return pd.read_parquet(g.check_path(p)) if p.exists() else None

    def bars(root: str, d: str) -> np.ndarray:
        return data36.load_bars_raw(root, d)

    return Env(trade_dates=[x.isoformat() for x in cal36.trade_dates()],
               oof=[x.isoformat() for x in cal36.oof_dates()], day=day, features=feats, bars=bars,
               excluded=lambda d: bool(cal36.excluded(d)[0]))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--features", required=True, help="a full feature store <sha12> folder (A or B)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    t0 = time.time()
    res = run_lt11(real_env(Path(args.features)))
    res["features"] = args.features
    res["seconds"] = round(time.time() - t0, 1)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"LT11 oof_dates {res['oof_dates']} rows {res['rows']} violations {res['violations']} "
          f"(window {len(res['viol_window'])}, l13 {len(res['viol_l13'])}, segment {len(res['viol_segment'])}, "
          f"roll {len(res['viol_roll'])}) zl_front_changes {len(res['zl_front_changes'])} shares {res['shares']} "
          f"missing_day {len(res['missing_day'])} seconds {res['seconds']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
