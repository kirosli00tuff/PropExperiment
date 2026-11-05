"""The synthetic source for E.36 B4: generate the 52 dates of synth_streams36 into DERIVED/b4/synth/<seed>/ and
replace data36's raw loaders with readers of that folder (the narrowest injection both builders allow: A reads
the ZL book through data36.load_zl / load_zl_raw, the bars through data36.load_bars_raw and the definitions
through data36.zl_definitions; B reads the same three functions through labB36_cal.data36() and its feature
modules; cal36.tick also reads data36._bar_month for its off-tick count, so that one is replaced too).
Nothing else is replaced: both builders keep their real calendars (grains calendar, Z3 symbology, release
files). Synthetic data only.

Layout of DERIVED/b4/synth/<seed>/: zl/<D>.npy (MBP1_SPLIT), bars/<ROOT>/<D>.npy (BAR_DTYPE),
info/<D>.json (plants with absolute times and prices, episode list, counts), defs.npy (definition records),
meta.json (dates, opens, seeds, limits plan, code sha256 of the generator)."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
for _p in (str(PIPE), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402
import data36  # noqa: E402
import synth_streams36 as ss  # noqa: E402

OUT = g.DERIVED / "b4" / "synth"
UNDEF_LIMIT_TARGETS = (19,)  # target k with UNDEF_PRICE limits (rule 5 skip case; LP3 last-valid-touch mark)
TIGHT_TARGETS = {15: 140}  # target k -> HL distance in ticks (the LP4 limit-band plant)
STALE = {27: [("ZM", 10, 0, 5)], 28: [("ZS", 11, 0, 3)]}  # target k -> (root, hh, mm, minutes) without bars
MISSING = {29: [("ZS", 12, 0)]}  # one missing ZS bar, not stale


def code_sha() -> dict[str, str]:
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in (HERE / "synth_streams36.py", HERE / "synth_source36.py")}


def opens(seed: int) -> dict[str, dict[str, int]]:
    """Opening levels (ticks) of ZL (bid), ZS and ZM (bar close) per date: daily random walks, drawn up front so
    dates generate in parallel; the trade-date window starts at D-1 16:00 CT, so the level jump between dates
    falls in the closed hours."""
    rng = np.random.default_rng(seed)
    n = len(ss.ALL_DATES)
    zl = 6000 + np.concatenate([[0], np.cumsum(rng.normal(0, 60, n - 1))]).round().astype(int)
    zs = 6000 + np.concatenate([[0], np.cumsum(rng.normal(0, 25, n - 1))]).round().astype(int)
    zm = 4500 + np.concatenate([[0], np.cumsum(rng.normal(0, 30, n - 1))]).round().astype(int)
    return {d: {"ZL": int(zl[k]), "ZS": int(zs[k]), "ZM": int(zm[k])} for k, d in enumerate(ss.ALL_DATES)}


def target_index(day: str) -> int | None:
    return ss.TARGETS.index(day) if day in ss.TARGETS else None


def limits_abs(day: str, op: dict[str, int]) -> tuple[int, int] | None:
    k = target_index(day)
    if k in UNDEF_LIMIT_TARGETS:
        return None
    return op["ZL"] + TIGHT_TARGETS.get(k, ss.LIMIT_HALF), op["ZL"] - ss.LIMIT_HALF


def _mid_changes_by_minute(arr: np.ndarray, front: int, stamps: list[int]) -> dict[int, float]:
    """Per minute stamp m: the ZL mid change over [m, m + 1 min) from the generated updates (last F_LAST record
    of the front at or before each end; undefined mids give 0). Used only to link the leader paths to ZL."""
    m = arr[(arr["instrument_id"] == front) & ((arr["flags"] & ss.F_LAST) != 0)]
    ok = (m["bid_px_00"] != ss.UNDEF) & (m["ask_px_00"] != ss.UNDEF)
    mid = np.where(ok, (m["bid_px_00"].astype(np.float64) + m["ask_px_00"]) / 2 / ss.TICK["ZL"], np.nan)
    st = np.asarray(stamps, dtype=np.int64)
    k0 = np.searchsorted(m["ts_recv"], st, side="right") - 1
    k1 = np.searchsorted(m["ts_recv"], st + ss.MIN_NS, side="right") - 1
    a = np.where(k0 >= 0, mid[np.maximum(k0, 0)], np.nan)
    b = np.where(k1 >= 0, mid[np.maximum(k1, 0)], np.nan)
    d = np.nan_to_num(b - a)
    return {int(s): float(x) for s, x in zip(st, d, strict=True)}


def make_day(task: tuple) -> dict:
    """[quote removed: 17 words]"""
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.nice(10 - os.getpriority(os.PRIO_PROCESS, 0))
    seed, day, folder_s, op = task
    folder = Path(folder_s)
    done = folder / "info" / f"{day}.json"
    if done.is_file():
        return json.loads(done.read_text())["summary"]
    t0 = time.time()
    k_all = ss.ALL_DATES.index(day)
    k_t = target_index(day)
    rng_ep = np.random.default_rng(seed * 1000 + k_all)
    lim = limits_abs(day, op)
    bar_plants, f09_wins = ss._leader_plants(day, k_t if k_t is not None else -1)
    wins = (ss._label_windows(day, k_t, lim) if k_t is not None else []) + f09_wins + \
        ss._f10_window(day, k_t if k_t is not None else -1)
    ep = ss.episodes_for(day, k_all, k_t, rng_ep)
    z = ss.ZLDay(day, k_all, seed * 100_003 + k_all, op["ZL"], wins, ep)
    arr, info = z.run()
    zl_bars = ss.zl_bars_from_records(arr, ss.front_of(day))
    pv = ss.prev_day(day)
    stamps = list(range(ss.ct_ns(pv, 19, 0), ss.ct_ns(day, 7, 45), ss.MIN_NS)) + \
        list(range(ss.ct_ns(day, 8, 30), ss.ct_ns(day, 13, 20), ss.MIN_NS))
    dz = _mid_changes_by_minute(arr, ss.front_of(day), stamps)
    flat = [(w.meta["flat_from"], w.hi) for w in f09_wins]
    bars = {"ZL": zl_bars}
    for j, root in enumerate(("ZS", "ZM")):
        stale = [(ss.ct_ns(day, hh, mm), ss.ct_ns(day, hh, mm) + n * ss.MIN_NS)
                 for r, hh, mm, n in STALE.get(k_t, []) if r == root]
        missing = [ss.ct_ns(day, hh, mm) for r, hh, mm in MISSING.get(k_t, []) if r == root]
        bars[root], _ = ss.leader_bars(root, day, seed * 7919 + 31 * k_all + j, op[root], dz, bar_plants,
                                       stale, missing, flat)
    (folder / "zl").mkdir(parents=True, exist_ok=True)
    np.save(folder / "zl" / f"{day}.npy", arr)
    for root, b in bars.items():
        (folder / "bars" / root).mkdir(parents=True, exist_ok=True)
        np.save(folder / "bars" / root / f"{day}.npy", b)
    act = {chr(a): int(np.count_nonzero(arr["action"] == a)) for a in np.unique(arr["action"])}
    lo, hi = ss.ct_ns(day, 8, 30), ss.ct_ns(day, 13, 20)
    summary = {
        "date": day, "k_all": k_all, "k_target": k_t, "front": ss.front_of(day), "records": int(len(arr)),
        "day_session_records": int(np.count_nonzero((arr["ts_recv"] >= lo) & (arr["ts_recv"] < hi))),
        "actions": act, "f_last": int(np.count_nonzero(arr["flags"] & ss.F_LAST)),
        "bad_flag": int(np.count_nonzero(arr["flags"] & ss.F_BAD)),
        "snapshot_flag": int(np.count_nonzero(arr["flags"] & ss.F_SNAPSHOT)),
        "side_n": int(np.count_nonzero(arr["side"] == ss.SN)),
        "ts_event_after_recv": int(np.count_nonzero(arr["ts_event"] > arr["ts_recv"])),
        "lag_over_1s": int(np.count_nonzero(arr["ts_recv"] - arr["ts_event"] > ss.NS)),
        "rule2_late": int(np.count_nonzero(arr["ts_recv"] - arr["ts_event"] > 86_400 * ss.NS)),
        "rule2_early": int(np.count_nonzero(arr["ts_event"] < ss.SEAL_END_NS)),
        "rule3_other_iid": int(np.count_nonzero(arr["instrument_id"] != ss.front_of(day))),
        "bars": {r: int(len(b)) for r, b in bars.items()},
        "day_bars": {r: int(np.count_nonzero((b["ts_event"] >= lo) & (b["ts_event"] < hi))) for r, b in bars.items()},
        "bar_ids": {r: sorted({int(x) for x in b["instrument_id"]}) for r, b in bars.items()},
        "limits_ticks": lim, "seconds": round(time.time() - t0, 1),
    }
    info["summary"] = summary
    info["episodes"] = [[int(ts), list(item)] for ts, item in ep["scripted"]]
    info["bar_plants"] = [{"root": p.root, "from_ns": p.from_ns, "delta": p.delta} for p in bar_plants]
    info["stale"] = STALE.get(k_t, [])
    info["missing"] = MISSING.get(k_t, [])
    (folder / "info").mkdir(parents=True, exist_ok=True)
    tmp = done.with_suffix(".tmp")
    tmp.write_text(json.dumps(info, indent=1, default=int))
    tmp.replace(done)
    return summary


def generate(seed: int, procs: int = 2, dates: tuple[str, ...] = ss.ALL_DATES) -> dict:
    folder = g.check_path(OUT / str(seed))
    folder.mkdir(parents=True, exist_ok=True)
    op = opens(seed)
    tasks = [(seed, d, str(folder), op[d]) for d in dates]
    if procs <= 1:
        res = [make_day(t) for t in tasks]
    else:
        with ProcessPoolExecutor(max_workers=min(procs, 2)) as pool:
            res = list(pool.map(make_day, tasks))
    refs = {d: op[d]["ZL"] for d in ss.ALL_DATES}
    undef = tuple(ss.TARGETS[k] for k in UNDEF_LIMIT_TARGETS)
    tight = {ss.TARGETS[k]: v for k, v in TIGHT_TARGETS.items()}
    np.save(folder / "defs.npy", ss.definitions(refs, undef, tight))
    meta = {"seed": seed, "dates": list(dates), "targets": list(ss.TARGETS), "history": list(ss.HISTORY),
            "opens": op, "undefined_limit_dates": list(undef), "tight_limit_dates": tight,
            "sigma_tb_fixed": ss.SIGMA_TB, "code_sha256": code_sha(),
            "written": datetime.now(UTC).isoformat()}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1))
    return {"dates": len(res), "summaries": res}


# ------------------------------------------------------------------ the injection ----
class SynthLoaders:
    """Replacements for data36.load_zl_raw, load_bars_raw, zl_definitions and _bar_month that read
    DERIVED/b4/synth/<seed>/; same guard calls, ordering, window check and cut-off rules as data36."""

    def __init__(self, folder: Path) -> None:
        self.folder = g.check_path(folder)
        self._defs: np.ndarray | None = None
        self._bars: dict[str, tuple[np.ndarray, np.ndarray]] = {}

    def load_zl_raw(self, d: date | str, cutoff_ns: int | None = None) -> np.ndarray:
        day = g.check_date(d)
        path = g.check_path(self.folder / "zl" / f"{day.isoformat()}.npy")
        if not path.is_file():
            raise FileNotFoundError(f"{path}: no synthetic ZL stream for {day}")
        arr = np.load(path)
        if arr.dtype != data36.MBP1_SPLIT:
            raise g.GuardRefused(f"{path}: dtype differs from MBP1_SPLIT")
        g.check_records(arr["ts_recv"], arr["ts_event"], str(path))
        arr = data36._in_order(arr, "ts_recv", "ZL", day)
        data36._check_window(arr, day, str(path))
        return data36.truncate(arr, cutoff_ns)

    def load_bars_raw(self, root: str, d: date | str, cutoff_ns: int | None = None) -> np.ndarray:
        if root not in data36.BAR_ROOTS:
            raise ValueError(f"root must be one of {data36.BAR_ROOTS}, not {root!r}")
        day = g.check_date(d)
        path = g.check_path(self.folder / "bars" / root / f"{day.isoformat()}.npy")
        out = np.load(path) if path.is_file() else self.stub_bar(root, day)
        g.check_records(out["ts_event"], out["ts_event"], f"{root} bars {day}")
        out = data36._in_order(out, "ts_event", f"bars {root}", day)
        data36._check_window(out, day, f"{root} bars {day}", key="ts_event")
        if cutoff_ns is not None:
            out = data36.truncate(out, int(cutoff_ns) - data36.RULE_B_NS, key="ts_event")
        return out

    @staticmethod
    def stub_bar(root: str, day: date) -> np.ndarray:
        """A date outside the 52 generated dates (read only by the builders' 816-date segment and bar-id tables):
        one 08:30 CT bar carrying the id the synthetic schedule gives that date (ZL: D's real front), so that
        segment numbers are comparable between A and B (real data has bars on every date, data facts 4)."""
        d = day.isoformat()
        ts = ss.ct_ns(d, 8, 30)
        if root == "ZL":
            import cal36  # noqa: PLC0415  (Z3 symbology: metadata)

            iid = int(cal36.zl_front(d))
        else:
            iid = ss.bar_id(root, d, ts)
        px = {"ZL": 6000, "ZS": 6000, "ZM": 4500}[root] * ss.TICK[root]
        return np.array([(ts, iid, px, px, px, px, 1)], dtype=data36.BAR_DTYPE)

    def zl_definitions(self, cutoff_ns: int | None = None) -> np.ndarray:
        if self._defs is None:
            arr = np.load(g.check_path(self.folder / "defs.npy"))
            arr.setflags(write=False)
            self._defs = arr
        return data36.truncate(self._defs, cutoff_ns)

    def bar_month(self, root: str, month: str) -> np.ndarray:
        """cal36._bar_price_off_tick reads whole months: the synthetic bars of the generated dates in that
        UTC month (empty for other months)."""
        if root not in self._bars:
            files = sorted((self.folder / "bars" / root).glob("*.npy"))
            parts = [np.load(f) for f in files]
            allb = np.concatenate(parts) if parts else np.zeros(0, dtype=data36.BAR_DTYPE)
            mon = allb["ts_event"].astype("datetime64[ns]").astype("datetime64[M]").astype(str)
            self._bars[root] = (allb, mon)
        allb, mon = self._bars[root]
        return allb[mon == month]


def patch(folder: Path) -> SynthLoaders:
    """Install the synthetic loaders in data36 (this process and forked workers) and clear every lru_cache that
    may hold real data (cal36's definition and bar-id tables; labB36_cal's definitions and tick)."""
    src = SynthLoaders(folder)
    data36.load_zl_raw = src.load_zl_raw
    data36.load_bars_raw = src.load_bars_raw
    data36.zl_definitions = src.zl_definitions
    data36._bar_month = src.bar_month
    data36._zl_definitions_cached = lambda: src.zl_definitions()  # never the real file
    for modname in ("cal36", "labB36_cal", "calB36", "dayB36", "barsB36", "bookB36", "featB36", "feat36",
                    "build_features36", "build_featB36"):
        mod = sys.modules.get(modname)
        if mod is None:
            continue
        for name in dir(mod):
            fn = getattr(mod, name)
            if callable(fn) and hasattr(fn, "cache_clear"):
                fn.cache_clear()
    data36.SYNTH_SOURCE = str(src.folder)  # marker for checks
    return src


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3601)
    ap.add_argument("--procs", type=int, default=2)
    args = ap.parse_args(argv)
    os.nice(10)
    t0 = time.time()
    res = generate(args.seed, args.procs)
    s = res["summaries"]
    print(f"generated {res['dates']} dates in {time.time() - t0:.0f} s; median records "
          f"{int(np.median([x['records'] for x in s]))}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
