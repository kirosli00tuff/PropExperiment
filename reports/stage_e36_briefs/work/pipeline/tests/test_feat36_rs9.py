"""Tests of feat36 for the lead's rulings R-S9-5, R-S9-6 and R-S9-7, with pins of R-S9-8 and R-S9-9
(E.36 lead session 10; FixCoderA3). Hand-built synthetic cases; each expected value is worked out in
the comments and was written before any run. The docstring of a test of a changed rule says what the
code before these rulings (code_sha12 b6c0249d60c7) gave; the pins pass on both. Synthetic data only
(RULES36 rule 4).

The early-close axis of these cases: (19:00 D-1, 07:45], (08:30, 12:05]. Marks 19:01..07:45 are axis
slots 0..764, 08:31..12:05 are slots 765..979, so p = 979 for t = 12:05 and for every closed t.
"""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import test_feat36 as tf  # noqa: E402  (the shared helpers; its tests are not re-collected)
from test_feat36 import (  # noqa: E402
    ACT_C,
    ACT_M,
    ACT_T,
    DAY,
    FRONT,
    MS,
    PREV,
    PZ,
    SB,
    TM9,
    TS9,
    ZM0,
    ZM_ID,
    ZS0,
    ZS_ID,
    R,
    T,
    W,
    _hist_wall,
    _l13_hist,
    bars,
    fv,
    info,
    no_bars,
    recs,
    refs,
)

F = tf.F
F09 = [f"L1_{k}" for k in range(1, 9)] + [f"L2_{k}" for k in range(1, 10)]  # the 17 F09 features
# R-S9-6: the F09 columns built from O(t). Not L1.7 (bar volumes) and not L2.1-L2.6 (S or M only).
USES_O = ("L1_1", "L1_2", "L1_3", "L1_4", "L1_5", "L1_6", "L1_8", "L2_7", "L2_8", "L2_9")
I_1205, I_1206, I_1207 = 210, 211, 212
SIG_ZS, SIG_ZM = 2.0, 1.25  # refs(): sigma_ZS and sigma_ZM
# rS_k and rM_k at p = 979 (t = 12:05 and t = 12:06), closes as in _bars: 979 % 7 = 6, 974 % 7 = 1,
# 964 % 7 = 5, 949 % 7 = 4; 979 % 11 = 0, 974 % 11 = 6, 964 % 11 = 7, 949 % 11 = 3
L2_AT_979 = {"L2_1": 5 / (SIG_ZS * math.sqrt(5)), "L2_2": 1 / (SIG_ZS * math.sqrt(15)),
             "L2_3": 2 / (SIG_ZS * math.sqrt(30)), "L2_4": -6 / (SIG_ZM * math.sqrt(5)),
             "L2_5": -7 / (SIG_ZM * math.sqrt(15)), "L2_6": -3 / (SIG_ZM * math.sqrt(30))}


def _early_axis(day: date = DAY) -> F.Axis:
    prev = day - timedelta(days=1)
    return F.build_axis(day, [(F.wall_ns(prev, 19, 0), F.wall_ns(day, 7, 45)),
                              (F.wall_ns(day, 8, 30), F.wall_ns(day, 12, 5))])


def _bars(ax: F.Axis, skip_zs: tuple[int, ...] = (), after: list[int] | None = None) -> dict:
    """ZL, ZS and ZM bars of volume 1 in every axis slot k (stamped mark k - 1 min): ZS closes at
    ZS0 + (k % 7) ticks, ZM at ZM0 + (k % 11) ticks, ZL at PZ, so every F09 window has variation.
    skip_zs: ZS stamps left out. after: stamps of further bars of all three roots (closed time)."""
    st = (ax.marks - F.MIN_NS).tolist()
    more = after or []
    return {"ZL": bars([(s_, PZ, 1, FRONT) for s_ in st + more]),
            "ZS": bars([(s_, ZS0 + (k % 7) * TS9, 1, ZS_ID)
                        for k, s_ in enumerate(st + more) if s_ not in skip_zs]),
            "ZM": bars([(s_, ZM0 + (k % 11) * TM9, 1, ZM_ID) for k, s_ in enumerate(st + more)])}


def _book(jump_ticks: int = 39) -> list[dict]:
    """The book PZ/PZ + T (5 x 5) from 19:00:30 on D-1; a closed-time update 0.256 s after the 12:05
    halt moves it jump_ticks (the shape of the record on the half days, FD2Trace K2)."""
    rows = [R(W(19, 0, 30, day=PREV), PZ, 5, PZ + T, 5)]
    if jump_ticks:
        rows.append(R(W(12, 5, 0, 256 * MS), PZ + jump_ticks * T, 5, PZ + (jump_ticks + 1) * T, 5,
                      act=ACT_C))
    return rows


def _feats(rows: list[dict], b: dict, ax: F.Axis):
    p1, _ = F.stream_day(recs(rows), b, ax)
    vals, oks = F.features_day(p1, info(), refs())
    return vals, oks, p1


# ------------------------------------------------------------------ R-S9-5 ----
def test_every_f09_feature_is_stale_at_wall_t_at_the_closed_rows_212_262_r_s9_5():
    """Old code: rows 212..262 copied row 210: every F09 valid, C_11 = C_12 = 1 (FD2Trace K3). The
    last bars are stamped 12:04, so from t = 12:07 on they are stamped earlier than t - 2 min."""
    ax = _early_axis()
    vals, oks, _ = _feats(_book(), _bars(ax), ax)
    for i in range(I_1207, F.N_GRID):
        for name in F09:
            assert fv(vals, oks, i, name) is None, (i, name)  # fv: an invalid value is stored 0
        assert fv(vals, oks, i, "C_11") == 0.0 and fv(vals, oks, i, "C_12") == 0.0, i


def test_the_open_end_of_the_session_keeps_its_f09_values_r_s9_5():
    """12:05:00 is open time (R-S7-4): no F09 value changes at row 210 (passes on the old code).
    L1.3 at p = 979: O = 60.005, S = 1400 + 6 x 0.25 = 1401.5, M = 400 + 0 x 0.1 = 400;
    a + b_S S + b_M M = 37.975 + 14.015 + 8 = 59.99; e = 0.015 c/lb = 1.5 ticks; / sd_e 2 = 0.75."""
    ax = _early_axis()
    vals, oks, _ = _feats(_book(), _bars(ax), ax)
    assert fv(vals, oks, I_1205, "L1_3") == pytest.approx(0.75)
    assert fv(vals, oks, I_1205, "L1_7") == pytest.approx(1 / 3)  # 15 bars of each root
    for name, want in L2_AT_979.items():
        assert fv(vals, oks, I_1205, name) == pytest.approx(want), name
    assert fv(vals, oks, I_1205, "C_11") == 1.0 and fv(vals, oks, I_1205, "C_12") == 1.0


def test_staleness_at_a_closed_minute_is_per_root_r_s9_5():
    """No ZS bar stamped 12:04: at t = 12:06 the last ZS bar (12:03) is stamped earlier than t - 2
    min, while ZM's (12:04) is not. G3: the features using ZS leave, those using only ZM stay.
    Old code: ZS read at the 12:05 mark, where 12:03 is t - 2 min: L2.1-L2.3 and L1.7 were valid."""
    ax = _early_axis()
    vals, oks, _ = _feats(_book(), _bars(ax, skip_zs=(W(12, 4),)), ax)
    for name in ("L2_1", "L2_2", "L2_3", "L1_7"):
        assert fv(vals, oks, I_1206, name) is None, name
    for name in ("L2_4", "L2_5", "L2_6"):
        assert fv(vals, oks, I_1206, name) == pytest.approx(L2_AT_979[name]), name
    # at t = 12:05 the 12:03 bar is t - 2 min: rS_5 = (978 % 7 - 974 % 7)/(2 sqrt 5) = 4/(2 sqrt 5)
    assert fv(vals, oks, I_1205, "L2_1") == pytest.approx(4 / (SIG_ZS * math.sqrt(5)))
    assert fv(vals, oks, I_1205, "L1_7") == pytest.approx(15 / (15 + 14 + 15))  # V_ZS(15) = 14


def test_a_closed_time_bar_does_not_make_a_root_fresh_reading_fixcodera3_1():
    """READING FixCoderA3-1: only a bar on the axis counts. Bars stamped 12:05..12:56 lie in closed
    time; t = 12:06 still has the axis bar of 12:04 at t - 2 min, t >= 12:07 has none. Old code:
    every row 212..262 valid."""
    ax = _early_axis()
    later = [W(12, 5) + j * F.MIN_NS for j in range(52)]
    vals, oks, _ = _feats(_book(), _bars(ax, after=later), ax)
    for name in ("L2_1", "L2_4", "L1_7"):
        assert fv(vals, oks, I_1206, name) is not None, name
    for i in (I_1207, 240, F.N_GRID - 1):
        for name in F09:
            assert fv(vals, oks, i, name) is None, (i, name)


# ------------------------------------------------------------------ R-S9-6 ----
@pytest.mark.parametrize("jump_ticks", [39, 0])
def test_o_is_undefined_at_the_closed_minute_12_06_with_fresh_bars_r_s9_6(jump_ticks: int):
    """t = 12:06: the 12:04 bars are t - 2 min, so S(t) and M(t) stand, but O(t) is undefined, with
    or without a closed-time update. Columns that leave: L1.1, L1.2, L1.3, L1.4, L1.5, L1.6, L1.8,
    L2.7, L2.8, L2.9, and so C_11 and C_12. Columns that stay: L1.7 (a window of bar volumes) and
    L2.1-L2.6 (no O). Old code: O read at the 12:05 mark: all valid, flags 1."""
    ax = _early_axis()
    vals, oks, _ = _feats(_book(jump_ticks), _bars(ax), ax)
    for name in USES_O:
        assert fv(vals, oks, I_1206, name) is None, name
    assert fv(vals, oks, I_1206, "C_11") == 0.0 and fv(vals, oks, I_1206, "C_12") == 0.0
    assert fv(vals, oks, I_1206, "L1_7") == pytest.approx(1 / 3)
    for name, want in L2_AT_979.items():
        assert fv(vals, oks, I_1206, name) == pytest.approx(want), name


# ------------------------------------------------------------------ R-S9-7 (i) ----
def _sigma_day(ax: F.Axis, jump_ticks: int) -> dict:
    """D's mid 60.01 from 19:00:30 on D-1, +1 tick at 10:00:30, +3 at 12:04:30, jump_ticks at
    12:05:00.256. Spread 2 ticks. Changes of the wall-minute mids: +1 in (10:00, 10:01], +3 in
    (12:04, 12:05], jump_ticks in (12:05, 12:06]; the rest 0."""
    rows = [R(W(19, 0, 30, day=PREV), PZ, 5, PZ + 2 * T, 5),
            R(W(10, 0, 30), PZ + T, 5, PZ + 3 * T, 5),
            R(W(12, 4, 30), PZ + 4 * T, 5, PZ + 6 * T, 5)]
    if jump_ticks:
        rows.append(R(W(12, 5, 0, 256 * MS), PZ + (4 + jump_ticks) * T, 5,
                      PZ + (6 + jump_ticks) * T, 5, act=ACT_C))
    p1, _ = F.stream_day(recs(rows), no_bars(), ax)
    return p1


def _regular_19() -> list[dict]:
    """19 regular dates: 278 changes, +2 ticks once and -0.5 once. Over the 19: n = 5282 changes,
    sum = 19 x 1.5 = 28.5, sum of squares = 19 x 4.25 = 80.75."""
    ch = np.zeros(278)
    ch[5], ch[100] = 2.0, -0.5
    return [_hist_wall(list(ch)) for _ in range(19)]


def _sd(n: int, s1: float, s2: float) -> float:
    return math.sqrt(s2 / n - (s1 / n) ** 2)


@pytest.mark.parametrize("jump_ticks", [39, 0])
def test_sigma_zl_pools_210_intervals_from_an_early_close_date_r_s9_7(jump_ticks: int):
    """From the early-close date: 210 intervals (08:35..12:05), sum 1 + 3 = 4, squares 1 + 9 = 10,
    with (12:04, 12:05] kept and (12:05, 12:06] gone, whatever it holds. Pool: n = 5282 + 210 =
    5492, s1 = 32.5, s2 = 90.75. Old code: n = 5560, and at jump 39 s1 = 71.5, s2 = 1611.75."""
    p1 = _sigma_day(_early_axis(), jump_ticks)
    ok, iid = p1["zl_wok"], p1["zl_wiid"]
    assert ok[I_1205] and not ok[I_1206:].any()
    assert int(np.count_nonzero(ok[1:] & ok[:-1] & (iid[1:] == iid[:-1]))) == 210
    assert F.sigma_zl(_regular_19() + [p1]) == pytest.approx(_sd(5492, 32.5, 90.75), rel=1e-12)


def test_sigma_zl_counts_the_interval_ending_at_the_halt_r_s9_7():
    """Only (12:04, 12:05] moves on the early-close date (jump 0): n = 5492 and the +3 is in the
    pool. Dropping it would give s1 = 29.5, s2 = 81.75. Passes on the old code only with n = 5560,
    so it fails there on n, not on the +3."""
    p1 = _sigma_day(_early_axis(), 0)
    got = F.sigma_zl(_regular_19() + [p1])
    assert got == pytest.approx(_sd(5492, 32.5, 90.75), rel=1e-12)
    assert got != pytest.approx(_sd(5492, 29.5, 81.75), rel=1e-6)


def test_a_late_open_date_loses_its_closed_minutes_too_r_s9_7():
    """(19:00 D-1, 07:45], (09:30, 13:20]: wall 08:35..09:30 (56 minutes) are closed, 09:31.. open.
    Old code: zl_wok true at all 279 (the overnight book)."""
    ax = F.build_axis(DAY, [(W(19, 0, day=PREV), W(7, 45)), (W(9, 30), W(13, 20))])
    p1, _ = F.stream_day(recs([R(W(19, 0, 30, day=PREV), PZ, 5, PZ + 2 * T, 5),
                               R(W(9, 30, 0, 500 * MS), PZ, 5, PZ + 2 * T, 5, act=ACT_M)]),
                         no_bars(), ax)
    assert np.flatnonzero(~p1["zl_wok"]).tolist() == list(range(56))


# ------------------------------------------------------------------ R-S9-7 (ii) ----
def _early_fit_date() -> tuple[dict, F.DayInfo]:
    """An early-close date whose open wall samples satisfy O = 1 + 0.01 S + 0.02 M exactly (zero
    residual), (S, M) cycling over the 4 corners of _l13_hist. Each minute's book update comes at
    u - 30 s, the ZS and ZM bars are stamped u - 1 min. A closed-time update at 12:05:00.3 moves the
    book +39 ticks; at 12:06 both roots' 12:04 bars still count through the w - 2 min fallback."""
    d = DAY - timedelta(days=1)
    ax = _early_axis(d)
    rows, zs, zm = [], [], []
    for j in range(I_1205 + 1):
        u = int(ax.wall[j])
        ds, dm = j % 2, (j // 2) % 2  # (0, 0), (1, 0), (0, 1), (1, 1)
        mid = (2300 + ds + 2 * dm) * T  # O = 1 + 14 + 8 = 23 c/lb at the corner (1400, 400)
        rows.append(R(u - 30 * F.NS, mid - T, 5, mid + T, 5))
        zs.append((u - F.MIN_NS, (1400 + ds) * 10**9, 1, ZS_ID))
        zm.append((u - F.MIN_NS, (400 + dm) * 10**9, 1, ZM_ID))
    last = int(ax.wall[I_1205])
    mid = (2300 + 2 + 39) * T  # 210 % 4 = 2: the corner (1400, 401), O = 23.02, then +39 ticks
    rows.append(R(last + 300 * MS, mid - T, 5, mid + T, 5, act=ACT_C))
    p1, _ = F.stream_day(recs(rows), {"ZL": bars([]), "ZS": bars(zs), "ZM": bars(zm)}, ax)
    return p1, info(day=d)


def test_a_fit_sample_at_a_closed_wall_minute_leaves_the_l13_fit_r_s9_7():
    """Two regular dates of 276 balanced samples with residuals +-2 ticks (orthogonal to 1, S, M)
    and the early-close date's 211 samples at 08:35..12:05 with residual 0: OLS returns the relation
    exactly, a = 1, b_S = 0.01, b_M = 0.02; n = 552 + 211 = 763; SSR = 552 x 0.02^2, so sd_e =
    sqrt(552 x 4/763) ticks. Old code: the 12:06 sample at +39 ticks entered: n = 764, coefficients
    off."""
    he, ie = _early_fit_date()
    assert he["zs_wbok"][I_1206] and he["zm_wbok"][I_1206]  # the sample's bars do exist
    assert not he["zs_wbok"][I_1207]
    f = F.l13_fit(info(), _l13_hist(r_ticks=2.0, n_dates=2) + [(he, ie)])
    assert f["n_dates"] == 3 and f["n_samples"] == 763
    assert f["b_S"] == pytest.approx(0.01, rel=1e-9) and f["b_M"] == pytest.approx(0.02, rel=1e-9)
    assert f["a"] == pytest.approx(1.0, rel=1e-9)
    assert f["sd_e"] == pytest.approx(math.sqrt(552 * 4 / 763), rel=1e-9)


# ------------------------------------------------------------------ pins, both codes ----
def test_l1_4_at_i0_on_an_fd2_axis_is_invalid_r_s9_8():
    """A's value before and after: zC30(t - 5) at 08:35 is L1.1 as known at 08:30, the previous
    date's 13:20 mark, where D has shown no bar. L1.1 at t itself stands; at i = 1 the lagged mark
    is 08:31, with D's 08:30 bars usable."""
    ax = F.build_axis(DAY, [(W(8, 30), W(13, 20))],
                      prev_interval=(W(8, 30, day=PREV), W(13, 20, day=PREV)))
    rows = [R(W(8, 30, 0, 500 * MS, day=PREV), PZ, 5, PZ + T, 5)]
    vals, oks, _ = _feats(rows, _bars(ax), ax)
    assert fv(vals, oks, 0, "L1_4") is None and fv(vals, oks, 0, "C_11") == 0.0
    assert fv(vals, oks, 0, "L1_1") is not None
    assert fv(vals, oks, 1, "L1_4") is not None


def test_window_references_at_a_closed_mark_equal_the_12_05_window_r_s9_9():
    """A buy of 3 at 12:04:30 and a closed-time buy of 7 at 12:30, which enters no window. Every
    closed mark holds the window ending at the halt: V_ZL(15) = 3, TI_5 = 3/3 = 1, C.5 = log(4/6)
    with Vbar 5. The minute before the buy has V_ZL(15) = 0."""
    ax = _early_axis()
    rows = _book() + [R(W(12, 30), PZ + 39 * T, 5, PZ + 40 * T, 5, act=ACT_T, side=SB,
                        px=PZ + 40 * T, sz=7)]
    rows.insert(1, R(W(12, 4, 30), PZ, 5, PZ + T, 5, act=ACT_T, side=SB, px=PZ + T, sz=3))
    vals, oks, p1 = _feats(rows, no_bars(), ax)
    assert p1["ref_v15"][I_1205 - 1] == 0.0
    assert (p1["ref_v15"][I_1205:] == 3.0).all() and len(p1["ref_v15"][I_1205:]) == 69
    for key in ("ref_aofi5", "ref_aofi15", "ref_aofi30", "ref_sw15", "ref_arf15", "ref_lam"):
        a = p1[key]
        assert np.array_equal(a[I_1205:], np.full(69, a[I_1205]), equal_nan=True), key
    for i in (I_1205, I_1206, 240, F.N_GRID - 1):
        assert fv(vals, oks, i, "F10_4") == pytest.approx(1.0), i
        assert fv(vals, oks, i, "C_5") == pytest.approx(math.log(4 / 6)), i


def test_a_regular_date_has_no_closed_minute_and_keeps_its_values():
    """The same book and bars on a regular axis: p = 980 at 12:06 and 1031 at 12:57. 12:06: S = 1400
    + 0 x 0.25, M = 400 + 1 x 0.1; fit 37.975 + 14 + 8.002 = 59.977, e = 2.8 ticks, L1.3 = 1.4;
    rS_5 = (0 - 2)/(2 sqrt 5), rM_5 = (1 - 7)/(1.25 sqrt 5). 12:57: S = 1400.5, M = 400.8; fit
    37.975 + 14.005 + 8.016 = 59.996, e = 0.9 ticks, L1.3 = 0.45; rS_5 = (2 - 4)/(2 sqrt 5),
    rM_5 = (8 - 3)/(1.25 sqrt 5)."""
    ax = F.axis(DAY)
    vals, oks, p1 = _feats(_book(0), _bars(ax), ax)
    assert p1["zl_wok"].all() and len(p1["zl_wok"]) == 279
    assert np.array_equal(p1["zl_wok"], p1["zl_ok"][ax.map_pos])
    want = {I_1206: (1.4, -2 / (SIG_ZS * math.sqrt(5)), -6 / (SIG_ZM * math.sqrt(5))),
            F.N_GRID - 1: (0.45, -2 / (SIG_ZS * math.sqrt(5)), 5 / (SIG_ZM * math.sqrt(5)))}
    for i, (l13, rs, rm) in want.items():
        assert fv(vals, oks, i, "L1_3") == pytest.approx(l13), i
        assert fv(vals, oks, i, "L2_1") == pytest.approx(rs), i
        assert fv(vals, oks, i, "L2_4") == pytest.approx(rm), i
        assert fv(vals, oks, i, "L1_7") == pytest.approx(1 / 3), i
        assert fv(vals, oks, i, "C_11") == 1.0 and fv(vals, oks, i, "C_12") == 1.0, i


def test_a_regular_date_pools_all_278_intervals_r_s9_7():
    """The same records as the early-close case on a regular axis: 12:05:00.256 is open time, so the
    +39 stays: n = 5282 + 278 = 5560, s1 = 28.5 + 43 = 71.5, s2 = 80.75 + 1 + 9 + 1521 = 1611.75."""
    p1 = _sigma_day(F.axis(DAY), 39)
    assert F.sigma_zl(_regular_19() + [p1]) == pytest.approx(_sd(5560, 71.5, 1611.75), rel=1e-12)
