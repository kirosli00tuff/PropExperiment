"""E.36 raw-record loaders (brief_DataCoder36 deliverable 2; INTERFACE36 section 4). Every read goes
through guard36. No loader imports the ``databento`` package: DBN files are decoded with
``zstandard`` and the record dtypes of ``databento_dbn`` (numpy views of the raw bytes); E.33's ZL
split store is read with numpy.

Loaders (``cutoff_ns=None``; with a cutoff they keep only what is known at cutoff_ns, INTERFACE36
3.1):

- ``load_zl_raw(D)``: E.33's ZL MBP-1 split (derived/e33/split/ZL/<D>.npy, dtype ``MBP1_SPLIT``),
  every record of D's ts_recv window [D-1 16:00 CT, D 16:00 CT), in ts_recv order, window-checked,
  no drops; cutoff: ts_recv <= cutoff_ns.
- ``drop_records(arr, D)``: P1.2 record drops (1) F_SNAPSHOT or F_BAD_TS_RECV; (2) ts_event before
  2020-11-30T22:00:00Z or ts_recv - ts_event above 86,400 s; (3) instrument_id not D's ZL front
  (cal36.zl_front). Returns (kept, counts): every record counted under each rule it meets and once
  in total.
- ``load_zl(D)``: load_zl_raw then drop_records.
- ``load_bars_raw(root, D)``: the ohlcv-1m bars of root (ZL, ZS, ZM) whose ts_event (bar start) lies
  in D's window, in ts_event order, dtype ``BAR_DTYPE`` (prices int64 1e-9 units, volume int64);
  cutoff: the bars usable at cutoff_ns under rule B (ts_event <= cutoff_ns - 60 s). Decoded once per
  month into DERIVED/bars/<root>/<YYYY-MM>.npy with a JSON sidecar holding the source sha256.
- ``zl_definitions()``: the ZL records (asset "ZL": outrights and spreads) of the 39 Z4 definition
  files in ts_recv order (stable), fields ``DEF_FIELDS``; cutoff: ts_recv <= cutoff_ns. Cached once
  in DERIVED/defs/ with the source sha256 of every file and a manifest. The array returned is
  read-only.

Ordering (P0.3, LT4): loaders count ts_recv (bars: ts_event) decreases as stored; with any, they
return a stable sort and record the count in ``ORDER_LOG`` (expected to stay empty; E.33 DATA-1).
"""

# ruff: noqa: I001 - guard36 blocks databento and sets sys.path before the repo imports
from __future__ import annotations

import json
import os
import struct
import sys
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import guard36 as g  # noqa: E402  (first: blocks `import databento`, adds REPO and the E.31 pilot)
import databento_dbn as dbn  # noqa: E402  (record dtypes only; no API client)
import zstandard  # noqa: E402
from data.session import ct_ns as _ct_ns  # noqa: E402

NS = g.NS
DAY_NS = 86_400 * NS
SPLIT_ZL = g.E33_SPLIT_ZL
DONE_SUFFIX = ".DONE"
BARS_DIR = g.DERIVED / "bars"
DEFS_DIR = g.DERIVED / "defs"
DEFS_FILE = DEFS_DIR / "zl_definitions.npy"
DEFS_MANIFEST = DEFS_DIR / "zl_definitions_manifest.json"
DEFS_DONE = DEFS_DIR / f"zl_definitions{DONE_SUFFIX}"
BAR_ROOTS = g.BAR_ROOTS
RULE_B_NS = 60 * NS  # rule B: a bar stamped m is usable at t iff m <= t - 1 min

# MBP-1 flag bits (Databento): F_LAST 128, F_TOB 64, F_SNAPSHOT 32, F_MBP 16, F_BAD_TS_RECV 8,
# F_MAYBE_BAD_BOOK 4.
F_LAST, F_TOB, F_SNAPSHOT, F_MBP, F_BAD_TS_RECV, F_MAYBE_BAD_BOOK = 128, 64, 32, 16, 8, 4
DROP_KEYS = (
    "records",
    "rule1",
    "rule1_snapshot",
    "rule1_bad_ts_recv",
    "rule2",
    "rule2_ts_event_before_seal_end",
    "rule2_delta_over_86400s",
    "rule3",
    "rule1_and_rule2",
    "rule1_and_rule3",
    "rule2_and_rule3",
    "rule1_and_rule2_and_rule3",
    "total",
    "kept",
)

# E.33's split record (data33.MBP1_SPLIT): every MBP-1 field but length; ts as int64,
# action/side as uint8.
MBP1_SPLIT = np.dtype(
    [
        ("ts_recv", "<i8"),
        ("ts_event", "<i8"),
        ("rtype", "u1"),
        ("publisher_id", "<u2"),
        ("instrument_id", "<u4"),
        ("action", "u1"),
        ("side", "u1"),
        ("depth", "u1"),
        ("price", "<i8"),
        ("size", "<u4"),
        ("flags", "u1"),
        ("ts_in_delta", "<i4"),
        ("sequence", "<u4"),
        ("bid_px_00", "<i8"),
        ("ask_px_00", "<i8"),
        ("bid_sz_00", "<u4"),
        ("ask_sz_00", "<u4"),
        ("bid_ct_00", "<u4"),
        ("ask_ct_00", "<u4"),
    ]
)

BAR_DTYPE = np.dtype(
    [
        ("ts_event", "<i8"),
        ("instrument_id", "<u4"),
        ("open", "<i8"),
        ("high", "<i8"),
        ("low", "<i8"),
        ("close", "<i8"),
        ("volume", "<i8"),
    ]
)
OHLCV_1M_RTYPE = 33
DEFINITION_RTYPE = 19

# Z4 fields kept: data33.DEF_FIELDS (source dtypes, except ts_recv/ts_event as int64). Prices
# int64 1e-9 units; expiration/activation uint64 ns UTC (UNDEF_TIMESTAMP 2^64-1 kept as is);
# S fields bytes.
DEF_FIELDS = (
    "ts_recv",
    "ts_event",
    "instrument_id",
    "raw_symbol",
    "instrument_class",
    "security_update_action",
    "expiration",
    "activation",
    "high_limit_price",
    "low_limit_price",
    "min_price_increment",
    "display_factor",
    "unit_of_measure_qty",
    "min_price_increment_amount",
    "max_price_variation",
    "match_algorithm",
    "inst_attrib_value",
    "market_depth_implied",
    "maturity_year",
    "maturity_month",
    "maturity_day",
    "asset",
    "group",
    "channel_id",
    "rtype",
    "publisher_id",
)
ZL_ASSET = b"ZL"

ORDER_LOG: dict[str, int] = {}  # "<feed> <D>" -> decreases found (then sorted)


# ------------------------------------------------------------------ helpers ----
def as_date(d: date | datetime | str) -> date:
    return g._as_date(d)


def window(d: date | str) -> tuple[int, int]:
    """[D-1 16:00 CT, D 16:00 CT) in UTC ns (measure31.day_bounds convention, DST-aware)."""
    day = as_date(d)
    return _ct_ns(day - timedelta(days=1), time(16, 0)), _ct_ns(day, time(16, 0))


def ts_recv_decreases(ts: np.ndarray) -> int:
    return int(np.count_nonzero(np.diff(ts.astype(np.int64)) < 0)) if len(ts) > 1 else 0


def _in_order(arr: np.ndarray, key: str, feed: str, day: date) -> np.ndarray:
    dec = ts_recv_decreases(arr[key])
    if dec == 0:
        return arr
    ORDER_LOG[f"{feed} {day}"] = dec
    return arr[np.argsort(arr[key], kind="stable")]


def truncate(arr: np.ndarray, cutoff_ns: int | None, key: str = "ts_recv") -> np.ndarray:
    """Records with arr[key] <= cutoff_ns (arr must be in key order)."""
    if cutoff_ns is None:
        return arr
    return arr[: int(np.searchsorted(arr[key], np.int64(cutoff_ns), side="right"))]


def _check_window(arr: np.ndarray, day: date, where: str, key: str = "ts_recv") -> None:
    lo, hi = window(day)
    if len(arr) and (int(arr[key][0]) < lo or int(arr[key][-1]) >= hi):
        raise g.GuardRefused(f"{where}: records outside the trade-date window of {day}")


def _save(path: Path, arr: np.ndarray) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with tmp.open("wb") as fh:
        np.save(fh, arr)
    tmp.replace(path)


def _write_json(path: Path, obj: dict[str, Any]) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)


# ------------------------------------------------------------------ ZL MBP-1 ----
def zl_path(d: date | str) -> Path:
    return SPLIT_ZL / f"{as_date(d).isoformat()}.npy"


def load_zl_raw(d: date | str, cutoff_ns: int | None = None) -> np.ndarray:
    """E.33's ZL MBP-1 split records of trade date D (MBP1_SPLIT, every field), in ts_recv order,
    window-checked, no drops; truncated at ts_recv <= cutoff_ns when given."""
    day = g.check_date(d)
    path = g.check_request(zl_path(day), day, day)
    done = g.check_path(path.with_suffix(DONE_SUFFIX))
    if not done.is_file():
        raise FileNotFoundError(f"{path}: no DONE marker in E.33's ZL split")
    expected = int(json.loads(done.read_text(encoding="utf-8"))["records"])
    arr = np.load(path)
    if arr.dtype != MBP1_SPLIT or len(arr) != expected:
        raise g.GuardRefused(f"{path}: dtype or record count differs from its DONE marker")
    g.check_records(arr["ts_recv"], arr["ts_event"], str(path))
    arr = _in_order(arr, "ts_recv", "ZL", day)
    _check_window(arr, day, str(path))
    return truncate(arr, cutoff_ns)


def drop_masks(arr: np.ndarray, front: int) -> dict[str, np.ndarray]:
    """Boolean masks of the three P1.2 drop rules (each record may meet several)."""
    flags = arr["flags"].astype(np.uint8)
    ts_recv = arr["ts_recv"].astype(np.int64)
    ts_event = arr["ts_event"].astype(np.int64)
    snap = (flags & F_SNAPSHOT) != 0
    bad_recv = (flags & F_BAD_TS_RECV) != 0
    early = ts_event < g.SEAL_END_NS
    late = (ts_recv - ts_event) > DAY_NS
    return {
        "rule1": snap | bad_recv,
        "rule1_snapshot": snap,
        "rule1_bad_ts_recv": bad_recv,
        "rule2": early | late,
        "rule2_ts_event_before_seal_end": early,
        "rule2_delta_over_86400s": late,
        "rule3": arr["instrument_id"].astype(np.int64) != int(front),
    }


def drop_records(
    arr: np.ndarray, d: date | str, front: int | None = None
) -> tuple[np.ndarray, dict[str, int]]:
    """P1.2 record drops on D's records: (1) F_SNAPSHOT (32) or F_BAD_TS_RECV (8); (2) ts_event
    before 2020-11-30T22:00:00Z or ts_recv - ts_event above 86,400 s; (3) instrument_id !=
    cal36.zl_front(D) (``front`` overrides it, for synthetic tests). Returns (kept records in input
    order, counts): each record under every rule it meets, once in ``total``; the pairwise and
    triple overlaps are reported."""
    if front is None:
        import cal36  # local: cal36 imports data36

        front = cal36.zl_front(as_date(d))
    m = drop_masks(arr, int(front))
    r1, r2, r3 = m["rule1"], m["rule2"], m["rule3"]
    drop = r1 | r2 | r3
    counts = {"records": int(len(arr))}
    counts.update({k: int(np.count_nonzero(v)) for k, v in m.items()})
    counts.update(
        {
            "rule1_and_rule2": int(np.count_nonzero(r1 & r2)),
            "rule1_and_rule3": int(np.count_nonzero(r1 & r3)),
            "rule2_and_rule3": int(np.count_nonzero(r2 & r3)),
            "rule1_and_rule2_and_rule3": int(np.count_nonzero(r1 & r2 & r3)),
            "total": int(np.count_nonzero(drop)),
        }
    )
    counts["kept"] = counts["records"] - counts["total"]
    return arr[~drop], {k: counts[k] for k in DROP_KEYS}


def load_zl(d: date | str, cutoff_ns: int | None = None) -> tuple[np.ndarray, dict[str, int]]:
    """load_zl_raw(D, cutoff_ns) after the P1.2 drops: (kept, counts)."""
    return drop_records(load_zl_raw(d, cutoff_ns), d)


# ------------------------------------------------------------------ DBN decoding ----
def decode_dbn(path: Path, msg: Any, rtype: int) -> tuple[Any, np.ndarray]:
    """(metadata, records) of a local DBN v3 file (zstd), records as a numpy view with msg._dtypes.
    The caller has passed the file through guard36."""
    with path.open("rb") as fh:
        raw = zstandard.ZstdDecompressor().stream_reader(fh).read()
    if raw[:3] != b"DBN" or raw[3] != 3:
        raise g.GuardRefused(f"{path}: not a DBN v3 file (header {raw[:4]!r})")
    mlen = struct.unpack("<I", raw[4:8])[0]
    dec = dbn.DBNDecoder()
    dec.write(raw[: 8 + mlen])
    meta = dec.decode()[0]
    dtype = np.dtype(msg._dtypes)
    body = raw[8 + mlen :]
    if len(body) % dtype.itemsize:
        raise g.GuardRefused(
            f"{path}: {len(body)} record bytes are not a multiple of {dtype.itemsize}"
        )
    recs = np.frombuffer(body, dtype=dtype)
    if len(recs) and (
        np.any(recs["rtype"] != rtype)
        or np.any(recs["length"].astype(np.int64) * 4 != dtype.itemsize)
    ):
        raise g.GuardRefused(
            f"{path}: a record has rtype != {rtype} or a length other than {dtype.itemsize} bytes"
        )
    return meta, recs


def _meta_dict(meta: Any) -> dict[str, Any]:
    return {
        "version": int(meta.version),
        "dataset": str(meta.dataset),
        "schema": str(meta.schema),
        "stype_in": str(meta.stype_in),
        "symbols": [str(s) for s in meta.symbols],
        "start": int(meta.start),
        "end": int(meta.end),
    }


def _utc_ns(stamp: str) -> int:
    moment = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return int(moment.timestamp()) * NS


# ------------------------------------------------------------------ bars ----
def _month_bounds(month: str) -> tuple[int, int]:
    first = date.fromisoformat(f"{month}-01")
    nxt = (first.replace(day=28) + timedelta(days=4)).replace(day=1)
    return (
        int(datetime(first.year, first.month, 1, tzinfo=UTC).timestamp()) * NS,
        int(datetime(nxt.year, nxt.month, 1, tzinfo=UTC).timestamp()) * NS,
    )


def _bar_entry(root: str, month: str) -> tuple[Path, str] | None:
    for m, path, digest in g.bar_files(root):
        if m == month:
            return path, digest
    return None


def build_bar_month(root: str, month: str) -> dict[str, Any]:
    """Decode one listed bar file into DERIVED/bars/<root>/<month>.npy (+ .json with the source
    sha256)."""
    entry = _bar_entry(root, month)
    if entry is None:
        raise g.GuardRefused(f"no listed {root} bar file for {month}")
    src, digest = entry
    src = g.check_path(src)  # sha256 checked against the bar list
    meta, recs = decode_dbn(src, dbn.OHLCVMsg, OHLCV_1M_RTYPE)
    md = _meta_dict(meta)
    lo, hi = _month_bounds(month)
    if (md["schema"], md["dataset"], md["stype_in"], md["symbols"], md["start"], md["end"]) != (
        "ohlcv-1m",
        "GLBX.MDP3",
        "continuous",
        [f"{root}.v.0"],
        lo,
        hi,
    ):
        raise g.GuardRefused(f"{src}: metadata {md} differs from {root}.v.0 ohlcv-1m {month}")
    out = np.empty(len(recs), dtype=BAR_DTYPE)
    for name in BAR_DTYPE.names:
        out[name] = recs[name]
    if np.any(recs["volume"] > np.iinfo(np.int64).max):
        raise g.GuardRefused(f"{src}: a volume does not fit int64")
    g.check_records(out["ts_event"], out["ts_event"], str(src))
    if len(out) and (int(out["ts_event"].min()) < lo or int(out["ts_event"].max()) >= hi):
        raise g.GuardRefused(f"{src}: a bar lies outside the file's month {month}")
    dec = ts_recv_decreases(out["ts_event"])
    if dec:
        out = out[np.argsort(out["ts_event"], kind="stable")]
    folder = BARS_DIR / root
    folder.mkdir(parents=True, exist_ok=True)
    npy = g.check_path(folder / f"{month}.npy")
    pairs = (
        np.unique(
            np.stack([out["ts_event"], out["instrument_id"].astype(np.int64)], axis=1), axis=0
        )
        if len(out)
        else np.empty((0, 2))
    )
    info = {
        "root": root,
        "month": month,
        "source": str(src),
        "source_sha256": digest,
        "records": int(len(out)),
        "ts_event_decreases_in_file": dec,
        "duplicate_ts_event_instrument": int(len(out) - len(pairs)),
        "instrument_ids": sorted({int(x) for x in np.unique(out["instrument_id"])}),
        "metadata": md,
        "fields": list(BAR_DTYPE.names),
        "written": datetime.now(UTC).isoformat(),
    }
    _save(npy, out)
    _write_json(npy.with_suffix(".json"), info)
    return info


@lru_cache(maxsize=16)
def _bar_month(root: str, month: str) -> np.ndarray:
    entry = _bar_entry(root, month)
    if entry is None:
        raise g.GuardRefused(f"no listed {root} bar file for {month}")
    src, digest = entry
    g.check_path(src)  # the source still matches the reference list
    npy = g.check_path(BARS_DIR / root / f"{month}.npy")
    side = npy.with_suffix(".json")
    if (
        not (npy.is_file() and side.is_file())
        or json.loads(side.read_text(encoding="utf-8")).get("source_sha256") != digest
    ):
        build_bar_month(root, month)
    info = json.loads(side.read_text(encoding="utf-8"))
    arr = np.load(npy)
    if (
        arr.dtype != BAR_DTYPE
        or len(arr) != int(info["records"])
        or info["source_sha256"] != digest
    ):
        raise g.GuardRefused(f"{npy}: dtype, count or source sha256 differs from its sidecar")
    arr.setflags(write=False)
    return arr


def _utc_month(ns: int) -> str:
    return datetime.fromtimestamp(ns / NS, UTC).strftime("%Y-%m")


def load_bars_raw(root: str, d: date | str, cutoff_ns: int | None = None) -> np.ndarray:
    """The ohlcv-1m bars of root (ZL, ZS, ZM: the ZL.v.0, ZS.v.0, ZM.v.0 files) whose ts_event lies
    in D's window [D-1 16:00 CT, D 16:00 CT), in ts_event order (BAR_DTYPE). With cutoff_ns: only
    the bars usable at cutoff_ns under rule B (ts_event <= cutoff_ns - 1 min). READING
    DataCoder36-1: a window part that lies in a month with no listed file (only 2020-11-30
    22:00Z..24:00Z, before trade date 2020-12-01, when the market is closed) is not read."""
    if root not in BAR_ROOTS:
        raise ValueError(f"root must be one of {BAR_ROOTS}, not {root!r}")
    day = g.check_date(d)
    lo, hi = window(day)
    parts = []
    for month in sorted({_utc_month(lo), _utc_month(hi - 1)}):
        if _bar_entry(root, month) is None:
            continue
        arr = _bar_month(root, month)
        parts.append(arr[(arr["ts_event"] >= lo) & (arr["ts_event"] < hi)])
    out = np.concatenate(parts) if parts else np.empty(0, dtype=BAR_DTYPE)
    g.check_records(out["ts_event"], out["ts_event"], f"{root} bars {day}")
    out = _in_order(out, "ts_event", f"bars {root}", day)
    _check_window(out, day, f"{root} bars {day}", key="ts_event")
    if cutoff_ns is not None:
        out = truncate(out, int(cutoff_ns) - RULE_B_NS, key="ts_event")
    return out


# ------------------------------------------------------------------ definitions ----
def _def_dtype(src: np.dtype) -> np.dtype:
    return np.dtype(
        [(n, "<i8" if n in ("ts_recv", "ts_event") else src[n].str) for n in DEF_FIELDS]
    )


def build_zl_definitions() -> dict[str, Any]:
    """Decode the 39 Z4 files (sha256 against the manifest), keep the ZL records (asset "ZL"),
    DEF_FIELDS, stable ts_recv order; write DERIVED/defs/zl_definitions.npy, its manifest and a DONE
    marker."""
    DEFS_DIR.mkdir(parents=True, exist_ok=True)
    g.check_path(DEFS_DIR)
    parts, per_file, dec_file, other_symbol = [], {}, {}, {}
    for f in g.source_entries("Z4"):
        src = g.verify_source_sha(f["path"])
        meta, recs = decode_dbn(src, dbn.InstrumentDefMsg, DEFINITION_RTYPE)
        md = _meta_dict(meta)
        req = f["request"]
        if (md["schema"], md["dataset"], md["start"], md["end"]) != (
            "definition",
            "GLBX.MDP3",
            _utc_ns(req["start"]),
            _utc_ns(req["end"]),
        ):
            raise g.GuardRefused(f"{src}: metadata {md} differs from the manifest request {req}")
        if len(recs) != int(f["records"]):
            raise g.GuardRefused(f"{src}: {len(recs)} records, manifest {f['records']}")
        ts_recv = recs["ts_recv"].astype(np.int64)
        g.check_records(ts_recv, recs["ts_event"].astype(np.int64), str(src))
        asset = np.char.rstrip(recs["asset"], b"\x00")
        zl = asset == ZL_ASSET
        prefix_zl = np.char.startswith(recs["raw_symbol"], ZL_ASSET)
        other_symbol[f["month"]] = int(np.count_nonzero(zl != prefix_zl))
        sel = recs[zl]
        out = np.empty(len(sel), dtype=_def_dtype(recs.dtype))
        for name in DEF_FIELDS:
            out[name] = sel[name]
        per_file[f["month"]] = int(len(out))
        dec_file[f["month"]] = ts_recv_decreases(ts_recv)
        parts.append(out)
    arr = np.concatenate(parts)
    cross = ts_recv_decreases(arr["ts_recv"])
    arr = arr[np.argsort(arr["ts_recv"], kind="stable")]
    outright = arr["instrument_class"] == b"F"
    _save(g.check_path(DEFS_FILE), arr)
    info = {
        "records": int(len(arr)),
        "outright_records": int(np.count_nonzero(outright)),
        "outright_instruments": int(len(np.unique(arr["instrument_id"][outright]))),
        "instruments": int(len(np.unique(arr["instrument_id"]))),
        "records_per_file": per_file,
        "ts_recv_decreases_within_files_all_roots": dec_file,
        "ts_recv_decreases_concatenated_before_sort": cross,
        "asset_zl_vs_raw_symbol_prefix_disagreements": other_symbol,
        "source_sha256": {f["month"]: f["sha256"] for f in g.source_entries("Z4")},
        "filter": "asset == 'ZL' (READING DataCoder36-2)",
        "fields": list(DEF_FIELDS),
        "written": datetime.now(UTC).isoformat(),
    }
    _write_json(g.check_path(DEFS_MANIFEST), info)
    g.check_path(DEFS_DONE).write_text(datetime.now(UTC).isoformat() + "\n", encoding="utf-8")
    _zl_definitions_cached.cache_clear()
    return info


@lru_cache(maxsize=1)
def _zl_definitions_cached() -> np.ndarray:
    path = g.check_path(DEFS_FILE)
    if not (g.check_path(DEFS_DONE).is_file() and path.is_file()):
        build_zl_definitions()
    info = json.loads(g.check_path(DEFS_MANIFEST).read_text(encoding="utf-8"))
    want = {f["month"]: f["sha256"] for f in g.source_entries("Z4")}
    if info.get("source_sha256") != want:
        raise g.GuardRefused(f"{DEFS_MANIFEST}: source sha256 differ from the discovery manifest")
    arr = np.load(path)
    if len(arr) != int(info["records"]) or tuple(arr.dtype.names) != DEF_FIELDS:
        raise g.GuardRefused(f"{path}: record count or fields differ from its manifest")
    g.check_records(arr["ts_recv"], arr["ts_event"], str(path))
    if ts_recv_decreases(arr["ts_recv"]):
        raise g.GuardRefused(f"{path}: not in ts_recv order")
    arr.setflags(write=False)
    return arr


def zl_definitions(cutoff_ns: int | None = None) -> np.ndarray:
    """The ZL definition records (asset "ZL") of the 39 Z4 files in ts_recv order (fields
    DEF_FIELDS), truncated at ts_recv <= cutoff_ns when given. Read-only."""
    return truncate(_zl_definitions_cached(), cutoff_ns)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["definitions"]:
        info = build_zl_definitions()
        print(
            {
                k: v
                for k, v in info.items()
                if k
                not in (
                    "records_per_file",
                    "source_sha256",
                    "fields",
                    "ts_recv_decreases_within_files_all_roots",
                )
            }
        )
        return 0
    if args == ["bars"]:
        for root in BAR_ROOTS:
            n = sum(build_bar_month(root, m)["records"] for m, _, _ in g.bar_files(root))
            print(f"{root}: 39 months, {n} bars")
        return 0
    print("usage: data36.py definitions | bars")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
