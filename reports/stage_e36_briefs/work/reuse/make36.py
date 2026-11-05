"""Stage E.36 B1 (SearchCoder): build search36.py, run_search36.py, select36.py and their tests as copies of
E.33's frozen files with a declared substitution list, then write one unified diff per file and REUSE.md.

Every change is a rule (class, old text, new text, expected count, reason). The run refuses an E.33 input whose
sha256 differs from reports/stage_e33_pipeline_freeze.sha256 and any rule whose old text does not occur exactly
the expected number of times. Re-running it reproduces the E.36 files byte for byte.

  uv run python reports/stage_e36_briefs/work/reuse/make36.py            # build, diff, REUSE.md
  uv run python reports/stage_e36_briefs/work/reuse/make36.py --check    # verify the E.36 files equal a rebuild
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
E33 = REPO / "reports" / "stage_e33_briefs" / "work" / "pipeline"
E36 = REPO / "reports" / "stage_e36_briefs" / "work" / "pipeline"
FREEZE33 = REPO / "reports" / "stage_e33_pipeline_freeze.sha256"

P04, P72, INFRA, CITE, CHANGE, TADD = ("P0.4 substitution", "P7.2/P8 value", "infrastructure",
                                       "infrastructure (reading citation, INTERFACE36 0)", "E36 CHANGE",
                                       "test addition (brief deliverable 3)")


@dataclass(frozen=True)
class Rule:
    cls: str
    old: str
    new: str
    count: int = 1
    why: str = ""
    regex: bool = False


def R(cls, old, new, count=1, why=""):
    return Rule(cls, old, new, count, why)


def RX(cls, pattern, repl, count, why=""):
    return Rule(cls, pattern, repl, count, why, regex=True)


CITE_S = RX(CITE, r"READING S(\d+)", r"READING E33:S\1", None, "E.33 SearchCoder readings S<n>, adopted by E.33's lead")
CITE_Q = RX(CITE, r"READING Q(\d+)", r"READING E33:Q\1", None, "E.33 ProofCoder readings Q<n>, adopted by E.33's lead")

# ====================================================================================== search33 -> search36
SEARCH = [
    R(INFRA, '''"""Stage E.33 pipeline A search engine (SearchCoder).

One configuration (feature set, label, grid point) -> six P6.1 folds with P5's models, P3.5's EV rule,
P3.8's simulation and P6.2's statistics, written per INTERFACE.md 4.3 under <root>/search/<config_id>/.
<root> is the real DERIVED tree or a synthetic proof tree (DERIVED/proofs/seed<s>/): the engine reads
features and labels only through the INTERFACE.md 4.1 and 4.2 schemas.

Protocol: reports/stage_e32_discovery_protocol.md (sha256 c4ffb9d7...), cited P<n>. Readings are marked
`# READING S<n>` and logged in reports/stage_e33_briefs/work/SearchCoder_readings.md.
"""''', '''"""Stage E.36 pipeline A search engine (SearchCoder): E.33's frozen search33.py (sha256 a7d30b2a...) with
protocol v1.1 0.4's mirror substitutions only (reports/stage_e36_briefs/work/reuse/REUSE.md).

One configuration (feature set, label, grid point) -> six P6.1 folds with P5's models, P3.5's EV rule,
P3.8's simulation and P6.2's statistics, written per INTERFACE36.md 3.3 under <root>/search/<config_id>/.
<root> is the real DERIVED tree or a synthetic proof tree (DERIVED/proofs/seed<s>/): the engine reads
features and labels only through the INTERFACE36.md 3.1 and 3.2 schemas.

Protocol: reports/stage_e34_zl_protocol_v1.1.md; its "as E.32" rules read reports/stage_e32_discovery_protocol.md
(sha256 c4ffb9d7...) after 0.4's substitutions, cited P<n>. E.33's readings are marked `# READING E33:S<n>`
(reports/stage_e33_protocol_readings.md); new ones are logged in reports/stage_e36_briefs/work/SearchCoder_readings.md.
"""''', why="module docstring: stage, schema section numbers, protocol and readings files"),
    R(P04, "N_FEATURE_MINUTES = 273\n",
      "[quote removed: 16 words]",
      why="P0.4 labels F05..T30 -> F15..T30: the feature grid is G_15 (263 minutes)"),
    R(P04, '''_FAMILIES = (("C", 15), ("F1", 8), ("F2", 11), ("F3", 12), ("F4", 13))
FEATURE_COLUMNS = tuple(f"{fam}_{j}" for fam, n in _FAMILIES for j in range(1, n + 1))
_FAM_COLS = {fam: tuple(f"{fam}_{j}" for j in range(1, n + 1)) for fam, n in _FAMILIES}
SETS = {"S1": _FAM_COLS["C"] + _FAM_COLS["F1"], "S2": _FAM_COLS["C"] + _FAM_COLS["F2"],
        "S3": _FAM_COLS["C"] + _FAM_COLS["F3"], "S4": _FAM_COLS["C"] + _FAM_COLS["F4"],
        "S5": FEATURE_COLUMNS}''', '''# INTERFACE36 2: C (14; C.14 does not exist), F09c -> L1 (8), F09p -> L2 (9), F10 (12): the 43 S_pool columns
_FAMILIES = (("C", (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15)), ("L1", (1, 2, 3, 4, 5, 6, 7, 8)),
             ("L2", (1, 2, 3, 4, 5, 6, 7, 8, 9)), ("F10", (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)))
FEATURE_COLUMNS = tuple(f"{fam}_{j}" for fam, idx in _FAMILIES for j in idx)
_FAM_COLS = {fam: tuple(f"{fam}_{j}" for j in idx) for fam, idx in _FAMILIES}
SETS = {"C": _FAM_COLS["C"] + _FAM_COLS["L1"], "P": _FAM_COLS["C"] + _FAM_COLS["L2"],
        "B": _FAM_COLS["C"] + _FAM_COLS["F10"], "L": FEATURE_COLUMNS}''',
      why="[quote removed: 23 words]"
          "S3 -> B (S_book), S5 -> L (S_pool), S4 -> none; 59 -> 43 columns"),
    R(P04, 'LABEL_H = {"F05": 5, "F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}',
      'LABEL_H = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}', why="P0.4 / P3.1: five labels, no F05"),
    R(P04, 'SET_ORDER = ("S5", "S1", "S3", "S2", "S4")          # P5 run order',
      'SET_ORDER = ("L", "C", "B", "P")                    # P7.1 run order: S_pool, S_crush, S_book, S_prop',
      why="P0.4 / P7.1 run order"),
    R(P04, 'LABEL_ORDER = ("F15", "F30", "F05", "F60", "T15", "T30")',
      'LABEL_ORDER = ("F15", "F30", "F60", "T15", "T30")', why="P7.1: inside a set FH15, FH30, FH60, TB15, TB30"),
    R(INFRA, 'ID_PREFIXES = ("E33", "E33A")                         # P7.1; E33A = P4.1 LT7 re-registration',
      'ID_PREFIXES = ("E36", "E36A")                         # P7.1; E36A = P4.1 LT7 re-registration',
      why="registry test name E36 (INTERFACE36 3.4)"),
    R(INFRA, '''    """search33.py, run_search33.py and every pipeline/ module they import, transitively (SF1)."""''',
      '''    """search36.py, run_search36.py and every pipeline/ module they import, transitively (SF1)."""''',
      why="file names"),
    R(INFRA, 'todo = ["search33", "run_search33"]', 'todo = ["search36", "run_search36"]', why="file names"),
    R(P04, '''    if prefix not in ID_PREFIXES or len(body) != 10:
        raise ValueError(f"not a P7.1 id: {cid!r}")
    set_name, label, grid = body[:2], body[2:5], body[5:]''', '''    if prefix not in ID_PREFIXES or len(body) != 9:
        raise ValueError(f"not a P7.1 id: {cid!r}")
    set_name, label, grid = body[:1], body[1:4], body[4:]''',
      why="P7.1: one-letter set codes C, P, B, L (E36-<set><label><grid>, 9 characters after the dash)"),
    R(P04, '''def all_config_ids(prefix: str = "E33") -> list[str]:
    """The 300 P7.1 ids in P5's run order (set, label, grid)."""''', '''def all_config_ids(prefix: str = "E36") -> list[str]:
    """The 200 P7.1 ids in P7.1's run order (set, label, grid)."""''', why="P0.4 300 -> 200; test name E36"),
    R(INFRA, '"""|G_h(D)|: minutes i = 0..277-h (INTERFACE 3)."""', '"""|G_h(D)|: minutes i = 0..277-h (INTERFACE36 2)."""',
      why="schema section number"),
    R(INFRA, "# ---------------------------------------------------------------- tables (INTERFACE 4.1, 4.2)",
      "# ---------------------------------------------------------------- tables (INTERFACE36 3.1, 3.2)",
      why="schema section numbers"),
    R(P04, "X: np.ndarray          # all 59 FEATURE_COLUMNS, rows = label grid rows",
      "X: np.ndarray          # all 43 FEATURE_COLUMNS, rows = label grid rows", why="P0.4 59 -> 43 columns"),
    R(P04, "sigma_zm: np.ndarray   # per OOF date (P8 G5 d)", "sigma_zl: np.ndarray   # per OOF date (P8 G5 d)",
      why="P0.4 sigma_ZM -> sigma_ZL"),
    R(INFRA, 'DERIVED_E33 = Path("/mnt/large-storage/market_data/PropExperiment/derived/e33")',
      'DERIVED_E36 = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")', why="DERIVED e36 (INTERFACE36 1)"),
    R(INFRA, '''    """guard33 (P1.2) for roots inside the E.33 DERIVED tree (real and proof tables); None for synthetic''',
      '''    """guard36 (P1.2) for roots inside the E.36 DERIVED tree (real and proof tables); None for synthetic''',
      why="guard36 in place of guard33"),
    R(INFRA, "relative_to(DERIVED_E33.resolve())", "relative_to(DERIVED_E36.resolve())", why="DERIVED e36"),
    R(INFRA, '''    import guard33  # pipeline A (DataCoder)
    return guard33''', '''    import guard36  # pipeline A (DataCoder36)
    return guard36''', why="guard36 in place of guard33"),
    R(P04, '"""Features gathered at the label\'s grid rows, label fields and sigma_ZM(D); cached per process."""',
      '"""Features gathered at the label\'s grid rows, label fields and sigma_ZL(D); cached per process."""',
      why="P0.4 sigma_ZM -> sigma_ZL"),
    R(INFRA, 'guard.check_date(d, where="search33")', 'guard.check_date(d, where="search36")', why="file name"),
    R(P04, 'raise ValueError(f"{d}: feature minutes are not 0..272")',
      'raise ValueError(f"{d}: feature minutes are not 0..262")', why="P0.4: 263 feature minutes"),
    R(P04, "sigma = np.array([_sigma_zm(fdir, d, digest)", "sigma = np.array([_sigma_zl(fdir, d, digest)",
      why="P0.4 sigma_ZM -> sigma_ZL"),
    R(P04, "lab=labcols, sigma_zm=sigma,", "lab=labcols, sigma_zl=sigma,", why="P0.4 sigma_ZM -> sigma_ZL"),
    R(P04, "_TABLE_CACHE.clear()  # one table per process: about 0.13 GB for S5 at 209,000 grid rows",
      "[quote removed: 17 words]",
      why="comment: S5 -> L, 59 -> 43 columns"),
    R(P04, '''def _sigma_zm(fdir: Path, d: str, digest) -> float:
    value = json.loads(_read_bytes(fdir / "_day" / f"{d}.json", digest, "day")).get("sigma_zm")
    # READING S5: an OOF date without a finite positive sigma_ZM(D) stops the run (G5 d undefined)
    if value is None or not math.isfinite(float(value)) or float(value) <= 0:
        raise ValueError(f"{d}: sigma_zm {value!r} is not finite and positive")''', '''def _sigma_zl(fdir: Path, d: str, digest) -> float:
    value = json.loads(_read_bytes(fdir / "_day" / f"{d}.json", digest, "day")).get("sigma_zl")
    # READING S5: an OOF date without a finite positive sigma_ZL(D) stops the run (G5 d undefined)
    if value is None or not math.isfinite(float(value)) or float(value) <= 0:
        raise ValueError(f"{d}: sigma_zl {value!r} is not finite and positive")''',
      why="P0.4 sigma_ZM -> sigma_ZL (INTERFACE36 3.1 _day key sigma_zl)"),
    R(INFRA, "intercepts unpenalised (proved in tests/test_search33.py).", "intercepts unpenalised (proved in tests/test_search36.py).",
      why="file name"),
    R(P04, '"""P8 G5 (d): dates sorted by sigma_ZM(D) ascending, ties by date; ranks 1-265, 266-530, 531-796."""',
      '"""P8 G5 (d): dates sorted by sigma_ZL(D) ascending, ties by date; ranks 1-265, 266-530, 531-796."""',
      why="P0.4 / P8 G5: terciles of sigma_ZL(D)"),
    R(P04, "realised mid move M_ZM(t + L + h) - M_ZM(t + L) (label column mid_move; ",
      "realised mid move M_ZL(t + L + h) - M_ZL(t + L) (label column mid_move; ", why="P0.4 M_ZM -> M_ZL"),
    R(P04, '"vol_terciles": vol_terciles(dates, tables.sigma_zm, x),', '"vol_terciles": vol_terciles(dates, tables.sigma_zl, x),',
      why="P0.4 sigma_ZM -> sigma_ZL"),
    R(CITE, "(READING S7, S8)", "(READING E33:S7, E33:S8)", why="E.33 readings S7, S8"),
    CITE_S,
]

# ============================================================================== run_search33 -> run_search36
RUNNER = [
    R(INFRA, '''"""Stage E.33 search runner (SearchCoder): run P7.1 configurations through search33 (P5, P6, P10).''',
      '''"""Stage E.36 search runner (SearchCoder): run P7.1 configurations through search36 (P5, P6, P10).''',
      why="stage and file names"),
    R(INFRA, '''  uv run python reports/stage_e33_briefs/work/pipeline/run_search33.py --root DIR --ids E33-S5F15L001A ...
  ... --all                       the 300 E33 ids in P5 run order
  ... --probe E33-S5F15L100E ...  time fold 6 alone (writes timing only, under <root>/probes/search/)''',
      '''  uv run python reports/stage_e36_briefs/work/pipeline/run_search36.py --root DIR --ids E36-LF15L001A ...
  ... --all                       the 200 E36 ids in P7.1 run order
  ... --probe E36-LF15L100E ...   time fold 6 alone (writes timing only, under <root>/probes/search/)''',
      why="usage: path, ids, 300 -> 200"),
    R(INFRA, 'os.environ[_var] = "1"  # INTERFACE 2.4; LightGBM sets its own num_threads per fit',
      'os.environ[_var] = "1"  # RULES36 6; LightGBM sets its own num_threads per fit', why="rule reference"),
    R(INFRA, "import search33 as s  # noqa: E402", "import search36 as s  # noqa: E402", why="file name"),
    R(INFRA, "REAL_ROOT = s.DERIVED_E33", "REAL_ROOT = s.DERIVED_E36", why="DERIVED e36"),
    R(INFRA, 'log = logging.getLogger("run_search33")', 'log = logging.getLogger("run_search36")', why="file name"),
    R(INFRA, '"""Real outcomes are read only after the P7.1 registration (INTERFACE 2.1)."""',
      '"""Real outcomes are read only after the P7.1 registration (RULES36 4)."""', why="rule reference"),
    R(P04, 'help="the 300 E33 ids in P5 run order")', 'help="the 200 E36 ids in P7.1 run order")',
      why="P0.4 300 -> 200; test name E36"),
    CITE_S,
]

# ====================================================================================== select33 -> select36
SELECT = [
    R(INFRA, '''"""Stage E.33 P8 selection rule, mechanical (ProofCoder).''',
      '''"""Stage E.36 P8 selection rule, mechanical (SearchCoder; E.33's frozen select33.py, sha256 9b992806...,
with protocol v1.1 0.4's substitutions and the values of P7.2 and P8 only: reports/stage_e36_briefs/work/reuse/).''',
      why="stage, owner and provenance"),
    R(P04, '''Inputs: the OOF daily series X_D (796 values) of every configuration and its trade counts (P6.2), failed''',
      '''Inputs: the OOF daily series X_D (796 values) of each of the 200 configurations and its trade counts (P6.2), failed''',
      why="P0.4 300 -> 200 (docstring)"),
    R(INFRA, '''Protocol: reports/stage_e32_discovery_protocol.md P8 (and P6.2, P7.2, 0.3). Statistics of daily series are''',
      '''Protocol: reports/stage_e34_zl_protocol_v1.1.md P8, P7.2 and P6 (reading E.32 P8, P6.2, P7.2, 0.3 after 0.4's
substitutions). Statistics of daily series are''', why="protocol file"),
    R(INFRA, '''(unrounded). Readings are marked `# READING Q<n>` and logged in ProofCoder_readings.md.

  uv run python select33.py --root DIR --all --n 838 --out FILE.json
  uv run python select33.py --root DIR --ids E33-S5F15L001A ... --n 838 --out FILE.json''',
      '''(unrounded). E.33's readings are marked `# READING E33:Q<n>` (reports/stage_e33_protocol_readings.md); new ones
are logged in reports/stage_e36_briefs/work/SearchCoder_readings.md.

  uv run python select36.py --root DIR --all --n 1038 --out FILE.json
  uv run python select36.py --root DIR --ids E36-LF15L001A ... --n 1038 --out FILE.json''',
      why="readings files, usage, N 838 -> 1038"),
    R(P72, '''N_EXPECTED = 838
B_TEST_838_DISPLAYED = 0.164882        # P7.2: p7_final.py's unrounded value at N 838, shown to 6 decimals''',
      '''N_EXPECTED = 1038
B_TEST_1038_DISPLAYED = 0.166967       # P7.2: p7_final.py's unrounded value at N 1038, shown to 6 decimals''',
      why="P0.4 N 838 -> N_reg 1038; P7.2 b_test 0.166967"),
    R(P72, "G2_MIN_NET = 0.50                      # ticks per trade (Topstep, market, L = 1 s)",
      "[quote removed: 18 words]",
      why="P8 G2: 0.50 ZL tick (value unchanged)"),
    R(P72, 'SET_INDEX = {"S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5}', 'SET_INDEX = {"C": 1, "P": 2, "B": 3, "L": 4}',
      why="P8: set index S_crush 1, S_prop 2, S_book 3, S_pool 4"),
    R(P04, 'LABEL_KEY = {"F05": (5, 0), "F15": (15, 0), "F30": (30, 0), "F60": (60, 0), "T15": (15, 1), "T30": (30, 1)}',
      'LABEL_KEY = {"F15": (15, 0), "F30": (30, 0), "F60": (60, 0), "T15": (15, 1), "T30": (30, 1)}',
      why="P0.4 / P3.1: five labels, no F05"),
    R(INFRA, 'PREFIXES = ("E33", "E33A")', 'PREFIXES = ("E36", "E36A")', why="registry test name E36"),
    R(P04, '''    """P7.1 id E33-<set><label><grid> -> its parts (the ranking's tie-breaks)."""
    prefix, _, body = cid.partition("-")
    if prefix not in PREFIXES or len(body) != 10:
        raise ValueError(f"not a P7.1 id: {cid!r}")
    st, lab, grid = body[:2], body[2:5], body[5:]''', '''    """P7.1 id E36-<set><label><grid> -> its parts (the ranking's tie-breaks)."""
    prefix, _, body = cid.partition("-")
    if prefix not in PREFIXES or len(body) != 9:
        raise ValueError(f"not a P7.1 id: {cid!r}")
    st, lab, grid = body[:1], body[1:4], body[4:]''', why="P7.1: one-letter set codes (as search36.parse_config_id)"),
    R(P72, '''    if n_trials == N_EXPECTED and round(b, 6) != B_TEST_838_DISPLAYED:
        raise AssertionError(f"b_test at N 838 = {b!r}, protocol pins {B_TEST_838_DISPLAYED}")''',
      '''    if n_trials == N_EXPECTED and round(b, 6) != B_TEST_1038_DISPLAYED:
        raise AssertionError(f"b_test at N 1038 = {b!r}, protocol pins {B_TEST_1038_DISPLAYED}")''',
      why="P7.2 pinned b_test at N 1038"),
    R(P04, '"""G5 (d): dates sorted by sigma_ZM(D) ascending, ties by date; ranks 1-265, 266-530, 531-796."""',
      '"""G5 (d): dates sorted by sigma_ZL(D) ascending, ties by date; ranks 1-265, 266-530, 531-796."""',
      why="P8 G5: terciles of sigma_ZL(D)"),
    R(CHANGE, '''            "reports": {"pbo": pbo_report(results, series), "bh_holm": bh_holm(results),''',
      '''            "reports": {"pbo": pbo_report(results, series), "bh_holm": bh_holm(results),
                        # E36 CHANGE protocol v1.1 P6 "FDR report: Benjamini-Hochberg at q = 0.10" and prompt D1
                        # (READING SearchCoder-1: E.33's q = 0.05 report is kept beside it; reports, never gates)
                        "bh_q010": bh_holm(results, q=0.10),''',
      why="[quote removed: 19 words]"),
    R(INFRA, "# ---------------------------------------------------------------- loading a search root (INTERFACE 4.3)",
      "# ---------------------------------------------------------------- loading a search root (INTERFACE36 3.3)",
      why="schema section number"),
    R(P04, '''"""(dates, sigma_ZM per date, {cid: None | (x, n_trades)}) from <root>/search/<cid>/ and the features' _day.''',
      '''"""(dates, sigma_ZL per date, {cid: None | (x, n_trades)}) from <root>/search/<cid>/ and the features' _day.''',
      why="P0.4 sigma_ZM -> sigma_ZL"),
    R(P04, '''        v = json.loads((fdir / "_day" / f"{d}.json").read_text()).get("sigma_zm")
        if v is None or not math.isfinite(float(v)) or float(v) <= 0:
            raise ValueError(f"{d}: sigma_zm {v!r}")''', '''        v = json.loads((fdir / "_day" / f"{d}.json").read_text()).get("sigma_zl")
        if v is None or not math.isfinite(float(v)) or float(v) <= 0:
            raise ValueError(f"{d}: sigma_zl {v!r}")''', why="P0.4 sigma_ZM -> sigma_ZL (INTERFACE36 3.1)"),
    R(P04, '''    grp.add_argument("--all", action="store_true", help="the 300 E33 ids")''',
      '''    grp.add_argument("--all", action="store_true", help="the 200 E36 ids")''', why="P0.4 300 -> 200"),
    R(P04, '''        ids = [f"E33-{s}{lab}{g}" for s in ("S5", "S1", "S3", "S2", "S4")
               for lab in ("F15", "F30", "F05", "F60", "T15", "T30") for g in GRID_ORDER]''',
      '''        ids = [f"E36-{s}{lab}{g}" for s in ("L", "C", "B", "P")
               for lab in ("F15", "F30", "F60", "T15", "T30") for g in GRID_ORDER]''',
      why="P7.1 ids and run order"),
    CITE_Q,
]

# ============================================================================ synth_search33 -> synth_search36
SYNTH = [
    R(INFRA, '''"""Synthetic feature and label tables in the INTERFACE.md 4.1 / 4.2 schemas, for search33's tests and''',
      '''"""Synthetic feature and label tables in the INTERFACE36.md 3.1 / 3.2 schemas, for search36's tests and''',
      why="schema section numbers, file name"),
    R(P04, "FEE = 0.528", "FEE = 0.880", why="P0.4 f 0.528 -> 0.880"),
    R(P04, "N_MIN = 273", "N_MIN = 263", why="P0.4: 263 feature minutes"),
    R(P04, 'not_made_share=0.01, excluded_every=0, no_class=None, columns_const=("C_14",),',
      'not_made_share=0.01, excluded_every=0, no_class=None, columns_const=("C_15",),',
      why="C.14 does not exist (INTERFACE36 2): the constant test column is C_15"),
    R(P04, "beta: ticks of mid move per unit of F3_1 (the planted signal)", "beta: ticks of mid move per unit of F10_1 (the planted signal)",
      why="P0.4 F3 -> F10"),
    R(INFRA, "    import search33 as s\n", "    import search36 as s\n", why="file name"),
    R(P04, '(fdir / "_day" / f"{d}.json").write_text(json.dumps({"sigma_zm": sig, "sigma_zs": 1.0, "sigma_zl": 1.0}))',
      '(fdir / "_day" / f"{d}.json").write_text(json.dumps({"sigma_zl": sig, "sigma_zs": 1.0, "sigma_zm": 1.0}))',
      why="P0.4 sigma_ZM -> sigma_ZL (the traded leg's sigma drives terciles and the TB barrier)"),
    R(P04, 'z = x[:, s.FEATURE_COLUMNS.index("F3_1")]', 'z = x[:, s.FEATURE_COLUMNS.index("F10_1")]', why="P0.4 F3 -> F10"),
    R(P04, "# M_ZM(t+L+h) - M_ZM(t+L): defined on entry minutes", "# M_ZL(t+L+h) - M_ZL(t+L): defined on entry minutes",
      why="P0.4 M_ZM -> M_ZL"),
]

# ============================================================================== test_search33 -> test_search36
_IDS_TEST_OLD = '''    ids = s.all_config_ids()
    assert len(ids) == 300 and len(set(ids)) == 300
    assert ids[:3] == ["E33-S5F15L001A", "E33-S5F15L001E", "E33-S5F15L010A"]
    assert ids[9] == "E33-S5F15G3200" and ids[10] == "E33-S5F30L001A" and ids[60] == "E33-S1F15L001A"
    cfg = s.parse_config_id("E33-S2T30G3200")
    assert (cfg.set_name, cfg.label, cfg.h, cfg.family, cfg.params) == (
        "S2", "T30", 30, "LGBM", {"depth": 3, "leaf_mult": 200})
    assert len(cfg.columns) == 26 and s.parse_config_id("E33A-S5F05L100E").params == {"C": 1.0, "rho": 0.5}
    assert len(s.FEATURE_COLUMNS) == 59 and len(s.SETS["S1"]) == 23
    for bad in ("E33-S6F15L001A", "E34-S5F15L001A", "E33-S5F15L001X", "E33-S5F15L001"):
        with pytest.raises(ValueError):
            s.parse_config_id(bad)
'''
_IDS_TEST_NEW = '''    ids = s.all_config_ids()
    assert len(ids) == 200 and len(set(ids)) == 200
    assert ids[:3] == ["E36-LF15L001A", "E36-LF15L001E", "E36-LF15L010A"]
    assert ids[9] == "E36-LF15G3200" and ids[10] == "E36-LF30L001A" and ids[50] == "E36-CF15L001A"
    cfg = s.parse_config_id("E36-PT30G3200")
    assert (cfg.set_name, cfg.label, cfg.h, cfg.family, cfg.params) == (
        "P", "T30", 30, "LGBM", {"depth": 3, "leaf_mult": 200})
    assert len(cfg.columns) == 23 and s.parse_config_id("E36A-LF60L100E").params == {"C": 1.0, "rho": 0.5}
    assert len(s.FEATURE_COLUMNS) == 43 and len(s.SETS["C"]) == 22
    for bad in ("E36-XF15L001A", "E37-LF15L001A", "E36-LF15L001X", "E36-LF15L001", "E36-LF05L001A",
                'E33-S5F15L001A', "E36-S5F15L001A"):  # an E.33 id, an E.33 set code
        with pytest.raises(ValueError):
            s.parse_config_id(bad)


def test_200_ids_in_p71_order_and_the_43_columns():
    """P7.1 / INTERFACE36 3.4: sets L, C, B, P; inside a set F15, F30, F60, T15, T30; inside a label the grid
    order; 200 ids. INTERFACE36 2: the 43 columns in order and the four sets, built here independently."""
    grid = ["L001A", "L001E", "L010A", "L010E", "L100A", "L100E", "G2050", "G2200", "G3050", "G3200"]
    labels = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}
    want = [f"E36-{st}{lab}{gp}" for st in ("L", "C", "B", "P") for lab in labels for gp in grid]
    assert s.all_config_ids() == want and len(want) == 200 and want[-1] == "E36-PT30G3200"
    assert s.all_config_ids("E36A") == ["E36A-" + c[4:] for c in want]
    c = tuple(f"C_{j}" for j in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15))
    l1 = tuple(f"L1_{j}" for j in range(1, 9))
    l2 = tuple(f"L2_{j}" for j in range(1, 10))
    f10 = tuple(f"F10_{j}" for j in range(1, 13))
    assert s.FEATURE_COLUMNS == c + l1 + l2 + f10 and "C_14" not in s.FEATURE_COLUMNS
    assert s.SETS == {"C": c + l1, "P": c + l2, "B": c + f10, "L": c + l1 + l2 + f10}
    assert [len(s.SETS[k]) for k in ("C", "P", "B", "L")] == [22, 23, 26, 43]
    for cid in want:
        cfg = s.parse_config_id(cid)
        assert cfg.h == labels[cfg.label] and cfg.columns == s.SETS[cfg.set_name] and cfg.prefix == "E36"
        assert cfg.family == ("LOGIT" if cfg.grid[0] == "L" else "LGBM")
    assert s.N_FEATURE_MINUTES == 263 and [s.grid_size(h) for h in (15, 30, 60)] == [263, 248, 218]
    assert (s.SEED, s.N_OOF, s.EMBARGO, s.ENTRY_CAP) == (20261027, 796, 21, 20)
'''

_E2E_RUNNER_TEST = '''

# ---------------------------------------------------------------- E.36: one configuration end to end (runner CLI)
def test_runner_end_to_end_one_configuration(tmp_path):
    """One configuration through the runner CLI on a tiny synthetic tree under a scratch root: the six folds, the
    INTERFACE36 3.3 outputs and markers, the run manifest (nice 10, single-thread BLAS) and a no-op rerun."""
    root = tmp_path / "e2e"
    dates = g.synth_dates(N_SMALL)
    g.write_tables(root, dates, ("F15",), seed=51, beta=2.0, excluded_every=13)
    cid = "E36-LF15L100E"
    r = _runner(root, [cid], "--max-procs", "2")
    assert r.returncode == 0, r.stderr[-2000:]
    base = s.config_dir(root, cid)
    done = json.loads((base / "DONE").read_text())
    assert done["status"] == "ok" and done["pipeline_sha"] == s.PIPELINE_SHA
    assert all(s.fold_state(root, cid, k) == "done" and s.read_attempts(root, cid, k) == 1 for k in range(1, 7))
    stats = json.loads((base / "stats.json").read_text())
    daily, trades = pd.read_parquet(base / "daily.parquet"), pd.read_parquet(base / "trades.parquet")
    assert (stats["config"], stats["set"], stats["label"], stats["h"], stats["family"]) == (
        cid, "L", "F15", 15, "LOGIT")
    assert stats["params"] == {"C": 1.0, "rho": 0.5} and stats["seed"] == 20261027 and not stats["failed"]
    assert list(daily["date"]) == dates and stats["n_dates"] == N_SMALL
    assert stats["moments"] == moments(daily["X_D"].tolist()) and stats["trade_count"] == len(trades) > 0
    assert sum(v["n_dates"] for v in stats["vol_terciles"].values()) == N_SMALL
    for name in ("daily", "trades", "not_made"):
        assert done[f"{name}_sha256"] == s.sha256_file(base / f"{name}.parquet")
    manifest = json.loads(sorted((root / "search" / "_logs").glob("run_*.json"))[0].read_text())
    assert manifest["ids"] == [cid] and manifest["seed"] == s.SEED and manifest["nice"] >= 10
    assert manifest["rc"] == 0 and manifest["expected_n"] is None
    assert manifest["env"] == {v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}
    r2 = _runner(root, [cid])
    assert r2.returncode == 0 and "0 fold tasks" in r2.stderr
'''

TEST_SEARCH = [
    R(INFRA, '''"""Tests for search33 / run_search33 (Stage E.33 SearchCoder). Synthetic tables only.

Run: uv run pytest -q reports/stage_e33_briefs/work/pipeline/tests/test_search33.py''',
      '''"""Tests for search36 / run_search36 (Stage E.36 SearchCoder; E.33's test_search33.py with protocol v1.1 0.4's
substitutions, plus the 200 P7.1 ids and one runner end-to-end run). Synthetic tables only.

Run: uv run pytest -q reports/stage_e36_briefs/work/pipeline/tests/test_search36.py''', why="stage, file names"),
    R(INFRA, '''import search33 as s  # noqa: E402
import synth_search33 as g  # noqa: E402''', '''import search36 as s  # noqa: E402
import synth_search36 as g  # noqa: E402''', why="file names"),
    R(INFRA, 'RUNNER = PIPE / "run_search33.py"', 'RUNNER = PIPE / "run_search36.py"', why="file name"),
    R(INFRA, 'mktemp("search33_small")', 'mktemp("search36_small")', why="file name"),
    R(P04, _IDS_TEST_OLD, _IDS_TEST_NEW, why="P7.1 200 ids, sets C/P/B/L, 43 columns; new test of the 200 ids"),
    R(INFRA, "import search33 as s;", "import search36 as s;", count=2, why="file name inside subprocess code"),
    R(INFRA, '''    assert s.guard_for(s.DERIVED_E33 / "proofs" / "seed1").__name__ == "guard33"''',
      '''    assert s.guard_for(s.DERIVED_E36 / "proofs" / "seed1").__name__ == "guard36"''', why="guard36, DERIVED e36"),
    R(INFRA, "    import run_search33 as rs\n", "    import run_search36 as rs\n", count=2, why="file name"),
    R(INFRA, '''    assert {"search33.py", "run_search33.py", "guard33.py"} <= names and "synth_search33.py" not in names''',
      '''    assert {"search36.py", "run_search36.py", "guard36.py"} <= names and "synth_search36.py" not in names''',
      why="file names"),
    RX(P04, r'"E33-S5', '"E36-L', None, "P0.4 S5 -> S_pool (L)"),
    RX(P04, r'"E33-S1', '"E36-C', None, "P0.4 S1 -> S_crush (C)"),
    RX(P04, r'"E33-S3', '"E36-B', None, "P0.4 S3 -> S_book (B)"),
]
TEST_SEARCH_TAIL = [  # applied after the id regexes: appends the end-to-end runner test
    R(TADD, '''    assert s.run_fold(tmp_path, cid, 1, expected_n=None)["status"] == "done"
    assert s.read_attempts(tmp_path, cid, 1) == 2
''', '''    assert s.run_fold(tmp_path, cid, 1, expected_n=None)["status"] == "done"
    assert s.read_attempts(tmp_path, cid, 1) == 2
''' + _E2E_RUNNER_TEST, why="brief deliverable 3: one end-to-end run of one configuration on a tiny synthetic tree"),
]

# ============================================================================== test_select33 -> test_select36
_RANK_OLD = '''        _r("E33-S5F15L001A", 0.250049, 900),   # rounds to 0.2500
        _r("E33-S1F15L001A", 0.249951, 900),   # rounds to 0.2500: same SR, same trades -> lower set index first
        _r("E33-S1F15G2050", 0.25, 800),       # 0.2500, fewer trades -> first
        _r("E33-S1F15L001E", 0.25, 900),       # same as S1F15L001A except grid -> after it
        _r("E33-S1T15L001A", 0.25, 900),       # TB15 after FH15 at equal h
        _r("E33-S1F05L001A", 0.25, 900),       # shorter horizon before
        _r("E33-S1F15G3200", 0.25, 900),       # LGBM after every LOGIT at equal SR and trades
        _r("E33-S2F60L100E", 0.2501, 2000),    # higher rounded SR: first of all
    ]'''
_RANK_NEW = '''        _r("E36-LF15L001A", 0.250049, 900),   # rounds to 0.2500
        _r("E36-CF15L001A", 0.249951, 900),   # rounds to 0.2500: same SR, same trades -> lower set index first
        _r("E36-CF15G2050", 0.25, 800),       # 0.2500, fewer trades -> first
        _r("E36-CF15L001E", 0.25, 900),       # same as CF15L001A except grid -> after it
        _r("E36-CT15L001A", 0.25, 900),       # TB15 after FH15 at equal h
        _r("E36-CF30L001A", 0.25, 900),       # longer horizon after (no F05 here: FH30 after FH15 and TB15)
        _r("E36-CF15G3200", 0.25, 900),       # LGBM after every LOGIT at equal SR and trades
        _r("E36-PF60L100E", 0.2501, 2000),    # higher rounded SR: first of all
    ]'''

_P72_TESTS = '''

def test_p72_values_at_n1038():
    """P7.2 at N 1038 (T_disc 796, T_test 870), recomputed with the functions P7.1 names: G3 0.1746 (DSR > 0.95 as a
    daily Sharpe, both via p7_thresholds.required_sharpe and via the program's DSR, which G3 calls), b_test 0.166967
    pinned and reproduced unrounded from p7_final, G4 0.2028 (z 5.72), SR80_test 0.1957, discovery SR80 0.2330."""
    from statistics import NormalDist
    b = sel.b_test_at(N1038)
    import p7_final as p7
    from p7_thresholds import required_sharpe
    assert b == max(3.0 / math.sqrt(870), p7.required_sharpe(N1038, 870, 1 / 869, 0.0, 3.0))
    assert b == 0.1669670873964729 and round(b, 6) == sel.B_TEST_1038_DISPLAYED == 0.166967
    assert sel.N_EXPECTED == N1038 and sel.T_DISC == 796
    assert round(required_sharpe(N1038, 796, 1 / 795, 0.0, 3.0), 4) == 0.1746
    g3 = bisect(lambda s: deflated_sharpe_ratio(s, 796, N1038, 1 / 795, 0.0, 3.0)["deflated_sharpe_ratio"] > 0.95,
                0.0, 1.0)
    assert round(g3, 4) == 0.1746
    g4 = p7.g4_threshold(b, 796)
    assert round(g4, 4) == 0.2028 and round(g4 * math.sqrt(796), 2) == 5.72
    z80 = NormalDist().inv_cdf(0.8)
    assert round(b + z80 * p7.se_sharpe(b, 870), 4) == 0.1957
    assert round(g4 + z80 * p7.se_sharpe(g4, 796), 4) == 0.2330
    assert (sel.G2_MIN_NET, sel.SET_INDEX) == (0.50, {"C": 1, "P": 2, "B": 3, "L": 4})


def test_all_ids_cli_is_the_200_in_p71_order(monkeypatch, tmp_path):
    import search36 as s
    seen = {}

    def fake_load_root(root, ids, feat_sha=None):
        seen["ids"] = list(ids)
        raise RuntimeError("stop after the id list")

    monkeypatch.setattr(sel, "load_root", fake_load_root)
    with pytest.raises(RuntimeError, match="stop after"):
        sel.main(["--root", str(tmp_path), "--all", "--n", "1038", "--out", str(tmp_path / "x.json")])
    assert seen["ids"] == s.all_config_ids() and len(seen["ids"]) == 200
'''

_BH_Q010_TEST = '''

def test_bh_q010_report():
    """[quote removed: 22 words]"""
    from statistics import NormalDist
    z = NormalDist()
    ts = {"E36-LF15L001A": z.inv_cdf(1 - 0.001), "E36-LF15L001E": z.inv_cdf(1 - 0.02),
          "E36-LF15L010A": z.inv_cdf(1 - 0.07), "E36-LF15L010E": None}
    res = sel.bh_holm([{"config": k, "t": v} for k, v in ts.items()], q=0.10)
    # m = 4: BH thresholds 0.025, 0.05, 0.075, 0.10 -> ranks 1..3 rejected; Holm at 0.10: 0.001, 0.02 <= 0.0333,
    # 0.07 > 0.05 stops
    assert res["q"] == 0.10 and res["bh_rejected"] == ["E36-LF15L001A", "E36-LF15L001E", "E36-LF15L010A"]
    assert res["holm_rejected"] == ["E36-LF15L001A", "E36-LF15L001E"]
    q05 = sel.bh_holm([{"config": k, "t": v} for k, v in ts.items()])
    assert q05["q"] == 0.05 and q05["bh_rejected"] == ["E36-LF15L001A", "E36-LF15L001E"]
'''

TEST_SELECT = [
    R(INFRA, '''"""Tests for select33 (P8, mechanical selection). Synthetic series only; the real 796 OOF dates (cal33) give
the calendar of quarters, months and terciles.

Run: uv run pytest -q reports/stage_e33_briefs/work/pipeline/tests/test_select33.py''',
      '''"""Tests for select36 (P8, mechanical selection; E.33's test_select33.py with protocol v1.1 0.4's substitutions
and the values of P7.2 and P8). Synthetic series only; the real 796 OOF dates (cal36) give the calendar of
quarters, months and terciles.

Run: uv run pytest -q reports/stage_e36_briefs/work/pipeline/tests/test_select36.py''', why="stage, file names"),
    R(INFRA, "import select33 as sel  # noqa: E402", "import select36 as sel  # noqa: E402", why="file name"),
    R(P72, "N838 = 838", "N1038 = 1038", why="P0.4 N 838 -> N_reg 1038"),
    R(INFRA, '''    import cal33
    return [d.isoformat() for d in cal33.oof_dates()]''', '''    import cal36
    return [d.isoformat() for d in cal36.oof_dates()]''', why="pipeline A calendar cal36 (DataCoder36)"),
    R(P72, '''def test_b_test_838_is_the_pinned_value():
    b = sel.b_test_at(N838)
    assert round(b, 6) == 0.164882
    assert round(b, 4) == 0.1649''', '''def test_b_test_1038_is_the_pinned_value():
    b = sel.b_test_at(N1038)
    assert round(b, 6) == 0.166967
    assert round(b, 4) == 0.1670''', why="P7.2 b_test 0.166967 at N 1038"),
    R(P72, '''    b900 = sel.b_test_at(900)
    direct = max(3.0 / math.sqrt(870), p7.required_sharpe(900, 870, 1 / 869, 0.0, 3.0))
    assert b900 == direct
    assert b900 > sel.b_test_at(N838)''', '''    b1200 = sel.b_test_at(1200)
    direct = max(3.0 / math.sqrt(870), p7.required_sharpe(1200, 870, 1 / 869, 0.0, 3.0))
    assert b1200 == direct
    assert b1200 > sel.b_test_at(N1038)''', why="another N above N_reg (900 < 1038 no longer is)"),
    R(P72, '''def test_g4_threshold_at_838_matches_protocol(dates, sigma):
    """A normal-moment series needs SR_d >= 0.2007 at G4 (P7.2)."""
    import p7_final as p7
    g4 = p7.g4_threshold(sel.b_test_at(N838), 796)
    assert round(g4, 4) == 0.2007''', '''def test_g4_threshold_at_1038_matches_protocol(dates, sigma):
    """A normal-moment series needs SR_d >= 0.2028 at G4 (P7.2)."""
    import p7_final as p7
    g4 = p7.g4_threshold(sel.b_test_at(N1038), 796)
    assert round(g4, 4) == 0.2028''' + _P72_TESTS, why="P7.2 G4 0.2028 at N 1038; new tests of every P7.2 value"),
    R(P72, "N838", "N1038", count=None, why="P0.4 N 838 -> N_reg 1038"),
    R(INFRA, "def test_parse_id_matches_search33():\n    import search33 as s",
      "def test_parse_id_matches_search36():\n    import search36 as s", why="file name"),
    R(P04, 'sel.parse_id("E33-S6F15L001A")', 'sel.parse_id("E36-XF15L001A")', why="an invalid set code"),
    R(P04, _RANK_OLD, _RANK_NEW, why="[quote removed: 19 words]"),
    R(P04, '''    assert order == ["E33-S2F60L100E", "E33-S1F15G2050", "E33-S1F05L001A", "E33-S1F15L001A", "E33-S1F15L001E",
                     "E33-S1T15L001A", "E33-S5F15L001A", "E33-S1F15G3200"]''',
      '''    assert order == ["E36-PF60L100E", "E36-CF15G2050", "E36-CF15L001A", "E36-CF15L001E", "E36-CT15L001A",
                     "E36-CF30L001A", "E36-LF15L001A", "E36-CF15G3200"]''', why="the same rule's expected order"),
    R(P72, '''    ref = sel.reference_thresholds(300, N1038)
    assert round(ref["bonferroni_holm_step1_m"], 3) == 3.588
    assert round(ref["by_rank1"], 3) == 4.042 and round(ref["by_c_m"], 3) == 6.283
    assert round(ref["bonferroni_at_N"], 3) == 3.847''', '''    ref = sel.reference_thresholds(200, N1038)  # P0.4: E.32's figures at m 200 and N_reg 1038
    assert round(ref["bonferroni_holm_step1_m"], 3) == 3.481
    assert round(ref["by_rank1"], 3) == 3.930 and round(ref["by_c_m"], 3) == 5.878
    assert round(ref["bonferroni_at_N"], 3) == 3.900''', why="P0.4: reference thresholds at m 200, N 1038"),
    R(TADD, '''    assert res["p_values"]["E33-S5F15L010E"] == 1.0
''', '''    assert res["p_values"]["E33-S5F15L010E"] == 1.0
''' + _BH_Q010_TEST, why="the BH report at q = 0.10 (E36 CHANGE in select36)"),
    R(TADD, '''    assert res["reports"]["pbo"]["n_strategies"] == 4 and 0.0 <= res["reports"]["pbo"]["pbo"] <= 1.0''',
      '''    assert res["reports"]["pbo"]["n_strategies"] == 4 and 0.0 <= res["reports"]["pbo"]["pbo"] <= 1.0
    assert res["reports"]["bh_q010"]["q"] == 0.10 and res["reports"]["bh_q010"]["m"] == 5
    assert res["reports"]["bh_holm"]["q"] == 0.05''', why="the q = 0.10 report is in select()'s output"),
    R(P04, '(fdir / f"{d}.json").write_text(json.dumps({"sigma_zm": s}))',
      '(fdir / f"{d}.json").write_text(json.dumps({"sigma_zl": s}))', why="P0.4 sigma_ZM -> sigma_ZL"),
    R(P72, '''"--n", "838",''', '''"--n", "1038",''', why="N_reg 1038"),
    R(P72, '''res["n_trials"] == 838''', '''res["n_trials"] == 1038''', why="N_reg 1038"),
    RX(P04, r'"E33-S5', '"E36-L', None, "P0.4 S5 -> S_pool (L)"),
    RX(P04, r'"E33-S1', '"E36-C', None, "P0.4 S1 -> S_crush (C)"),
]

FILES = [  # (E.33 path, E.36 path, rules)
    ("search33.py", "search36.py", SEARCH),
    ("run_search33.py", "run_search36.py", RUNNER),
    ("select33.py", "select36.py", SELECT),
    ("tests/synth_search33.py", "tests/synth_search36.py", SYNTH),
    ("tests/test_search33.py", "tests/test_search36.py", TEST_SEARCH + TEST_SEARCH_TAIL),
    ("tests/test_select33.py", "tests/test_select36.py", TEST_SELECT),
]
HARNESS = ["screening/stage_e_verdict.py", "funnel/multiple_comparisons.py",
           "reports/stage_e32_briefs/protocol/p7_final.py", "reports/stage_e32_briefs/protocol/p7_thresholds.py",
           "screening/trial_registry.py"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze33() -> dict:
    out = {}
    for line in FREEZE33.read_text().splitlines():
        if line and not line.startswith("#"):
            digest, rel = line.split(None, 1)
            out[rel.strip()] = digest
    return out


def apply(text: str, rules: list, name: str) -> tuple:
    used = []
    for r in rules:
        if r.regex:
            n = len(re.findall(r.old, text))
            if n == 0 or (r.count is not None and n != r.count):
                raise SystemExit(f"{name}: regex {r.old!r} matched {n} times")
            text = re.sub(r.old, r.new, text)
        else:
            n = text.count(r.old)
            if n == 0 or (r.count is not None and n != r.count):
                raise SystemExit(f"{name}: rule ({r.why}) old text found {n} times, expected {r.count}")
            text = text.replace(r.old, r.new)
        used.append((r, n))
    return text, used


def hunks(diff_lines: list) -> list:
    out, cur = [], None
    for line in diff_lines:
        if line.startswith("@@"):
            cur = {"header": line.strip(), "minus": [], "plus": []}
            out.append(cur)
        elif cur is not None and line.startswith("-") and not line.startswith("---"):
            cur["minus"].append(line[1:].rstrip("\n"))
        elif cur is not None and line.startswith("+") and not line.startswith("+++"):
            cur["plus"].append(line[1:].rstrip("\n"))
    return out


def _attributed(line: str, side: str, rules: list) -> set:
    classes = set()
    probe = line.strip()
    if not probe:
        return classes
    for r in rules:
        if r.regex:
            if side == "minus":
                hit = re.search(r.old, line) is not None
            elif "\\1" in r.new:  # a citation rule: its replacement leaves this marker
                hit = "READING E33:" in line
            else:
                hit = r.new in line
            if hit:
                classes.add(r.cls)
            continue
        text = r.old if side == "minus" else r.new
        if ("\n" in text and probe in text) or ("\n" not in text and (text.strip() in line or probe in text)):
            classes.add(r.cls)
    return classes


def build(write: bool) -> list:
    frozen = freeze33()
    results = []
    for src_rel, dst_rel, rules in FILES:
        src, dst = E33 / src_rel, E36 / dst_rel
        key = str(src.relative_to(REPO))
        if frozen.get(key) != sha256(src):
            raise SystemExit(f"{key}: sha256 differs from the E.33 freeze list")
        old_text = src.read_text()
        new_text, used = apply(old_text, rules, src_rel)
        if write:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(new_text)
        elif not dst.exists() or dst.read_text() != new_text:
            raise SystemExit(f"{dst_rel}: differs from a rebuild")
        diff = list(difflib.unified_diff(old_text.splitlines(keepends=True), new_text.splitlines(keepends=True),
                                         fromfile=f"a/{key}", tofile=f"b/{dst.relative_to(REPO)}", n=3))
        results.append({"src": key, "dst": str(dst.relative_to(REPO)), "src_sha": frozen[key],
                        "dst_sha": hashlib.sha256(new_text.encode()).hexdigest(), "diff": diff, "used": used,
                        "rules": rules, "name": Path(dst_rel).stem})
    return results


def write_reports(results: list) -> None:
    frozen = freeze33()
    lines = ["# Stage E.36 B1 reuse record (SearchCoder): E.33 frozen files -> E.36 copies", "",
             "Written by reports/stage_e36_briefs/work/reuse/make36.py (rerun with --check to prove the E.36 files "
             "equal a rebuild from the E.33 inputs and the rule list). E.33 sha256 from "
             "reports/stage_e33_pipeline_freeze.sha256 (each input verified before the build).", "",
             "## Reused files", "",
             "[quote removed: 19 words]", "|---|---|---|---|---|---|"]
    for res in results:
        minus = sum(1 for ln in res["diff"] if ln.startswith("-") and not ln.startswith("---"))
        plus = sum(1 for ln in res["diff"] if ln.startswith("+") and not ln.startswith("+++"))
        res["counts"] = (minus, plus)
        lines.append(f"| {res['src']} | {res['src_sha']} | {res['dst']} | {res['dst_sha']} | {minus}/{plus} | "
                     f"{len(hunks(res['diff']))} |")
    lines += ["", "## Harness modules used unchanged (imported, never copied)", "",
              "| file | sha256 now | sha256 in the E.33 freeze list | equal |", "|---|---|---|---|"]
    for rel in HARNESS:
        now = sha256(REPO / rel)
        then = frozen.get(rel, "(not listed)")
        lines.append(f"| {rel} | {now} | {then} | {'yes' if now == then else 'NO'} |")
    unmatched_total = 0
    for res in results:
        lines += ["", f"## {res['src']} -> {res['dst']}", "",
                  f"Diff: reports/stage_e36_briefs/work/reuse/{Path(res['src']).stem}_to_{res['name']}.diff", "",
                  "### Rules applied (in order)", "", "| # | class | occurrences | reason |", "|---|---|---|---|"]
        for j, (r, n) in enumerate(res["used"], 1):
            lines.append(f"| {j} | {r.cls} | {n} | {r.why} |")
        lines += ["", "### Hunks", "", "| hunk | -/+ lines | classes |", "|---|---|---|"]
        for h in hunks(res["diff"]):
            classes, unmatched = set(), 0
            for side in ("minus", "plus"):
                for line in h[side]:
                    got = _attributed(line, side, res["rules"])
                    if not got and line.strip():
                        unmatched += 1
                    classes |= got
            unmatched_total += unmatched
            tag = "; ".join(sorted(classes)) + (f"; UNMATCHED LINES {unmatched}" if unmatched else "")
            lines.append(f"| `{h['header']}` | {len(h['minus'])}/{len(h['plus'])} | {tag} |")
    lines += ["", f"Unmatched changed lines over all files: {unmatched_total} (every changed line is traced to a "
              "declared rule when 0).", "",
              "Classes: P0.4 substitution = protocol v1.1 0.4's mirror rule (sets, labels, columns, ids, sigma_ZL, "
              "[quote removed: 18 words]"
              "[quote removed: 16 words]"
              "reading citation = `# READING S<n>/Q<n>` -> `# READING E33:S<n>/Q<n>` (INTERFACE36 0, comments only); "
              "[quote removed: 18 words]"
              "[quote removed: 20 words]"]
    (HERE / "REUSE.md").write_text("\n".join(lines) + "\n")
    for res in results:
        (HERE / f"{Path(res['src']).stem}_to_{res['name']}.diff").write_text("".join(res["diff"]))
    print(f"unmatched changed lines: {unmatched_total}")
    for res in results:
        print(f"{res['dst']}: -{res['counts'][0]}/+{res['counts'][1]} lines, {len(hunks(res['diff']))} hunks, "
              f"sha256 {res['dst_sha'][:12]}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="verify the E.36 files equal a rebuild; write nothing")
    args = ap.parse_args(argv)
    results = build(write=not args.check)
    if args.check:
        print("E.36 files equal a rebuild from the E.33 inputs and the rule list")
        return 0
    write_reports(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
