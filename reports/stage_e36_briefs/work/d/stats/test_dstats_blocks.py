"""[quote removed: 17 words]"""
from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
for _p in (str(REPO), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dstats_lib as L  # noqa: E402
import dstats_null as NB  # noqa: E402
import dstats_p105 as PB  # noqa: E402
import run_dstats as RUN  # noqa: E402

P7 = {"sr0_disc": 0.1158, "g3": 0.1746, "binding": 0.2028, "sr80_test": 0.2, "sr80_disc": 0.25}


def _weekdays(first: date, n: int) -> list:
    out, d = [], first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _row(cid: str, sharpe: float, trades: int, sd: float, net: float | None, g1: bool = False) -> dict:
    return {**L.parse_id(cid), "sharpe": sharpe, "t": sharpe * math.sqrt(796) if trades else None, "constant": trades == 0,
            "trade_count": trades, "trades_per_date": trades / 796, "mean_net_per_trade": net,
            "moments": {"sd": sd}, "gates": {"G1": g1, "G2": net is not None and net >= 0.5}}


# ---------------------------------------------------------------- run_dstats pieces
def test_p62_sums_folds_quarters_months_and_terciles():
    dates = _weekdays(date(2021, 1, 4), 796)
    x = [1.0] * 796
    c = {"x": x, "trade_net": np.asarray([1.0, -1.0, 2.0])}
    r = RUN.p62(c, dates, [float(j) for j in range(796)])
    assert r["per_fold_sums"] == {"1": 133.0, "2": 133.0, "3": 133.0, "4": 133.0, "5": 132.0, "6": 132.0}
    assert math.fsum(v["sum"] for v in r["per_quarter"].values()) == 796.0
    assert math.fsum(v["sum"] for v in r["per_month_sums"].values()) == 796.0
    assert r["tercile_means"] == [1.0, 1.0, 1.0]
    assert r["hit_rate"] == pytest.approx(2 / 3) and r["mean_net_per_trade_from_trades"] == pytest.approx(2 / 3)


def test_p62_no_trades_has_no_hit_rate():
    dates = _weekdays(date(2021, 1, 4), 796)
    r = RUN.p62({"x": [0.0] * 796, "trade_net": np.asarray([])}, dates, [1.0] * 796)
    assert r["hit_rate"] is None and r["trades_rows"] == 0


def test_trade_integrity_flags_a_wrong_sum_a_wrong_fee_and_an_outside_date():
    dates = ["2021-01-04", "2021-01-05"]
    good = {"x": [1.12, 0.0], "nt": [1, 0], "trade_net": np.asarray([1.12]), "trade_dates": ["2021-01-04"]}
    g = RUN.trade_integrity(good, dates)
    assert g["max_sum_diff"] == 0.0 and g["n_gross_not_integer_ticks"] == 0 and g["dates_outside_series"] == 0
    bad = {"x": [1.0, 0.0], "nt": [2, 0], "trade_net": np.asarray([1.0]), "trade_dates": ["2021-01-06"]}
    b = RUN.trade_integrity(bad, dates)
    assert b["max_sum_diff"] == 1.0 and b["max_count_diff"] == 2 and b["n_gross_not_integer_ticks"] == 1
    assert b["dates_outside_series"] == 1


def test_check_vs_select_counts_flag_mismatches():
    dates = _weekdays(date(2021, 1, 4), 796)
    from funnel.multiple_comparisons import deflated_sharpe_ratio
    from screening.stage_e_verdict import moments, t_stat
    x = [0.1 if j % 2 else -0.09 for j in range(796)]
    mine = L.evaluate(x, [1] * 796, dates, [1.0] * 796, 1038, 0.1669, moments, t_stat, deflated_sharpe_ratio)
    sel = {k: mine[k] for k in RUN.NUM_FIELDS} | {"g5": dict(mine["g5"]), "gates": dict(mine["gates"]),
                                                   "moments": mine["moments"], "constant": False}
    same = RUN.check_vs_select(mine, sel)
    assert same["gates_mismatch"] == 0.0 and same["g5_parts_mismatch"] == 0.0 and same["sharpe"] == 0.0
    sel2 = sel | {"gates": {**sel["gates"], "G1": not sel["gates"]["G1"]}, "sharpe": mine["sharpe"] + 0.5}
    diff = RUN.check_vs_select(mine, sel2)
    assert diff["gates_mismatch"] == 1.0 and diff["sharpe"] == pytest.approx(0.5)


def test_jsonable_handles_infinities_and_numpy():
    out = RUN._jsonable({"a": math.inf, "b": float("nan"), "c": np.float64(1.5), "d": np.bool_(True), "e": (1, 2)})
    assert out == {"a": "inf", "b": None, "c": 1.5, "d": True, "e": [1, 2]}


def test_g5_counts_and_counts_block_on_two_rows():
    per = {"E36-CF15L001A": _row("E36-CF15L001A", 0.1, 800, 2.0, 0.6, g1=True),
           "E36-CF15L001E": _row("E36-CF15L001E", 0.0, 0, 0.0, None)}
    per["E36-CF15L001A"].update(g5={"a": True, "b": False, "c": False, "d": True, "total": 480.0, "max_month_share": 0.5,
                                    "quarters_positive": 9, "min_lomo_t": 1.2}, dates_with_trade=400)
    per["E36-CF15L001E"].update(g5={"a": False, "b": False, "c": False, "d": False, "total": 0.0, "max_month_share": None,
                                    "quarters_positive": 0, "min_lomo_t": None}, dates_with_trade=0)
    g = RUN.g5_counts(per)
    assert (g["a_alone"], g["b_alone"], g["d_alone"], g["n_total_net_positive"]) == (1, 0, 1, 1)
    assert g["largest_month_share_where_total_positive"]["q0.5"] == 0.5 and g["max_min_lomo_t"] == 1.2
    c = RUN.counts_block(per)
    assert c["n_never_trade"] == 1 and c["never_trade_ids"] == ["E36-CF15L001E"] and c["n_sharpe_gt_0"] == 1
    assert c["per_label"]["F15"]["trades_pooled"] == 800 and c["per_label"]["T30"]["n_configs"] == 0
    assert c["g1_passers"]["max_mean_net_config"] == "E36-CF15L001A" and list(c["g2_passers"]) == ["E36-CF15L001A"]


# ---------------------------------------------------------------- dstats_null
def test_mc_max_matches_the_closed_form_for_two_iid_normals():
    rng = np.random.default_rng(1)
    v = NB._mc_max(np.zeros(2), 1.0, 200_000, rng)
    assert v == pytest.approx(1 / math.sqrt(math.pi), abs=0.01)   # E[max of 2 N(0,1)]


def test_mc_max_tracks_a_dominant_mean():
    rng = np.random.default_rng(2)
    assert NB._mc_max(np.asarray([5.0, -5.0]), 0.01, 2_000, rng) == pytest.approx(5.0, abs=0.01)


def test_correlation_block_counts_pairs_and_skips_constants():
    x1 = [float(j % 5) for j in range(50)]
    per = {"a": {"constant": False}, "b": {"constant": False}, "c": {"constant": False}, "d": {"constant": True}}
    real = {"a": {"x": x1}, "b": {"x": [2 * v for v in x1]}, "c": {"x": [float((j * 7) % 11) for j in range(50)]},
            "d": {"x": [0.0] * 50}}
    r = NB.correlation_block(per, real)
    assert r["n_series"] == 3 and r["n_pairs"] == 3 and r["n_pairs_above_0.70"] == 1
    assert r["max_pair"] == ["a", "b"] and r["max_corr"] == pytest.approx(1.0)


def test_real_block_counts_lines_and_null_comparisons():
    per = {"E36-LF15L001A": _row("E36-LF15L001A", 0.15, 10, 1.0, 1.0), "E36-CF15L001A": _row("E36-CF15L001A", -0.1, 10, 1.0, -1.0),
           "E36-LT30L001A": _row("E36-LT30L001A", 0.0, 0, 0.0, None)}
    null = {"sharpe_all": [-0.1, 0.02, 0.05], "seed_maxima_with_trades": [0.02, 0.2],
            "summary": {"per_config_all": {"q0.95": 0.05}, "per_config_with_trades": {"q0.95": 0.04}}}
    r = NB.real_block(per, null, P7)
    assert r["real_max"] == 0.15 and r["n_at_or_above"] == {"SR0": 1, "G3": 0, "binding": 0}
    assert r["n_above_zero"] == 1 and r["n_above_null_max_of_400"] == 1
    assert r["seed_maxima_at_or_above_real_max"] == 1 and r["seed_maxima_n"] == 2
    assert r["summary_like_for_like_all"]["n"] == 2 and r["summary_like_for_like_with_trades"]["n"] == 1


# ---------------------------------------------------------------- dstats_p105
def test_mde_block_by_label_uses_each_series_sd_and_trade_rate():
    per = {"E36-CF15L001A": _row("E36-CF15L001A", 0.0, 796, 4.0, 1.0, g1=True),
           "E36-CF15L001E": _row("E36-CF15L001E", 0.0, 398, 4.0, 0.1),
           "E36-CT30L001A": _row("E36-CT30L001A", 0.0, 0, 0.0, None)}
    m = PB.mde_block(per, P7)
    f15 = m["measured"]["F15"]
    assert f15["n_with_trades"] == 2 and f15["n_g1"] == 1 and f15["formula_applies"]
    assert f15["test"]["g1"]["min"] == pytest.approx(0.2 * 4.0 / 1.0)
    assert f15["test"]["with_trades"]["q0"] == pytest.approx(0.8) and f15["test"]["with_trades"]["q0.5"] == pytest.approx(1.2)
    assert f15["discovery"]["g1"]["median"] == pytest.approx(1.0)
    assert f15["test"]["n_mean_net_at_or_above"] == 1
    t30 = m["measured"]["T30"]
    assert t30["n_with_trades"] == 0 and t30["test"]["g1"] is None and not t30["formula_applies"]
    assert [r["n_per_date"] for r in m["formula"]["fh_caps"]] == [17, 8, 4]
    assert all(r["h"] == 30 for r in m["formula"]["h30_rows"])


def test_set_rows_best_with_trades_skips_no_trade_series():
    per = {"E36-CF15L001A": _row("E36-CF15L001A", -0.02, 5, 1.0, -1.0), "E36-CF15L001E": _row("E36-CF15L001E", 0.0, 0, 0.0, None),
           "E36-PF15L001A": _row("E36-PF15L001A", 0.0, 0, 0.0, None)}
    s = PB.set_rows(per, L.rank_key)
    assert s["S_crush"]["best_with_trades"] == "E36-CF15L001A" and s["S_crush"]["n_never_trade"] == 1
    assert s["S_prop"]["best_with_trades"] is None and s["S_prop"]["best_sharpe"] is None and s["S_book"]["n_configs"] == 0


def test_every_quote_is_verbatim_in_the_criteria_file():
    text = PB.criteria_text()
    assert all(" ".join(q.split()) in text for _, q in PB.QUOTES.values())


def test_a_paraphrase_is_not_found_in_the_criteria_text():
    assert "The statement is made per family" not in PB.criteria_text()


def test_family_names_come_from_the_protocol_headings():
    n = PB.family_names()
    assert n["S_crush"].startswith("F09c Crush residual") and n["S_prop"].startswith("F09p Propagation")
    assert n["S_book"].startswith("F10 ZL order flow") and "F09c" in n["S_pool"]


def test_bootstrap_reference_skips_constants_and_passes_seed_by_run_order():
    seen = {}

    def fake_means(x, b, seed):
        seen[len(seen)] = (b, seed)
        return np.zeros(b)

    def fake_summary(x, means):
        from types import SimpleNamespace
        return SimpleNamespace(theta_hat=0.0, ucb95=1.0, se_boot=2.0)

    per = {c: {"constant": c != "E36-LF15L001A"} for c in L.all_ids()}
    real = {"E36-LF15L001A": {"x": [1.0, 2.0]}}
    out = PB.bootstrap_reference(per, real, 11, fake_means, fake_summary, lambda se, eps: eps / se)
    assert list(out) == ["E36-LF15L001A"] and out["E36-LF15L001A"]["power_at_eps"] == 5.5
    assert seen[0] == (10_000, 20260923 + 1)
