"""B4 LT5 leak canary (protocol v1.1 P4.1 LT5 = E.32 P4.1 LT5, lines 480-481): a deliberately leaked feature, the
label shifted by one step (LEAK(t) = y(t - 1 min), whose span ends at t - 1 min + L + h > t), must be caught by LT1
(truncation at ts_recv <= t) and LT2 (no feature window reaches past t) and must give an absurd CV score; then it
is removed: it exists only in this test's memory and pytest tmp folders and is never a production column.
Synthetic data only.

Interpretation (stated, as E.33's T-LT5): "shifted by one step" = one grid minute back in time, the subtle form.
LT1 and LT2 parts: Coder-A's label code (lab36.replay_mbp1 / compute_label) on one synthetic ZL MBP-1 day of
synth_streams36 (target 20, a DST-change Monday), production = the full day, recompute = the records with
ts_recv <= t. CV part: search36.run_fold / finalize_config on synthetic INTERFACE36 tables (60 dates, FH15 labels
from one random-walk mid path per date, so neighbouring labels overlap by 14 of 15 minutes) with the canary in
column F10_1, against the same tables without it (configuration E36-LF15L010A)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
for _p in (str(HERE), str(PIPE), str(PIPE / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36  # noqa: E402,F401
import data36  # noqa: E402
import lab36  # noqa: E402
import synth_streams36 as ss  # noqa: E402
import synth_source36 as src  # noqa: E402

NS = ss.NS
MIN = ss.MIN_NS
LEAK_SEED = 20261029
K_T = 20


def leak_from_labels(cols: dict, n_feat_rows: int = 263) -> tuple[np.ndarray, np.ndarray]:
    """[quote removed: 24 words]"""
    y, ok, end = cols["y"], cols["row_ok"], cols["span_end_ns"]
    val = np.zeros(n_feat_rows)
    src_end = np.full(n_feat_rows, -1, dtype=np.int64)
    for i in range(1, n_feat_rows):
        j = i - 1
        if j < len(y) and ok[j]:
            val[i] = float(y[j])
            src_end[i] = int(end[j])
    return val, src_end


def honest_ret5(hist: lab36.BookHistory, t_ns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Control: 2 x the mid change over the 5 minutes ending at t (as-of states; 0 where undefined). Inputs end
    at t."""
    def s2(u: np.ndarray) -> np.ndarray:
        k = np.searchsorted(hist.t, u, side="right") - 1
        out = np.zeros(len(u))
        ok = k >= 0
        kk = np.where(ok, k, 0)
        good = ok & hist.good[kk]
        out[good] = (hist.bid[kk] + hist.ask[kk])[good]
        return out
    return s2(t_ns) - s2(t_ns - 5 * MIN), t_ns.copy()


@pytest.fixture(scope="module")
def synth_day():
    day = ss.TARGETS[K_T]
    k_all = ss.ALL_DATES.index(day)
    op = src.opens(7)[day]
    ep = ss.episodes_for(day, k_all, K_T, np.random.default_rng(7))
    arr, _ = ss.ZLDay(day, k_all, 7_000 + k_all, op["ZL"], [], ep).run()
    kept, _ = data36.drop_records(arr, day, front=ss.front_of(day))
    return day, kept


def _labels(day: str, kept: np.ndarray, cutoff: int | None):
    end = ss.ct_ns(day, 13, 20) - 1
    rec = kept if cutoff is None else kept[kept["ts_recv"] <= cutoff]
    hist = lab36.replay_mbp1(rec, ss.front_of(day), ss.TICK["ZL"], end_ns=end)
    di = lab36.DayInputs(date=day, t0_ns=ss.ct_ns(day, 8, 35), close_ns=ss.ct_ns(day, 13, 13),
                         session_end_ns=ss.ct_ns(day, 13, 20), releases=(), limits=None,
                         tick=ss.TICK["ZL"], excluded=False, sigma_zl=ss.SIGMA_TB)
    cols, _ = lab36.compute_label(hist, di, "F15")
    return cols, hist


def test_canary_caught_by_lt1_truncation(synth_day) -> None:
    day, kept = synth_day
    full_cols, full_hist = _labels(day, kept, None)
    t_grid = ss.ct_ns(day, 8, 35) + np.arange(263, dtype=np.int64) * MIN
    prod_leak, _ = leak_from_labels(full_cols)
    prod_ret, _ = honest_ret5(full_hist, t_grid)
    rng = np.random.default_rng(LEAK_SEED)
    sample = np.sort(rng.choice(np.arange(6, 262), size=40, replace=False))
    leak_bad = ret_bad = 0
    for i in sample.tolist():
        t = int(t_grid[i])
        cols_t, hist_t = _labels(day, kept, t)
        re_leak, _ = leak_from_labels(cols_t)
        re_ret, _ = honest_ret5(hist_t, t_grid)
        leak_bad += int(prod_leak[i] != re_leak[i])
        ret_bad += int(prod_ret[i] != re_ret[i])
    print(f"LT5 LT1: {len(sample)} truncation times; canary mismatches {leak_bad}; honest-feature mismatches {ret_bad}")
    assert ret_bad == 0  # the honest feature survives truncation at t
    assert leak_bad > 0  # the canary does not: LT1 catches it


def test_canary_caught_by_lt2_span(synth_day) -> None:
    day, kept = synth_day
    cols, hist = _labels(day, kept, None)
    t_grid = ss.ct_ns(day, 8, 35) + np.arange(263, dtype=np.int64) * MIN
    _, leak_end = leak_from_labels(cols)
    _, ret_end = honest_ret5(hist, t_grid)
    assert int(np.sum(ret_end > t_grid)) == 0
    n_leak = int(np.sum(leak_end > t_grid))
    defined = int(np.sum(leak_end >= 0))
    print(f"LT5 LT2: canary rows reaching past t {n_leak} of {defined} defined; honest 0")
    assert n_leak == defined and n_leak > 150  # every defined canary value reaches past t


N_DATES = 60
H = 15


def _write_path_tables(root: Path, seed: int, leak: bool) -> None:
    import synth_search36 as g
    import search36 as s

    g.write_tables(root, g.synth_dates(N_DATES), ("F15",), seed=seed, beta=0.0)
    fdir = root / "features" / g.FEAT_SHA
    ldir = root / "labels" / g.LABEL_SHA / "F15"
    rng = np.random.default_rng(seed + 1)
    gs = 278 - H
    for d in g.synth_dates(N_DATES):
        t_ns = g.grid_t_ns(d)[:gs]
        path = np.concatenate([[0.0], np.cumsum(rng.normal(0.0, 5.52, 277))])  # mid at 08:35 + j min, ticks
        move = path[H:H + gs] - path[:gs]
        spread = np.where(rng.random(gs) < 0.8, 1.0, 2.0)
        n_long, n_short = move - spread - g.FEE, -move - spread - g.FEE
        y = np.where(n_long > 0, 1, np.where(n_short > 0, -1, 0)).astype(np.int8)
        ok = np.ones(gs, bool)
        cols = {"i": np.arange(gs, dtype=np.int16), "t_ns": t_ns, "entry_ok": ok, "row_ok": ok, "y": y,
                "n_long": n_long, "n_short": n_short, "w": g.uniqueness(ok, H),
                "span_end_ns": (t_ns + H * MIN + NS).astype(np.int64)}
        for side, net in (("long", n_long), ("short", n_short)):
            cols[f"{side}_made"] = ok
            cols[f"{side}_net"] = net
            cols[f"{side}_entry_ns"] = (t_ns + NS).astype(np.int64)
            cols[f"{side}_exit_ns"] = (t_ns + H * MIN + NS).astype(np.int64)
            cols[f"{side}_flags"] = np.zeros(gs, np.int16)
        pd.DataFrame(cols).to_parquet(ldir / f"{d}.parquet", index=False)
        if leak:
            fr = pd.read_parquet(fdir / f"{d}.parquet")
            v, _ = leak_from_labels({"y": y, "row_ok": ok, "span_end_ns": cols["span_end_ns"]})
            fr["F10_1"] = v  # the canary replaces one S_pool column; never a production column of its own
            fr.to_parquet(fdir / f"{d}.parquet", index=False)
    assert "LEAK" not in s.FEATURE_COLUMNS


def _run(root: Path) -> dict:
    import search36 as s

    cid = "E36-LF15L010A"
    for k in range(1, 7):
        res = s.run_fold(root, cid, k, threads=1, expected_n=None)
        assert res["status"] == "done", res
    return s.finalize_config(root, cid, expected_n=None)


def test_canary_absurd_cv_score(tmp_path: Path) -> None:
    clean, leaky = tmp_path / "clean", tmp_path / "leak"
    _write_path_tables(clean, 5, leak=False)
    _write_path_tables(leaky, 5, leak=True)
    s_clean, s_leak = _run(clean), _run(leaky)
    t_clean, t_leak = s_clean["t_stat"], s_leak["t_stat"]
    m_c, m_l = s_clean.get("moments"), s_leak.get("moments")
    sr_c = m_c.get("sharpe") if isinstance(m_c, dict) else None
    sr_l = m_l.get("sharpe") if isinstance(m_l, dict) else None
    print(f"LT5 CV: clean t {t_clean} SR {sr_c} trades {s_clean.get('trade_count')}; "
          f"leaked t {t_leak} SR {sr_l} trades {s_leak.get('trade_count')}")
    assert abs(t_clean) < 4.0
    assert t_leak > 10.0  # absurd: far beyond every P7.2 threshold on 60 dates
    # removed: the canary lived only in tmp_path; the production feature list has no such column
    import search36 as s

    assert "F10_1" in s.FEATURE_COLUMNS and not any("LEAK" in c for c in s.FEATURE_COLUMNS)
