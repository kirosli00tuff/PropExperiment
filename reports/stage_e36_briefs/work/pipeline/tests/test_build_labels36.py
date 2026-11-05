"""Unit tests for build_labels36 on synthetic MBP-1 days: the data36 and cal36 functions that read real files are
monkeypatched (cal36.ct_ns, cal36.grid_ns and data36.drop_masks are pure and stay real). No real data is read."""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_labels36 as bl  # noqa: E402
import cal36  # noqa: E402
import data36  # noqa: E402
import lab36 as lb  # noqa: E402

TICK = 10_000_000
FRONT = 7
DATES = ("2022-03-15", "2022-11-08")  # one CDT date, one CST date


def _records(d: str, seed: int) -> np.ndarray:
    """A synthetic ZL day: two-sided updates every 1-6 s from 08:00 to 13:30 CT on a random walk, one batch of a
    flagged record plus its F_LAST record at 10:00 CT, one record of another instrument, one dropped snapshot."""
    rng = np.random.default_rng(seed)
    rows = []
    t = cal36.ct_ns(d, "08:00:00")
    end = cal36.ct_ns(d, "13:30:00")
    mid = 5000
    bad_at = cal36.ct_ns(d, "10:00:00")
    while t < end:
        t += int(rng.integers(1, 7)) * lb.NS
        mid += int(rng.integers(-1, 2))
        rows.append((t, FRONT, ord("A"), lb.mb.F_LAST, mid, mid + 1))
    # one bad batch at 10:00:00.5 (a flagged record, then its F_LAST record); the next update makes the book good
    rows.append((bad_at + lb.NS // 2, FRONT, ord("C"), lb.mb.F_MAYBE_BAD_BOOK, 5000, 5001))
    rows.append((bad_at + lb.NS // 2, FRONT, ord("C"), lb.mb.F_LAST, 5000, 5001))
    rows.append((cal36.ct_ns(d, "09:00:00"), 99, ord("A"), lb.mb.F_LAST, 7000, 7001))
    rows.append((cal36.ct_ns(d, "09:00:01"), FRONT, ord("A"), lb.mb.F_LAST | lb.mb.F_SNAPSHOT, 4000, 4001))
    rows.sort(key=lambda r: r[0])  # stable: the flagged record stays before its F_LAST record
    arr = np.zeros(len(rows), dtype=data36.MBP1_SPLIT)
    for k, (ts, iid, act, fl, b, a) in enumerate(rows):
        arr["ts_recv"][k] = ts
        arr["ts_event"][k] = ts - 1000
        arr["instrument_id"][k] = iid
        arr["action"][k] = act
        arr["side"][k] = ord("N")
        arr["flags"][k] = fl
        arr["bid_px_00"][k] = b * TICK
        arr["ask_px_00"][k] = a * TICK
        arr["bid_sz_00"][k] = 5
        arr["ask_sz_00"][k] = 5
    return arr


@pytest.fixture
def fake_sources(monkeypatch, tmp_path):
    recs = {d: _records(d, k) for k, d in enumerate(DATES)}

    def load_zl_raw(d, cutoff_ns=None):
        arr = recs[str(d)]
        return arr if cutoff_ns is None else arr[arr["ts_recv"] <= cutoff_ns]

    def load_zl(d, cutoff_ns=None):
        return data36.drop_records(load_zl_raw(d, cutoff_ns), d, front=FRONT)

    state = {"excluded": set()}
    monkeypatch.setattr(data36, "load_zl_raw", load_zl_raw)
    monkeypatch.setattr(data36, "load_zl", load_zl)
    monkeypatch.setattr(cal36, "zl_front", lambda d: FRONT)
    monkeypatch.setattr(cal36, "tick", lambda root: TICK)
    monkeypatch.setattr(cal36, "limits", lambda d: (5450 * TICK, 4550 * TICK))
    monkeypatch.setattr(cal36, "releases", lambda d: [cal36.ct_ns(d, "11:00:00")])
    monkeypatch.setattr(
        cal36, "excluded", lambda d: (str(d) in state["excluded"], ("roll",) if str(d) in state["excluded"] else ())
    )
    monkeypatch.setattr(cal36, "oof_dates", lambda: [date.fromisoformat(x) for x in DATES])
    monkeypatch.setattr(bl.g, "check_path", lambda p: Path(p))
    monkeypatch.setattr(bl, "FEATURE_ROOT", tmp_path / "features")
    monkeypatch.setattr(bl.os, "nice", lambda inc: 10)
    return state


def _feature_day(tmp_path: Path, sha: str, sigma: dict[str, float | None]) -> None:
    folder = tmp_path / "features" / sha / "_day"
    folder.mkdir(parents=True, exist_ok=True)
    for d, s in sigma.items():
        (folder / f"{d}.json").write_text(json.dumps({"sigma_zl": s}))


def test_build_date_writes_the_interface_tables(fake_sources, tmp_path):
    out = tmp_path / "labels" / "abc"
    task = {"date": DATES[0], "labels": ["F15", "T30"], "out": str(out), "sigma": 2.5,
            "code_sha12": "abc", "sigma_source": "x"}
    res = bl.build_date(task)
    for label, n in (("F15", 263), ("T30", 248)):
        frame = pd.read_parquet(out / label / f"{DATES[0]}.parquet")
        assert tuple(frame.columns) == lb.COLUMNS and len(frame) == n
        for c in lb.COLUMNS:
            assert frame[c].dtype == np.dtype(lb.DTYPES[c]), c
        excl = json.loads((out / label / "_excl" / f"{DATES[0]}.json").read_text())
        done = json.loads((out / label / "_done" / f"{DATES[0]}.DONE").read_text())
        assert done["code_sha12"] == "abc" and done["rows_kept"] == int(frame["row_ok"].sum())
        assert done["sigma_source"] == ("x" if label == "T30" else None)
        # the batch with a flagged record at 10:00 is bad: spans over it are removed under r5_locked_span
        assert excl["rows_removed_first_rule"]["r5_locked_span"] > 0
        assert excl["rows_removed_first_rule"]["r3_release"] > 0
        assert excl["book_stats"]["bad_updates"] >= 1
        assert excl["book_stats"]["other_instrument_records"] == 0  # P1.2 rule 3 dropped it on load
        assert excl["load_counts"]["rule1_snapshot"] == 1 and excl["load_counts"]["rule3"] == 1
        assert excl["drop_report"]["front_records_dropped_rule1_or_2"] == 1
        assert excl["drop_report"]["of_which_f_last"] == 1
        assert excl["front_iid"] == FRONT
    assert set(res["labels"]) == {"F15", "T30"} and res["updates"] > 0


def test_build_date_excluded_date_writes_flags_false(fake_sources, tmp_path):
    fake_sources["excluded"].add(DATES[1])
    out = tmp_path / "labels" / "abc"
    bl.build_date({"date": DATES[1], "labels": ["T15"], "out": str(out), "sigma": None,
                   "code_sha12": "abc", "sigma_source": None})
    frame = pd.read_parquet(out / "T15" / f"{DATES[1]}.parquet")
    assert not frame["entry_ok"].any() and not frame["row_ok"].any()
    assert frame["mid_move"].notna().any()  # READING E33:L19
    excl = json.loads((out / "T15" / "_excl" / f"{DATES[1]}.json").read_text())
    assert excl["exclusion_reasons"] == ["roll"] and excl["rows_removed_first_rule"]["r4_roll_calendar"] == 263


def test_main_end_to_end_resumable_with_manifest(fake_sources, tmp_path, capsys):
    root = tmp_path / "labels"
    _feature_day(tmp_path, "featsha", {d: 3.0 for d in DATES})
    argv = ["--dates", "all", "--labels", "F15,F30,F60,T15,T30", "--processes", "1",
            "--features-sha", "featsha", "--out-root", str(root)]
    assert bl.main(argv) == 0
    sha12, shas = bl.code_identity()
    out = root / sha12
    manifest = json.loads((out / "manifest.json").read_text())
    assert manifest["code_sha12"] == sha12 and manifest["code_files"] == shas
    assert manifest["sigma_source"] == "features/featsha/_day" and manifest["fee_ticks"] == 0.880
    for label in lb.LABELS:
        for d in DATES:
            assert (out / label / f"{d}.parquet").exists()
    first = capsys.readouterr().out
    assert "to_do 2" in first
    assert bl.main(argv) == 0  # resumable: nothing left to do
    assert "to_do 0" in capsys.readouterr().out
    runs = sorted((out / "_runs").glob("run_*.json"))
    assert runs
    assert len(runs) == 2
    first_run = json.loads(runs[0].read_text())
    assert len(first_run["results"]) == 2 and json.loads(runs[1].read_text())["results"] == []
    assert "n_long" not in runs[0].read_text() and "net" not in first_run["results"][0]["labels"]["F15"]


def test_main_refuses_a_different_sigma_source_for_done_tb_labels(fake_sources, tmp_path):
    root = tmp_path / "labels"
    _feature_day(tmp_path, "s1", {d: 3.0 for d in DATES})
    _feature_day(tmp_path, "s2", {d: 3.0 for d in DATES})
    base = ["--dates", DATES[0], "--labels", "T15", "--processes", "1", "--out-root", str(root)]
    assert bl.main([*base, "--features-sha", "s1"]) == 0
    with pytest.raises(SystemExit):
        bl.main([*base, "--features-sha", "s2"])


def test_main_tb_needs_sigma_and_stops_on_null_sigma(fake_sources, tmp_path):
    root = tmp_path / "labels"
    with pytest.raises(SystemExit):
        bl.main(["--dates", DATES[0], "--labels", "T15", "--processes", "1", "--out-root", str(root)])
    _feature_day(tmp_path, "nullsig", {DATES[0]: None})
    with pytest.raises(lb.LabelError):  # READING E33:R-B3-D5
        bl.main(["--dates", DATES[0], "--labels", "T15", "--processes", "1", "--out-root", str(root),
                 "--features-sha", "nullsig"])
    # FH labels need no sigma
    assert bl.main(["--dates", DATES[0], "--labels", "F15", "--processes", "1", "--out-root", str(root)]) == 0


def test_sigma_override_is_probe_only(fake_sources, tmp_path):
    with pytest.raises(SystemExit):
        bl.main(["--dates", DATES[0], "--labels", "T15", "--sigma-override", "4.0", "--out-root", str(tmp_path)])
    assert bl.main(["--dates", DATES[0], "--labels", "T15", "--sigma-override", "4.0", "--probe",
                    "--processes", "1", "--out-root", str(tmp_path / "probe")]) == 0


def test_main_rejects_non_oof_dates_unknown_labels_and_too_many_processes(fake_sources, tmp_path):
    with pytest.raises(SystemExit):
        bl.main(["--dates", "2020-12-01", "--labels", "F15", "--out-root", str(tmp_path)])
    with pytest.raises(SystemExit):
        bl.main(["--dates", DATES[0], "--labels", "F05", "--out-root", str(tmp_path)])
    with pytest.raises(SystemExit):
        bl.main(["--dates", DATES[0], "--labels", "F15", "--processes", "99", "--out-root", str(tmp_path)])


def test_check_grid_uses_cal36_grid_ns():
    d = DATES[1]
    dy = lb.DayInputs(date=d, t0_ns=cal36.ct_ns(d, "08:35:00"), close_ns=cal36.ct_ns(d, "13:13:00"),
                      session_end_ns=cal36.ct_ns(d, "13:20:00"), releases=(), limits=None, tick=TICK,
                      excluded=False)
    for h in (15, 30, 60):
        bl.check_grid(d, dy, h)
    bad = lb.DayInputs(date=d, t0_ns=cal36.ct_ns(d, "08:36:00"), close_ns=cal36.ct_ns(d, "13:14:00"),
                       session_end_ns=cal36.ct_ns(d, "13:21:00"), releases=(), limits=None, tick=TICK,
                       excluded=False)
    with pytest.raises(lb.LabelError):
        bl.check_grid(d, bad, 15)


def test_code_identity_changes_with_any_code_file(tmp_path, monkeypatch):
    a, b = tmp_path / "a.py", tmp_path / "b.py"
    a.write_text("x = 1\n")
    b.write_text("y = 2\n")
    monkeypatch.setattr(bl, "REPO", tmp_path)
    s1, shas = bl.code_identity((a, b))
    assert set(shas) == {"a.py", "b.py"} and len(s1) == 12
    b.write_text("y = 3\n")
    assert bl.code_identity((a, b))[0] != s1


def test_code_files_cover_the_label_path():
    names = {p.name for p in bl.CODE_FILES}
    assert {"lab36.py", "build_labels36.py", "cal36.py", "data36.py", "guard36.py", "mbo_book31.py"} <= names
    assert all(p.exists() for p in bl.CODE_FILES)


def test_lower_priority_never_lowers_niceness(monkeypatch):
    calls = []

    def fake_nice(inc):
        calls.append(inc)
        return 15 if inc == 0 else 15 + inc

    monkeypatch.setattr(bl.os, "nice", fake_nice)
    assert bl.lower_priority(10) == 15 and calls == [0]


def test_excluded_and_nonexcluded_dates_mid_move_nan_only_where_undefined(fake_sources, tmp_path):
    out = tmp_path / "labels" / "abc"
    bl.build_date({"date": DATES[0], "labels": ["F60"], "out": str(out), "sigma": None,
                   "code_sha12": "abc", "sigma_source": None})
    frame = pd.read_parquet(out / "F60" / f"{DATES[0]}.parquet")
    assert frame["mid_move"].notna().sum() > 200
    assert all(math.isnan(x) for x in frame.loc[~frame["row_ok"], "n_long"])
