"""Tests of compare_b3.py on synthetic tables with planted mismatches it must catch (synthetic data only)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import compare_b3 as cb  # noqa: E402

D1, D2 = "2023-03-13", "2023-03-14"
NS, MIN = 1_000_000_000, 60_000_000_000
SENTINEL = 123.456789012  # a label value that must never reach stdout or the markdown


@pytest.fixture(autouse=True)
def _no_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cb, "READ_GUARD", lambda p: Path(p))


def label_frame(h: int, seed: int = 0) -> pd.DataFrame:
    n = 278 - h
    rng = np.random.default_rng(seed)
    i = np.arange(n, dtype=np.int16)
    t = 1_678_714_500 * NS + i.astype(np.int64) * MIN
    row_ok = rng.random(n) > 0.1
    nl = np.where(row_ok, rng.integers(-5, 5, n) - 0.88, np.nan)
    ns_ = np.where(row_ok, rng.integers(-5, 5, n) - 0.88, np.nan)
    y = np.where(~row_ok, 0, np.where(nl > 0, 1, np.where(ns_ > 0, -1, 0))).astype(np.int8)
    df = pd.DataFrame({
        "i": i, "t_ns": t, "entry_ok": row_ok.copy(), "row_ok": row_ok, "y": y, "n_long": nl, "n_short": ns_,
        "w": np.where(row_ok, rng.random(n), np.nan), "span_end_ns": np.where(row_ok, t + NS + h * MIN, -1),
    })
    for s, net in (("long", nl), ("short", ns_)):
        df[f"{s}_made"] = row_ok.copy()
        df[f"{s}_net"] = net.copy()
        df[f"{s}_entry_ns"] = np.where(row_ok, t + NS, -1).astype(np.int64)
        df[f"{s}_exit_ns"] = np.where(row_ok, t + NS + h * MIN, -1).astype(np.int64)
        df[f"{s}_flags"] = np.zeros(n, dtype=np.int16)
    df["mid_move"] = rng.integers(-20, 20, n) / 2.0
    df = df.astype(cb.LABEL_SCHEMA)
    return df[list(cb.LABEL_SCHEMA)]


def feature_frame(d: str, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = 263
    df = pd.DataFrame({"date": [d] * n, "i": np.arange(n, dtype=np.int16),
                       "t_ns": 1_678_714_500 * NS + np.arange(n, dtype=np.int64) * MIN})
    for c in cb.FEATURE_COLS:
        df[c] = rng.normal(size=n) * 3.0
    df["C_11"] = 1.0
    df["L1_1"] = 0.0
    return df


def write_tree(root: Path, sha: str, frames: dict[tuple[str, str], pd.DataFrame], excl: dict | None = None,
               superseded: bool = False) -> Path:
    folder = root / sha
    folder.mkdir(parents=True)
    (folder / "manifest.json").write_text(json.dumps({"code_sha12": sha, "files": {}}))
    if superseded:
        (folder / "SUPERSEDED.txt").write_text("x")
    for (lab, d), df in frames.items():
        p = folder / lab / f"{d}.parquet" if lab else folder / f"{d}.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(p, index=False)
        if excl is not None and lab:
            e = folder / lab / "_excl" / f"{d}.json"
            e.parent.mkdir(parents=True, exist_ok=True)
            e.write_text(json.dumps(excl[(lab, d)]))
    return folder


# ---------------------------------------------------------------- cell rules --
def test_eq_g7_boundaries() -> None:
    a = np.array([1e6, 1e6, 0.0, 0.0, np.nan, np.nan, np.inf, 1.0])
    b = np.array([1e6 + 5e-4, 1e6 + 2e-3, 5e-13, 2e-12, np.nan, 1.0, np.inf, np.nan])
    assert cb.eq_g7(a, b).tolist() == [True, False, True, False, True, False, True, False]


def test_eq_exact_nan_and_ints() -> None:
    assert cb.eq_exact(np.array([1.0, np.nan, 2.0]), np.array([1.0, np.nan, 2.0 + 1e-15])).tolist() == [
        True, True, False]
    assert cb.eq_exact(np.array([1, 2], dtype=np.int16), np.array([1, 3], dtype=np.int64)).tolist() == [True, False]


# ---------------------------------------------------------------- labels --
def planted_label_pair() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
    a = label_frame(15, seed=3)
    b = a.copy()
    ok = np.flatnonzero(a["row_ok"].to_numpy())
    r = [int(x) for x in ok[:12]]
    want: dict[str, int] = {}
    b.loc[r[0], "y"] = np.int8(1 - int(a.loc[r[0], "y"])) ; want["y"] = 1  # noqa: E702
    b.loc[r[1], "n_long"] = a.loc[r[1], "n_long"] + 1e-6 ; want["n_long"] = 1  # noqa: E702  outside 1e-9
    b.loc[r[2], "n_short"] = a.loc[r[2], "n_short"] * (1 + 1e-13)  # inside the tolerance (inexact)
    b.loc[r[3], "w"] = np.nan ; want["w"] = 1  # noqa: E702
    b.loc[r[4], "long_flags"] = np.int16(2) ; want["long_flags"] = 1  # noqa: E702
    b.loc[r[5], "t_ns"] = a.loc[r[5], "t_ns"] + 1 ; want["t_ns"] = 1  # noqa: E702
    b.loc[r[6], "entry_ok"] = not bool(a.loc[r[6], "entry_ok"]) ; want["entry_ok"] = 1  # noqa: E702
    b.loc[r[7], "span_end_ns"] = -1 ; want["span_end_ns"] = 1  # noqa: E702
    b.loc[r[8], "short_exit_ns"] = a.loc[r[8], "short_exit_ns"] + 1 ; want["short_exit_ns"] = 1  # noqa: E702
    b.loc[r[9], "mid_move"] = a.loc[r[9], "mid_move"] + 0.5 ; want["mid_move"] = 1  # noqa: E702
    a.loc[r[10], "long_net"] = SENTINEL
    b.loc[r[10], "long_net"] = SENTINEL + 1.0 ; want["long_net"] = 1  # noqa: E702
    b.loc[r[11], "short_made"] = not bool(a.loc[r[11], "short_made"]) ; want["short_made"] = 1  # noqa: E702
    b = b.drop(index=262).reset_index(drop=True) ; want[cb.ROW_COL] = 1  # noqa: E702  a row on A only
    return a, b, want


def test_compare_frames_catches_every_planted_label_mismatch() -> None:
    a, b, want = planted_label_pair()
    t, cells = cb.compare_frames(a, b, cb.LABEL_RULES)
    got = {c: n for c, n in t.disagree.items() if n}
    assert got == want
    assert t.inexact["n_short"] == 1 and t.disagree["n_short"] == 0
    assert t.rows == 262 and t.rows_with_mismatch == len(want)
    assert {c["column"] for c in cells} == set(want)


def test_identical_label_tables_agree_everywhere() -> None:
    a = label_frame(30, seed=5)
    t, cells = cb.compare_frames(a, a.copy(), cb.LABEL_RULES)
    assert t.cells_disagree == 0 and not cells and t.rows == 248


def test_label_family_reports_locations_without_values(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    a, b, want = planted_label_pair()
    a2, b2 = label_frame(30, seed=7), label_frame(30, seed=7)
    b2["i"] = b2["i"].astype(np.int32)  # schema deviation only: values still compared
    fa = {("F15", D1): a, ("F30", D1): a2}
    fb = {("F15", D1): b, ("F30", D1): b2}
    ex = {"grid_minutes": 263, "entry_ok_minutes": 250, "rows_kept": 240, "excluded_date": False,
          "exclusion_reasons": [], "front_iid": 7,
          "entry_minutes_removed_first_rule": {"r4_roll_calendar": 0, "r1_open": 0, "r2_close": 0, "r3_release": 13,
                                               "r5_book_at_t": 2, "r5_limit": 0},
          "flag_counts": {s: {k: 0 for k in ("entry_fallback", "entry_not_made", "exit_fallback",
                                             "exit_last_touch_mark", "exit_limit_mark", "tb_entry_not_made")}
                          for s in cb.SIDES}, "made_counts": {"long": 240, "short": 240}}
    exb = {"grid_minutes": 263, "entry_minutes": 250, "rows": 241, "excluded_date": False, "exclusion_reasons": [],
           "front_instrument_id": 7,
           "removed_first_entry_rule": {"p14_excluded": 0, "r1_open": 0, "r2_close": 0, "r3_release": 13,
                                        "book_t": 1, "mid_t": 1, "r5_limit": 0},
           "sim": {s: {**{k: 0 for k in ("entry_fallback", "entry_not_made", "exit_fallback", "exit_last_touch_mark",
                                         "exit_limit_mark", "tb_entry_not_made")}, "made": 240} for s in cb.SIDES}}
    ra = write_tree(tmp_path / "A", "aaaaaaaaaaaa", fa, {k: ex for k in fa})
    rb = tmp_path / "B"
    write_tree(rb, "bbbbbbbbbbb0", fb, superseded=True)
    write_tree(rb, "bbbbbbbbbbbb", fb, {k: exb for k in fb})
    md = tmp_path / "r0.md"
    rc = cb.main(["--run", "r0", "--families", "labels,excl", "--labels", "F15,F30", "--dates", D1,
                  "--a-labels", str(ra.parent), "--b-labels", str(rb), "--md", str(md),
                  "--out-dir", str(tmp_path / "out"), "--max-locs", "50"])
    assert rc == 0
    text = md.read_text()
    out = capsys.readouterr().out
    for blob in (text, out):
        assert "123.456" not in blob and "124.456" not in blob  # the sentinel value never appears
    assert "bbbbbbbbbbbb (code_sha12 bbbbbbbbbbbb" in text and "SUPERSEDED.txt, skipped" in text
    assert "i dtype int32 (want int16)" in text
    assert "labels F15: rows 262 rows_with_mismatch 12" in out and "labels F30: rows 248 rows_with_mismatch 0" in out
    locs = pd.read_parquet(tmp_path / "out" / "r0_label_locations.parquet")
    assert list(locs.columns) == ["label", "date", "i", "column"] and len(locs) == len(want)
    assert set(locs["column"]) == set(want)
    summ = json.loads((tmp_path / "out" / "r0_summary.json").read_text())
    assert summ["labels"]["F15"]["disagree"]["y"] == 1
    assert "123.456" not in json.dumps(summ)
    # excl: rows_kept differs (240 vs 241); book_at_t = book_t + mid_t agrees
    assert "excl: fields with any disagreement ['rows_kept']" in out


def test_missing_label_file_is_reported(tmp_path: Path) -> None:
    a = label_frame(15)
    ra = write_tree(tmp_path / "A", "a" * 12, {("F15", D1): a, ("F15", D2): a})
    rb = write_tree(tmp_path / "B", "b" * 12, {("F15", D1): a})
    res = cb.compare_labels(ra, rb, [D1, D2], ["F15"])
    assert res["notes"] == [f"F15 {D2}: missing on B"]
    assert res["per_label"]["F15"].cells_disagree == 0


def test_find_tree_takes_newest_complete(tmp_path: Path) -> None:
    a = label_frame(15)
    write_tree(tmp_path, "old000000000", {("F15", D1): a, ("F15", D2): a})
    write_tree(tmp_path, "partial00000", {("F15", D1): a})
    write_tree(tmp_path, "superseded00", {("F15", D1): a, ("F15", D2): a}, superseded=True)
    import os
    import time
    new = write_tree(tmp_path, "new000000000", {("F15", D1): a, ("F15", D2): a})
    later = time.time() + 5
    os.utime(new / "manifest.json", (later, later))
    folder, notes = cb.find_tree(tmp_path, "labels", [D1, D2], ["F15"])
    assert folder == new
    assert any("partial00000: incomplete" in n for n in notes)
    assert any("superseded00: SUPERSEDED.txt" in n for n in notes)


# ---------------------------------------------------------------- features --
def test_feature_family_catches_planted_mismatches(tmp_path: Path) -> None:
    a = feature_frame(D1)
    b = a.copy()
    b.loc[3, "C_3"] = a.loc[3, "C_3"] * (1 + 2e-9)  # outside 1e-9 relative
    b.loc[4, "C_4"] = a.loc[4, "C_4"] * (1 + 5e-10)  # inside (inexact)
    b.loc[5, "L1_1"] = 5e-13  # near 0: inside 1e-12 absolute
    b.loc[6, "L1_1"] = 2e-12  # near 0: outside
    b.loc[7, "F10_7"] = np.nan  # NaN on one side
    a.loc[8, "F10_8"] = np.nan
    b.loc[8, "F10_8"] = np.nan  # NaN on both: agreement, counted as NaN cells
    b.loc[9, "date"] = D2
    b = b[["date", "i", "t_ns", *reversed(cb.FEATURE_COLS)]]  # order differs: a schema note
    ra = write_tree(tmp_path / "A", "a" * 12, {("", D1): a})
    rb = write_tree(tmp_path / "B", "b" * 12, {("", D1): b})
    res = cb.compare_features(ra, rb, [D1])
    t = res["total"]
    assert {c: n for c, n in t.disagree.items() if n} == {"C_3": 1, "L1_1": 1, "F10_7": 1, "date": 1}
    assert t.inexact["C_4"] == 1 and t.inexact["L1_1"] == 1
    assert res["nan_cells"] == {"A": 1, "B": 2}
    assert any("order differs" in n for n in res["notes"])
    md = cb.md_features(res, 10)
    assert any("C_3: A" in line for line in md)  # feature values may be shown


# ---------------------------------------------------------------- day statistics --
def test_compare_day_fields() -> None:
    base = {"sigma_zl": 12.5, "sigma_zs": 3.0, "sigma_zm": None, "segment": 4,
            "fronts": {"ZL": 1, "ZS": [2], "ZM": [3]}, "l13": {"a": 1.0, "b_S": 0.2, "b_M": 0.3, "sd_e": 2.0,
                                                               "n_dates": 10}}
    same = json.loads(json.dumps(base))
    assert set(cb.compare_day(base, same).values()) <= {"agree", "both null"}
    other = json.loads(json.dumps(base))
    other["sigma_zl"] = 12.5 * (1 + 1e-12)  # inside G7
    other["sigma_zs"] = None
    other["l13"]["n_dates"] = 9
    other["fronts"]["ZS"] = [2, 5]
    other["segment"] = 5
    st = cb.compare_day(base, other)
    assert st["sigma_zl"] == "agree" and st["sigma_zs"].startswith("DISAGREE")
    assert st["l13"] == "DISAGREE (n_dates)" and st["fronts"] == "DISAGREE (ZS)" and st["segment"] == "DISAGREE"
    other2 = json.loads(json.dumps(base))
    other2["l13"] = None
    assert cb.compare_day(base, other2)["l13"] == "DISAGREE (one null)"
    other3 = json.loads(json.dumps(base))
    other3["l13"] = {"a": 1.0, "b_s": 0.2, "b_m": 0.3, "sd_e": 2.0, "n_dates": 10}
    assert cb.compare_day(base, other3)["l13"] == "agree [schema: key spelling]"
    assert cb.compare_day(base, None)["sigma_zl"] == "missing B"


def test_segment_partition() -> None:
    assert cb.segment_partition_equal([(0, 10), (0, 10), (1, 11)])
    assert not cb.segment_partition_equal([(0, 10), (1, 10)])
    assert not cb.segment_partition_equal([(0, 10), (0, 11)])


def test_day_family_from_files(tmp_path: Path) -> None:
    for side, seg in (("A", 0), ("B", 7)):
        p = tmp_path / side / "_day"
        p.mkdir(parents=True)
        for d in (D1, D2):
            (p / f"{d}.json").write_text(json.dumps({"sigma_zl": 10.0, "sigma_zs": 2.0, "sigma_zm": 1.0,
                                                     "segment": seg, "fronts": {"ZL": 1, "ZS": [2], "ZM": [3]},
                                                     "l13": None}))
    res = cb.compare_day_family(tmp_path / "A", tmp_path / "B", [D1, D2])
    assert res["partition_equal"] and all(r["status"]["segment"] == "DISAGREE" for r in res["rows"])
    assert all(r["status"]["sigma_zl"] == "agree" for r in res["rows"])


# ---------------------------------------------------------------- schema --
def test_schema_notes_exact_and_deviant() -> None:
    a = label_frame(60)
    assert cb.schema_notes(a, cb.LABEL_SCHEMA) == []
    bad = a.drop(columns=["mid_move"]).astype({"y": "int64"})
    notes = cb.schema_notes(bad, cb.LABEL_SCHEMA)
    assert any("missing ['mid_move']" in n for n in notes) and "y dtype int64 (want int8)" in notes
    assert cb.schema_notes(feature_frame(D1), cb.FEATURE_SCHEMA) == []
