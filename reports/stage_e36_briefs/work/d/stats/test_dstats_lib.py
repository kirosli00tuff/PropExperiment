"""Tests for dstats_lib (Stage E.36 Part D). Run from the repo root:

    PYTHONPYCACHEPREFIX=<scratch> nice -n 10 uv run python -m pytest -q reports/stage_e36_briefs/work/d/stats
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
for _p in (str(REPO), str(HERE), str(REPO / "reports" / "stage_e32_briefs" / "protocol")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dstats_lib as L  # noqa: E402
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe  # noqa: E402
from screening.stage_e_verdict import moments, t_stat  # noqa: E402

N = 1038
B_TEST = 0.1669670873964729
P7 = json.loads((REPO / "reports/stage_e36_briefs/work/c1/p7_2_at_N.json").read_text())
PROTOCOL = (REPO / "reports/stage_e34_zl_protocol_v1.1.md").read_text()


def _weekdays(first: date, n: int) -> list:
    out, d = [], first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


# ---------------------------------------------------------------- ids and calendar groupings
def test_all_ids_are_200_unique_in_p71_run_order():
    ids = L.all_ids()
    assert len(ids) == 200 and len(set(ids)) == 200
    assert ids[0] == "E36-LF15L001A" and ids[-1] == "E36-PT30G3200"
    assert L.parse_id("E36-CT15G2200") == {"set": "C", "set_name": "S_crush", "label": "T15", "grid": "G2200",
                                            "h": 15, "family": "LGBM"}
    with pytest.raises(ValueError):
        L.parse_id("E36-XF15L001A")


@pytest.mark.parametrize("d, key", [("2020-12-30", "2020-12"), ("2021-01-04", "2020-12"), ("2021-02-26", "2020-12"),
                                    ("2021-03-01", "2021-03"), ("2021-05-31", "2021-03"), ("2021-06-01", "2021-06"),
                                    ("2021-11-30", "2021-09"), ("2024-02-29", "2023-12")])
def test_quarter_key_names_dec_feb_by_december(d, key):
    assert L.quarter_key(d) == key


def test_fold_slices_are_p61_blocks():
    s = L.fold_slices(796)
    assert [len(b) for b in s] == [133, 133, 133, 133, 132, 132]
    assert s[0][0] == 0 and s[-1][-1] == 795
    with pytest.raises(ValueError):
        L.fold_slices(795)


def test_tercile_slices_sizes_and_date_tiebreak():
    dates = _weekdays(date(2021, 1, 4), 796)
    s = L.tercile_slices(dates, [1.0] * 796)
    assert [len(v) for v in s] == [265, 265, 266]
    assert s[0] == list(range(265))  # all ties: date order


# ---------------------------------------------------------------- gates
def test_g1_boundaries_integer_comparisons():
    dates = _weekdays(date(2021, 1, 4), 796)
    sigma = [1.0 + 0.001 * j for j in range(796)]
    nt = [2] * 398 + [0] * 398       # 796 trades, 398 dates with a trade: passes
    x = [0.1 if k else 0.0 for k in nt]
    assert L.evaluate(x, nt, dates, sigma, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)["gates"]["G1"]
    nt2 = [2] * 397 + [1] + [0] * 398  # 795 trades: fails
    assert not L.evaluate(x, nt2, dates, sigma, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)["gates"]["G1"]
    nt3 = [3] * 397 + [0] * 399        # 1191 trades, 397 dates: fails the 50% share
    assert not L.evaluate(x, nt3, dates, sigma, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)["gates"]["G1"]


def test_g2_mean_net_per_trade_threshold():
    dates = _weekdays(date(2021, 1, 4), 796)
    nt = [1] * 796
    good = L.evaluate([0.5] * 796, nt, dates, [1.0] * 796, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)
    bad = L.evaluate([0.4999] * 796, nt, dates, [1.0] * 796, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)
    assert good["gates"]["G2"] and not bad["gates"]["G2"]


def test_constant_series_fails_every_gate_and_has_sharpe_zero():
    dates = _weekdays(date(2021, 1, 4), 796)
    r = L.evaluate([0.0] * 796, [0] * 796, dates, [1.0] * 796, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)
    assert r["constant"] and r["sharpe"] == 0.0 and r["dsr"] is None and r["se"] is None and r["t"] is None
    assert not any(r["gates"].values())
    assert r["mean_net_per_trade"] is None


def test_se_g4_undefined_radicand():
    assert L.se_sharpe_g4(0.5, 10.0, 3.0, 796) is None   # 1 - 5 + 0.125 < 0
    assert L.se_sharpe_g4(0.2, 0.0, 3.0, 796) == pytest.approx(math.sqrt((1 + 0.5 * 0.04) / 795))


def test_strong_steady_series_passes_every_gate():
    dates = _weekdays(date(2020, 12, 30), 796)
    sigma = [2.0 + (j % 7) * 0.1 for j in range(796)]
    noise = [((j * 7919) % 13 - 6) * 0.25 for j in range(796)]   # deterministic, mean about 0
    x = [2 * 0.9 + noise[j] for j in range(796)]
    r = L.evaluate(x, [2] * 796, dates, sigma, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)
    assert r["sharpe"] > 0.5
    assert all(r["gates"].values()), r["gates"]


def test_series_with_sharpe_below_g4_fails_only_the_power_gates():
    dates = _weekdays(date(2020, 12, 30), 796)
    sigma = [2.0 + (j % 7) * 0.1 for j in range(796)]
    # alternate +a and -b so the daily Sharpe sits at 0.10, below SR0 at N 1038
    x = [(1.0 if j % 2 == 0 else -0.8181818181818182) for j in range(796)]
    r = L.evaluate(x, [1] * 796, dates, sigma, N, B_TEST, moments, t_stat, deflated_sharpe_ratio)
    assert 0.09 < r["sharpe"] < 0.11
    assert r["gates"]["G1"] and not r["gates"]["G3"] and not r["gates"]["G4"]


def test_g5b_dominant_month_fails_and_share_reported():
    dates = _weekdays(date(2021, 1, 4), 796)
    x = [0.0] * 796
    for j in range(20):
        x[j] = 5.0          # January 2021 holds the whole total
    x[400] = -1.0
    g = L.g5_parts(x, dates, [1.0] * 796, moments, t_stat)
    assert g["max_month"] == "2021-01" and not g["b"]
    assert g["max_month_share"] == pytest.approx(100.0 / 99.0)


def test_g5a_counts_positive_quarters_and_g5c_flags_a_low_lomo_t():
    dates = _weekdays(date(2021, 3, 1), 796)
    x = [0.1 if j % 2 else -0.09 for j in range(796)]   # daily t about 1.5, so every leave-one-month-out t is below 2.5
    g = L.g5_parts(x, dates, [1.0] * 796, moments, t_stat)
    assert g["n_quarters"] >= 12 and g["quarters_positive"] <= g["n_quarters"]
    assert g["min_lomo_t"] < L.G5C_MIN_T and not g["c"]


def test_largest_month_share_undefined_when_total_not_positive():
    dates = _weekdays(date(2021, 1, 4), 60)
    lm = L.largest_month([1.0] * 20 + [-2.0] * 40, dates)
    assert lm["share"] is None and lm["total"] < 0


def test_funnel_alone_and_in_order():
    rows = [{"G1": True, "G2": True, "G3": False, "G4": False, "G5": True},
            {"G1": False, "G2": True, "G3": True, "G4": True, "G5": True},
            {"G1": True, "G2": False, "G3": False, "G4": False, "G5": False}]
    f = L.funnel(rows)
    assert f["alone"] == {"G1": 2, "G2": 2, "G3": 1, "G4": 1, "G5": 2}
    assert f["in_order"] == {"G1": 2, "G1..G2": 1, "G1..G3": 0, "G1..G4": 0, "G1..G5": 0}


def test_rank_key_tiebreaks():
    a = L.rank_key("E36-PF30G2200", 0.04778, 55)
    b = L.rank_key("E36-CF15G3200", 0.04778, 60)   # same rounded SR, more trades: after
    c = L.rank_key("E36-CF15L001A", 0.04778, 55)   # same trades, LOGIT: before
    assert sorted([a, b, c]) == [c, a, b]
    # equal to here: lower set index first (C 1, P 2, B 3, L 4), then shorter h, FH before TB, then the grid
    keys = ["E36-LF15G2050", "E36-BF15G2050", "E36-PF15G2050", "E36-CF15G2050"]
    assert sorted(keys, key=lambda k: L.rank_key(k, 0.0, 0)) == ["E36-CF15G2050", "E36-PF15G2050", "E36-BF15G2050",
                                                                   "E36-LF15G2050"]
    fh_tb = ["E36-CT15G2050", "E36-CF30G2050", "E36-CF15G2050", "E36-CF15G2200"]
    assert sorted(fh_tb, key=lambda k: L.rank_key(k, 0.0, 0)) == ["E36-CF15G2050", "E36-CF15G2200", "E36-CT15G2050",
                                                                   "E36-CF30G2050"]


def test_rank_key_ties_on_sharpe_rounded_to_4_decimals():
    a = L.rank_key("E36-CF15L001A", 0.12344, 10)
    b = L.rank_key("E36-CF15L001E", 0.12341, 10)
    assert a[0] == b[0] == -0.1234 and a < b


# ---------------------------------------------------------------- reports
BH_1995 = [0.0001, 0.0004, 0.0019, 0.0095, 0.0201, 0.0278, 0.0298, 0.0344, 0.0459, 0.3240, 0.4262, 0.5719,
           0.6528, 0.7590, 1.000]


def test_bh_and_holm_reproduce_benjamini_hochberg_1995():
    assert L.bh_count(BH_1995, 0.05) == 4      # BH (1995) section 4.2: four hypotheses rejected
    assert L.holm_count(BH_1995, 0.05) == 3


def test_bh_q_010_rejects_more_than_q_005_on_the_same_list():
    assert L.bh_count(BH_1995, 0.10) >= L.bh_count(BH_1995, 0.05)
    assert L.bh_count([0.5] * 10, 0.10) == 0 and L.holm_count([0.5] * 10, 0.10) == 0


def test_bh_closest_reports_ratio_to_the_line():
    r = L.bh_closest([0.01, 0.5], 0.10)
    assert r["rank"] == 1 and r["line"] == pytest.approx(0.05) and r["ratio_p_to_line"] == pytest.approx(0.2)


def test_one_sided_p():
    assert L.one_sided_p(None) == 1.0
    assert L.one_sided_p(0.0) == pytest.approx(0.5)
    assert L.one_sided_p(1.6448536269514722) == pytest.approx(0.05)


def test_p7_functions_at_n_reproduce_the_p7_json_and_the_protocol_digits():
    import p7_final as p7
    t_disc, t_test = 796, 870
    sr0 = expected_max_sharpe(N, 1 / (t_disc - 1))
    g3 = p7.required_sharpe(N, t_disc, 1 / (t_disc - 1), 0.0, 3.0)
    b_test = max(3.0 / math.sqrt(t_test), p7.required_sharpe(N, t_test, 1 / (t_test - 1), 0.0, 3.0))
    g4 = p7.g4_threshold(b_test, t_disc)
    assert sr0 == pytest.approx(P7["sr0_disc"], abs=1e-12) and g3 == pytest.approx(P7["g3"], abs=1e-9)
    assert b_test == pytest.approx(P7["b_test"], abs=1e-9) and g4 == pytest.approx(P7["g4"], abs=1e-9)
    assert (round(sr0, 4), round(g3, 4), round(g4, 4), round(b_test, 6)) == (0.1158, 0.1746, 0.2028, 0.166967)
    assert P7["binding"] == P7["g4"]
    # SR80 follows E.32's convention, se taken at the bar (P7.2's last lines)
    assert round(L.s80_at_bar(b_test, t_test), 4) == 0.1957 and round(L.s80_at_bar(g4, t_disc), 4) == 0.2330
    assert L.s80_at_bar(b_test, t_test) == pytest.approx(P7["sr80_test"], abs=1e-9)
    assert L.s80_at_bar(g4, t_disc) == pytest.approx(P7["sr80_disc"], abs=1e-9)


def test_standard_numbers_are_the_protocols():
    assert "[quote removed: 17 words]" in PROTOCOL.replace("5.52 / 12.05 / ", "")
    assert "17 / 8 / 4 trades a date at h 15 / 30 /" in PROTOCOL


@pytest.mark.parametrize("h, want", [(15, "0.97"), (30, "1.94"), (60, "3.74")])
def test_e80_reproduces_p72_at_the_fh_grid_caps(h, want):
    assert f"{L.e80_formula(P7['sr80_test'], L.SIGMA_H[h], L.FH_GRID_CAPS[h]):.2f}" == want


@pytest.mark.parametrize("n, want", [(1, "5.50"), (2, "3.89"), (4, "2.75")])
def test_e80_reproduces_p72_at_h30(n, want):
    assert f"{L.e80_formula(P7['sr80_test'], L.SIGMA_H[30], n):.2f}" == want


def test_p72_table_prints_the_digits_the_tests_reproduce():
    assert "0.97 / 1.94 / 3.74 (L.b)" in PROTOCOL and "5.50 / 3.89 / 2.75" in PROTOCOL


def test_e80_measured():
    assert L.e80_measured(0.2, 5.0, 2.0) == pytest.approx(0.5)
    assert L.e80_measured(0.2, 5.0, 0.0) is None
    assert L.e80_measured(0.2, 0.0, 1.0) is None


def test_quantiles_and_summary_match_numpy_linear():
    import numpy as np
    xs = [3.0, 1.0, 4.0, 1.0, 5.0, 9.0, 2.0, 6.0]
    q = L.quantiles(xs, (0.1, 0.5, 0.9))
    for k, v in (("q0.1", 0.1), ("q0.5", 0.5), ("q0.9", 0.9)):
        assert q[k] == pytest.approx(float(np.quantile(xs, v)))
    s = L.summary(xs)
    assert s["n"] == 8 and s["sd"] == pytest.approx(float(np.std(xs))) and s["q1"] == 9.0
    assert L.summary([]) == {"n": 0}


def test_centred_spread_hand_values():
    by = {"a": [0.1, 0.3], "b": [None, None], "c": [None, 0.2]}
    s = L.centred_spread(by)
    # all: a residuals +-0.1; b residuals 0, 0; c values 0, 0.2 residuals +-0.1
    assert s["all"]["n"] == 6 and s["all"]["k"] == 3
    assert s["all"]["sd"] == pytest.approx(math.sqrt(4 * 0.01 / 6))
    assert s["all"]["sd_df"] == pytest.approx(math.sqrt(4 * 0.01 / 3))
    # nonconstant: a residuals +-0.1; c one value, residual 0; b left out
    assert s["nonconstant"]["n"] == 3 and s["nonconstant"]["k"] == 2
    assert s["nonconstant"]["sd"] == pytest.approx(math.sqrt(2 * 0.01 / 3))


def test_diff_num_and_max_diffs():
    assert L.diff_num(None, None) is None and L.diff_num(None, 1.0) == math.inf
    assert L.diff_num(True, True) == 0.0 and L.diff_num(True, False) == math.inf
    assert L.diff_num(1.0, 1.5) == 0.5
    assert L.max_diffs({"a": {"x": 1.0, "y": None}, "b": {"x": 0.5, "y": 2.0}}) == {"x": 1.0, "y": 2.0}


def test_no_e33_constant_survives_in_the_adapted_code():
    forbidden = ("0.528", "838", "E33-", '"S5"', "select33", "derived/e33", "sigma_zm", "SIGMA_1M", "3.15",
                 "stage_e33c_briefs/select", "Tradeify", "Lucid")
    allowed_mentions = {"dstats_lib.py": ("reports/stage_e33c_briefs/work/stats/dstats_lib.py",)}
    for path in HERE.glob("*.py"):
        if path.name in (Path(__file__).name, "test_outputs.py"):   # the two files that hold the forbidden list
            continue
        text = path.read_text()
        for a in allowed_mentions.get(path.name, ()):
            text = text.replace(a, "")
        hits = [tok for tok in forbidden if tok in text]
        assert not hits, f"{path.name} still carries {hits}"
