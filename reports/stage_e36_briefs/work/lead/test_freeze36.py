"""Tests of freeze36.py (E.36 B7 pipeline freeze list), adapted from E.33's test_freeze33.py.

  uv run python -m pytest -q reports/stage_e36_briefs/work/lead/test_freeze36.py

Unit tests run on temporary trees; the integration tests measure the real pipeline (a child interpreter imports
pipeline/*.py and runs the four read-only probes, about 10 s a build; the derived-inputs enumeration adds about 30 s,
because guard36 checks each listed bar file's sha256) and read market data only through guard36's path checks, printing
nothing from it.
"""
from __future__ import annotations

import ast
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import freeze36 as fz  # noqa: E402

sys.path.insert(0, str(fz.PIPE))  # guard36 / cal36 for the guard and derived-inputs tests (as in the child)

ENV = {"python": "3.12.13", "numpy": "2.5.3", "pandas": "3.0.5", "pyarrow": "25.0.1", "scikit-learn": "1.9.1",
       "lightgbm": "4.7.0", "scipy": "1.18.1"}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _tree(tmp: Path, files: dict[str, bytes]) -> dict[str, str]:
    for name, data in files.items():
        (tmp / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp / name).write_bytes(data)
    return {name: _sha(data) for name, data in files.items()}


# ----------------------------------------------------------------------------------------------- format
def test_render_parse_round_trip_keeps_sections_and_sorts_paths():
    sections = {"pipeline": {"b/z.py": "1" * 64, "a/y.csv": "2" * 64},
                "verification evidence": {"t/test_x.py": "3" * 64}, "freeze tools": {}}
    text = fz.render(ENV, sections)
    env, parsed = fz.parse(text)
    assert env == ENV
    assert parsed["pipeline"] == sections["pipeline"]
    assert parsed["verification evidence"] == sections["verification evidence"]
    assert parsed["freeze tools"] == {}
    body = [ln for ln in text.splitlines() if not ln.startswith("#")]
    assert body == [f"{'2' * 64}  a/y.csv", f"{'1' * 64}  b/z.py", f"{'3' * 64}  t/test_x.py"]


def test_parse_rejects_malformed_and_duplicate_lines():
    with pytest.raises(ValueError, match="not a freeze-list line"):
        fz.parse("# section pipeline: x\nabc  path\n")
    with pytest.raises(ValueError, match="duplicate"):
        fz.parse(f"# section pipeline: x\n{'a' * 64}  p\n{'b' * 64}  p\n")
    with pytest.raises(ValueError, match="not a freeze-list line"):
        fz.parse(f"{'a' * 64}  p\n")  # a hash line before any section


def test_render_refuses_a_path_sha256sum_cannot_carry():
    with pytest.raises(ValueError, match="not representable"):
        fz.render(ENV, {"pipeline": {"bad\nname": "0" * 64}})


@pytest.mark.skipif(shutil.which("sha256sum") is None, reason="sha256sum not installed")
def test_rendered_file_checks_with_sha256sum(tmp_path):
    digests = _tree(tmp_path, {"a.py": b"x = 1\n", "d/b.json": b"{}\n"})
    (tmp_path / "list.sha256").write_text(fz.render(ENV, {"pipeline": digests}))
    run = subprocess.run(["sha256sum", "-c", "list.sha256"], cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


# ----------------------------------------------------------------------------------------------- verify
def test_verify_lines_reports_changed_missing_and_environment(tmp_path):
    digests = _tree(tmp_path, {"a.py": b"a\n", "b.csv": b"b\n", "t/test_a.py": b"t\n"})
    text = fz.render(ENV, {"pipeline": {"a.py": digests["a.py"], "b.csv": digests["b.csv"]},
                           "verification evidence": {"t/test_a.py": digests["t/test_a.py"]}})
    assert fz.verify_lines(text, tmp_path, ENV) == []

    (tmp_path / "a.py").write_bytes(b"a = 2\n")
    (tmp_path / "t/test_a.py").unlink()
    diffs = fz.verify_lines(text, tmp_path, dict(ENV, numpy="9.9.9"))

    assert "CHANGED pipeline: a.py" in diffs
    assert "MISSING verification evidence: t/test_a.py" in diffs
    assert "ENV numpy: frozen 2.5.3, now 9.9.9" in diffs
    assert not any("b.csv" in d for d in diffs)


def test_carried_lines_recheck_every_file_of_the_p10_4_list(tmp_path):
    d = _tree(tmp_path, {"proto.md": b"p\n", "methods.md": b"m\n"})
    carried = tmp_path / "list.sha256"
    carried.write_text(f"{d['proto.md']}  proto.md\n{d['methods.md']}  methods.md\n")
    text = fz.render(ENV, {"documents": {"list.sha256": _sha(carried.read_bytes())}})
    assert fz.carried_lines(text, tmp_path, carried) == []

    (tmp_path / "methods.md").write_bytes(b"m2\n")
    (tmp_path / "proto.md").unlink()
    diffs = fz.carried_lines(text, tmp_path, carried)

    assert "CARRIED CHANGED (list.sha256): methods.md" in diffs
    assert "CARRIED MISSING (list.sha256): proto.md" in diffs
    assert fz.carried_lines(fz.render(ENV, {"documents": {}}), tmp_path, carried) == \
        ["CARRIED list.sha256: not in the documents section"]


def test_refuse_overwrite_keeps_an_existing_list(tmp_path, capsys):
    out = tmp_path / "freeze.sha256"
    assert not fz.refuse_overwrite(out, overwrite=False)
    out.write_text("x")
    assert fz.refuse_overwrite(out, overwrite=False) and "refused" in capsys.readouterr().out
    assert not fz.refuse_overwrite(out, overwrite=True)
    assert fz.main(["build", "--out", str(out), "--inputs", str(out)]) == 1 and out.read_text() == "x"


# ----------------------------------------------------------------------------------------------- check-proofs
def _proof_repo(tmp: Path) -> tuple[Path, Path, dict[str, str]]:
    pipe, p7 = tmp / "pipe", tmp / "p7"
    files = {"pipe/search36.py": b"import run_search36\nimport helper36\nimport numpy\n",
             "pipe/run_search36.py": b"import search36\n", "pipe/helper36.py": b"X = 1\n",
             "pipe/select36.py": b"Y = 2\n", "p7/p7_final.py": b"Z = 3\n", "screening/stage_e_verdict.py": b"V = 4\n",
             "uv.lock": b"lock\n"}
    return pipe, p7, _tree(tmp, files)


def _engine_sha(digests: dict[str, str], names: list[str]) -> str:
    """search36._pipeline_sha: name + NUL + raw digest over the sorted closure."""
    h = hashlib.sha256()
    for n in sorted(names):
        h.update(f"{n}.py".encode() + b"\0" + bytes.fromhex(digests[f"pipe/{n}.py"]))
    return h.hexdigest()


VERSIONS = {"python": "3.12.13", "numpy": "2.5.3", "pandas": "3.0.5", "pyarrow": "25.0.1", "sklearn": "1.9.1",
            "lightgbm": "4.7.0", "scipy": "1.18.1"}
CONSTANTS = {"n": 1038, "n_oof": None, "ids": ["E36-LF15L001A"], "plant_beta": 0.6224, "plant_feature": "F10_1",
             "generator_constants": {"FEE": 0.88, "SPREAD_SUPPORT": [1, 2]}}


def test_proof_lines_pass_when_manifest_and_list_agree(tmp_path):
    pipe, p7, d = _proof_repo(tmp_path)
    text = fz.render(ENV, {"pipeline": d})
    code = {"search36.py": d["pipe/search36.py"], "select36.py": d["pipe/select36.py"],  # pipeline/: by name
            "p7/p7_final.py": d["p7/p7_final.py"],                                      # elsewhere: repo path
            "screening/stage_e_verdict.py": d["screening/stage_e_verdict.py"]}
    manifest = {"code_sha256": code, "versions": dict(VERSIONS, uv_lock_sha256=d["uv.lock"]),
                "engine_pipeline_sha": _engine_sha(d, ["search36", "run_search36", "helper36"]), **CONSTANTS}

    lines, fails = fz.proof_lines(text, manifest, tmp_path, pipe, p7, constants_now=json.loads(json.dumps(CONSTANTS)))

    assert fails == [], lines
    assert any("screening/stage_e_verdict.py -> screening/stage_e_verdict.py" in ln for ln in lines)
    assert sum(ln.startswith("OK   constant") for ln in lines) == len(fz.PROOF_CONSTANT_KEYS)


def test_proof_lines_report_each_kind_of_difference(tmp_path):
    pipe, p7, d = _proof_repo(tmp_path)
    text = fz.render(dict(ENV, lightgbm="4.6.0"), {"pipeline": d})
    manifest = {"code_sha256": {"search36.py": "0" * 64, "gone36.py": "1" * 64, "funnel/gone.py": "4" * 64},
                "versions": dict(VERSIONS, uv_lock_sha256="2" * 64), "engine_pipeline_sha": "3" * 64,
                **dict(CONSTANTS, plant_beta=0.7)}
    now = dict(CONSTANTS, generator_constants={"FEE": 0.88, "SPREAD_SUPPORT": [1, 3]})
    del now["ids"]

    _lines, fails = fz.proof_lines(text, manifest, tmp_path, pipe, p7, constants_now=now)

    assert "manifest file search36.py: pipe/search36.py" in fails
    assert "manifest file gone36.py: missing" in fails
    assert "manifest file funnel/gone.py: missing" in fails
    assert "uv.lock" in fails and "env lightgbm" in fails and "engine_pipeline_sha" in fails
    assert {"constant plant_beta", "constant generator_constants", "constant ids"} <= set(fails)
    assert "constant n" not in fails and "constant n_oof" not in fails


def test_constants_code_lines_require_the_listed_bytes(tmp_path):
    d = _tree(tmp_path, {"pipe/synth36.py": b"A = 1\n", "pipe/run_proofs36.py": b"B = 2\n"})
    loaded = [str(tmp_path / "pipe/synth36.py"), str(tmp_path / "pipe/run_proofs36.py")]
    assert fz.constants_code_lines(loaded, d, tmp_path)[1] == []
    (tmp_path / "pipe/synth36.py").write_bytes(b"A = 2\n")
    fails = fz.constants_code_lines(loaded, {"pipe/synth36.py": d["pipe/synth36.py"]}, tmp_path)[1]
    assert fails == ["constants code pipe/run_proofs36.py: not in the pipeline section",
                     "constants code pipe/synth36.py: differs from its line"]


def test_unpinned_evidence_accepts_a_pinned_sha_or_an_old_clean_file_only():
    from datetime import datetime
    start = datetime(2026, 10, 29, 20, 6, tzinfo=fz.PT)
    before, after = datetime(2026, 10, 1, tzinfo=fz.PT), datetime(2026, 10, 29, 21, 0, tzinfo=fz.PT)
    pinned = {"pipe/guard36.py": f'X_SHA256 = "{"a" * 64}"'}
    assert fz.unpinned_evidence("a" * 64, after, start, "untracked", pinned)[0]
    assert fz.unpinned_evidence("b" * 64, before, start, "same as HEAD", pinned)[0]
    assert not fz.unpinned_evidence("b" * 64, after, start, "same as HEAD", pinned)[0]
    assert not fz.unpinned_evidence("b" * 64, before, start, "differs from HEAD", pinned)[0]
    assert not fz.unpinned_evidence("b" * 64, before, start, "untracked", pinned)[0]


# ----------------------------------------------------------------------------------------------- AST helpers
def test_static_import_targets_include_function_level_and_from_imports():
    tree = ast.parse("import a.b\nfrom c import d, e\ndef f():\n    import g\n    from .h import i\n")
    got = {name for name, _line in fz.static_import_targets(tree, "pkg")}
    assert {"a.b", "c", "c.d", "c.e", "g", "pkg.h", "pkg.h.i"} <= got


def test_dynamic_import_resolves_fstrings_from_literal_call_sites_only():
    lib = ast.parse("import importlib\ndef load(group):\n    name = f'data.calendars.{group}'\n"
                    "    return importlib.import_module(name)\n")
    caller = ast.parse("from lib import load\ndef grains():\n    return load('grains')\n")
    targets, unresolved, patterns = fz.dynamic_import_targets({"lib.py": lib, "caller.py": caller})
    assert [t for t, _ in targets] == ["data.calendars.grains"] and unresolved == [] and patterns == []

    other = ast.parse("def any_group(g):\n    return load(g)\n")
    targets, unresolved, patterns = fz.dynamic_import_targets({"lib.py": lib, "caller.py": caller,
                                                               "other.py": other})
    assert targets == [] and unresolved == []  # a non-literal call site: every module of the package
    assert [p for p, _ in patterns] == ["data.calendars.*"]

    opaque = ast.parse("import importlib\ndef f(x):\n    return importlib.import_module(x + 'y')\n")
    assert len(fz.dynamic_import_targets({"o.py": opaque})[1]) == 1  # neither literal nor pattern: reported


def test_safe_path_expr_allows_path_arithmetic_and_refuses_other_calls():
    ok = [ast.parse(s, mode="eval").body for s in ("str(P7_DIR)", "Path(__file__).resolve().parents[1] / 'x'")]
    bad = [ast.parse(s, mode="eval").body for s in ("os.system('x')", "open('f').read()", "str(f())")]
    assert all(fz.safe_path_expr(e) for e in ok)
    assert not any(fz.safe_path_expr(e) for e in bad)


def test_data_literals_skip_docstrings_and_turn_fstrings_into_patterns():
    tree = ast.parse('"""doc mentions x.json"""\nA = "cfg/a.json"\ndef f(d):\n    return f"{d}.parquet"\n')
    assert fz.data_literals(tree) == [(2, "cfg/a.json"), (4, "*.parquet")]


def test_top_level_names_skip_function_bodies():
    tree = ast.parse("[quote removed: 16 words]")
    assert fz.top_level_names(tree) == {"A", "B"}


def test_in_repo_excludes_the_environment_and_never_covers_sealed_and_credentials():
    repo = fz.REPO
    assert fz.in_repo(repo / "data" / "session.py")
    assert not fz.in_repo(repo / ".venv" / "lib" / "python3.12" / "site-packages" / "numpy" / "__init__.py")
    assert not fz.in_repo("/usr/lib/python3/x.py")
    assert fz.never("data/sealed/SOY_test_v1/x.sealed") and fz.never(".env") and fz.never("sub/.env")
    assert not fz.never("data/calendars/grains.py")


# ----------------------------------------------------------------------------------------------- assembly rules
def _measurement(**over) -> dict:
    m = {"loaded": {}, "opens": [], "constants": [], "literals": [], "sys_path_added": [], "unresolved_imports": [],
         "unresolved_dynamic": [], "libraries": [], "errors": []}
    m.update(over)
    return m


def test_assemble_constant_rules_owned_harness_state_refused_never_document():
    owned_file = fz.rel(fz.PIPE / "cal36.py")
    target = str(fz.REPO / "reports" / "stage_e28_briefs" / "A0_contract_stats.md")
    registry = str(fz.REPO / "ledger" / "trial_registrations.jsonl")
    m = _measurement(constants=[
        {"owner": "cal36.SOME_FILE", "file": owned_file, "path": target, "kind": "file", "refused": None},
        {"owner": "build_features36.PROTOCOL", "file": fz.rel(fz.PIPE / "build_features36.py"),
         "path": str(fz.PROTOCOL), "kind": "file", "refused": None},
        {"owner": "data.config.ACCESS_DOC_PATH", "file": "data/config.py", "path": str(fz.REPO / "docs/ACCESS.md"),
         "kind": "file", "refused": None},
        {"owner": "data.research_bars.X", "file": "data/research_bars.py", "path": str(fz.REPO / "pyproject.toml"),
         "kind": "file", "refused": "REFUSED (P1.2 soy test window): test"},
        {"owner": "screening.trial_registry.REGISTRY_PATH", "file": "screening/trial_registry.py", "path": registry,
         "kind": "file", "refused": None},
        {"owner": "data.config.ENV_FILE", "file": "data/config.py", "path": str(fz.REPO / ".env"), "kind": "file",
         "refused": None}])

    sections, rows, problems, _warnings = fz.assemble(m)

    assert any(p.startswith("unclassified path constant cal36.SOME_FILE") for p in problems)
    assert not any("build_features36.PROTOCOL" in p for p in problems)          # a documents file: hashed there
    assert any(r[0] == "constant-document" and r[1] == fz.rel(fz.PROTOCOL) for r in rows)
    assert fz.rel(fz.PROTOCOL) in sections["documents"] and fz.rel(fz.PROTOCOL) not in sections["pipeline"]
    assert "reports/stage_e28_briefs/A0_contract_stats.md" not in sections["pipeline"]
    assert "docs/ACCESS.md" in sections["pipeline"]                       # harness constant: hashed
    assert any(r[0] == "guard-refused" and r[1] == "pyproject.toml" for r in rows)
    assert any(r[0] == "state" and r[1] == "ledger/trial_registrations.jsonl" for r in rows)
    assert "ledger/trial_registrations.jsonl" not in sections["pipeline"]
    assert any(r[0] == "never" and r[1] == ".env" for r in rows) and ".env" not in sections["pipeline"]


def test_assemble_hashes_probe_reads_lists_writes_and_refuses_never_paths():
    read = str(fz.REPO / "reports" / "stage_e31_briefs" / "research" / "usda_releases.csv")
    written = str(fz.REPO / "reports" / "stage_e36_briefs" / "work" / "B5_proofs.md")
    m = _measurement(opens=[["probe p", read, "r"], ["probe p", written, "w"],
                            ["probe p", str(fz.REPO / ".env"), "r"]])

    sections, rows, problems, _warnings = fz.assemble(m)

    assert sections["pipeline"]["reports/stage_e31_briefs/research/usda_releases.csv"] == fz.sha256_file(Path(read))
    assert any(r[0] == "written" and r[1].endswith("B5_proofs.md") for r in rows)
    assert any(".env was opened" in p for p in problems)
    assert ".env" not in sections["pipeline"]


# ----------------------------------------------------------------------------------------------- derived inputs
def test_inputs_manifest_round_trip_verify_and_resume(tmp_path):
    a, b = tmp_path / "a.npy", tmp_path / "b.DONE"
    a.write_bytes(b"a" * 1000)
    b.write_bytes(b"{}")
    hashed = fz.hash_files([str(a), str(b)], jobs=2)
    text = fz.render_inputs(hashed)
    man = tmp_path / "inputs.sha256"
    man.write_text(text)

    assert fz.is_inputs_manifest(man) and "# files 2, bytes 1002" in text
    assert fz.parse(text)[1]["derived inputs"] == {str(a): _sha(b"a" * 1000), str(b): _sha(b"{}")}
    assert fz.verify_inputs(text, jobs=2) == []
    b.write_bytes(b"{1}")
    a.unlink()
    assert fz.verify_inputs(text, jobs=1) == [f"MISSING input: {a}", f"CHANGED input: {b}"]


def test_hash_files_resumes_from_its_cache_and_uses_one_process(tmp_path, monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_bytes(b"one")
    b.write_bytes(b"two")
    st = a.stat()
    cache = tmp_path / "cache.tsv"
    cache.write_text(f"{st.st_size}\t{st.st_mtime_ns}\t{'f' * 64}\t{a}\n")  # a finished in an earlier run
    seen = {}

    class Pool:
        def __init__(self, max_workers, initializer):
            seen["workers"] = max_workers

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def map(self, fn, items, chunksize):
            return map(fn, items)

    import concurrent.futures
    monkeypatch.setattr(concurrent.futures, "ProcessPoolExecutor", Pool)
    hashed = fz.hash_files([str(a), str(b)], jobs=8, cache=cache)

    assert hashed[str(a)] == (3, "f" * 64)          # taken from the cache, not re-read
    assert hashed[str(b)] == (3, _sha(b"two"))
    assert seen["workers"] == fz.MAX_HASH_JOBS == 1  # E.36 brief: ONE hashing process; --jobs 8 is capped
    assert fz.HASH_NICE == 10
    assert cache.read_text().count("\n") == 2       # b appended for the next resume


def test_derived_problems_stop_on_missing_or_refused_inputs():
    assert fz.derived_problems([]) == ["no derived inputs enumerated"]
    probs = fz.derived_problems([{"path": "/x", "exists": False, "refused": None},
                                 {"path": "/y", "exists": True, "refused": "REFUSED (P1.2 ...)"}])
    assert probs == ["derived input missing: /x", "derived input refused by guard36: /y: REFUSED (P1.2 ...)"]


def test_guard_refusal_uses_guard36():
    assert fz.guard_refusal(str(fz.REPO / "data" / "calendars" / "grains.py")) is None   # repo file, not market data
    fred = fz.REPO / "reports" / "stage_e20_briefs" / "pages" / "ZL" / "fred_PSOILUSDM.csv"
    assert "FRED soybean-oil csv" in (fz.guard_refusal(str(fred)) or "")
    sealed = fz.REPO / "data" / "sealed" / "SOY_test_v1" / "x"
    assert "sealed soy test data" in (fz.guard_refusal(str(sealed)) or "")
    e33_other = "/mnt/large-storage/market_data/PropExperiment/derived/e33/labels/x.npy"
    assert "E.33 outputs" in (fz.guard_refusal(e33_other) or "")


# ----------------------------------------------------------------------------------------------- the real pipeline
@pytest.fixture(scope="module")
def real_build():
    m = fz.measure(fz.pipeline_modules(), with_derived=True)
    sections, rows, problems, warnings = fz.assemble(m)
    text = fz.render(m["versions"], sections)
    return {"text": text, "rows": rows, "problems": problems, "warnings": warnings, "m": m,
            "sections": fz.parse(text)[1], "env": fz.parse(text)[0]}


# Pipeline-owned path constants the lead has not classified yet (the build stops on them). Empty since R-S5-F
# (lead session 5) classified the two B3 constants.
PENDING_LEAD_CLASSES: tuple[str, ...] = ()

REQUIRED_FILES = (  # code outside pipeline/ the search executes, the files it reads, prompt B7 / P5
    "screening/stage_e_verdict.py", "funnel/multiple_comparisons.py", "screening/trial_registry.py",
    "reports/stage_e32_briefs/protocol/p7_final.py", "reports/stage_e32_briefs/protocol/p7_thresholds.py",
    "reports/stage_e31_briefs/work/pilot/measure31.py", "reports/stage_e31_briefs/work/pilot/measure31_core.py",
    "reports/stage_e31_briefs/work/pilot/mbo_book31.py", "reports/stage_e31_briefs/work/pilot/kalgo31.py",
    "data/calendars/grains.py", "data/calendars/__init__.py", "data/session.py",
    "reports/stage_e31_briefs/research/usda_releases.csv", "reports/stage_e31_briefs/research/usda_releases_ext.csv",
    "reports/stage_e28_briefs/A2_firm_topstep.json", "reports/stage_e28_briefs/A3_econ.json",
    "reports/stage_e36_briefs/bar_files_e36.sha256", "docs/soy_test/SOY_TEST_MANIFEST.json",
    "reports/stage_e32_briefs/seal/derived_unsealed_files.tsv", "uv.lock", "pyproject.toml")


def test_real_build_stops_only_on_the_constants_pending_the_lead(real_build):
    assert [p for p in real_build["problems"] if not p.startswith("unclassified path constant")] == []
    owners = sorted(p.split()[3] for p in real_build["problems"] if p.startswith("unclassified path constant"))
    assert owners == sorted(PENDING_LEAD_CLASSES)


B3_REL = "reports/stage_e36_briefs/b3_dates.json"
LEDGER_REL = "ledger/databento_spend.jsonl"


def test_b3_constants_are_hashed_input_lines(real_build):
    assert fz.CONSTANT_CLASS["build_features36.B3_FILE"][0] == "input"
    assert fz.CONSTANT_CLASS["build_labels36.B3_DATES"][0] == "input"
    assert real_build["sections"]["pipeline"][B3_REL] == fz.sha256_file(fz.REPO / B3_REL)
    assert not any("B3_FILE" in p or "B3_DATES" in p for p in real_build["problems"])


def test_spend_ledger_is_state_not_a_verify_line(real_build):
    assert fz.CONSTANT_CLASS[fz.LEDGER_OWNER][0] == "state"
    for sec in real_build["sections"].values():
        assert LEDGER_REL not in sec
    assert LEDGER_REL not in real_build["text"]
    assert any(r[0] == "state" and r[1] == LEDGER_REL for r in real_build["rows"])


def test_provenance_holds_the_ledger_line_count_and_sha256(real_build, tmp_path):
    ledger = (fz.REPO / LEDGER_REL).read_bytes()
    detail = [r[2] for r in real_build["rows"] if r[0] == "state" and r[1] == LEDGER_REL]
    assert len(detail) == 1
    assert f"lines {len(ledger.splitlines())} sha256 {hashlib.sha256(ledger).hexdigest()}" in detail[0]
    assert "state, not verified" in detail[0]
    prov = tmp_path / "x.provenance.tsv"
    fz.write_provenance(prov, real_build["rows"])
    assert detail[0] in prov.read_text(encoding="utf-8")


def test_real_build_covers_the_required_files_and_every_pipeline_module(real_build):
    pipeline = real_build["sections"]["pipeline"]
    assert [f for f in REQUIRED_FILES if f not in pipeline] == []
    assert all(fz.rel(p) in pipeline for p in fz.PIPE.glob("*.py"))
    refused = {r[1] for r in real_build["rows"] if r[0] == "guard-refused"}
    assert "reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv" in refused
    assert not refused & set(pipeline)


def test_real_documents_section(real_build):
    docs = real_build["sections"]["documents"]
    readings = sorted(fz.WORK.glob("*_readings.md")) + sorted(fz.IMPLB.glob("*_readings.md"))
    assert readings and all(fz.rel(p) in docs for p in readings)
    assert all(fz.rel(p) in docs for p in fz.DOCUMENT_FILES)
    assert fz.rel(fz.READINGS) in docs and fz.rel(fz.PROTOCOL) in docs  # P0.2, P7.1
    assert not any(p in real_build["sections"]["verification evidence"] for p in docs)
    assert fz.carried_lines(real_build["text"]) == []


def test_real_derived_inputs_cover_every_loader_file_and_pass_the_guard(real_build):
    import guard36
    derived = real_build["m"]["derived"]
    assert fz.derived_problems(derived) == []
    paths = [d["path"] for d in derived]
    hows = [h for d in derived for h in d["how"]]
    assert sum(h.startswith("data36.zl_path(") for h in hows) == 816
    assert sum(h.startswith("data36.load_zl_raw DONE") for h in hows) == 816
    assert sum(h.startswith("guard36.bar_files(") for h in hows) == 117
    assert sum(h.startswith("data36._bar_month(") for h in hows) == 234
    assert sum(h.startswith("guard36.source_entries(Z4)") for h in hows) == 39
    assert sum(h.startswith("guard36.discovery_manifest") for h in hows) == 2
    assert sum(h.startswith("cal36.RELEASE_FILES") for h in hows) == 2
    assert any(p.endswith("/defs/zl_definitions.npy") for p in paths)
    assert not any("/features/" in p or "/labels/" in p for p in paths)  # outputs keyed by code hash
    listed_bars = {str(p) for r in guard36.BAR_ROOTS for _m, p, _d in guard36.bar_files(r)}
    vendor_bars = {p for p in paths if "/ohlcv-1m/" in p}
    assert vendor_bars == listed_bars                                     # no other bar month is read or hashed
    import cal36
    assert sorted(fz.rel(p) for p in paths if fz.in_repo(p)) == sorted(fz.rel(p) for p in cal36.RELEASE_FILES)


def test_real_build_sections_are_disjoint_and_exclude_environment_sealed_and_outputs(real_build):
    s = real_build["sections"]
    pipeline, evidence, tools = s["pipeline"], s["verification evidence"], s["freeze tools"]
    assert not (set(pipeline) & set(evidence)) and not (set(pipeline) & set(tools))
    implb, tests = "reports/stage_e36_briefs/work/implB/", "reports/stage_e36_briefs/work/pipeline/tests"
    assert not any(p.startswith((implb, tests)) for p in pipeline)
    assert any(p.startswith(implb) for p in evidence)
    for sub in ("tests/", "tests_b3/", "tests_b4/"):
        assert any(p.startswith(f"reports/stage_e36_briefs/work/pipeline/{sub}") for p in evidence)
    every = [p for sec in s.values() for p in sec]
    assert not any(p.startswith((".venv/", "data/sealed/", ".git/")) or Path(p).name == ".env" for p in every)
    assert "reports/stage_e36_briefs/work/B5_proofs.md" not in pipeline
    assert "ledger/trial_registrations.jsonl" not in pipeline  # registry state changes at C1
    assert {fz.rel(p) for p in fz.TOOL_FILES if p.is_file()} == set(tools)


def test_real_build_header_and_determinism(real_build):
    assert real_build["env"] == fz.env_versions()
    assert set(real_build["env"]) == {"python"} | {h for h, _ in fz.LIBRARIES}
    assert fz.verify_lines(real_build["text"]) == []
    again, _rows, _problems, _w, _m = fz.build_text()
    assert again == real_build["text"]


def test_engine_sha_from_list_equals_search36_pipeline_sha(real_build):
    code = ("import sys; sys.path.insert(0, %r); import search36; print(search36.PIPELINE_SHA)" % str(fz.PIPE))
    run = subprocess.run([sys.executable, "-I", "-B", "-c", code], cwd=fz.REPO, capture_output=True, text=True,
                         timeout=300)
    assert run.returncode == 0, run.stderr[-2000:]
    assert fz.engine_sha_from_list(real_build["sections"]["pipeline"]) == run.stdout.split()[-1]


@pytest.mark.skipif(not fz.PROOF_MANIFEST.exists(), reason="proof run manifest not on this machine")
def test_every_proof_manifest_file_resolves_to_a_pipeline_line(real_build):
    manifest = json.loads(fz.PROOF_MANIFEST.read_text())
    lines, _fails = fz.proof_lines(real_build["text"], manifest)
    unresolved = [ln for ln in lines if "not in the pipeline section" in ln]
    assert unresolved == []
    assert real_build["sections"]["pipeline"]["uv.lock"] == manifest["versions"]["uv_lock_sha256"]  # P5


@pytest.mark.skipif(not fz.PROOF_MANIFEST.exists(), reason="proof run manifest not on this machine")
def test_constants_child_recomputes_every_pinned_constant_key():
    now = fz.recompute_constants()
    manifest = json.loads(fz.PROOF_MANIFEST.read_text())
    assert set(fz.PROOF_CONSTANT_KEYS) <= set(now["constants"]) and set(fz.PROOF_CONSTANT_KEYS) <= set(manifest)
    assert set(manifest) - set(fz.PROOF_CONSTANT_KEYS) == {"code_sha256", "engine_pipeline_sha", "versions",
                                                            "created", "starts"}  # every pin has a check
    assert any(f.endswith("/synth36.py") for f in now["loaded"])
