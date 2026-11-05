"""E.36 B3 agreement harness (protocol v1.1 P4 G5-G7; E.32 P4 G7 lines 393-394): pipeline A against
implementation B on the 20 B3 dates (reports/stage_e36_briefs/b3_dates.json, lead reading R-B3-1).

Families (INTERFACE36 3.1 and 3.2):
- labels: per (label, date), rows joined on i. Integer fields, booleans and classes exactly (i, t_ns, entry_ok,
  row_ok, y, span_end_ns, <side>_made, <side>_entry_ns, <side>_exit_ns, <side>_flags). Nets, weights and the
  reported mid move (n_long, n_short, <side>_net, w, mid_move) within G7's numeric tolerance,
  |a - b| <= max(1e-9 max(|a|, |b|), 1e-12), or both NaN (READING TestCoder-1); cells inside the tolerance but not
  bit-equal are counted separately. A row on one side only is a mismatch of column `__row__`.
- features: per date, rows joined on i: date and t_ns exactly, the 43 columns within G7 (NaN on both sides counts
  as agreement but every NaN cell is counted: G3 says an invalid feature is 0, never NaN).
- day: the feature builders' day statistics (_day/<D>.json): sigma_zl, sigma_zs, sigma_zm (G7, or both null), l13
  (null on both sides, or a, b_S, b_M, sd_e within G7 and n_dates exact), fronts (exact), segment (exact; a
  numbering-only difference is shown by a partition check over the compared dates).
- excl: the label builders' _excl/<D>.json counts on the fields both schemas carry (agreement only).
- schema and coverage: column names, order and dtypes against INTERFACE36 3.1/3.2; files per date.

RULES36 rule 4: for labels this script prints and saves ONLY agreement counts and mismatch locations (date, label,
i, column), never a label value. Feature and day-statistic values may be printed (features are allowed on real data):
up to --max-locs feature mismatches with both values go to the markdown, all of them to
DERIVED/b3/<run>_feature_mismatches.parquet.

Usage (repo root):
  nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b3/compare_b3.py --run r1 \
      [--families labels,excl,features,day] [--labels F15,F30,F60] [--a-labels DIR] [--b-labels DIR] \
      [--a-features DIR] [--b-features DIR] [--dates b3|D1,D2] [--day-dates b3|common] [--md PATH]
Without a DIR the newest complete tree is taken: a <sha12> folder with manifest.json, no SUPERSEDED.txt, holding
every requested file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
WORK = PIPE.parent
STAGE = WORK.parent
REPO = STAGE.parents[1]
IMPLB = WORK / "implB"
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import guard36 as g  # noqa: E402  (importing it blocks any later `import databento`)

DERIVED = g.DERIVED
B3_JSON = STAGE / "b3_dates.json"
RUNS_DIR = WORK / "b3_runs"
READ_GUARD: Callable[[Path], Path] = g.check_path  # tests replace it for tmp folders

LABELS = ("F15", "F30", "F60", "T15", "T30")
H = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}
FEATURE_COLS = tuple(
    [f"C_{k}" for k in (*range(1, 14), 15)]
    + [f"L1_{k}" for k in range(1, 9)]
    + [f"L2_{k}" for k in range(1, 10)]
    + [f"F10_{k}" for k in range(1, 13)]
)
assert len(FEATURE_COLS) == 43
FEATURE_SCHEMA = {"date": "object", "i": "int16", "t_ns": "int64", **{c: "float64" for c in FEATURE_COLS}}
SIDES = ("long", "short")
LABEL_SCHEMA = {
    "i": "int16", "t_ns": "int64", "entry_ok": "bool", "row_ok": "bool", "y": "int8",
    "n_long": "float64", "n_short": "float64", "w": "float64", "span_end_ns": "int64",
    **{f"{s}_{c}": dt for s in SIDES for c, dt in (
        ("made", "bool"), ("net", "float64"), ("entry_ns", "int64"), ("exit_ns", "int64"), ("flags", "int16"))},
    "mid_move": "float64",
}
assert len(LABEL_SCHEMA) == 20
# READING TestCoder-1: the brief's "nets and weights within 1e-9" read as G7's numeric rule (1e-9 relative, 1e-12
# absolute near 0); mid_move (a float of half ticks) is treated like a net. Bit-inexact agreements are counted.
LABEL_TOL_COLS = ("n_long", "n_short", "w", "long_net", "short_net", "mid_move")
LABEL_RULES = {c: ("g7" if c in LABEL_TOL_COLS else "exact") for c in LABEL_SCHEMA if c != "i"}
FEATURE_RULES = {"date": "exact", "t_ns": "exact", **{c: "g7" for c in FEATURE_COLS}}
REL, ABS = 1e-9, 1e-12
ROW_COL = "__row__"
DAY_FIELDS = ("sigma_zl", "sigma_zs", "sigma_zm", "l13", "fronts", "segment")
L13_FLOAT = ("a", "b_S", "b_M", "sd_e")
# _excl fields carried by both label builders: (name, A key path, B key path)
EXCL_MAP = (
    ("grid_minutes", ("grid_minutes",), ("grid_minutes",)),
    ("entry_minutes", ("entry_ok_minutes",), ("entry_minutes",)),
    ("rows_kept", ("rows_kept",), ("rows",)),
    ("excluded_date", ("excluded_date",), ("excluded_date",)),
    ("exclusion_reasons", ("exclusion_reasons",), ("exclusion_reasons",)),
    ("front_iid", ("front_iid",), ("front_instrument_id",)),
    ("first_entry_r4_vs_p14", ("entry_minutes_removed_first_rule", "r4_roll_calendar"),
     ("removed_first_entry_rule", "p14_excluded")),
    ("first_entry_r1_open", ("entry_minutes_removed_first_rule", "r1_open"), ("removed_first_entry_rule", "r1_open")),
    ("first_entry_r2_close", ("entry_minutes_removed_first_rule", "r2_close"),
     ("removed_first_entry_rule", "r2_close")),
    ("first_entry_r3_release", ("entry_minutes_removed_first_rule", "r3_release"),
     ("removed_first_entry_rule", "r3_release")),
    ("first_entry_book_at_t", ("entry_minutes_removed_first_rule", "r5_book_at_t"),
     ("removed_first_entry_rule", ("book_t", "mid_t"))),
    ("first_entry_r5_limit", ("entry_minutes_removed_first_rule", "r5_limit"),
     ("removed_first_entry_rule", "r5_limit")),
    *[(f"{s}_{k}", ("flag_counts", s, k), ("sim", s, k)) for s in SIDES for k in (
        "entry_fallback", "entry_not_made", "exit_fallback", "exit_last_touch_mark", "exit_limit_mark",
        "tb_entry_not_made")],
    *[(f"{s}_made", ("made_counts", s), ("sim", s, "made")) for s in SIDES],
)


# ---------------------------------------------------------------- cell rules (pure) --
def eq_exact(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Exact equality; for floats NaN == NaN counts as equal."""
    if a.dtype.kind == "f" or b.dtype.kind == "f":
        af, bf = a.astype(np.float64), b.astype(np.float64)
        return (af == bf) | (np.isnan(af) & np.isnan(bf))
    if a.dtype.kind in "OUS" or b.dtype.kind in "OUS":
        return np.array([str(x) == str(y) for x, y in zip(a, b)], dtype=bool)
    return np.asarray(a == b, dtype=bool)


def eq_g7(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """[quote removed: 16 words]"""
    af, bf = a.astype(np.float64), b.astype(np.float64)
    with np.errstate(invalid="ignore", over="ignore"):
        tol = np.maximum(REL * np.maximum(np.abs(af), np.abs(bf)), ABS)
        ok = np.abs(af - bf) <= tol
    return ok | (np.isnan(af) & np.isnan(bf)) | (np.isinf(af) & (af == bf))


def bit_equal(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return eq_exact(a, b)


@dataclass
class Tally:
    agree: dict[str, int] = field(default_factory=dict)
    disagree: dict[str, int] = field(default_factory=dict)
    inexact: dict[str, int] = field(default_factory=dict)  # within tolerance, not bit-equal
    rows: int = 0
    rows_with_mismatch: int = 0

    def add(self, col: str, ok: int, bad: int, inexact: int = 0) -> None:
        self.agree[col] = self.agree.get(col, 0) + ok
        self.disagree[col] = self.disagree.get(col, 0) + bad
        self.inexact[col] = self.inexact.get(col, 0) + inexact

    def merge(self, other: Tally) -> None:
        for col in set(other.agree) | set(other.disagree):
            self.add(col, other.agree.get(col, 0), other.disagree.get(col, 0), other.inexact.get(col, 0))
        self.rows += other.rows
        self.rows_with_mismatch += other.rows_with_mismatch

    @property
    def cells_disagree(self) -> int:
        return sum(self.disagree.values())


def compare_frames(a: pd.DataFrame, b: pd.DataFrame, rules: dict[str, str], key: str = "i"
                   ) -> tuple[Tally, list[dict]]:
    """Join on key and apply each column's rule ('exact' or 'g7'). Returns the tally and the mismatching cells as
    dicts {key, column, a, b} (raw values; the caller decides whether values may be kept)."""
    for name, df in (("A", a), ("B", b)):
        if key not in df.columns:
            raise ValueError(f"side {name}: no key column {key}")
        if df[key].duplicated().any():
            raise ValueError(f"side {name}: duplicate {key}")
    tally, cells = Tally(), []
    ka, kb = set(a[key].astype(np.int64).tolist()), set(b[key].astype(np.int64).tolist())
    for k in sorted(ka - kb):
        cells.append({key: int(k), "column": ROW_COL, "a": "present", "b": "absent"})
    for k in sorted(kb - ka):
        cells.append({key: int(k), "column": ROW_COL, "a": "absent", "b": "present"})
    tally.add(ROW_COL, len(ka & kb), len(ka ^ kb))
    a2, b2 = a.copy(), b.copy()
    a2[key] = a2[key].astype(np.int64)
    b2[key] = b2[key].astype(np.int64)
    m = a2.merge(b2, on=key, how="inner", suffixes=("_a", "_b"))
    tally.rows = len(m)
    bad_any = np.zeros(len(m), dtype=bool)
    keys = m[key].to_numpy()
    for col, rule in rules.items():
        ca, cb = f"{col}_a", f"{col}_b"
        if ca not in m.columns or cb not in m.columns:
            tally.add(col, 0, len(m))
            side = "A" if ca not in m.columns else "B"
            cells.append({key: -1, "column": col, "a": f"column missing on {side}", "b": ""})
            bad_any[:] = True
            continue
        va, vb = m[ca].to_numpy(), m[cb].to_numpy()
        ok = eq_g7(va, vb) if rule == "g7" else eq_exact(va, vb)
        inexact = int((ok & ~bit_equal(va, vb)).sum()) if rule == "g7" else 0
        tally.add(col, int(ok.sum()), int((~ok).sum()), inexact)
        bad_any |= ~ok
        for j in np.flatnonzero(~ok):
            cells.append({key: int(keys[j]), "column": col, "a": va[j], "b": vb[j]})
    tally.rows_with_mismatch = int(bad_any.sum()) + len(ka ^ kb)
    return tally, cells


def schema_notes(df: pd.DataFrame, schema: dict[str, str]) -> list[str]:
    """Column names, order and dtypes against the INTERFACE36 schema (notes; empty when exact)."""
    notes = []
    cols = list(df.columns)
    if cols != list(schema):
        missing = [c for c in schema if c not in cols]
        extra = [c for c in cols if c not in schema]
        notes.append(f"columns differ (missing {missing}, extra {extra}, order "
                     f"[quote removed: 23 words]")
    for c, want in schema.items():
        if c in df.columns:
            got = str(df[c].dtype)
            if want == "object":
                if not (got in ("object", "string", "str") or got.startswith("string")):
                    notes.append(f"{c} dtype {got} (want str)")
            elif got != want:
                notes.append(f"{c} dtype {got} (want {want})")
    return notes


# ---------------------------------------------------------------- day statistics --
def _num_status(a: Any, b: Any) -> str:
    if a is None and b is None:
        return "both null"
    if a is None or b is None:
        return "DISAGREE (one null)"
    return "agree" if bool(eq_g7(np.array([float(a)]), np.array([float(b)]))[0]) else "DISAGREE"


def _get_ci(d: dict, k: str) -> tuple[Any, bool]:
    """d[k]; else a case-insensitive match (flagged as a schema deviation)."""
    if k in d:
        return d[k], False
    for kk, v in d.items():
        if kk.lower() == k.lower():
            return v, True
    return None, True


def _l13_status(a: Any, b: Any) -> str:
    if a is None and b is None:
        return "both null"
    if a is None or b is None:
        return "DISAGREE (one null)"
    bad, schema = [], False
    for k in L13_FLOAT:
        va, sa = _get_ci(a, k)
        vb, sb = _get_ci(b, k)
        schema |= sa or sb
        if _num_status(va, vb) not in ("agree", "both null"):
            bad.append(k)
    na, sa = _get_ci(a, "n_dates")
    nb, sb = _get_ci(b, "n_dates")
    schema |= sa or sb
    if na != nb:
        bad.append("n_dates")
    s = "agree" if not bad else f"DISAGREE ({', '.join(bad)})"
    return s + (" [schema: key spelling]" if schema else "")


def _ids(v: Any) -> Any:
    if isinstance(v, (list, tuple)):
        return [int(x) for x in v]
    return None if v is None else int(v)


def _fronts_status(a: Any, b: Any) -> str:
    if a is None and b is None:
        return "both null"
    if not isinstance(a, dict) or not isinstance(b, dict):
        return "DISAGREE (type)"
    bad = [r for r in ("ZL", "ZS", "ZM") if _ids(a.get(r)) != _ids(b.get(r))]
    return "agree" if not bad else f"DISAGREE ({', '.join(bad)})"


def compare_day(a: dict | None, b: dict | None) -> dict[str, str]:
    """Status per day field for one date (values are feature-layer and may be shown)."""
    if a is None or b is None:
        return {f: "missing " + ("A" if a is None else "") + ("B" if b is None else "") for f in DAY_FIELDS}
    out: dict[str, str] = {}
    for f in ("sigma_zl", "sigma_zs", "sigma_zm"):
        if f not in a or f not in b:
            out[f] = "DISAGREE (key missing on " + ("A" if f not in a else "B") + ")"
        else:
            out[f] = _num_status(a[f], b[f])
    out["l13"] = _l13_status(a.get("l13"), b.get("l13")) if ("l13" in a and "l13" in b) else "DISAGREE (key missing)"
    out["fronts"] = _fronts_status(a.get("fronts"), b.get("fronts"))
    sa, sb = a.get("segment"), b.get("segment")
    out["segment"] = "agree" if (sa is not None and sa == sb) else ("both null" if sa is None and sb is None
                                                                     else "DISAGREE")
    return out


def segment_partition_equal(pairs: list[tuple[Any, Any]]) -> bool:
    """[quote removed: 16 words]"""
    ab: dict[Any, Any] = {}
    ba: dict[Any, Any] = {}
    for sa, sb in pairs:
        if ab.setdefault(sa, sb) != sb or ba.setdefault(sb, sa) != sa:
            return False
    return True


# ---------------------------------------------------------------- _excl counts --
def _dig(d: Any, path: tuple) -> Any:
    cur = d
    for k in path:
        if isinstance(k, tuple):  # a sum of sibling keys
            if not isinstance(cur, dict) or any(x not in cur for x in k):
                return "<absent>"
            return sum(int(cur[x]) for x in k)
        if not isinstance(cur, dict) or k not in cur:
            return "<absent>"
        cur = cur[k]
    return cur


def compare_excl(a: dict, b: dict) -> dict[str, bool | None]:
    """True / False per mapped field; None when a side lacks the field."""
    out: dict[str, bool | None] = {}
    for name, pa, pb in EXCL_MAP:
        va, vb = _dig(a, pa), _dig(b, pb)
        if va == "<absent>" or vb == "<absent>":
            out[name] = None
        elif isinstance(va, list) or isinstance(vb, list):
            out[name] = sorted(map(str, va or [])) == sorted(map(str, vb or []))
        else:
            out[name] = va == vb
    return out


# ---------------------------------------------------------------- locating trees --
def _read_json(path: Path) -> dict:
    with open(READ_GUARD(path), encoding="utf-8") as fh:
        return json.load(fh)


def _read_parquet(path: Path) -> pd.DataFrame:
    return pd.read_parquet(READ_GUARD(path))


def tree_files(folder: Path, family: str, dates: list[str], labels: list[str]) -> list[Path]:
    if family == "labels":
        return [folder / lab / f"{d}.parquet" for lab in labels for d in dates]
    return [folder / f"{d}.parquet" for d in dates]


def find_tree(root: Path, family: str, dates: list[str], labels: list[str]) -> tuple[Path | None, list[str]]:
    """Newest complete code folder under root: manifest.json present, no SUPERSEDED.txt, every requested file
    present. Returns (folder or None, notes)."""
    notes: list[str] = []
    if (root / "manifest.json").exists():
        return root, notes
    if not root.exists():
        return None, [f"{root} does not exist"]
    cands = []
    for p in sorted(x for x in root.iterdir() if x.is_dir()):
        if not (p / "manifest.json").exists():
            continue
        if (p / "SUPERSEDED.txt").exists():
            notes.append(f"{p.name}: SUPERSEDED.txt, skipped")
            continue
        miss = [f for f in tree_files(p, family, dates, labels) if not f.exists()]
        if miss:
            notes.append(f"{p.name}: incomplete ({len(miss)} files missing), skipped")
            continue
        cands.append(((p / "manifest.json").stat().st_mtime, p))
    if not cands:
        return None, notes + ["no complete folder"]
    cands.sort()
    if len(cands) > 1:
        notes.append(f"{len(cands)} complete folders; newest taken: {cands[-1][1].name}")
    return cands[-1][1], notes


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_info(folder: Path) -> dict:
    """code_sha12 from manifest.json, whether the folder name equals it, and how many listed code files on disk
    still have the listed sha256 (A lists repo-relative paths under code_files; B lists implB names under files)."""
    m = _read_json(folder / "manifest.json")
    files = m.get("code_files") or m.get("files") or m.get("feature_code") or {}
    same = differ = absent = 0
    for name, sha in files.items():
        cands = [REPO / name, IMPLB / name, PIPE / name]
        p = next((c for c in cands if c.exists()), None)
        if p is None:
            absent += 1
        elif _sha256(p) == sha:
            same += 1
        else:
            differ += 1
    sha12 = str(m.get("code_sha12", "?"))
    return {"folder": str(folder), "code_sha12": sha12, "folder_name_matches": folder.name == sha12,
            "code_files": len(files), "on_disk_same": same, "on_disk_changed": differ, "on_disk_absent": absent}


# ---------------------------------------------------------------- B3 dates --
def b3_dates(verify: bool = True) -> tuple[list[str], str]:
    obj = json.loads(B3_JSON.read_text(encoding="utf-8"))
    dates = list(obj["dates"])
    if len(dates) != 20 or len(set(dates)) != 20:
        raise SystemExit("b3_dates.json does not hold 20 distinct dates")
    if not verify:
        return dates, "b3_dates.json (rule not re-derived)"
    try:
        import cal36  # noqa: PLC0415

        oof = sorted(d.isoformat() for d in cal36.oof_dates())
        idx = sorted(int(k) for k in np.random.default_rng(20261029).choice(len(oof), size=20, replace=False))
        ok = len(oof) == 796 and [oof[k] for k in idx] == dates and idx == list(obj.get("idx", idx))
        return dates, f"b3_dates.json; rule re-derived from cal36.oof_dates(): {'equal' if ok else 'DIFFERS'}"
    except Exception as exc:  # noqa: BLE001  reported, never hidden
        return dates, f"b3_dates.json; rule not re-derived ({exc!r})"


# ---------------------------------------------------------------- families --
def compare_labels(a_root: Path, b_root: Path, dates: list[str], labels: list[str]) -> dict:
    per_label = {lab: Tally() for lab in labels}
    per_date: dict[tuple[str, str], tuple[int, int, int]] = {}
    locs: list[dict] = []
    notes: list[str] = []
    for lab in labels:
        for d in dates:
            pa, pb = a_root / lab / f"{d}.parquet", b_root / lab / f"{d}.parquet"
            if not pa.exists() or not pb.exists():
                notes.append(f"{lab} {d}: missing on " + ("A" if not pa.exists() else "B"))
                continue
            fa, fb = _read_parquet(pa), _read_parquet(pb)
            for side, df in (("A", fa), ("B", fb)):
                for n in schema_notes(df, LABEL_SCHEMA):
                    notes.append(f"{lab} {d} side {side}: {n}")
                want = 278 - H[lab]
                if len(df) != want:
                    notes.append(f"{lab} {d} side {side}: {len(df)} rows (want {want})")
            t, cells = compare_frames(fa, fb, LABEL_RULES)
            per_label[lab].merge(t)
            per_date[(lab, d)] = (t.rows, t.rows_with_mismatch, t.cells_disagree)
            # RULES36 rule 4: locations only, the values are dropped here
            locs.extend({"label": lab, "date": d, "i": int(c["i"]), "column": c["column"]} for c in cells)
    return {"per_label": per_label, "per_date": per_date, "locs": locs, "notes": notes}


def compare_excl_family(a_root: Path, b_root: Path, dates: list[str], labels: list[str]) -> dict:
    agree: dict[str, int] = {}
    disagree: dict[str, list[str]] = {}
    absent: dict[str, int] = {}
    notes: list[str] = []
    for lab in labels:
        for d in dates:
            pa, pb = a_root / lab / "_excl" / f"{d}.json", b_root / lab / "_excl" / f"{d}.json"
            if not pa.exists() or not pb.exists():
                notes.append(f"{lab} {d}: _excl missing on " + ("A" if not pa.exists() else "B"))
                continue
            for name, ok in compare_excl(_read_json(pa), _read_json(pb)).items():
                if ok is None:
                    absent[name] = absent.get(name, 0) + 1
                elif ok:
                    agree[name] = agree.get(name, 0) + 1
                else:
                    disagree.setdefault(name, []).append(f"{lab} {d}")
    return {"agree": agree, "disagree": disagree, "absent": absent, "notes": notes}


def compare_features(a_root: Path, b_root: Path, dates: list[str]) -> dict:
    tot = Tally()
    per_date: dict[str, tuple[int, int, int]] = {}
    nan_cells = {"A": 0, "B": 0}
    cells: list[dict] = []
    notes: list[str] = []
    for d in dates:
        pa, pb = a_root / f"{d}.parquet", b_root / f"{d}.parquet"
        if not pa.exists() or not pb.exists():
            notes.append(f"{d}: missing on " + ("A" if not pa.exists() else "B"))
            continue
        fa, fb = _read_parquet(pa), _read_parquet(pb)
        for side, df in (("A", fa), ("B", fb)):
            for n in schema_notes(df, FEATURE_SCHEMA):
                notes.append(f"{d} side {side}: {n}")
            cols = [c for c in FEATURE_COLS if c in df.columns]
            nan_cells[side] += int(np.isnan(df[cols].to_numpy(dtype=np.float64)).sum())
            if len(df) != 263:
                notes.append(f"{d} side {side}: {len(df)} rows (want 263)")
        t, c = compare_frames(fa, fb, FEATURE_RULES)
        tot.merge(t)
        per_date[d] = (t.rows, t.rows_with_mismatch, t.cells_disagree)
        cells.extend({"date": d, **x} for x in c)
    return {"total": tot, "per_date": per_date, "nan_cells": nan_cells, "cells": cells, "notes": notes}


def compare_day_family(a_root: Path, b_root: Path, dates: list[str]) -> dict:
    rows: list[dict] = []
    seg_pairs: list[tuple[Any, Any]] = []
    for d in dates:
        pa, pb = a_root / "_day" / f"{d}.json", b_root / "_day" / f"{d}.json"
        ja = _read_json(pa) if pa.exists() else None
        jb = _read_json(pb) if pb.exists() else None
        st = compare_day(ja, jb)
        vals = {}
        for f in ("sigma_zl", "sigma_zs", "sigma_zm", "segment"):
            vals[f] = (None if ja is None else ja.get(f), None if jb is None else jb.get(f))
        if ja is not None and jb is not None:
            seg_pairs.append((ja.get("segment"), jb.get("segment")))
        rows.append({"date": d, "status": st, "values": vals})
    return {"rows": rows, "partition_equal": segment_partition_equal(seg_pairs), "n_pairs": len(seg_pairs)}


# ---------------------------------------------------------------- report --
def _f(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, float):
        return f"{v:.12g}"
    return str(v)


def md_labels(lab: dict, max_locs: int) -> list[str]:
    labs = list(lab["per_label"])
    out = ["## Labels: agree / disagree cells per column (sum over dates)", "",
           "Tolerance: integer fields, booleans and y exactly; n_long, n_short, <side>_net, w, mid_move within G7 "
           "(READING TestCoder-1); `(k inexact)` = agreements within the tolerance that are not bit-equal.", "",
           "| column | " + " | ".join(labs) + " |", "|---|" + "---|" * len(labs)]
    for col in (ROW_COL, *LABEL_RULES):
        parts = []
        for x in labs:
            t = lab["per_label"][x]
            s = f"{t.agree.get(col, 0)} / {t.disagree.get(col, 0)}"
            if t.inexact.get(col, 0):
                s += f" ({t.inexact[col]} inexact)"
            parts.append(s)
        out.append(f"| {col} | " + " | ".join(parts) + " |")
    out.append("| rows joined / rows with any mismatch | " + " | ".join(
        f"{lab['per_label'][x].rows} / {lab['per_label'][x].rows_with_mismatch}" for x in labs) + " |")
    out += ["", "## Labels: per date (rows with any mismatch / disagreeing cells [rows joined])", "",
            "| date | " + " | ".join(labs) + " |", "|---|" + "---|" * len(labs)]
    for d in sorted({d for (_, d) in lab["per_date"]}):
        parts = []
        for x in labs:
            v = lab["per_date"].get((x, d))
            parts.append("n/a" if v is None else f"{v[1]} / {v[2]} [{v[0]}]")
        out.append(f"| {d} | " + " | ".join(parts) + " |")
    if lab["locs"]:
        out += ["", f"Mismatch locations (label, date, i, column; first {max_locs} of {len(lab['locs'])}; "
                "no values, RULES36 rule 4):", ""]
        out += [f"- {x['label']} {x['date']} i={x['i']} {x['column']}" for x in lab["locs"][:max_locs]]
    if lab["notes"]:
        out += ["", "Notes: " + "; ".join(lab["notes"])]
    return out + [""]


def md_excl(ex: dict) -> list[str]:
    out = ["## _excl count files: per mapped field, (label, date) pairs agreeing / disagreeing (no values)", "",
           "| field | agree | disagree | absent on a side |", "|---|---|---|---|"]
    for name, _, _ in EXCL_MAP:
        dis = ex["disagree"].get(name, [])
        out.append(f"| {name} | {ex['agree'].get(name, 0)} | {len(dis)}"
                   + (f" ({', '.join(dis[:5])}{'...' if len(dis) > 5 else ''})" if dis else "")
                   + f" | {ex['absent'].get(name, 0)} |")
    if ex["notes"]:
        out += ["", "Notes: " + "; ".join(ex["notes"])]
    return out + [""]


def md_features(ft: dict, max_locs: int) -> list[str]:
    t = ft["total"]
    out = ["## Features: agree / disagree cells per column (sum over dates; G7)", "",
           f"Rows joined {t.rows}; rows with any mismatch {t.rows_with_mismatch}; NaN cells A {ft['nan_cells']['A']}, "
           f"B {ft['nan_cells']['B']}.", "", "| column | agree | disagree | inexact (within G7) |", "|---|---|---|---|"]
    for col in (ROW_COL, *FEATURE_RULES):
        out.append(f"| {col} | {t.agree.get(col, 0)} | {t.disagree.get(col, 0)} | {t.inexact.get(col, 0)} |")
    out += ["", "| date | rows joined | rows with any mismatch | disagreeing cells |", "|---|---|---|---|"]
    out += [f"| {d} | {v[0]} | {v[1]} | {v[2]} |" for d, v in sorted(ft["per_date"].items())]
    if ft["cells"]:
        out += ["", f"First {max_locs} of {len(ft['cells'])} feature mismatches (date, i, column, A, B):", ""]
        out += [f"- {c['date']} i={c['i']} {c['column']}: A {_f(c['a'])} B {_f(c['b'])}"
                for c in ft["cells"][:max_locs]]
    if ft["notes"]:
        out += ["", "Notes: " + "; ".join(ft["notes"])]
    return out + [""]


def md_day(dy: dict) -> list[str]:
    out = ["## Day statistics (_day/<D>.json; feature-layer values may be shown)", "",
           f"Segment partition over the {dy['n_pairs']} compared dates: "
           f"{'equal' if dy['partition_equal'] else 'DIFFERS'}.", "",
           "| date | " + " | ".join(DAY_FIELDS) + " | sigma_zl A / B |", "|---|" + "---|" * (len(DAY_FIELDS) + 1)]
    for r in dy["rows"]:
        a, b = r["values"]["sigma_zl"]
        out.append(f"| {r['date']} | " + " | ".join(r["status"][f] for f in DAY_FIELDS) + f" | {_f(a)} / {_f(b)} |")
    return out + [""]


def run_compare(args: argparse.Namespace) -> dict:
    fams = {x.strip() for x in args.families.split(",") if x.strip()}
    labels = [x.strip() for x in args.labels.split(",") if x.strip()]
    if args.dates == "b3":
        dates, dates_note = b3_dates(verify=not args.no_verify_dates)
    else:
        dates, dates_note = [x.strip() for x in args.dates.split(",") if x.strip()], "given"
    res: dict[str, Any] = {"run": args.run, "dates": dates, "dates_note": dates_note, "labels": labels,
                           "trees": {}, "tree_notes": {}}

    def tree(name: str, explicit: str | None, default: Path, family: str) -> Path | None:
        root = Path(explicit) if explicit else default
        folder, notes = find_tree(root, family, dates, labels)
        res["tree_notes"][name] = notes
        if folder is not None:
            res["trees"][name] = manifest_info(folder)
        return folder

    if fams & {"labels", "excl"}:
        a_lab = tree("A labels", args.a_labels, DERIVED / "labels", "labels")
        b_lab = tree("B labels", args.b_labels, DERIVED / "implB" / "labels", "labels")
        if a_lab and b_lab:
            if "labels" in fams:
                res["labels_res"] = compare_labels(a_lab, b_lab, dates, labels)
            if "excl" in fams:
                res["excl_res"] = compare_excl_family(a_lab, b_lab, dates, labels)
    if fams & {"features", "day"}:
        a_ft = tree("A features", args.a_features, DERIVED / "features", "features")
        b_ft = tree("B features", args.b_features, DERIVED / "implB" / "features", "features")
        if a_ft and b_ft:
            if "features" in fams:
                res["features_res"] = compare_features(a_ft, b_ft, dates)
            if "day" in fams:
                if args.day_dates == "common":
                    da = {p.stem for p in (a_ft / "_day").glob("*.json")}
                    db = {p.stem for p in (b_ft / "_day").glob("*.json")}
                    ddates = sorted(da & db)
                    res["day_note"] = f"common _day dates: {len(ddates)} (A {len(da)}, B {len(db)})"
                else:
                    ddates = dates
                res["day_res"] = compare_day_family(a_ft, b_ft, ddates)
    return res


def write_outputs(res: dict, md_path: Path, out_dir: Path, max_locs: int) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    run = res["run"]
    lab = res.get("labels_res")
    if lab is not None:
        pd.DataFrame(lab["locs"], columns=["label", "date", "i", "column"]).to_parquet(
            out_dir / f"{run}_label_locations.parquet", index=False)
    ft = res.get("features_res")
    if ft is not None:
        cdf = pd.DataFrame([{**c, "a": _f(c["a"]), "b": _f(c["b"])} for c in ft["cells"]],
                           columns=["date", "i", "column", "a", "b"])
        cdf.to_parquet(out_dir / f"{run}_feature_mismatches.parquet", index=False)
    summary = {"run": run, "dates_note": res["dates_note"], "trees": res["trees"], "tree_notes": res["tree_notes"]}
    if lab is not None:
        summary["labels"] = {x: {"rows": t.rows, "rows_with_mismatch": t.rows_with_mismatch, "agree": t.agree,
                                 "disagree": t.disagree, "inexact": t.inexact} for x, t in lab["per_label"].items()}
    if ft is not None:
        t = ft["total"]
        summary["features"] = {"rows": t.rows, "rows_with_mismatch": t.rows_with_mismatch, "disagree": t.disagree,
                               "nan_cells": ft["nan_cells"]}
    (out_dir / f"{run}_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    L = [f"# B3 agreement run {run}: pipeline A vs implementation B", "",
         f"Written by TestCoder-OpusXHigh, {time.strftime('%Y-%m-%d %H:%M:%S %Z')}; script "
         "reports/stage_e36_briefs/work/pipeline/tests_b3/compare_b3.py. Labels: counts and locations only "
         "(RULES36 rule 4).", "",
         f"- dates ({len(res['dates'])}): {res['dates_note']}: " + ", ".join(res["dates"])]
    for name, info in res["trees"].items():
        L.append(f"- {name}: {info['folder']} (code_sha12 {info['code_sha12']}; folder name matches "
                 f"{info['folder_name_matches']}; listed code files {info['code_files']}: on disk same "
                 f"{info['on_disk_same']}, changed {info['on_disk_changed']}, absent {info['on_disk_absent']})")
    for name, notes in res["tree_notes"].items():
        if notes:
            L.append(f"- {name} tree notes: " + "; ".join(notes))
    if "day_note" in res:
        L.append(f"- {res['day_note']}")
    L.append("")
    if lab is not None:
        L += md_labels(lab, max_locs)
    if res.get("excl_res") is not None:
        L += md_excl(res["excl_res"])
    if ft is not None:
        L += md_features(ft, max_locs)
    if res.get("day_res") is not None:
        L += md_day(res["day_res"])
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(L) + "\n", encoding="utf-8")


def stdout_counts(res: dict) -> list[str]:
    """Counts only (labels: rows and disagreeing cells; never a value)."""
    lines = []
    lab = res.get("labels_res")
    if lab is not None:
        for x, t in lab["per_label"].items():
            bad = {c: n for c, n in t.disagree.items() if n}
            lines.append(f"labels {x}: rows {t.rows} rows_with_mismatch {t.rows_with_mismatch} "
                         f"cells_disagree {t.cells_disagree} columns_disagreeing {sorted(bad)}")
        if lab["notes"]:
            lines.append(f"labels notes: {len(lab['notes'])}")
    ex = res.get("excl_res")
    if ex is not None:
        lines.append(f"excl: fields with any disagreement {sorted(ex['disagree'])}")
    ft = res.get("features_res")
    if ft is not None:
        t = ft["total"]
        lines.append(f"features: rows {t.rows} rows_with_mismatch {t.rows_with_mismatch} "
                     f"cells_disagree {t.cells_disagree} nan A {ft['nan_cells']['A']} B {ft['nan_cells']['B']}")
    dy = res.get("day_res")
    if dy is not None:
        bad = sum(1 for r in dy["rows"] for s in r["status"].values() if not s.startswith(("agree", "both null")))
        lines.append(f"day: dates {len(dy['rows'])} fields not agreeing {bad} partition_equal {dy['partition_equal']}")
    for name, info in res["trees"].items():
        lines.append(f"{name}: {info['code_sha12']} (code on disk changed {info['on_disk_changed']}, "
                     f"absent {info['on_disk_absent']})")
    return lines


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--families", default="labels,excl,features,day")
    ap.add_argument("--labels", default=",".join(LABELS))
    ap.add_argument("--dates", default="b3")
    ap.add_argument("--day-dates", default="b3", choices=("b3", "common"))
    ap.add_argument("--a-labels")
    ap.add_argument("--b-labels")
    ap.add_argument("--a-features")
    ap.add_argument("--b-features")
    ap.add_argument("--md", default=None, help="default: work/b3_runs/<run>.md")
    ap.add_argument("--out-dir", default=str(DERIVED / "b3"))
    ap.add_argument("--max-locs", type=int, default=10)
    ap.add_argument("--no-verify-dates", action="store_true")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    t0 = time.time()
    res = run_compare(args)
    md = Path(args.md) if args.md else RUNS_DIR / f"{args.run}.md"
    write_outputs(res, md, Path(args.out_dir), args.max_locs)
    for line in stdout_counts(res):
        print(line, flush=True)
    print(f"md {md}; seconds {time.time() - t0:.1f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
