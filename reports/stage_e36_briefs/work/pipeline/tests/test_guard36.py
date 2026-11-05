"""LT6 (protocol v1.1 P4.1, as E.32 P4.1): the E.36 data guard refuses every path and date class of
P1.2, one test per refused class, plus the allowed cases (P1.1 allowlist)."""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path

import numpy as np
import pytest

PIPELINE = Path(__file__).resolve().parents[1]
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import guard36 as g  # noqa: E402

Refused = g.GuardRefused
Z3_FIRST = "range=2020-11-30T220000Z_2020-12-31T220000Z.dbn.zst"


# ------------------------------------------------------------------ guard33's refused classes ----
def test_refuses_sealed_folder_whole() -> None:
    for p in (
        g.SEALED / "anything.dbn.zst.sealed",
        g.SEALED,
        g.SEALED_ROOT,
        g.SEALED_ROOT / "OTHER_seal" / "x.parquet",
    ):
        with pytest.raises(Refused, match="sealed soy test data"):
            g.check_path(p)
    with pytest.raises(Refused, match="sealed soy test data"):  # the resolved spelling
        g.check_path(g.SEALED_ROOT.resolve() / "SOY_test_v1" / "x")


def test_refuses_sealed_folder_through_a_symlink(tmp_path: Path) -> None:
    link = tmp_path / "innocent"
    link.symlink_to(g.SEALED_ROOT.resolve())
    with pytest.raises(Refused, match="sealed soy test data"):
        g.check_path(link / "SOY_test_v1" / "file.dbn.zst")


def test_refuses_original_location_of_a_sealed_file() -> None:
    data = json.loads(g.SEAL_MANIFEST.read_text(encoding="utf-8"))
    original = data["raw_files"][0]["original_path"]
    with pytest.raises(Refused, match="P1.2"):
        g.check_path(original)


@pytest.mark.parametrize("day", ["2017-05-01", "2019-03-05", "2020-11-30"])
def test_refuses_test_window_dates(day: str) -> None:
    with pytest.raises(Refused, match="soy test window"):
        g.check_date(day)


@pytest.mark.parametrize("day", ["2024-03-01", "2024-03-04", "2025-01-02"])
def test_refuses_dates_on_or_after_2024_03_01(day: str) -> None:
    with pytest.raises(Refused, match="on or after 2024-03-01"):
        g.check_date(day)


def test_refuses_dates_before_the_discovery_span_outside_the_window() -> None:
    with pytest.raises(Refused, match="outside the discovery span"):
        g.check_date("2016-06-01")


@pytest.mark.parametrize(
    "name",
    [
        "2019-03-05.parquet",
        "range=2020-10-31T210000Z_2020-11-30T220000Z.dbn.zst",
        "range=2017-03-31T210000Z_2017-04-30T210001Z.dbn.zst",
        "range=2020-11-01_2020-12-01.dbn.zst",
        "glbx-mdp3-2020-11-01_2020-12-31.dbn.zst",
        "ZL_2020-11-15_2020-12-15_abc123.parquet",
        "2020-11.npy",
    ],
)
def test_refuses_test_window_spans_read_from_file_names(name: str) -> None:
    with pytest.raises(Refused, match="soy test window"):
        g.check_path(g.DERIVED / "features" / "abc" / name)


def test_refuses_test_window_date_in_a_folder_name() -> None:
    with pytest.raises(Refused, match="soy test window"):
        g.check_path(g.DERIVED / "probes" / "2019-03-05" / "x.npy")


@pytest.mark.parametrize(
    "name",
    [
        "2024-03-01.npy",
        "range=2024-02-29T220000Z_2024-03-31T210000Z.dbn.zst",
        "range=2024-03-01_2024-04-01.dbn.zst",
        "2024-03.npy",
    ],
)
def test_refuses_post_cutoff_spans_read_from_file_names(name: str) -> None:
    with pytest.raises(Refused, match="on or after 2024-03-01"):
        g.check_path(g.DERIVED / "bars" / "ZL" / name)


def test_refuses_files_listed_in_derived_unsealed_tsv() -> None:
    lines = g.UNSEALED_TSV.read_text(encoding="utf-8").splitlines()[1:]
    listed = [ln.split("\t")[0] for ln in lines if ln.strip()]
    relative = next(p for p in listed if not p.startswith("/"))
    absolute = next(p for p in listed if p.startswith("/"))
    for p in (g.REPO / relative, absolute):
        with pytest.raises(Refused, match="derived_unsealed_files.tsv"):
            g.check_path(p)
    with pytest.raises(Refused, match="derived_unsealed_files.tsv"):
        g.check_path(Path(absolute).parent)  # a folder that holds a listed file


@pytest.mark.parametrize("rel", ["measure31", "measure31/2021-03-04/day.parquet", "stats31.json"])
def test_refuses_e31_runs(rel: str) -> None:
    with pytest.raises(Refused, match="E.31 measured outputs"):
        g.check_path(g.E31_RUNS / rel)


def test_check_request_refuses_a_span_that_meets_the_window() -> None:
    with pytest.raises(Refused, match="soy test window"):
        g.check_request(g.E33_SPLIT_ZL, "2017-01-03", "2021-01-04")
    with pytest.raises(Refused, match="P1.2"):
        g.check_request(g.E33_SPLIT_ZL, "2020-11-02", "2020-12-04")
    with pytest.raises(Refused, match="on or after 2024-03-01"):
        g.check_request(g.E33_SPLIT_ZL, "2024-02-01", "2024-03-04")
    with pytest.raises(Refused, match="bad request"):
        g.check_request(g.E33_SPLIT_ZL, "2021-02-01", "2021-01-04")


def test_check_records_refuses_records_outside_the_owned_window() -> None:
    ok = np.array([g.SEAL_END_NS, g.CUTOFF_NS - 1], dtype=np.int64)
    g.check_records(ok, ok, "edges")  # both edges allowed
    with pytest.raises(Refused, match="soy test window"):
        g.check_records(ok - 1, ok, "early")
    with pytest.raises(Refused, match="on or after 2024-03-01"):
        g.check_records(ok + 1, ok, "late recv")
    with pytest.raises(Refused, match="on or after 2024-03-01"):
        g.check_records(ok, ok + 1, "late event")


# ------------------------------------------------------------------ classes added for E.36 ----
def test_refuses_z1_and_z2_files_folders_and_manifest_copies() -> None:
    z2 = [f["path"] for f in g.discovery_manifest()["files"] if f["series"] == "Z2"]
    z1 = [f["path"] for f in g.discovery_manifest()["files"] if f["series"] == "Z1"]
    assert len(z1) == len(z2) == 39
    for p in (
        z1[5],
        z2[5],
        g.DISCOVERY_DIRS["Z1"],
        g.DISCOVERY_DIRS["Z2"],
        g.DISCOVERY_DIRS["Z1"] / "manifest.json",
        g.DISCOVERY_DIRS["Z2"] / "manifest.json",
        Path(z2[5]).resolve(),
    ):
        with pytest.raises(Refused, match="Z1/Z2 discovery series"):
            g.check_path(p)
    with pytest.raises(Refused, match="Z1/Z2 discovery series"):
        g.source_entries("Z2")


@pytest.mark.parametrize("rel", ["", "2021-03-04.npy", "2021-03.split.json"])
def test_refuses_e31_z1_split_store(rel: str) -> None:
    with pytest.raises(Refused, match="E.31 Z1 split store"):
        g.check_path(g.E31_Z1 / rel if rel else g.E31_Z1)


@pytest.mark.parametrize(
    "rel",
    [
        "",
        "split",
        "split/ZS",
        "split/ZS/2021-03-04.npy",
        "split/Z4/definitions_all.npy",
        "features",
        "features/0123456789ab/2021-03-04.parquet",
        "labels",
        "search",
        "search/E33-S5F15L001A",
        "proofs",
        "implB",
        "implB/features/x.parquet",
        "split/ZL_old",
        "split/ZLx/2021-03-04.npy",
    ],
)
def test_refuses_every_e33_path_but_the_zl_split(rel: str) -> None:
    with pytest.raises(Refused, match="E.33 outputs"):
        g.check_path(g.E33_DERIVED / rel if rel else g.E33_DERIVED)


@pytest.mark.parametrize("name", ["ZL_v_0_rolls.jsonl", "x"])
def test_refuses_rolls_files(name: str) -> None:
    for root in (g.ROLLS, g.ROLLS.resolve()):
        with pytest.raises(Refused, match="rolls files"):
            g.check_path(root / name)


def test_refuses_the_fred_csv() -> None:
    with pytest.raises(Refused, match="FRED soybean-oil csv"):
        g.check_path(g.FRED_CSV)


@pytest.mark.parametrize("p", [g.REPO / ".env", g.REPO / ".env.local", g.DERIVED / ".env"])
def test_refuses_env_files(p: Path) -> None:
    with pytest.raises(Refused, match=r"P1.2 \.env"):
        g.check_path(p)


@pytest.mark.parametrize(
    "rel", ["propexp_e99_unused", "propexp_e99_unused/model.pkl", "propexp_anything/x"]
)
def test_refuses_ml_caches(rel: str) -> None:
    with pytest.raises(Refused, match="ML caches"):
        g.check_path(g.CACHE / rel)
    with pytest.raises(
        Refused, match="P1.2"
    ):  # holds tsv-listed files: refused by that class first
        g.check_path(g.CACHE / "propexp_e12_phase1")


@pytest.mark.parametrize(
    "path",
    [
        g.OHLCV / "CL_v_0" / "range=2021-01-01_2021-02-01.dbn.zst",
        g.OHLCV / "HO_v_0" / "range=2021-01-01_2021-02-01.dbn.zst",
        g.OHLCV / "RB_v_0" / "range=2021-01-01_2021-02-01.dbn.zst",
        g.OHLCV / "ZC_v_0" / "range=2021-01-01_2021-02-01.dbn.zst",
        g.OHLCV / "ZL_v_0",  # the folder (other months' names)
        g.OHLCV / "ZL_v_0" / "manifest.json",
        g.OHLCV / "ZL_v_0" / "range=2021-01-01_2021-01-15.dbn.zst",
        g.VENDOR / "ohlcv-1d" / "ZL_v_0" / "range=2021-01-01_2021-02-01.dbn.zst",
        g.VENDOR / "mbp-1" / "ZM_v_0" / "range=2021-01-31T220000Z_2021-02-28T220000Z.dbn.zst",
        g.VENDOR / "mbo" / "ZL_v_0" / "range=2021-01-31T220000Z_2021-02-28T220000Z.dbn.zst",
        g.LARGE_DERIVED / "e31" / "Z2" / "2021-03-04.npy",
        g.LARGE_DERIVED / "e31" / "Z3" / "2021-03-04.npy",
        g.LARGE / "data" / "processed" / "x.parquet",
    ],
)
def test_refuses_other_market_data(path: Path) -> None:
    with pytest.raises(Refused, match="other market data"):
        g.check_path(path)


@pytest.mark.parametrize(
    "path",
    [
        g.REPO / "README.md",
        g.REPO / "data" / "processed" / "x.parquet",
        g.REPO / "reports" / "stage_e33_briefs" / "work" / "x.json",
    ],
)
def test_refuses_unlisted_files(path: Path) -> None:
    with pytest.raises(Refused, match="not on the E.36 allowlist"):
        g.check_path(path)


def test_refuses_a_bar_file_whose_sha256_differs(monkeypatch: pytest.MonkeyPatch) -> None:
    _, path, digest = g.bar_files("ZS")[3]
    monkeypatch.setattr(g, "_bar_sha", lambda: {path: "0" * 64})
    monkeypatch.setattr(g, "_VERIFIED", {})
    with pytest.raises(Refused, match="bar file sha256"):
        g.check_path(path)
    assert digest != "0" * 64


def test_refuses_a_changed_bar_list(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(g, "BAR_LIST_SHA256", "f" * 64)
    g._bar_list.cache_clear()
    try:
        with pytest.raises(Refused, match="pinned"):
            g._bar_list()
    finally:
        monkeypatch.undo()
        g._bar_list.cache_clear()
    assert len(g._bar_list()["ZL"]) == 39


def test_databento_import_is_blocked() -> None:
    assert sys.modules.get("databento", "absent") is None
    with pytest.raises(ImportError):
        __import__("databento")
    with pytest.raises(ImportError):
        __import__("databento.common")


def test_guard_refuses_to_load_after_databento(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "databento", types.ModuleType("databento"))  # a stand-in
    with pytest.raises(ImportError, match="already imported"):
        g._block_databento()
    monkeypatch.undo()
    assert sys.modules.get("databento", "absent") is None


def test_check_reference_pins_and_refuses_others() -> None:
    for ref in g.REFERENCE_FILES:
        g.check_reference(ref)
    with pytest.raises(Refused, match="reference data"):
        g.check_reference(g.PROGRAM_CALENDARS[1])


# ------------------------------------------------------------------ allowed ----
def test_allows_the_39_z3_and_39_z4_files_and_their_manifests() -> None:
    for series in ("Z3", "Z4"):
        files = g.source_entries(series)
        assert len(files) == 39
        for f in files:
            assert g.check_path(f["path"]) == Path(f["path"]).resolve()
        g.check_path(g.DISCOVERY_DIRS[series] / "manifest.json")
        g.check_path(g.DISCOVERY_DIRS[series])
    assert g.check_path(g.DISCOVERY_DIRS["Z3"] / Z3_FIRST).name == Z3_FIRST


def test_allows_the_117_listed_bar_files_after_their_sha256() -> None:
    n = 0
    for root in g.BAR_ROOTS:
        rows = g.bar_files(root)
        assert [m for m, _, _ in rows][0] == "2020-12" and rows[-1][0] == "2024-02"
        for _, path, digest in rows:
            assert g.check_path(path) == path
            assert g._VERIFIED[path] == digest
            n += 1
    assert n == 117


@pytest.mark.parametrize(
    "path",
    [
        g.E33_SPLIT_ZL,
        g.E33_SPLIT_ZL / "2020-12-01.npy",
        g.E33_SPLIT_ZL / "2024-02-29.npy",
        g.E33_SPLIT_ZL / "2021-03-04.DONE",
        g.E33_SPLIT_ZL / "split_manifest.json",
        g.DERIVED,
        g.DERIVED / "features" / "0123456789ab" / "_day" / "2022-06-30.json",
        g.DERIVED / "bars" / "ZS" / "2021-03.npy",
        g.DERIVED / "defs" / "zl_definitions.npy",
        *g.PROGRAM_CALENDARS,
        *g.REFERENCE_FILES,
    ],
)
def test_allows_the_zl_split_the_e36_tree_calendars_and_references(path: Path) -> None:
    g.check_path(path)


@pytest.mark.parametrize("day", ["2020-12-01", "2022-06-30", "2024-02-29"])
def test_allows_discovery_dates(day: str) -> None:
    assert g.check_date(day).isoformat() == day


def test_allows_a_discovery_request() -> None:
    g.check_request(g.E33_SPLIT_ZL / "2021-03-04.npy", "2020-12-01", "2024-02-29")


def test_verify_source_sha_on_a_z4_file() -> None:
    f = g.source_entries("Z4")[0]
    assert g.verify_source_sha(f["path"]) == Path(f["path"]).resolve()
    with pytest.raises(Refused):
        g.verify_source_sha(g.E33_SPLIT_ZL / "2021-03-04.npy")


def test_dry_check_refuses_all_thirteen_and_allows_the_control(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert g.main(["dry-check"]) == 0
    out = capsys.readouterr().out
    assert out.count("REFUSED (P1.2") == 12
    assert out.count("ModuleNotFoundError") == 1
    assert "NOT REFUSED" not in out and "WRONGLY REFUSED" not in out
    assert "dry-check: 13 of 13 refused; positive control allowed" in out
