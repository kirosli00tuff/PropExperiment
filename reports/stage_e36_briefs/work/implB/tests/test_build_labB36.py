"""The label builder (build_labB36.date_task) on a synthetic date: the INTERFACE36 3.2 schema,
the 13:20 replay cutoff, resumability per (label, date), TB pending without sigma_ZL(D), a TB
rebuild when sigma changes, the sigma source rules, dry runs and excluded dates.

The calendar, the guard and data36's loader are replaced by stubs (no real data is read).
"""

from __future__ import annotations

import json
import sys
from datetime import date, time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_labB36 as bl  # noqa: E402
import labB36 as lb  # noqa: E402
import labB36_book as bk  # noqa: E402
import labB36_cal as cal  # noqa: E402

MBP1 = np.dtype([
    ("ts_recv", "<i8"), ("ts_event", "<i8"), ("rtype", "u1"), ("publisher_id", "<u2"),
    ("instrument_id", "<u4"), ("action", "u1"), ("side", "u1"), ("depth", "u1"),
    ("price", "<i8"), ("size", "<u4"), ("flags", "u1"), ("ts_in_delta", "<i4"),
    ("sequence", "<u4"), ("bid_px_00", "<i8"), ("ask_px_00", "<i8"), ("bid_sz_00", "<u4"),
    ("ask_sz_00", "<u4"), ("bid_ct_00", "<u4"), ("ask_ct_00", "<u4")])
DAY = date(2022, 10, 21)
S = lb.NS
TICK = 10_000_000
FRONT = 777
SHA = "abc123def456"
DTYPES = {"i": "int16", "t_ns": "int64", "entry_ok": "bool", "row_ok": "bool", "y": "int8",
          "n_long": "double", "n_short": "double", "w": "double", "span_end_ns": "int64",
          "long_made": "bool", "long_net": "double", "long_entry_ns": "int64",
          "long_exit_ns": "int64", "long_flags": "int16", "short_made": "bool",
          "short_net": "double", "short_entry_ns": "int64", "short_exit_ns": "int64",
          "short_flags": "int16", "mid_move": "double"}


def at(hh: int, mm: int, sec: float = 0.0) -> int:
    return lb.ct_ns(DAY, time(hh, mm)) + int(round(sec * S))


def synthetic_records() -> np.ndarray:
    """A two-sided random-walk day 08:00-13:30 every 2.5 s, plus one record of another
    instrument (drop 3) and one F_BAD_TS_RECV record (drop 1)."""
    rng = np.random.default_rng(11)
    ts = np.arange(at(8, 0), at(13, 30), int(2.5 * S), dtype=np.int64)
    bid = 5000 + np.cumsum(rng.integers(-1, 2, len(ts)))
    out = np.zeros(len(ts) + 2, dtype=MBP1)
    out["ts_recv"][:len(ts)] = ts
    out["bid_px_00"][:len(ts)] = bid * TICK
    out["ask_px_00"][:len(ts)] = (bid + 1) * TICK
    out["instrument_id"][:len(ts)] = FRONT
    out["flags"][:len(ts)] = bk.F_LAST
    out["action"][:] = ord("A")
    extra = [(at(9, 0, 0.1), FRONT + 1, bk.F_LAST), (at(9, 0, 0.2), FRONT,
                                                      bk.F_LAST | bk.F_BAD_TS_RECV)]
    for k, (t, iid, fl) in enumerate(extra, start=len(ts)):
        out[k]["ts_recv"], out[k]["instrument_id"], out[k]["flags"] = t, iid, fl
        out[k]["bid_px_00"], out[k]["ask_px_00"] = 4000 * TICK, 4001 * TICK
    out["ts_event"] = out["ts_recv"] - 1000
    out = out[np.argsort(out["ts_recv"], kind="stable")]
    return out


class Loader:
    def __init__(self) -> None:
        self.calls: list[tuple[date, int | None]] = []
        self.rec = synthetic_records()

    def load_zl_raw(self, d: date, cutoff_ns: int | None = None) -> np.ndarray:
        self.calls.append((d, cutoff_ns))
        r = self.rec
        return r if cutoff_ns is None else r[r["ts_recv"] <= cutoff_ns]


class Guard:
    __name__ = "guard36"

    @staticmethod
    def check_path(p: object) -> object:
        return p


@pytest.fixture
def stubs(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Loader:
    loader = Loader()
    monkeypatch.setattr(cal, "data36", lambda: loader)
    monkeypatch.setattr(cal, "guard", lambda: Guard())
    monkeypatch.setattr(cal, "guard_name", lambda: "guard36")
    monkeypatch.setattr(cal, "zl_front", lambda d: FRONT)
    monkeypatch.setattr(cal, "zl_tick", lambda: (TICK, "test"))
    monkeypatch.setattr(cal, "exclusions", lambda: {})
    monkeypatch.setattr(cal, "releases", lambda: ({DAY: (at(11, 0),)}, {}))
    monkeypatch.setattr(cal, "limits", lambda d, iid: ((9000, 1000), ""))
    monkeypatch.setattr(bl, "FEATURES_ROOT", tmp_path / "features")
    return loader


def run(tmp_path: Path, labels: tuple[str, ...], sigma: str = "none", dry: bool = False
        ) -> dict:
    return bl.date_task(DAY.isoformat(), str(tmp_path / "out" / SHA), labels, sigma, dry, SHA)


def test_writes_interface_schema_with_cutoff_and_resumes(stubs: Loader, tmp_path: Path) -> None:
    info = run(tmp_path, ("F15", "F60"))
    out = tmp_path / "out" / SHA
    assert stubs.calls == [(DAY, lb.ct_ns(DAY, time(13, 20)) - 1)]  # E33:L16 replay end
    for label, n in (("F15", 263), ("F60", 218)):
        table = pq.read_table(out / label / f"{DAY}.parquet")
        assert table.column_names == list(lb.COLUMNS)
        assert {f.name: str(f.type) for f in table.schema} == DTYPES
        assert table.num_rows == n
        ex = json.loads((out / label / "_excl" / f"{DAY}.json").read_text())
        assert ex["code_sha12"] == SHA and ex["lt2_violations"] == {}
        assert ex["front_instrument_id"] == FRONT and ex["grid_minutes"] == n
    assert info["drops"]["rule3_not_front"] == 1 and info["drops"]["rule1_snapshot_or_bad_ts_recv"] == 1
    assert info["drops"]["dropped_total"] == 2
    assert json.loads((out / "_info" / f"{DAY}.json").read_text())["labels"].keys() == {
        "F15", "F60"}
    again = run(tmp_path, ("F15", "F60"))
    assert again.get("skipped_all_done") and len(stubs.calls) == 1  # nothing reloaded


def test_tb_pending_without_sigma_then_built_and_rebuilt_on_change(stubs: Loader,
                                                                   tmp_path: Path) -> None:
    out = tmp_path / "out" / SHA
    first = run(tmp_path, ("T15",), "none")
    assert first["labels_pending_sigma"] == ["T15"] and first.get("skipped_all_done")
    assert not (out / "T15").exists() and stubs.calls == []
    fx = tmp_path / "sigma.json"
    fx.write_text(json.dumps({DAY.isoformat(): 2.0}))
    built = run(tmp_path, ("T15",), f"fixture:{fx}")
    assert built["labels_pending_sigma"] == [] and "T15" in built["labels"]
    ex = json.loads((out / "T15" / "_excl" / f"{DAY}.json").read_text())
    assert ex["sigma_zl"] == 2.0 and ex["sigma_source"]["kind"] == "fixture"
    assert run(tmp_path, ("T15",), f"fixture:{fx}").get("skipped_all_done")
    fx.write_text(json.dumps({DAY.isoformat(): 3.0}))
    rebuilt = run(tmp_path, ("T15",), f"fixture:{fx}")
    assert "T15" in rebuilt["labels"]
    assert json.loads((out / "T15" / "_excl" / f"{DAY}.json").read_text())["sigma_zl"] == 3.0


def test_sigma_undefined_on_a_kept_date_stops(stubs: Loader, tmp_path: Path) -> None:
    fx = tmp_path / "sigma.json"
    fx.write_text(json.dumps({DAY.isoformat(): None}))
    with pytest.raises(lb.LabelStop, match="sigma_ZL"):
        run(tmp_path, ("T30",), f"fixture:{fx}")


def test_sigma_auto_takes_the_one_folder_and_refuses_two(stubs: Loader, tmp_path: Path) -> None:
    root = tmp_path / "features"
    (root / "aaa" / "_day").mkdir(parents=True)
    (root / "aaa" / "_day" / f"{DAY}.json").write_text(json.dumps({"sigma_zl": 4.5}))
    v, src = bl.sigma_for(DAY, "auto")
    assert v == 4.5 and src["kind"] == "implB_features_day" and len(src["sha256"]) == 64
    assert bl.sigma_for(date(2022, 10, 24), "auto") is None  # no json for that date: pending
    (root / "bbb" / "_day").mkdir(parents=True)
    (root / "bbb" / "_day" / f"{DAY}.json").write_text(json.dumps({"sigma_zl": 4.5}))
    with pytest.raises(RuntimeError, match="2 feature folders"):
        bl.sigma_for(DAY, "auto")
    assert bl.sigma_for(DAY, "features:bbb")[0] == 4.5
    with pytest.raises(ValueError, match="unknown"):
        bl.sigma_for(DAY, "newest")


def test_dry_run_writes_nothing(stubs: Loader, tmp_path: Path) -> None:
    info = run(tmp_path, ("F30",), dry=True)
    assert info["dry"] and info["labels"]["F30"]["counts"]["grid_minutes"] == 248
    assert not (tmp_path / "out").exists()


def test_excluded_date_every_flag_false(stubs: Loader, monkeypatch: pytest.MonkeyPatch,
                                        tmp_path: Path) -> None:
    monkeypatch.setattr(cal, "exclusions", lambda: {DAY: ("roll_day",)})
    fx = tmp_path / "sigma.json"
    fx.write_text(json.dumps({DAY.isoformat(): None}))  # undefined sigma: no stop when excluded
    info = run(tmp_path, ("F15", "T15"), f"fixture:{fx}")
    assert info["excluded"] and set(info["labels"]) == {"F15", "T15"}
    out = tmp_path / "out" / SHA
    for label in ("F15", "T15"):
        t = pq.read_table(out / label / f"{DAY}.parquet").to_pydict()
        for name in ("entry_ok", "row_ok", "long_made", "short_made"):
            assert not any(t[name]), name
        assert set(t["long_flags"]) == {0} and set(t["span_end_ns"]) == {-1}
