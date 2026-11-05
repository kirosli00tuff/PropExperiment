"""Tests for synth36 (protocol v1.1 P4.2 synthetic proof generator). Non-production seeds only (9001+, 70001+, 80001+).

Run: uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_synth36.py
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
for _p in (str(PIPE), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import synth36 as g  # noqa: E402

N_SMALL = 60
BETA_TEST = 0.55
CALIB = PIPE.parent / "ProofCoder_calibration.json"
SPREAD_JSON = PIPE.parent / "ProofCoder" / "zl_spread_b3.json"


@pytest.fixture(scope="module")
def small():
    return g.generate(9011, "planted", N_SMALL, beta=BETA_TEST)


# ---------------------------------------------------------------- seeds, kinds, calibration
def test_production_seed_kinds():
    assert g.kind_of_seed(1) == "null" and g.kind_of_seed(20) == "null"
    assert g.kind_of_seed(101) == "planted" and g.kind_of_seed(120) == "planted"
    for s in (0, 21, 100, 121, 9001):
        with pytest.raises(ValueError):
            g.kind_of_seed(s)
    assert g.beta_of("null") == 0.0 and g.beta_of("planted") == g.PLANT_BETA


def test_calibration_seeds_are_never_proof_seeds():
    proof = set(g.NULL_SEEDS) | set(g.PLANTED_SEEDS)
    assert not proof & set(g.CALIB_SEEDS) and not proof & set(g.CHECK_SEEDS)
    assert not set(g.CALIB_SEEDS) & set(g.CHECK_SEEDS)


def test_beta_is_the_calibrated_value():
    cal = json.loads(CALIB.read_text())
    assert g.PLANT_BETA == cal["beta"] > 0
    assert abs(cal["calib_mean"] - 0.35) < 3 * cal["calib_se"]
    assert abs(cal["check_mean"] - 0.35) < 3 * cal["check_se"]


def test_calibration_reproduces_with_this_code():
    """The plant's calibration on the full 796-date series: the oracle Sharpe of the first 6 check draws at the pinned
    beta, recomputed with the code as it stands, equals the calibration's values (path, labels and oracle unchanged)."""
    cal = json.loads(CALIB.read_text())
    for k, seed in enumerate(g.CHECK_SEEDS[:6]):
        assert g.oracle_sharpe(seed, cal["beta"]) == pytest.approx(cal["check_values"][k], abs=1e-12), seed


def test_oracle_is_flat_under_the_null():
    data = g.generate(9017, "null", None, with_features=False, labels=("F15",))
    res = g.oracle_fh(data.cal, data.path, data.labels["F15"], 0.0)
    assert res["trades"] == 0 and res["sharpe"] == 0.0     # the dead zone: no positive EV without a plant


# ---------------------------------------------------------------- rates (P0.5, the B3 spread counts)
def test_spread_counts_match_the_b3_measurement():
    meas = json.loads(SPREAD_JSON.read_text())
    folded = dict.fromkeys(g.SPREAD_SUPPORT, 0)
    for tag in ("t", "t+L"):
        for k, v in meas["spread_counts"][tag].items():
            folded[min(int(k), 5)] += v
    assert tuple(folded[k] for k in g.SPREAD_SUPPORT) == g.SPREAD_COUNTS
    for tag, eq in (("t|t+L", g.SPREAD_EQ_AB), ("t+L|t+2L", g.SPREAD_EQ_BC)):
        pairs = meas["joint_counts"][tag]
        n_eq = sum(v for k, v in pairs.items() if min(int(k.split(",")[0]), 5) == min(int(k.split(",")[1]), 5))
        assert (n_eq, sum(pairs.values())) == eq
    assert not any(meas["undefined_counts"][t] for t in ("t", "t+L"))


def test_spread_chain_rates():
    rng = np.random.default_rng(5)
    sp = g.draw_spreads(rng, 816)
    pi = g.spread_pmf()
    for p in range(3):
        shares = np.array([(sp[:, :, p] == k).mean() for k in g.SPREAD_SUPPORT])
        assert np.allclose(shares, pi, atol=0.003)
    assert (sp[:, :, 0] == sp[:, :, 1]).mean() == pytest.approx(g.SPREAD_EQ_AB[0] / g.SPREAD_EQ_AB[1], abs=0.003)
    assert (sp[:, :, 1] == sp[:, :, 2]).mean() == pytest.approx(g.SPREAD_EQ_BC[0] / g.SPREAD_EQ_BC[1], abs=0.003)


def test_touch_is_an_unbiased_rounding():
    rng = np.random.default_rng(6)
    x = rng.uniform(0, 1000, 400_000)
    for s in g.SPREAD_SUPPORT:
        bid, ask = g.touch(x, np.full(x.shape, s))
        assert np.all(ask - bid == s) and np.all(bid <= x) and np.all(ask >= x)
        mid = (bid + ask) / 2.0
        assert np.all(np.abs(mid - x) <= 0.5)
        assert abs(float(np.mean(mid - x))) < 0.002


def test_volatility_matches_p05_at_h15():
    """Pooled SD of 15-minute mid changes over 6 full-size draws is within 3% of 20.37 (the matched horizon) and the
    implied 1-, 5-, 30-, 60-minute values sit where a martingale puts them (ProofCoder-1)."""
    sds = {h: [] for h in (1, 5, 15, 30, 60)}
    for seed in range(70101, 70107):
        p = g.make_path(seed, 0.0, 816)
        m = (p.bid[:, :, 1] + p.ask[:, :, 1]) / 2.0
        for h in sds:
            d = m[:, g.PRE + h:g.PRE + 278] - m[:, g.PRE:g.PRE + 278 - h]
            sds[h].append(float(np.mean(d * d)))
    pooled = {h: math.sqrt(np.mean(v)) for h, v in sds.items()}
    assert pooled[15] == pytest.approx(20.37, rel=0.03)
    v1 = (20.37 ** 2 - 1 / 6) / 15
    for h in (1, 5, 30, 60):
        assert pooled[h] == pytest.approx(math.sqrt(h * v1 + 1 / 6), rel=0.035), h


def test_sigma_zl_is_trailing_and_scaled(small):
    p = small.path
    marks = g.mid_a(p)[:, g.PRE:g.PRE + 279]
    d = np.diff(marks, axis=1)
    assert np.all(np.isnan(p.sigma_zl[:g.N_BURN]))
    for k in (g.N_BURN, g.N_BURN + 17, len(p.sigma) - 1):
        assert p.sigma_zl[k] == pytest.approx(float(np.std(d[k - g.N_BURN:k].ravel())), rel=1e-12)
    # the scale is tested on full draws (test_volatility_matches_p05_at_h15); 80 dates of an AR(1) log-volatility
    # with phi 0.90 can sit well away from the mean


# ---------------------------------------------------------------- determinism, schema
def test_deterministic_per_seed():
    a = g.generate(9012, "null", 25)
    b = g.generate(9012, "null", 25)
    c = g.generate(9013, "null", 25)
    assert np.array_equal(a.feats, b.feats) and np.array_equal(a.path.bid, b.path.bid)
    for lb in g.LABELS:
        for k in g.LABEL_COLUMNS:
            assert np.array_equal(a.labels[lb][k], b.labels[lb][k], equal_nan=True), (lb, k)
    assert not np.array_equal(a.feats, c.feats)


def test_reduced_calendar_is_a_prefix():
    a = g.generate(9014, "planted", 25, beta=BETA_TEST)
    b = g.generate(9014, "planted", 40, beta=BETA_TEST)
    assert np.array_equal(a.path.bid, b.path.bid[:45]) and np.array_equal(a.path.spread, b.path.spread[:45])
    assert np.array_equal(a.feats, b.feats[:25])


def test_schema_and_engine_load(tmp_path, monkeypatch):
    import search36 as s
    monkeypatch.setattr(g, "PLANT_BETA", BETA_TEST)
    g.write_seed(9015, tmp_path, "planted", 30)
    for lb in g.LABELS:
        t = s.load_tables(tmp_path, lb, expected_n=None)
        assert t.X.shape == (30 * (278 - s.LABEL_H[lb]), 43)
        assert "mid_move" in t.lab
    assert tuple(g.FEATURE_COLUMNS) == tuple(s.FEATURE_COLUMNS)
    assert tuple(c for c in g.LABEL_COLUMNS if c != "mid_move") == tuple(s.LABEL_COLUMNS)
    assert (tmp_path / "synth" / "DONE").exists() and (tmp_path / "synth" / "oracle.json").exists()
    import cal36
    fdir = next((tmp_path / "features").iterdir())
    for day in ("2020-12-30", "2021-01-12"):
        import pyarrow.parquet as pq
        tab = pq.read_table(fdir / f"{day}.parquet", columns=["t_ns"]).column("t_ns").to_numpy()
        assert np.array_equal(tab, cal36.grid_ns(day, 15))          # the real decision grid G_15 (LT13)
    assert g.write_seed(9015, tmp_path, "planted", 30)["seed"] == 9015    # resume: skipped


# ---------------------------------------------------------------- labels
def test_calendar_rules(small):
    cal = small.cal
    import cal36
    for d in range(cal.n_oof):
        day = cal.dates[g.N_BURN + d]
        assert bool(cal.excluded[g.N_BURN + d]) == cal36.excluded(day)[0]
        assert cal.releases[g.N_BURN + d] == tuple(cal36.releases(day))
    for lb, (_kind, h) in g.LABELS.items():
        lab = small.labels[lb]
        assert lab["t_ns"].shape[1] == 278 - h
        for d in range(cal.n_oof):
            if cal.excluded[g.N_BURN + d]:
                assert not lab["entry_ok"][d].any() and not lab["row_ok"][d].any()
                assert np.all(np.isnan(lab["mid_move"][d]))
                continue
            t = lab["t_ns"][d]
            hit = np.zeros(len(t), bool)
            for r in cal.releases[g.N_BURN + d]:
                hit |= (t <= r + 30 * g.MIN_NS) & (t + g.L_NS + h * g.MIN_NS >= r - 2 * g.MIN_NS)
            assert np.array_equal(lab["entry_ok"][d], ~hit)
            assert np.array_equal(lab["row_ok"][d], lab["entry_ok"][d])
            assert lab["t_ns"][d][-1] + g.L_NS + h * g.MIN_NS <= cal.t0_ns[g.N_BURN + d] + 278 * g.MIN_NS + g.L_NS
            assert np.all(lab["span_end_ns"][d][lab["row_ok"][d]] <= cal.t0_ns[g.N_BURN + d] + 278 * g.MIN_NS)


def test_fh_label_invariants(small):
    lab = small.labels["F15"]
    ok = lab["row_ok"]
    y, nl, ns = lab["y"][ok], lab["n_long"][ok], lab["n_short"][ok]
    assert np.all((y == 1) == (nl > 0)) and np.all((y == -1) == (ns > 0))
    assert not np.any((nl > 0) & (ns > 0))
    assert np.array_equal(lab["long_net"][ok], nl) and np.array_equal(lab["short_net"][ok], ns)
    assert np.all(lab["long_exit_ns"][ok] == lab["t_ns"][ok] + 15 * g.MIN_NS + g.L_NS)
    assert np.all(lab["long_entry_ns"][ok] == lab["t_ns"][ok] + g.L_NS)
    assert np.allclose(nl + g.FEE, np.round(nl + g.FEE)) and np.allclose(ns + g.FEE, np.round(ns + g.FEE))
    path, cal = small.path, small.cal
    for d in range(0, cal.n_oof, 7):                                   # both sides by independent arithmetic
        dd = g.N_BURN + d
        r = lab["row_ok"][d]
        i = np.flatnonzero(r)
        ref_s = (path.bid[dd, g.PRE + i, 1] - path.ask[dd, g.PRE + i + 15, 1]).astype(float) - 0.880
        ref_l = (path.bid[dd, g.PRE + i + 15, 1] - path.ask[dd, g.PRE + i, 1]).astype(float) - 0.880
        assert np.array_equal(lab["n_short"][d][r], ref_s) and np.array_equal(lab["n_long"][d][r], ref_l)


def test_tb_label_against_a_row_loop(small):
    lab, path, cal = small.labels["T30"], small.path, small.cal
    h = 30
    for d in (0, 7, 33, 51):
        dd = g.N_BURN + d
        if cal.excluded[dd]:
            continue
        mid2 = path.bid[dd, :, 1] + path.ask[dd, :, 1]
        b = path.sigma_zl[dd] * math.sqrt(h)
        for i in range(0, 278 - h, 13):
            jb = g.PRE + i
            k_hit, y = h, 0
            for k in range(1, h + 1):
                diff = (mid2[jb + k] - mid2[jb]) / 2.0
                if diff >= b:
                    k_hit, y = k, 1
                    break
                if diff <= -b:
                    k_hit, y = k, -1
                    break
            jx = jb + k_hit
            n_long = float(path.bid[dd, jx, 2] - path.ask[dd, jb, 1]) - g.FEE
            n_short = float(path.bid[dd, jb, 1] - path.ask[dd, jx, 2]) - g.FEE
            if not lab["entry_ok"][d, i]:
                continue
            assert lab["y"][d, i] == y
            assert lab["long_net"][d, i] == n_long and lab["short_net"][d, i] == n_short
            assert lab["long_exit_ns"][d, i] == lab["t_ns"][d, i] + k_hit * g.MIN_NS + 2 * g.L_NS


def test_weights_match_lab36(small):
    import lab36
    for lb in g.LABELS:
        lab = small.labels[lb]
        for d in range(0, small.cal.n_oof, 9):
            r = lab["row_ok"][d]
            if not r.any():
                continue
            ref = lab36.uniqueness_weights(lab["t_ns"][d][r], lab["span_end_ns"][d][r])
            assert np.allclose(lab["w"][d][r], ref, rtol=1e-12, atol=0)


# ---------------------------------------------------------------- no look-ahead
def _perturbed(small, dates, cut: int):
    """Path and leaders with every input of `dates` changed from column `cut` on (the B and C points of column
    cut - 1 as well), sigma_ZL recomputed from the changed path."""
    p, ld = small.path, small.leaders
    bid, ask, spread, z = p.bid.copy(), p.ask.copy(), p.spread.copy(), p.z.copy()
    s, m = ld.s.copy(), ld.m.copy()
    vol = {k: v.copy() for k, v in ld.vol.items()}
    for d in dates:
        bid[d, cut:] += 7
        ask[d, cut:] += 9
        spread[d, cut:] += 2
        bid[d, cut - 1, 1:] += 3
        ask[d, cut - 1, 1:] += 3
        z[d, cut:] += 1.0
        s[d, cut:] += 11
        m[d, cut:] -= 5
        for v in vol.values():
            v[d, cut:] *= 3.0
    p2 = g.with_sigma(replace(p, bid=bid, ask=ask, spread=spread, z=z))
    sz = g.trailing_sigma(s[:, g.PRE:g.PRE + 279])
    sm = g.trailing_sigma(m[:, g.PRE:g.PRE + 279])
    return p2, g.Leaders(s, m, vol, sz, sm)


def test_no_look_ahead_within_a_date(small):
    """[quote removed: 19 words]"""
    i0 = 120
    last = len(small.cal.dates) - 1
    p2, l2 = _perturbed(small, [last], g.PRE + i0 + 1)
    f1 = g.make_features(9011, small.cal, small.path, small.leaders)
    f2 = g.make_features(9011, small.cal, p2, l2)
    assert np.array_equal(f1[:-1], f2[:-1])
    assert np.array_equal(f1[-1, :i0 + 1], f2[-1, :i0 + 1])
    assert not np.array_equal(f1[-1, i0 + 1:], f2[-1, i0 + 1:])


def test_no_look_ahead_across_dates(small):
    """Changing a whole date leaves every earlier date's features unchanged (trailing statistics use earlier dates)."""
    d = g.N_BURN + 30
    p2, l2 = _perturbed(small, [d], 0)
    f1 = g.make_features(9011, small.cal, small.path, small.leaders)
    f2 = g.make_features(9011, small.cal, p2, l2)
    assert np.array_equal(f1[:30], f2[:30])
    assert not np.array_equal(f1[30], f2[30]) and not np.array_equal(f1[31], f2[31])


def test_plant_drift_uses_only_the_current_z():
    """[quote removed: 16 words]"""
    rng = np.random.default_rng(8)
    nd, c0 = 3, g.PRE + 50
    sigma = np.full(nd, 5.0)
    z = rng.standard_normal((nd, g.NJ))
    eps = rng.standard_normal((nd, g.NJ, 3))
    spread = np.ones((nd, g.NJ, 3), dtype=np.int64)
    level = np.full(nd, 6000.3)
    a = g.build_path(sigma, z, eps, spread, level, 0.8)
    z2 = z.copy()
    z2[:, c0 + 1:] += 3.0
    b = g.build_path(sigma, z2, eps, spread, level, 0.8)
    assert np.array_equal(a.bid[:, :c0 + 2, 0], b.bid[:, :c0 + 2, 0])
    assert np.array_equal(a.bid[:, :c0 + 1, 1:], b.bid[:, :c0 + 1, 1:])
    assert not np.array_equal(a.bid[:, c0 + 2:, 0], b.bid[:, c0 + 2:, 0])


# ---------------------------------------------------------------- the plant and the oracle
# |corr| bound for 796 x 263 overlapping 15-minute moves: about 13,000 independent windows, SE about 0.009; 4 SE
CORR_BOUND = 0.035


def test_null_has_no_drift_and_plant_is_f10_1():
    null = g.generate(9016, "null", None, with_features=False, labels=("F15",))
    lab = null.labels["F15"]
    ok = lab["row_ok"]
    z = null.path.z[g.N_BURN:][:, g.PRE:g.PRE + lab["t_ns"].shape[1]][ok]
    assert abs(np.corrcoef(z, lab["mid_move"][ok])[0, 1]) < CORR_BOUND
    planted = g.generate(9016, "planted", None, with_features=False, labels=("F15",), beta=BETA_TEST)
    lab_p = planted.labels["F15"]
    assert np.corrcoef(z, lab_p["mid_move"][lab_p["row_ok"]])[0, 1] > 0.1
    assert g.PLANT_FEATURE == "F10_1" and g.FEATURE_COLUMNS.index("F10_1") == 31


def test_f10_1_is_the_plant_latent(small):
    k = g.FEATURE_COLUMNS.index("F10_1")
    zi = small.path.z[g.N_BURN:][:, g.PRE:g.PRE + g.N_FEAT_MIN]
    assert np.array_equal(small.feats[:, :, k], np.clip(zi / g.SQRT_2_OVER_PI, -5, 5))


def test_null_features_carry_no_signal():
    """[quote removed: 19 words]"""
    data = g.generate(9018, "null", None, labels=("F15",))
    lab = data.labels["F15"]
    ok = lab["row_ok"]
    mv = lab["mid_move"][ok]
    for k, name in enumerate(g.FEATURE_COLUMNS):
        x = data.feats[:, :lab["t_ns"].shape[1], k][ok]
        if np.std(x) == 0:
            continue
        assert abs(np.corrcoef(x, mv)[0, 1]) < CORR_BOUND, name


def test_oracle_probabilities_closed_form_vs_monte_carlo():
    rng = np.random.default_rng(1)
    pi = g.spread_pmf()
    n = 1_500_000
    for m, v in ((0.0, 400.0), (5.0, 380.0), (-2.0, 9.0)):
        a = rng.uniform(0, 1000, n)
        e = a + rng.normal(m, math.sqrt(v), n)
        s_a = g._categorical(rng.random(n))
        s_b = np.where(rng.random(n) < g.KEEP_AB, s_a, g._categorical(rng.random(n)))
        s_x = g._categorical(rng.random(n))
        bid_e, ask_e = g.touch(a, s_b)
        bid_x, ask_x = g.touch(e, s_x)
        up, dn = bid_x - ask_e - g.FEE > 0, bid_e - ask_x - g.FEE > 0
        for sa in (1, 2, 3):
            sel = s_a == sa
            pu, pd = g.fh_class_probs(np.array([m]), np.array([v]), np.array([sa]))
            assert abs(up[sel].mean() - pu[0]) < 0.003, (m, v, sa)
            assert abs(dn[sel].mean() - pd[0]) < 0.003, (m, v, sa)
    assert np.isclose(pi.sum(), 1.0)


def test_drift_moments_by_simulation():
    beta, h = 0.6, 15
    m, vz = g.drift_moments(beta, h)
    rng = np.random.default_rng(4)
    n, phi = 200_000, g.PLANT_PHI
    z = np.empty((n, h + 1))
    z[:, 0] = 1.5
    for k in range(1, h + 1):
        z[:, k] = phi * z[:, k - 1] + math.sqrt(1 - phi * phi) * rng.standard_normal(n)
    c = np.ones(h + 1)
    c[0], c[h] = 59 / 60, 1 / 60
    drift = beta * (z * c).sum(axis=1)
    assert drift.mean() == pytest.approx(m * 1.5, rel=0.01)
    assert drift.var() == pytest.approx(vz, rel=0.02)


def test_oracle_simulation_matches_search36(small):
    import search36 as s
    lab, cal = small.labels["F15"], small.cal
    ev_l, ev_s, _, _ = g.oracle_ev(cal, small.path, lab, small.beta)
    for d in range(cal.n_oof):
        outcome = {side: {f: lab[f"{side}_{f}"][d] for f in ("made", "net", "entry_ns", "exit_ns", "flags")}
                   for side in ("long", "short")}
        trades = s.simulate_date(lab["t_ns"][d], lab["entry_ok"][d], ev_l[d], ev_s[d], outcome)[0]
        tot, k = g.simulate_day(lab["t_ns"][d], lab["entry_ok"][d], ev_l[d], ev_s[d], lab["long_net"][d],
                                lab["short_net"][d], lab["long_exit_ns"][d], lab["short_exit_ns"][d])
        assert k == len(trades) and tot == pytest.approx(sum(t[2] for t in trades), abs=1e-9)
