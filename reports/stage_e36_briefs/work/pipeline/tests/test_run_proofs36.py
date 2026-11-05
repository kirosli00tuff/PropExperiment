"""Tests for run_proofs36's guards, run-once manifest and summary (no search is run here; the smoke run is logged in
work/ProofCoder_readings.md).

Run: uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_run_proofs36.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import run_proofs36 as rp  # noqa: E402


def test_seeds_ids_and_thresholds():
    assert rp.parse_seeds("1-20,101-120") == list(range(1, 21)) + list(range(101, 121))
    assert rp.parse_seeds("9001") == [9001]
    order = rp.parse_seeds(rp.DEFAULT_SEED_ORDER)
    assert order[:4] == [1, 101, 2, 102] and sorted(order) == sorted(rp.PRODUCTION_SEEDS) and len(order) == 40
    assert len(rp.IDS) == 20 and rp.IDS[0] == "E36-LF15L001A" and rp.IDS[10] == "E36-LT30L001A"
    assert rp.IDS[9] == "E36-LF15G3200" and rp.IDS[-1] == "E36-LT30G3200"
    assert rp.N_PROOF == 1038 and rp.NULL_FAIL_AT == 2 and rp.PLANTED_PASS_AT == 14
    import search36
    assert all(search36.parse_config_id(c).set_name == "L" for c in rp.IDS)
    assert {search36.parse_config_id(c).label for c in rp.IDS} == {"F15", "T30"}


@pytest.mark.parametrize("argv", [
    ["--seeds", "1,9001"],                                   # production and test seeds mixed
    ["--seeds", "1-5"],                                      # a subset of the 40 production seeds
    ["--seeds", "1-20,101-120", "--n-oof", "100"],           # production seeds at reduced size
    ["--seeds", "1-20,101-120", "--n", "838"],               # production seeds at another N
    ["--seeds", "1-20,101-120", "--configs", "E36-LF15L001A"],   # production seeds on a subset of configurations
    ["--seeds", "1-20,101-120", "--kind", "null"],           # production seeds with a forced kind
    ["--seeds", "9001", "--kind", "null"],                   # test seeds without their own summary
    ["--seeds", "9001", "--kind", "null", "--summary", "/tmp/x.md"],   # test seeds in the production proofs dir
    ["--seeds", "9001", "--kind", "null", "--summary", "/tmp/x.md", "--proofs-dir", "/tmp/p",
     "--configs", "E36-LF60L001A"],                          # a configuration outside the proof set
])
def test_refusals(argv):
    with pytest.raises(SystemExit):
        rp.main(argv + ["--summary-only"])


def test_manifest_pins_code_and_settings(tmp_path):
    args = SimpleNamespace(n=1038, n_oof=50)
    rp.check_manifest(tmp_path, [9001], args)
    rp.check_manifest(tmp_path, [9001], args)                # same code: resume allowed
    man = json.loads((tmp_path / "run_manifest.json").read_text())
    assert len(man["starts"]) == 2 and "synth36.py" in man["code_sha256"]
    assert man["versions"]["lightgbm"] and man["versions"]["uv_lock_sha256"] and man["engine_pipeline_sha"]
    assert set(rp.HASHED) <= set(man["code_sha256"])
    for key in ("reports/stage_e32_briefs/protocol/p7_final.py", "screening/stage_e_verdict.py",
                "funnel/multiple_comparisons.py"):
        assert key in man["code_sha256"], key
    assert any(k.startswith("reports/stage_e31_briefs/work/pilot/") for k in man["code_sha256"])
    for key, val in (("code_sha256", "search36.py"), ("code_sha256", "screening/stage_e_verdict.py"),
                     ("versions", "sklearn"), ("versions", "uv_lock_sha256"),
                     ("generator_constants", "SPREAD_COUNTS")):
        bad = json.loads(json.dumps(man))
        bad[key][val] = "changed"
        (tmp_path / "run_manifest.json").write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            rp.check_manifest(tmp_path, [9001], args)
    for key, val in (("plant_beta", 0.123), ("n", 900), ("ids", ["E36-LF15L001A"])):
        bad = json.loads(json.dumps(man))
        bad[key] = val
        (tmp_path / "run_manifest.json").write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            rp.check_manifest(tmp_path, [9001], args)


def test_code_hashes_cover_the_engine_files():
    import search36
    names = set(rp.code_hashes())
    assert {p.name for p in search36.pipeline_files()} <= names
    assert {"synth36.py", "run_proofs36.py", "select36.py"} <= names


def test_finished_seed_is_never_rerun(tmp_path, monkeypatch):
    """A seed with selection.DONE is skipped without generating or searching (run once per pipeline hash)."""
    root = tmp_path / "seed9001"
    root.mkdir()
    (root / "selection.DONE").write_text("{}")
    called = []
    monkeypatch.setattr(rp.synth36, "write_seed", lambda *a, **k: called.append("synth"))
    monkeypatch.setattr(rp.subprocess, "call", lambda *a, **k: called.append("search") or 0)
    rp.run_seed(9001, "null", tmp_path, SimpleNamespace(n_oof=None, n=1038, max_procs=1, lgbm_threads=4))
    assert called == []


def test_search_failure_stops_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(rp.synth36, "write_seed", lambda *a, **k: {"seconds": 0.1})
    monkeypatch.setattr(rp.subprocess, "call", lambda *a, **k: 3)
    monkeypatch.setattr(rp, "wait_window", lambda: None)
    with pytest.raises(SystemExit):
        rp.run_seed(9001, "null", tmp_path, SimpleNamespace(n_oof=None, n=1038, max_procs=1, lgbm_threads=4))
    assert not (tmp_path / "seed9001" / "selection.DONE").exists()
    timing = json.loads((tmp_path / "seed9001" / "proof_timing.json").read_text())
    assert timing["search_runs"][0]["rc"] == 3


def _fake_seed(pdir, seed, tier_a, failed_cfgs, oracle=None):
    root = pdir / f"seed{seed}"
    configs = []
    for cid in rp.IDS:
        f = cid in failed_cfgs
        configs.append({"config": cid, "failed": f, "defined": not f, "constant": False if not f else None,
                        "sharpe": None if f else 0.01 * (seed % 7)})
        if f:
            b = root / "search" / cid
            b.mkdir(parents=True)
            (b / "stats.json").write_text(json.dumps({"failed": True, "errors": {"3": "x", "5": "y"}}))
    sel = {"configs": configs, "tier_a": tier_a, "best_config": rp.IDS[0], "best_sharpe": 0.01, "kind": "x",
           "funnel": {"in_order": {"G1": 1, "G1..G2": 0, "G1..G3": 0, "G1..G4": 0, "G1..G5": 0},
                      "alone": {"G1": 1, "G2": 0, "G3": 0, "G4": 0, "G5": 0}, "failed_configs": len(failed_cfgs)}}
    root.mkdir(parents=True, exist_ok=True)
    (root / "selection.json").write_text(json.dumps(sel))
    (root / "selection.DONE").write_text("{}")
    if oracle is not None:
        (root / "synth").mkdir(exist_ok=True)
        (root / "synth" / "oracle.json").write_text(json.dumps({"sharpe": oracle}))


def test_summary_reports_failed_fits_and_counts_them(tmp_path):
    _fake_seed(tmp_path, 1, [], [])
    _fake_seed(tmp_path, 2, [], ["E36-LF15G2050"])                 # empty Tier A but a failed configuration
    _fake_seed(tmp_path, 3, ["E36-LF15L001A"], [])
    _fake_seed(tmp_path, 101, ["E36-LF15L001A"], [], oracle=0.34)
    _fake_seed(tmp_path, 102, ["E36-LF15L001A"], ["E36-LT30G3200"], oracle=0.36)
    out = tmp_path / "s.md"
    js = rp.write_summary(tmp_path, out, [1, 2, 3], [101, 102])
    text = out.read_text()
    assert "| 2 | - | failed fits: 1 |" in text
    assert "[quote removed: 17 words]" \
        in text
    assert "seed 2: LF15G2050 folds [3, 5]" in text
    assert "pass count (Tier A non-empty and no failed configuration): 1" in text
    assert "Counting rule" in text and "run_proofs36.py that wrote this summary" in text and "N = 1038" in text
    on_disk = json.loads((tmp_path / "summary.json").read_text())
    assert on_disk["null"]["counted_against"] == 2 and on_disk["planted"]["pass_count"] == 1
    assert on_disk["planted"]["oracle_mean"] == pytest.approx(0.35)
    assert [r["oracle_sharpe"] for r in on_disk["planted"]["best_vs_oracle"]] == [0.34, 0.36]
    assert on_disk["seeds"]["2"]["failed"] == {"E36-LF15G2050": [3, 5]}
    assert js["null"]["centred_sharpe_sd"]["n_all"] == 59


def test_null_sharpe_sd():
    loaded = {s: {"sel": {"configs": [
        {"config": "A", "defined": True, "sharpe": 0.01 * s, "constant": False},
        {"config": "B", "defined": True, "sharpe": 0.0, "constant": True},
        {"config": "C", "defined": False, "sharpe": None, "constant": None}]}} for s in (1, 2, 3)}
    out = rp.null_sharpe_sd(loaded)
    assert out["n_all"] == 6 and out["n_live"] == 3 and out["n_constant"] == 3
    assert out["sd_live"] == pytest.approx(0.01 * (2 / 3) ** 0.5)
    assert out["sd_live_df"] == pytest.approx(out["sd_live"] * (3 / 2) ** 0.5)
    assert out["reference"] == pytest.approx(0.0354, abs=1e-4)
