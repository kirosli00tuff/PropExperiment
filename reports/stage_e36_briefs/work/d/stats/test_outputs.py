"""Integration checks on the written outputs (W/d/D_stats.json, D_stats.md, selection_table_200.md). They run after
run_dstats.py and make_md.py, and skip with a reason when the outputs do not exist yet."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
OUT = HERE.parent
sys.path.insert(0, str(HERE))

if not (OUT / "D_stats.json").exists() or not (OUT / "D_stats.md").exists():
    pytest.skip("outputs not written yet", allow_module_level=True)

STATS = json.loads((OUT / "D_stats.json").read_text())
MD = (OUT / "D_stats.md").read_text()
TABLE = (OUT / "selection_table_200.md").read_text()
SEL = json.loads((REPO / "reports/stage_e36_briefs/work/select/P8_select36.json").read_text())


def _rows(text: str) -> list:
    return [ln for ln in text.splitlines() if ln.startswith("| ") and not ln.startswith("| rank")]


def test_selection_table_has_all_200_once_in_select36s_order():
    ids = [ln.split(" | ")[1] for ln in _rows(TABLE)]
    assert ids == SEL["ranking_all"] and len(set(ids)) == 200


def test_selection_table_row_prints_select36s_values():
    by_id = {c["config"]: c for c in SEL["configs"]}
    for ln in _rows(TABLE)[:25]:
        cells = [c.strip() for c in ln.strip("| ").split(" | ")]
        c = by_id[cells[1]]
        assert cells[5] == f"{c['sharpe']:.4f}" and cells[10] == str(c["trade_count"])
        assert cells[-5:] == ["Y" if c["gates"][g] else "N" for g in ("G1", "G2", "G3", "G4", "G5")]


def test_json_matches_the_selection_and_the_funnel_the_lead_was_given():
    assert STATS["selection_as_written"]["tier_a"] == [] and STATS["selection_as_written"]["tier_b"] == SEL["tier_b"]
    assert STATS["funnel"]["alone"] == {k: SEL["funnel"]["alone"][k] for k in STATS["funnel"]["alone"]}
    assert STATS["ranking_all"] == SEL["ranking_all"]
    assert STATS["agreement_with_select36"]["ranking_all_equal"] and not STATS["agreement_with_select36"]["configs_with_gate_mismatch"]
    assert len(STATS["configs"]) == 200


def test_thresholds_are_read_from_p7_and_print_the_briefs_digits():
    t = STATS["thresholds"]
    assert (round(t["sr0_disc"], 4), round(t["g3"], 4), round(t["binding"], 4)) == (0.1158, 0.1746, 0.2028)
    assert t["n"] == 1038


def test_formula_rows_in_the_report_are_p72s_digits():
    rows = STATS["mde"]["formula"]
    assert [f"{r['e80_test']:.2f}" for r in rows["fh_caps"]] == ["0.97", "1.94", "3.74"]
    assert [f"{r['e80_test']:.2f}" for r in rows["h30_rows"]] == ["5.50", "3.89", "2.75"]


def test_null_block_is_400_series_and_20_maxima_labelled_as_such():
    n = STATS["null"]
    assert len(n["sharpe_all"]) == 400 and len(n["seed_maxima_with_trades"]) == 20
    assert n["verify"]["b5_best_agree_seeds"] == 20 and n["verify"]["b5_spreads_reproduced"]
    assert "not the null of the maximum over 200" in MD


def test_only_window_eps_and_names_of_k6_reach_the_output():
    k = STATS["families"]["k6"]
    assert set(k["zl_members"][0]) == {"member", "eps_ticks", "eps_usd_per_day_at_q"}
    assert "all_member_names" not in k and not STATS["families"]["any_e36_config_is_member"]


def test_each_quote_was_found_verbatim_and_every_family_has_no_statement():
    assert all(q["found_verbatim"] for q in STATS["families"]["quotes"])
    assert {r["statement"] for r in STATS["families"]["families"].values()} == {"no statement"}


def test_the_closing_sentence_is_left_to_the_lead():
    assert "the test window stays sealed" not in MD and "no test data purchase" not in MD


def test_the_null_band_quoted_is_the_e32_protocols():
    text = (REPO / "reports/stage_e32_discovery_protocol.md").read_text()
    assert "about 0.13-0.83 for a null search on 39 months" in text
    assert STATS["pbo"]["null_band_quoted"] == [0.13, 0.83]


@pytest.mark.parametrize("name", ["D_stats.md", "selection_table_200.md", "D_stats.json"])
def test_no_e33_token_survives_in_the_outputs(name):
    text = (OUT / name).read_text()
    for tok in ("E33-", "select33", "derived/e33", "sigma_zm", "Tradeify", "S5F", "stage_e33c_briefs/select"):
        assert tok not in text, f"{name} carries {tok}"
    # E.33's fee as a number of its own: not a prefix of a longer E.36 value such as the PBO
    assert not re.search(r"(?<![\d.])0\.528(?!\d)", text), f"{name} carries E.33's fee"
