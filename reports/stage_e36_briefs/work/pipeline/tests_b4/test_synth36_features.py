"""Outcome checks of the canonical E.36 B4 synthetic feature run (run_synth_features36.py --seed 3602 --tag _r4):
planted F09c / F09p / F10 hand values equal both builders, the day statistics (sigma, L1.3) agree, TB labels with each
implementation's own sigma agree exactly, and every A/B feature disagreement belongs to the reading classes reported in
work/B4_synth.md (a new column or a raw-statistic difference fails). Synthetic data only; skipped when not built."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import synth_source36 as src  # noqa: E402

RUN = src.OUT / "3602"
TAG = "_r5"
REPORTED = {"C_13", "L1_1", "L1_2", "L1_4", "L1_5", "L1_6", "L1_8", "L2_1", "L2_2", "L2_3", "F10_1", "F10_2",
            "F10_3", "F10_7", "F10_8", "F10_9", "F10_10", "F10_11"}
need = pytest.mark.skipif(not (RUN / f"plants_features{TAG}.json").is_file(), reason="feature run not built")


@need
def test_feature_plants_match_hand_values_in_both_builders() -> None:
    t = json.loads((RUN / f"plants_features{TAG}.json").read_text())["totals"]
    assert t["mismatches"] == 0 and t["cells_checked"] >= 700
    for d, v in t["day_stats_ok"].items():
        assert all(v["sigma"]["A"]) and all(v["sigma"]["B"]) and v["l13"] == {"A": True, "B": True}, d


@need
def test_tb_labels_with_own_sigma_agree() -> None:
    s = json.loads((RUN / f"tb_summary{TAG}.json").read_text())
    assert all(not v for v in s["disagreeing_cells_by_column"].values())
    assert s["sigma_A_equals_sigma_B_G7"] == s["sigma_dates"] == 30


@need
def test_feature_disagreements_stay_inside_the_reported_reading_classes() -> None:
    s = json.loads((RUN / f"features_summary{TAG}.json").read_text())
    assert set(s["disagreeing_cells_by_column"]) <= REPORTED
    assert all(v == 0 for v in s["day_stat_disagreements"].values())
    att = json.loads((RUN / f"f10_attribution{TAG}.json").read_text())
    assert all(v["raw_differ"] == 0 and v["B_zero_A_nonzero"] == 0 for v in att.values())
