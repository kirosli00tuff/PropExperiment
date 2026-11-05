"""Tests of feat36 (E.36 B1, Coder-A features; brief_FeatureCoder.md deliverable 2).

Hand-built cases with the arithmetic in the comments: the open-time axis, ts_recv ordering,
book-update stepping, sigma_X, the trailing references, the L1.3 fit, every one of the 43 P4
features, G1 (nothing after t matters), G2 (segments, front changes, roll chaining), G3 (invalid ->
0 and the family flag), G4 (exactly the clipped IDs), G6 (no feature reads ts_recv - ts_event),
rule B and LT12 (F10.7 rise-then-fall, both placements of a post-fill reduction in F10.9).
Synthetic data only (RULES36 rule 4).
"""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

PIPE = Path(__file__).resolve().parents[1]
if str(PIPE) not in sys.path:
    sys.path.insert(0, str(PIPE))

import data36  # noqa: E402  (record dtypes only; no data is read)
import feat36 as F  # noqa: E402

DAY = date(2022, 3, 22)  # a Tuesday, CDT
PREV = DAY - timedelta(days=1)
FRONT, ZS_ID, ZM_ID = 101, 201, 301
T = F.TICK9["ZL"]  # 0.01 c/lb = 10,000,000
TS9, TM9 = F.TICK9["ZS"], F.TICK9["ZM"]
P = 600 * T  # ZL bid 60.00 c/lb
UNDEF = F.I64_MAX
ACT_A, ACT_C, ACT_M, ACT_T, ACT_F, ACT_R = (ord(c) for c in "ACMTFR")
SA, SB, SN = F.SIDE_ASK, F.SIDE_BID, F.SIDE_NONE
MS = 1_000_000  # ns


def W(hh: int, mm: int, ss: int = 0, ns: int = 0, day: date = DAY) -> int:
    """CT wall time on ``day`` as UTC ns."""
    return F.wall_ns(day, hh, mm, ss) + ns


def R(ts: int, b: int, bs: int, a: int, as_: int, act: int = ACT_A, side: int = SN,
      px: int = UNDEF, sz: int = 0, last: bool = True, bad: bool = False,
      ev: int | None = None, iid: int = FRONT) -> dict:
    """One MBP-1 record: its top-of-book state after the record (bid, bid size, ask, ask size)."""
    fl = (F.F_LAST if last else 0) | (F.F_MAYBE_BAD_BOOK if bad else 0)
    return {"ts_recv": ts, "ts_event": ts - 5 * MS if ev is None else ev, "action": act,
            "side": side, "price": px, "size": sz, "flags": fl, "bid_px_00": b,
            "ask_px_00": a, "bid_sz_00": bs, "ask_sz_00": as_, "instrument_id": iid}


def recs(rows: list[dict]) -> np.ndarray:
    arr = np.zeros(len(rows), dtype=data36.MBP1_SPLIT)
    for k, r in enumerate(rows):
        for key, v in r.items():
            arr[k][key] = v
    return arr


def bars(rows: list[tuple[int, int, int, int]]) -> np.ndarray:
    """ohlcv-1m bars (stamp, close, volume, instrument_id)."""
    arr = np.zeros(len(rows), dtype=data36.BAR_DTYPE)
    for k, (st, cl, vol, iid) in enumerate(rows):
        arr[k]["ts_event"], arr[k]["close"], arr[k]["volume"] = st, cl, vol
        arr[k]["open"] = arr[k]["high"] = arr[k]["low"] = cl
        arr[k]["instrument_id"] = iid
    return arr


def no_bars() -> dict[str, np.ndarray]:
    return {r: bars([]) for r in ("ZL", "ZS", "ZM")}


def at(ax: F.Axis, t: int) -> int:
    """Axis index of mark t."""
    k = int(np.searchsorted(ax.marks, t))
    assert ax.marks[k] == t
    return k


def cnt_win(tab: dict, ax: F.Axis, key: str, t: int, k: int) -> int:
    return int(F.win(tab["zl_cnt"][F.CI[key]], at(ax, t), k))


def info(**kw) -> F.DayInfo:
    base = dict(day=DAY, zl_front=FRONT, zs_ids=(ZS_ID,), zm_ids=(ZM_ID,), seg=7,
                prev_zl_front=FRONT, prev_bar_ids=((ZS_ID,), (ZM_ID,), (FRONT,)), prev_seg=7)
    base.update(kw)
    return F.DayInfo(**base)


# ------------------------------------------------------------------ the open-time axis ----
def test_axis_skips_pause_and_close_and_samples_the_junction_at_0745():
    ax = F.axis(DAY)
    m = ax.marks
    assert m[0] == W(19, 1, day=PREV) and m[-1] == W(13, 20)
    assert len(m) == 765 + 290  # 19:01..07:45 and 08:31..13:20
    k = at(ax, W(7, 45))
    assert m[k + 1] == W(8, 31)  # 07:46..08:30 are not open time
    p = int(ax.map_pos[0])
    assert m[p] == W(8, 35)
    # sample points t - j min, j = 1..15 at t = 08:35 (READING E33:FA-1: 08:30 is sampled at 07:45)
    assert [m[p - j] for j in (1, 4, 5, 6, 15)] == [W(8, 34), W(8, 31), W(7, 45), W(7, 44),
                                                    W(7, 35)]
    assert len(ax.wall) == 279 and ax.wall[0] == W(8, 35) and ax.wall[-1] == W(13, 13)
    # the 300 one-second marks of F10.8 at 08:35 are 08:30:01 .. 08:35:00
    g = int(ax.grid_sec[0])
    assert ax.secs[g] == W(8, 35) and ax.secs[g - 299] == W(8, 30, 1)


def test_axis_early_close_maps_closed_minutes_to_the_halt():
    ax = F.build_axis(DAY, [(W(19, 0, day=PREV), W(7, 45)), (W(8, 30), W(12, 5))])
    j = (12 * 60 + 10) - (8 * 60 + 35)  # wall 12:10 is index 215
    assert ax.marks[ax.map_pos[j]] == W(12, 5)  # ruling R-B3-FD1: the last open mark
    assert ax.secs[ax.grid_sec[j]] == W(12, 5)


def test_axis_without_overnight_starts_with_the_previous_day_session():
    ax = F.build_axis(DAY, [(W(8, 30), W(13, 20))],
                      prev_interval=(W(8, 30, day=PREV), W(13, 20, day=PREV)))
    assert ax.n_prev == 290
    p = int(ax.map_pos[0])
    assert p == 294 and ax.marks[p - 5] == W(13, 20, day=PREV)  # ruling R-B3-FD2


def test_axis_wall_minutes_equal_cal36_grid_across_dst():
    import cal36

    for d in (date(2022, 1, 11), date(2022, 7, 12)):  # CST and CDT
        ax = F.axis(d)
        assert np.array_equal(ax.wall[:F.N_GRID], cal36.grid_ns(d, 15))
    hour_utc = [int(F.axis(d).wall[0] // (3600 * 10**9)) % 24
                for d in (date(2022, 1, 11), date(2022, 7, 12))]
    assert hour_utc == [14, 13]  # 08:35 CST = 14:35 UTC, 08:35 CDT = 13:35 UTC (LT13)


# ------------------------------------------------------------- stream: ordering and updates ----
def test_records_out_of_ts_recv_order_are_refused():
    rows = [R(W(9, 0, 2), P, 5, P + T, 5), R(W(9, 0, 1), P, 5, P + T, 5)]
    with pytest.raises(ValueError, match="ts_recv order"):
        F.stream_zl(recs(rows), F.axis(DAY))


def test_book_state_steps_only_at_f_last_records_of_any_action():
    ax = F.axis(DAY)
    rows = [R(W(9, 0, 10), P, 5, P + T, 6, last=False),  # no F_LAST: no book update yet
            R(W(9, 1, 30), P, 4, P + T, 6, act=ACT_F),  # an F record ending a batch: an update
            R(W(9, 2, 30), P, 4, P + 2 * T, 3, act=ACT_R)]  # an R record ending a batch
    tab, st = F.stream_zl(recs(rows), ax)
    q1, q2, q3 = at(ax, W(9, 1)), at(ax, W(9, 2)), at(ax, W(9, 3))
    assert not tab["zl_ok"][q1]  # 09:00:10 had no F_LAST: the book is still undefined
    assert tab["zl_ok"][q2] and tab["zl_raw2"][q2] == 2 * P + T and tab["zl_touch"][q2] == 10
    assert tab["zl_spread"][q3] == 2 * T and tab["zl_touch"][q3] == 7
    assert st["updates"] == 2 and st["trades_open"] == 0  # F and R are no trades
    assert int(tab["zl_cnt"][F.CI["vol"], -1]) == 0


def test_bad_batch_marks_only_its_update_and_locked_book_has_no_mid():
    ax = F.axis(DAY)
    rows = [R(W(9, 0, 1), P, 5, P + T, 5),
            R(W(9, 1, 10), P, 5, P + T, 5, last=False, bad=True),  # flag on a non-last record
            R(W(9, 1, 11), P, 4, P + T, 5),  # its batch's update is bad
            R(W(9, 2, 5), P, 4, P + T, 5),  # the next good update
            R(W(9, 3, 5), P + T, 4, P + T, 5)]  # locked: bid = ask
    tab, _ = F.stream_zl(recs(rows), ax)
    ok = [bool(tab["zl_ok"][at(ax, W(9, m))]) for m in (1, 2, 3, 4)]
    assert ok == [True, False, True, False]


# ------------------------------------------------------------------ stream: counts ----
def test_trade_counted_by_its_own_ts_recv_and_closed_time_excluded():
    ax = F.axis(DAY)
    rows = [R(W(8, 0), P, 5, P + T, 5, act=ACT_T, side=SB, px=P + T, sz=9),  # in the pause
            R(W(9, 0, 1), P, 5, P + T, 5),
            R(W(9, 0, 59, 900 * MS), P, 5, P + T, 5, act=ACT_T, side=SB, px=P + T, sz=3,
              last=False),  # its batch ends after 09:01:00
            R(W(9, 1, 0, 100 * MS), P, 5, P + T, 2, act=ACT_C),
            R(W(9, 1, 10), P, 5, P + T, 2, act=ACT_T, side=SA, px=P, sz=1, last=False),
            R(W(9, 1, 11), P, 5, P + T, 2, act=ACT_F, sz=4),  # an F record: no trade
            R(W(9, 1, 12), P, 5, P + T, 2, act=ACT_T, side=SN, px=P, sz=2)]
    tab, _ = F.stream_zl(recs(rows), ax)
    assert cnt_win(tab, ax, "vol", W(9, 1), 1) == 3  # G1: the T at 09:00:59.9 counts at 09:01
    assert cnt_win(tab, ax, "buy", W(9, 1), 1) == 3
    assert cnt_win(tab, ax, "vol", W(9, 2), 1) == 3  # 1 (side A) + 2 (side N); the F adds 0
    assert cnt_win(tab, ax, "sell", W(9, 2), 1) == 1 and cnt_win(tab, ax, "buy", W(9, 2), 1) == 0
    assert cnt_win(tab, ax, "vol", W(8, 31), 1) == 0  # (07:45, 08:31] holds no open-time trade
    assert cnt_win(tab, ax, "ntr", W(9, 2), 2) == 3


def test_ofi_terms_first_update_one_sided_pairs_and_crossed_states():
    ax = F.axis(DAY)
    rows = [R(W(9, 0, 10), P, 5, P + T, 6),  # first update of the session: no term (FD3a)
            R(W(9, 0, 20), P, 7, P + T, 6),  # e = 7 - 5 - 6 + 6 = 2
            R(W(9, 0, 30), P + T, 1, P + 2 * T, 4),  # e = +qb_n 1 + qa_{n-1} 6 = 7
            R(W(9, 1, 30), P + T, 1, UNDEF, 0),  # one-sided: the pair (n-1, n) is not computable
            R(W(9, 1, 40), P + T, 2, P + 2 * T, 4),  # its successor pair also not computable
            R(W(9, 2, 10), P + 2 * T, 3, P + T, 2)]  # crossed but two-sided: literal e_n
    tab, st = F.stream_zl(recs(rows), ax)
    assert cnt_win(tab, ax, "ofi", W(9, 1), 1) == 9 and cnt_win(tab, ax, "ofi_bad", W(9, 1), 1) == 0
    assert cnt_win(tab, ax, "ofi_bad", W(9, 2), 1) == 2
    # crossed pair: bid P+T -> P+2T (up): +3; bid <= ? no; ask P+2T -> P+T (down): -qa_n 2;
    # ask >= ? no: e = 3 - 2 = 1
    assert cnt_win(tab, ax, "ofi", W(9, 3), 1) == 1
    assert st["ofi_terms"] == 3 and st["ofi_bad_pairs"] == 2


# ------------------------------------------------------------------ bars and rule B ----
def test_rule_b_bar_stamped_t_minus_1_usable_bar_stamped_t_not():
    ax = F.axis(DAY)
    b = {"ZL": bars([]), "ZM": bars([]),
         "ZS": bars([(W(9, 59), 1400 * TS9, 5, ZS_ID), (W(10, 0), 1404 * TS9, 7, ZS_ID)])}
    tab, _ = F.bar_tables(b, ax)
    q = at(ax, W(10, 0))
    assert tab["zs_bok"][q] and tab["zs_bclose"][q] == 1400 * TS9  # the bar stamped t - 1 min
    assert tab["zs_bclose"][q + 1] == 1404 * TS9  # at 10:01 the 10:00 bar is the rule-B bar
    assert tab["zs_bok"][q + 2] and tab["zs_bclose"][q + 2] == 1404 * TS9  # stamped t - 2: ok
    assert not tab["zs_bok"][q + 3] and tab["zs_bstale"][q + 3]  # last bar before t - 2: stale
    j = (10 * 60) - (8 * 60 + 35)  # wall index of 10:00
    assert tab["zs_wsok"][j] and tab["zs_wsclose"][j] == 1400 * TS9
    assert not tab["zs_wsok"][j + 2] and tab["zs_wbok"][j + 2]  # strict vs staleness-bounded
    assert int(F.win(tab["zs_bvolcum"], q + 1, 2)) == 12  # bars covering (09:59, 10:01]


def test_staleness_on_the_wall_clock_at_the_first_open_mark():
    ax = F.axis(DAY)
    b = no_bars()
    b["ZS"] = bars([(W(7, 44), ZS0, 3, ZS_ID)])
    tab, _ = F.bar_tables(b, ax)
    q = at(ax, W(8, 31))
    # at 08:31 the last bar is stamped 07:44, earlier than t - 2 min = 08:29: stale (READING
    # FeatureCoder-1), though it is only two marks back on the open-time axis
    assert tab["zs_bok"][q - 1] and tab["zs_bstale"][q] and not tab["zs_bok"][q]
    b["ZS"] = bars([(W(7, 44), ZS0, 3, ZS_ID), (W(8, 30), ZS0 + TS9, 4, ZS_ID)])
    tab, _ = F.bar_tables(b, ax)
    assert tab["zs_bok"][q] and tab["zs_bclose"][q] == ZS0 + TS9  # the opening bar is usable
    assert tab["zs_bok"][q + 1] and not tab["zs_bok"][q + 2]  # 08:32 fresh, 08:33 stale


def test_bar_volume_window_at_0835_reaches_back_across_the_pause():
    ax = F.axis(DAY)
    stamps = [W(7, 34), W(7, 35), W(7, 44), W(8, 30), W(8, 34), W(8, 35)]
    b = no_bars()
    b["ZL"] = bars([(s, P, 1 + k, FRONT) for k, s in enumerate(stamps)])
    tab, _ = F.bar_tables(b, ax)
    p = int(ax.map_pos[0])
    # the 15 bars stamped 07:35-07:44 and 08:30-08:34: volumes 2 + 3 + 4 + 5 = 14 (07:34 and
    # 08:35 are outside)
    assert int(F.win(tab["zl_bvolcum"], p, 15)) == 14


# ------------------------------------------------------------------ sigma_X and references ----
def _hist_wall(changes: list[float], ok_mask: np.ndarray | None = None, iid: int = FRONT) -> dict:
    """A history date's wall-minute ZL mids built from mid changes (ticks) at the 278 intervals."""
    mids = np.concatenate([[1000.0], 1000.0 + np.cumsum(changes)])
    raw2 = np.round(mids * 2 * T).astype(np.int64)
    ok = np.ones(F.N_REF, bool) if ok_mask is None else ok_mask
    return {"zl_wraw2": raw2, "zl_wok": ok, "zl_wiid": np.full(F.N_REF, iid, np.int64)}


def test_sigma_zl_pools_valid_changes_over_20_dates_by_hand():
    # each date: 278 changes, one of +2 ticks, one of -0.5, the rest 0; one date has an undefined
    # mid at minute 10, which removes the intervals (9, 10] and (10, 11]
    h = []
    for k in range(20):
        ch = np.zeros(278)
        ch[5], ch[100] = 2.0, -0.5
        okm = np.ones(F.N_REF, bool)
        if k == 3:
            okm[10] = False
        h.append(_hist_wall(list(ch), okm, iid=FRONT + (k % 2)))  # fronts differ: chained
    # pooled: n = 20 * 278 - 2 = 5558 changes; sum = 20 * 1.5 = 30; sum of squares = 20 * 4.25
    n, s1, s2 = 5558, 30.0, 85.0
    want = math.sqrt(s2 / n - (s1 / n) ** 2)
    assert F.sigma_zl(h) == pytest.approx(want, rel=1e-12)
    assert F.sigma_zl(h[1:] + [None]) is None and F.sigma_zl(h[1:]) is None  # FA-15


def test_sigma_bar_skips_intervals_with_a_missing_bar():
    h = []
    for _k in range(20):
        c = 1400 * TS9 + np.arange(F.N_REF, dtype=np.int64) % 2 * TS9  # +1, -1, +1 ... ticks
        ok = np.ones(F.N_REF, bool)
        ok[50] = False  # the bar stamped w - 1 min is missing at minute 50: two intervals skip
        h.append({"zs_wsclose": c, "zs_wsok": ok, "zs_wsiid": np.full(F.N_REF, ZS_ID)})
    # per date 276 changes of +-1 tick: 138 of each sign (intervals 50 and 51 removed are one +1
    # and one -1), so the mean is 0 and the population SD is exactly 1
    assert F.sigma_bar(h, "ZS") == pytest.approx(1.0, rel=1e-12)


def test_pooled_reference_mean_median_over_defined_marks():
    h = [{"x": np.array([1.0, np.nan, 3.0])} for _ in range(20)]
    assert F.pooled_ref(h, "x") == pytest.approx(2.0)
    h[0] = {"x": np.array([np.nan, np.nan, 10.0])}
    # values: 19 x {1, 3} and one 10: mean (19 * 4 + 10)/39; median of 39 values = 3
    assert F.pooled_ref(h, "x") == pytest.approx(86 / 39)
    assert F.pooled_ref(h, "x", median=True) == 3.0
    assert F.pooled_ref(h[:19], "x") is None


def _l13_hist(r_ticks: float, n_dates: int = 10, seg: int = 7,
              release: bool = False) -> list[tuple[dict, F.DayInfo] | None]:
    """History dates whose wall-minute samples satisfy O = 1 + 0.01 S + 0.02 M + e exactly,
    (S, M) cycling over 4 corners with residuals (+r, -r, -r, +r): orthogonal to 1, S and M."""
    out = []
    corners = [(1400.0, 400.0, 1), (1401.0, 400.0, -1), (1400.0, 401.0, -1), (1401.0, 401.0, 1)]
    for k in range(n_dates):
        d = DAY - timedelta(days=20 - k)
        s = np.array([corners[j % 4][0] for j in range(F.N_REF)])
        m = np.array([corners[j % 4][1] for j in range(F.N_REF)])
        e = np.array([corners[j % 4][2] for j in range(F.N_REF)]) * r_ticks * 0.01
        o = 1.0 + 0.01 * s + 0.02 * m + e  # cents/lb
        wall = F.axis(d).wall
        okm = np.arange(F.N_REF) < 276  # 276 = 69 x 4 samples: a balanced design
        h = {"zl_wraw2": np.round(o * 2e9).astype(np.int64), "zl_wok": okm,
             "zl_wiid": np.full(F.N_REF, FRONT), "zs_wbclose": np.round(s * 1e9).astype(np.int64),
             "zs_wbok": np.ones(F.N_REF, bool), "zs_wbiid": np.full(F.N_REF, ZS_ID),
             "zm_wbclose": np.round(m * 1e9).astype(np.int64),
             "zm_wbok": np.ones(F.N_REF, bool), "zm_wbiid": np.full(F.N_REF, ZM_ID),
             "wall_ns": wall}
        rel = (F.wall_ns(d, 11, 0),) if release else ()
        out.append((h, info(day=d, seg=seg, releases=rel)))
    return [None] * (F.N_HIST - n_dates) + out


def test_l13_fit_recovers_coefficients_and_residual_sd_by_hand():
    f = F.l13_fit(info(), _l13_hist(r_ticks=2.0))
    # exact data: b_S = 0.01, b_M = 0.02, a = 1; residuals +-0.02 c/lb -> sd_e = 2 ZL ticks
    assert f["b_S"] == pytest.approx(0.01, abs=1e-9) and f["b_M"] == pytest.approx(0.02, abs=1e-9)
    assert f["a"] == pytest.approx(1.0, abs=1e-6) and f["sd_e"] == pytest.approx(2.0, rel=1e-6)
    assert f["n_dates"] == 10 and f["n_samples"] == 10 * 276
    # the release at 11:00 removes the marks 10:58..11:30 (wall indices 143..175: 33 per date,
    # READING E33:FA-18)
    g = F.l13_fit(info(), _l13_hist(r_ticks=2.0, release=True))
    assert g["n_samples"] == 10 * (276 - 33)


def test_l13_fit_segment_dates_minimum_and_degenerate_cases():
    h = _l13_hist(r_ticks=1.0)
    for k in range(10, 18):  # 8 of the 10 dates in another segment: 2 dates left
        h[k] = (h[k][0], info(day=h[k][1].day, seg=6))
    assert F.l13_fit(info(), h) is None  # fewer than 3 dates (P4 L1.3)
    h[17] = (h[17][0], info(day=h[17][1].day, seg=7))
    assert F.l13_fit(info(), h)["n_dates"] == 3


# ------------------------------------------------------------------ pass 2 helpers ----
ZS0, ZM0 = 1400 * 10**9, 400 * 10**9  # ZS 1400.00 c/bu, ZM 400.00 USD/short ton (1e-9 units)
PZ = 6000 * T  # a ZL bid of 60.00 c/lb for the F09 cases


def refs(**kw) -> F.Refs:
    base = dict(sigma={"zl": 2.0, "zs": 2.0, "zm": 1.25}, obar={5: 2.0, 15: 0.5, 30: 0.25},
                sbar15=4.0, rbar15=2.0, lam_med=0.25, vbar=np.full(F.N_GRID, 5.0),
                l13={"a": 37.975, "b_S": 0.01, "b_M": 0.02, "sd_e": 2.0, "n_dates": 10,
                     "n_samples": 2760})
    base.update(kw)
    return F.Refs(**base)


def base_p1(day: date = DAY) -> dict:
    """Pass-1 tables of a quiet synthetic day: the ZL book PZ/PZ+T (5 x 5) from 19:00:30 on D-1,
    and ZL, ZS, ZM bars at every open minute (volume 1): ZS 1400 c/bu, ZM 400 USD/short ton."""
    ax = F.axis(day)
    st = (ax.marks - F.MIN_NS).tolist()
    b = {"ZL": bars([(s, PZ, 1, FRONT) for s in st]), "ZS": bars([(s, ZS0, 1, ZS_ID) for s in st]),
         "ZM": bars([(s, ZM0, 1, ZM_ID) for s in st])}
    p1, _ = F.stream_day(recs([R(W(19, 0, 30, day=day - timedelta(1)), PZ, 5, PZ + T, 5)]), b, ax)
    return {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in p1.items()}


_BASE: dict = {}


def fresh_p1() -> dict:
    if not _BASE:
        _BASE.update(base_p1())
    return {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in _BASE.items()}


def fv(vals: np.ndarray, oks: np.ndarray, i: int, name: str) -> float | None:
    """[quote removed: 16 words]"""
    k = F.FI[name]
    if not oks[i, k]:
        assert vals[i, k] == 0.0
        return None
    return float(vals[i, k])


def stream_feats(rows: list[dict], ref: F.Refs | None = None, inf: F.DayInfo | None = None,
                 bars_: dict | None = None, ax: F.Axis | None = None):
    ax = ax or F.axis(DAY)
    p1, _ = F.stream_day(recs(rows), bars_ or no_bars(), ax)
    vals, oks = F.features_day(p1, inf or info(), ref or refs())
    return vals, oks, p1


# ------------------------------------------------------------------ C ----
def test_context_features_by_hand():
    p1 = fresh_p1()
    p = lambda i: int(p1["map_pos"][i])  # noqa: E731
    p1["zl_spread"][p(10)], p1["zl_touch"][p(10)] = 2 * T, 7
    p1["zl_spread"][p(11)] = 7 * T
    p1["zl_ok"][p(12)] = False  # READING E33:FA-24: no mid at t -> C.3, C.4 invalid
    cum = p1["zl_cnt"][F.CI["vol"]]
    cum[p(20) - 3:] += 12  # 12 contracts at the mark 3 minutes before row 20's mark
    ref = refs(vbar=np.arange(F.N_GRID, dtype=float))  # Vbar = i at row i
    inf = info(releases=(W(11, 0),), expiry_dates=30, monday_or_after_closure=True, jja=False)
    vals, oks = F.features_day(p1, inf, ref)
    assert fv(vals, oks, 10, "C_1") == pytest.approx(10 / 278)  # C.1 tod
    assert fv(vals, oks, 10, "C_2") == pytest.approx((10 / 278) ** 2)  # C.2
    assert fv(vals, oks, 10, "C_3") == pytest.approx(2.0)  # C.3 two ticks
    assert fv(vals, oks, 11, "C_3") == pytest.approx(5.0)  # min(7, 5)
    assert fv(vals, oks, 10, "C_4") == pytest.approx(math.log(8))  # log(1 + 7)
    assert fv(vals, oks, 12, "C_3") is None and fv(vals, oks, 12, "C_4") is None
    assert fv(vals, oks, 20, "C_5") == pytest.approx(math.log(13 / 21))  # log((12 + 1)/(20 + 1))
    assert fv(vals, oks, 40, "C_5") == pytest.approx(math.log(1 / 41))  # no trade in its window
    assert fv(vals, oks, 0, "C_6") == pytest.approx(math.log(2.0))  # log sigma_ZL(D) = log 2
    assert fv(vals, oks, 0, "C_7") == pytest.approx(0.5)  # min(30, 60)/60
    assert fv(vals, oks, 174, "C_8") == 1.0 and fv(vals, oks, 174, "C_9") == 0.0  # 11:29
    assert fv(vals, oks, 175, "C_9") == 1.0  # 11:30
    assert fv(vals, oks, 0, "C_10") == 1.0 and fv(vals, oks, 0, "C_15") == 0.0
    vals2, oks2 = F.features_day(p1, info(expiry_dates=75, jja=True),
                                 refs(sigma={"zl": None, "zs": 2.0, "zm": 1.25}))
    assert fv(vals2, oks2, 0, "C_7") == 1.0 and fv(vals2, oks2, 0, "C_15") == 1.0
    assert fv(vals2, oks2, 0, "C_8") == 0.0 and fv(vals2, oks2, 0, "C_10") == 0.0
    assert fv(vals2, oks2, 0, "C_6") is None  # sigma undefined


# ------------------------------------------------------------------ F09c ----
def _alternating_zs(p1: dict, p: int, ct_ticks: int) -> None:
    """ZS closes at the marks before p alternate ZS0 -+ 1 tick (the crush C = c0 + 0.25 at even
    marks, c0 - 0.25 at odd ones), and S(t) = ZS0 - ct_ticks ticks (C(t) = c0 + 0.25 ct_ticks)."""
    q = np.arange(len(p1["zs_bclose"]))
    p1["zs_bclose"][:] = np.where(q % 2 == 0, ZS0 - TS9, ZS0 + TS9)
    p1["zs_bclose"][p] = ZS0 - ct_ticks * TS9


def test_l1_1_l1_2_l1_4_l1_6_l1_7_l1_8_by_hand():
    p1 = fresh_p1()
    i = 100
    p = int(p1["map_pos"][i])
    assert p == 869 and (p - 5) % 2 == 0  # 765 overnight marks + 4 + i; p - 5 is even
    _alternating_zs(p1, p, 3)
    vals, oks = F.features_day(p1, info(), refs())
    # L1.1: samples p-30..p-1 hold 15 of each value: mean c0, population SD 0.25;
    # C(t) = c0 + 0.75 -> zC30 = 0.75/0.25 = 3
    assert fv(vals, oks, i, "L1_1") == pytest.approx(3.0, rel=1e-9)
    assert fv(vals, oks, i, "L1_2") == pytest.approx(3.0, rel=1e-9)  # 60 of each over 120
    # L1.4: zC30 at p-5 (even: C = c0 + 0.25; its samples p-35..p-6 balanced) = +1 -> 3 - 1
    assert fv(vals, oks, i, "L1_4") == pytest.approx(2.0, rel=1e-9)
    # L1.5: dO_30 = 0, dM_30 = 0, dS_30 = S(t) - S(t - 30) = (ZS0 - 3 tk) - (ZS0 + 1 tk) (p-30 odd)
    # = -1.00 c/bu -> oL30 = 0/1.00 = 0, so L1.6 = 3 x (1 - 0) = 3
    assert fv(vals, oks, i, "L1_5") == 0.0 and fv(vals, oks, i, "L1_6") == pytest.approx(3.0)
    # L1.7: one contract per bar for each root -> 15/(15 + 15 + 15); L1.8 = 3 x 1/3
    assert fv(vals, oks, i, "L1_7") == pytest.approx(1 / 3)
    assert fv(vals, oks, i, "L1_8") == pytest.approx(1.0, rel=1e-9)
    # P4 G4: C(t) = c0 + 2.00 -> zC30 = 8, L1.1 clipped to 5; L1.4, L1.6, L1.8 from the clipped
    # L1.1: L1.4 = clip(5 - 1) = 4 (from the unclipped 8 it would be clip(7) = 5)
    _alternating_zs(p1, p, 8)
    vals, oks = F.features_day(p1, info(), refs())
    assert fv(vals, oks, i, "L1_1") == 5.0 and fv(vals, oks, i, "L1_4") == pytest.approx(4.0)
    assert fv(vals, oks, i, "L1_6") == pytest.approx(5.0)  # 5 x (1 - |0|)
    assert fv(vals, oks, i, "L1_8") == pytest.approx(5 / 3)


def test_l1_3_and_l1_5_by_hand():
    p1 = fresh_p1()
    i = 50
    p = int(p1["map_pos"][i])
    vals, oks = F.features_day(p1, info(), refs())
    # O = (2 PZ + T)/2e9 = 60.005 c/lb, S = 1400, M = 400: e_L = (60.005 - 37.975 - 14 - 8)/0.01
    # = 3 ticks; zRL = 3/2 = 1.5
    assert fv(vals, oks, i, "L1_3") == pytest.approx(1.5, rel=1e-9)
    assert fv(vals, oks, i, "L1_5") is None  # dO = dM = dS = 0: denominator 0 (G3)
    assert fv(vals, oks, i, "C_11") == 0.0  # L1.1 also invalid (constant crush, SD 0)
    # L1.5: O +2 ticks (bid and ask +2: raw2 + 4T; 11 dO = 0.22 c/bu), M +1 tick (2.2 dM = 0.22),
    # S -1 tick (dS = -0.25) over 30 minutes -> 0.22/(0.22 + 0.22 + 0.25) = 22/69
    p1["zl_raw2"][p] += 4 * T
    p1["zm_bclose"][p] += TM9
    p1["zs_bclose"][p] -= TS9
    vals, oks = F.features_day(p1, info(), refs(l13=None))
    assert fv(vals, oks, i, "L1_5") == pytest.approx(22 / 69, rel=1e-12)
    assert fv(vals, oks, i, "L1_3") is None  # no fit for D
    vals, oks = F.features_day(p1, info(), refs(l13={"a": 1.0, "b_S": 0.0, "b_M": 0.0,
                                                     "sd_e": 0.0}))
    assert fv(vals, oks, i, "L1_3") is None  # sd_e = 0: zero denominator (G3)


# ------------------------------------------------------------------ F09p ----
def test_l2_1_to_l2_9_by_hand():
    p1 = fresh_p1()
    i = 60
    p = int(p1["map_pos"][i])
    zs, zm, r2 = p1["zs_bclose"], p1["zm_bclose"], p1["zl_raw2"]
    zs[p] = ZS0 + 2 * TS9  # dS_5 = +2 ticks; S(t - 15) = ZS0 + 5 tk -> dS_15 = -3; dS_30 = +2
    zs[p - 15] = ZS0 + 5 * TS9
    zm[p] = ZM0 + TM9  # dM_k = +1 tick (0.10 USD) for k = 5, 15, 30
    r2[p] += 2 * T  # dO_k = +1 tick (0.01 c/lb)
    vals, oks = F.features_day(p1, info(), refs())
    # L2.1-L2.3: dS/0.25/(sigma_ZS sqrt k), sigma_ZS = 2
    assert fv(vals, oks, i, "L2_1") == pytest.approx(2 / (2 * math.sqrt(5)), rel=1e-12)
    assert fv(vals, oks, i, "L2_2") == pytest.approx(-3 / (2 * math.sqrt(15)), rel=1e-12)
    assert fv(vals, oks, i, "L2_3") == pytest.approx(2 / (2 * math.sqrt(30)), rel=1e-12)
    # L2.4-L2.6: 1 tick/(1.25 sqrt k)
    for n, k in ((4, 5), (5, 15), (6, 30)):
        assert fv(vals, oks, i, f"L2_{n}") == pytest.approx(1 / (1.25 * math.sqrt(k)), rel=1e-12)
    # L2.7: [b_S dS + b_M dM - dO]/0.01/(sigma_ZL sqrt 5) = [0.01 x 0.50 + 0.02 x 0.10 - 0.01]
    # = -0.003 c/lb = -0.3 ticks -> -0.3/(2 sqrt 5); L2.8 with dS_15 = -0.75 c/bu:
    # [-0.0075 + 0.002 - 0.01] = -0.0155 -> -1.55/(2 sqrt 15)
    assert fv(vals, oks, i, "L2_7") == pytest.approx(-0.3 / (2 * math.sqrt(5)), rel=1e-9)
    assert fv(vals, oks, i, "L2_8") == pytest.approx(-1.55 / (2 * math.sqrt(15)), rel=1e-9)
    assert fv(vals, oks, i, "L2_9") == pytest.approx(-0.3 / (2 * math.sqrt(30)), rel=1e-9)
    assert fv(vals, oks, i, "C_12") == 1.0
    zs[p] = ZS0 + 31 * TS9  # dS_5 = +31 ticks -> 31/(2 sqrt 5) = 6.93 -> clipped to 5 (G4)
    vals, oks = F.features_day(p1, info(), refs())
    assert fv(vals, oks, i, "L2_1") == 5.0
    # READING FeatureCoder-10: gR_k invalid when L1.3 is invalid at t (here sd_e = 0)
    vals, oks = F.features_day(p1, info(), refs(l13={"a": 1.0, "b_S": 0.01, "b_M": 0.02,
                                                     "sd_e": 0.0}))
    assert all(fv(vals, oks, i, f"L2_{n}") is None for n in (7, 8, 9))
    assert fv(vals, oks, i, "L2_1") == 5.0 and fv(vals, oks, i, "C_12") == 0.0
    vals, oks = F.features_day(p1, info(), refs(sigma={"zl": 2.0, "zs": 0.0, "zm": None}))
    assert all(fv(vals, oks, i, f"L2_{n}") is None for n in range(1, 7))  # sigma 0 / undefined


# ------------------------------------------------------------------ G3: stale leaders ----
def test_stale_zs_invalidates_every_f09_feature_that_uses_it():
    p1 = fresh_p1()
    i = 100
    p = int(p1["map_pos"][i])
    _alternating_zs(p1, p, 3)
    p1["zs_bstale"][p], p1["zs_bok"][p] = True, False  # no ZS bar stamped t - 1 or t - 2 min
    vals, oks = F.features_day(p1, info(), refs())
    for n in (1, 2, 3, 4, 5, 6, 7, 8):  # L1.7 uses V_ZS(15) (G3: stale root at t)
        assert fv(vals, oks, i, f"L1_{n}") is None
    for n in (1, 2, 3, 7, 8, 9):
        assert fv(vals, oks, i, f"L2_{n}") is None
    for n in (4, 5, 6):  # rM_k use only ZM: valid (dM = 0 -> 0)
        assert fv(vals, oks, i, f"L2_{n}") == 0.0
    assert fv(vals, oks, i, "C_11") == 0.0 and fv(vals, oks, i, "C_12") == 0.0
    # 31 minutes later no F09p sample point is the stale mark (k <= 30): C.12 = 1 again
    assert fv(vals, oks, i + 31, "C_12") == 1.0
    p1 = fresh_p1()
    _alternating_zs(p1, p, 3)
    p1["zm_bstale"][p], p1["zm_bok"][p] = True, False  # a stale ZM root instead
    vals, oks = F.features_day(p1, info(), refs())
    assert all(fv(vals, oks, i, f"L2_{n}") is None for n in (4, 5, 6, 7, 8, 9))
    assert fv(vals, oks, i, "L2_1") is not None and fv(vals, oks, i, "L1_7") is None


# ------------------------------------------------------------------ R-B3-F5 ----
def _switch_day(switch: int | None) -> tuple[list[dict], dict[str, np.ndarray], F.Axis]:
    """A synthetic day whose ZS bars carry id ZS_ID before ``switch`` and ZS_ID + 1 from it on
    (None: one id all day); ZS closes vary (slot % 7 ticks), ZM and ZL closes constant."""
    ax = F.axis(DAY)
    st = (ax.marks - F.MIN_NS).tolist()
    zs = [(s_, ZS0 + (k % 7) * TS9, 1, ZS_ID if (switch is None or s_ < switch) else ZS_ID + 1)
          for k, s_ in enumerate(st)]
    b = {"ZL": bars([(s_, PZ, 1, FRONT) for s_ in st]), "ZS": bars(zs),
         "ZM": bars([(s_, ZM0, 1, ZM_ID) for s_ in st])}
    rows = [R(W(19, 0, 30, day=PREV), PZ, 5, PZ + T, 5)]
    return rows, b, ax


F09_LEVELS = (["L1_1", "L1_2", "L1_3", "L1_4", "L1_5", "L1_6", "L1_8"]
              + [f"L2_{k}" for k in range(1, 10)])


def test_segment_continuity_needs_evidence_of_each_root_on_d():
    ax = F.build_axis(DAY, [(W(8, 30), W(13, 20))],
                      prev_interval=(W(8, 30, day=PREV), W(13, 20, day=PREV)))
    st = (ax.marks - F.MIN_NS).tolist()
    b = {"ZL": bars([(s_, PZ, 1, FRONT) for s_ in st]),
         "ZS": bars([(s_, ZS0, 1, ZS_ID) for s_ in st]),
         "ZM": bars([(s_, ZM0, 1, ZM_ID) for s_ in st if not W(8, 30) <= s_ < W(8, 40)])}
    tab, _ = F.bar_tables(b, ax)
    sc = F.seg_cont(tab | {"marks": ax.marks, "n_prev": np.int64(ax.n_prev)}, info())
    # ZM has no bar of D's before the one stamped 08:40 (usable at 08:41): the segment is not
    # confirmed before 08:41 (READING FeatureCoder-19), confirmed from then on
    assert not sc[at(ax, W(8, 40))] and sc[at(ax, W(8, 41))] and sc[-1]
    assert not sc[:ax.n_prev].any()  # at PREV's own marks D has shown no bar yet
    tab2 = dict(tab)
    tab2["zs_slot_iid"] = np.where(np.arange(len(st)) >= at(ax, W(9, 0)), ZS_ID + 1,
                                   tab["zs_slot_iid"])
    sc2 = F.seg_cont(tab2 | {"marks": ax.marks, "n_prev": np.int64(ax.n_prev)}, info())
    assert sc2[at(ax, W(8, 59))] and not sc2[at(ax, W(9, 0))]  # a new ZS id ends it at once


def test_two_id_date_switch_after_t_leaves_t_valid_and_lt1_equal_r_b3_f5():
    # (a) the ZS id switches at 11:00 (bars stamped 11:00 on carry ZS_ID + 1); t = 10:00 (row 85)
    rows, b, ax = _switch_day(W(11, 0))
    vf, of, _ = stream_feats(rows, bars_=b, ax=ax)
    cut = W(10, 0)
    bt = {k: v[v["ts_event"] <= cut - F.MIN_NS] for k, v in b.items()}  # rule B at t
    vt, ot, _ = stream_feats(rows, bars_=bt, ax=ax)
    k = 86  # rows 0..85: no bar after t may decide a value or a validity at t
    assert np.array_equal(vf[:k], vt[:k]) and np.array_equal(of[:k], ot[:k])
    for name in F09_LEVELS:  # all valid at t: the whole-date void is gone
        assert fv(vf, of, 85, name) is not None, name
    assert fv(vf, of, 85, "C_11") == 1.0 and fv(vf, of, 85, "C_12") == 1.0


def test_two_id_date_crossing_window_invalid_window_after_switch_computed_r_b3_f5():
    rows, b, ax = _switch_day(W(11, 0))
    v, o, _ = stream_feats(rows, bars_=b, ax=ax)
    rows1, b1, _ = _switch_day(None)  # the same day on one id all day
    v1, o1, _ = stream_feats(rows1, bars_=b1, ax=ax)
    # (b) t = 11:10 (row 155): L1.1's samples 10:40..11:10 hold bars stamped 10:39..11:09 of
    # both ids; L2.3's change from 10:40 (id ZS_ID) to 11:10 (ZS_ID + 1); L1.3's fit is on the
    # previous date's ZS id, which D no longer continues -> all invalid, and with L1.3 the gR_k
    i = 155
    for name in ("L1_1", "L1_2", "L1_3", "L1_4", "L2_3", "L2_7", "L2_8", "L2_9"):
        assert fv(v, o, i, name) is None, name
    # (c) wholly after the switch: L2.1 (11:05 -> 11:10) and L2.2 (10:55 -> 11:10 crosses: no)
    assert fv(v, o, i, "L2_1") == fv(v1, o1, i, "L2_1") and fv(v, o, i, "L2_1") is not None
    assert fv(v, o, i, "L2_2") is None
    i = 185  # 11:40: L1.1's samples 11:10..11:40 carry one id -> computed as on a one-id day
    assert fv(v, o, i, "L1_1") is not None and fv(v, o, i, "L1_1") == fv(v1, o1, i, "L1_1")
    assert fv(v, o, i, "L1_5") == fv(v1, o1, i, "L1_5") and fv(v, o, i, "L1_5") is not None
    assert fv(v, o, i, "L1_2") is None  # its 120 samples still reach 09:40
    assert fv(v, o, 262, "L1_2") is None  # 12:57: its 120 samples reach 10:57, before 11:00
    for i in (40, 155, 262):  # roots without a switch are untouched
        assert all(fv(v, o, i, f"L2_{k}") == fv(v1, o1, i, f"L2_{k}") for k in (4, 5, 6))
    # READING R-S3-E16 (FixCoderA; this assertion encoded the overruled FeatureCoder-11 "bars of
    # any id count"): at 11:10 L1.7's window holds ZS bars stamped 10:55..10:59 (ZS_ID) and
    # 11:00..11:09 (ZS_ID + 1) -> invalid; at 09:15 and 12:57 its window is on one id
    assert fv(v, o, 155, "L1_7") is None
    for i in (40, 262):
        assert fv(v, o, i, "L1_7") is not None and fv(v, o, i, "L1_7") == fv(v1, o1, i, "L1_7")


def test_l13_fit_with_a_sample_of_another_id_is_invalid_r_b3_f5():
    h = _l13_hist(r_ticks=2.0)
    h[15][0]["zs_wbiid"][100] = ZS_ID + 1  # one sample of a fit date carries another ZS id
    assert F.l13_fit(info(), h) is None  # never fitted on the remaining samples
    two = info(prev_bar_ids=((ZS_ID, ZS_ID + 1), (ZM_ID,), (FRONT,)))
    assert F.l13_fit(two, _l13_hist(r_ticks=2.0)) is None  # a two-id previous date
    # D's own (whole-day) ids are never read: a two-id D keeps the fit of its previous date
    assert F.l13_fit(info(zs_ids=(ZS_ID, ZS_ID + 1)), _l13_hist(r_ticks=2.0)) is not None


# ------------------------------------------------------------------ G2 ----
def test_f09_window_crossing_a_segment_or_a_leader_id_change_is_invalid():
    ax = F.build_axis(DAY, [(W(8, 30), W(13, 20))],
                      prev_interval=(W(8, 30, day=PREV), W(13, 20, day=PREV)))
    st = (ax.marks - F.MIN_NS).tolist()
    q = np.arange(len(st))
    zs_cl = np.where(q % 2 == 0, ZS0 - TS9, ZS0 + TS9)
    b = {"ZL": bars([(s, PZ, 1, FRONT) for s in st]),
         "ZS": bars([(s, int(c), 1, ZS_ID) for s, c in zip(st, zs_cl, strict=True)]),
         "ZM": bars([(s, ZM0, 1, ZM_ID) for s in st])}
    rows = [R(W(8, 30, 30, day=PREV), PZ, 5, PZ + T, 5), R(W(8, 30, 30), PZ, 5, PZ + T, 5)]
    vals, oks, p1 = stream_feats(rows, inf=info(), bars_=b, ax=ax)
    assert fv(vals, oks, 0, "L1_1") is not None  # 30 samples reach back into PREV's session
    # PREV's ZM bars carry another id: a segment boundary between PREV and D (P4 G2), known at t
    # from D's first ZM bar (08:30); L2.1 uses only ZS, yet its window crosses the boundary
    zm2 = bars([(s_, ZM0, 1, ZM_ID + 7 if s_ < W(8, 30) else ZM_ID) for s_ in st])
    b2 = dict(b, ZM=zm2)
    inf2 = info(prev_bar_ids=((ZS_ID,), (ZM_ID + 7,), (FRONT,)))
    vals2, oks2, _ = stream_feats(rows, inf=inf2, bars_=b2, ax=ax)
    assert fv(vals2, oks2, 0, "L1_1") is None and fv(vals2, oks2, 0, "L2_1") is None
    # row 25 (09:00, mark 319): sample 289 is PREV's 13:20; row 26: samples 290..319, all on D
    assert fv(vals2, oks2, 25, "L1_1") is None and fv(vals2, oks2, 26, "L1_1") is not None
    assert fv(vals2, oks2, 25, "L2_1") is not None  # its 5-minute change lies inside D
    # a ZS bar of another instrument id in one minute: a window holding it is invalid, one wholly
    # before or after it is computed (P4 G2 per window, READING R-B3-F5)
    p1b = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in p1.items()}
    pp = int(p1b["map_pos"][40])
    p1b["zs_slot_iid"][pp - 7] = 999
    p1b["zs_biid"][pp - 7] = 999
    v3, o3 = F.features_day(p1b, info(), refs())
    assert fv(v3, o3, 40, "L1_1") is None  # mark 327 is one of row 40's samples 304..333
    assert fv(v3, o3, 32, "L1_1") is not None and fv(v3, o3, 64, "L1_1") is not None


def test_f10_window_spanning_two_zl_ids_is_invalid():
    ax = F.build_axis(DAY, [(W(8, 30), W(13, 20))],
                      prev_interval=(W(8, 30, day=PREV), W(13, 20, day=PREV)))
    rows = [R(W(13, 0, day=PREV), P, 5, P + T, 5, iid=FRONT - 1),
            R(W(13, 1, day=PREV), P, 5, P + T, 5, act=ACT_T, side=SB, px=P + T, sz=1,
              iid=FRONT - 1),
            R(W(8, 31), P, 5, P + T, 5),  # the first open record of D's front (a new id)
            R(W(8, 33), P, 5, P + T, 5, act=ACT_T, side=SB, px=P + T, sz=2),
            R(W(8, 38), P, 5, P + T, 5, act=ACT_T, side=SA, px=P, sz=1)]
    vals, oks, _ = stream_feats(rows, ax=ax)
    assert fv(vals, oks, 0, "F10_4") is None  # (08:30, 08:35] spans the id change (P4 G2)
    assert fv(vals, oks, 5, "F10_4") == -1.0  # (08:35, 08:40]: one id; B 0, S 1 -> -1
    assert fv(vals, oks, 5, "F10_5") is None  # its 15-minute window reaches PREV's session


# ------------------------------------------------------------------ F10 ----
def test_f10_1_to_f10_6_ofi_and_ti_by_hand():
    s0 = (P, 5, P + T, 6)
    rows = [R(W(8, 31), *s0),  # first update of the session: no OFI term (FD3a)
            R(W(8, 40), *s0, act=ACT_T, side=SB, px=P + T, sz=3, last=False),
            R(W(8, 40, 0, 500 * MS), P, 7, P + T, 6),  # e = 7 - 5 - 6 + 6 = +2
            R(W(8, 52), P, 7, P + T, 6, act=ACT_T, side=SA, px=P, sz=5, last=False),
            R(W(8, 52, 0, 500 * MS), P, 4, P + T, 6),  # e = 4 - 7 - 6 + 6 = -3
            R(W(9, 2), P, 4, P + T, 6, act=ACT_T, side=SB, px=P + T, sz=2, last=False),
            R(W(9, 2, 0, 100 * MS), P, 4, P + T, 6, act=ACT_T, side=SN, px=P, sz=4, last=False),
            R(W(9, 2, 0, 500 * MS), P, 4, P + T, 2)]  # e = 4 - 4 - 2 + 6 = +4
    vals, oks, _ = stream_feats(rows)
    i = 30  # t = 09:05
    assert fv(vals, oks, i, "F10_1") == pytest.approx(4 / 2.0)  # OFI_5 = 4, Obar_5 = 2
    assert fv(vals, oks, i, "F10_2") == pytest.approx((-3 + 4) / 0.5)  # OFI_15 = 1
    assert fv(vals, oks, i, "F10_3") == 5.0  # OFI_30 = 3, / 0.25 = 12 -> clipped (G4)
    assert fv(vals, oks, i, "F10_4") == 1.0  # TI_5: B 2, S 0 (side N excluded)
    assert fv(vals, oks, i, "F10_5") == pytest.approx(-3 / 7)  # TI_15: B 2, S 5
    assert fv(vals, oks, i, "F10_6") == 0.0  # TI_30: B 5, S 5
    assert fv(vals, oks, 1, "F10_4") is None and fv(vals, oks, 1, "C_13") == 0.0  # no B or S
    assert fv(vals, oks, 1, "F10_1") == 0.0  # (08:31, 08:36] holds no OFI term: 0, valid
    vals, oks, _ = stream_feats(rows, ref=refs(obar={5: 0.0, 15: None, 30: 1.0}))
    assert fv(vals, oks, i, "F10_1") is None and fv(vals, oks, i, "F10_2") is None


def test_f10_7_rise_then_fall_second_lt12():
    t = W(9, 5)
    rows = [R(W(8, 31), P, 9, P + 3 * T, 6),
            R(t - 3000 * MS, P, 5, P + 3 * T, 6),
            R(t - 500 * MS, P + T, 2, P + 3 * T, 2),  # bid rises (p -> p + 1)
            R(t - 300 * MS, P + T, 2, P + 3 * T, 7),
            R(t - 200 * MS, P, 4, P + 3 * T, 7),  # ... and falls back to p (old orders rest at p)
            R(t - 100 * MS, P, 3, P + 3 * T, 7),
            R(W(9, 5, 59, 600 * MS), P + T, 8, P + 3 * T, 7)]  # a rise inside 09:05:59-09:06
    vals, oks, p1 = stream_feats(rows)
    # bid: the last change in (t - 1 s, t] is the fall at t - 0.2 s, so not 0; t_c = t - 0.2 s;
    # the states in [t_c, t] hold 4 and 3 -> qb~ = 3 (MathReview B1: the min over [t - 0.2 s, t])
    # ask: no price change in the last second; t_c = t - 1 s; the state as of t_c holds 6, then
    # 2, 7, 7, 7 -> qa~ = 2; QI1s = (3 - 2)/(3 + 2) = 0.2
    assert fv(vals, oks, 30, "F10_7") == pytest.approx(0.2)
    # 09:06:00: the bid rose at 09:05:59.6 -> qb~ = 0; ask 7 throughout -> (0 - 7)/(0 + 7)
    assert fv(vals, oks, 31, "F10_7") == pytest.approx(-1.0)


def test_side_qi_units_open_rule_change_from_undefined_and_size_minimum():
    q = F.SideQI(bid=True)
    q.reset()
    assert q.value(W(9, 0)) is None  # no open-time state yet: the state as of u is pre-open
    q.update(W(9, 0), P, 5)  # the interval's first state (READING R-B3-F2)
    assert q.value(W(9, 0, 0, 500 * MS)) is None  # whether it changed bid_1 needs the pre-open
    assert q.value(W(9, 0, 1, 500 * MS)) == 5  # t_c = t - 1 s; the state as of t_c holds 5
    q.update(W(9, 0, 2), P, 3)  # a size change at the same price
    assert q.value(W(9, 0, 2, 500 * MS)) == 3  # min(5 as of t_c, 3)
    q.update(W(9, 0, 2, 600 * MS), P, 9)
    assert q.value(W(9, 0, 3, 500 * MS)) == 3  # as of t_c = 09:00:02.5 holds 3, then 9
    assert q.value(W(9, 0, 3, 700 * MS)) == 9  # as of t_c = 09:00:02.7 holds 9
    q.update(W(9, 0, 5), F.I64_MIN, 0)  # the bid becomes undefined: a decrease
    assert q.value(W(9, 0, 5, 500 * MS)) == 0  # the minimum since the change holds size 0
    q.update(W(9, 0, 6), P, 4)  # from an undefined bid: an increase (MathReview B1, FixVerify F7)
    assert q.value(W(9, 0, 6, 500 * MS)) == 0 and q.value(W(9, 0, 7, 500 * MS)) == 4
    a = F.SideQI(bid=False)
    a.reset()
    a.update(W(9, 0), P + T, 4)  # first state
    a.update(W(9, 0, 0, 500 * MS), P + T, 3)  # same price
    assert a.value(W(9, 0, 0, 900 * MS)) is None
    a.update(W(9, 0, 0, 700 * MS), P, 2)  # the ask fell: a decrease between two open-time states
    # READING R-B3-F2: still invalid at 09:00:00.9, because the state as of t - 1 s is pre-open
    assert a.value(W(9, 0, 0, 900 * MS)) is None
    assert a.value(W(9, 0, 1, 500 * MS)) == 0  # the fall at 09:00:00.7 lies in the last second
    assert a.value(W(9, 0, 1, 800 * MS)) == 2  # t_c = 09:00:00.8; the state as of t_c holds 2
    a.update(W(9, 0, 5), P + 2 * T, 6)  # the ask rose: not a decrease -> the minimum since then
    assert a.value(W(9, 0, 5, 1 * MS)) == 6


def test_qi_at_the_open_needs_no_pre_open_state_r_b3_f2():
    pre = R(W(8, 0), P, 5, P + T, 5)  # a pause-time book update (skipped time)
    rows = [pre,
            R(W(8, 30, 0, 200 * MS), P, 6, P + T, 3),  # the session's first update
            R(W(8, 30, 0, 600 * MS), P - T, 4, P + T, 3)]  # the bid falls: an open-time change
    vals, oks, p1 = stream_feats(rows)
    g = int(p1["grid_sec"][0])
    # 08:30:01: the state as of t - 1 s = 08:30:00 is the pause-time update -> invalid (R-B3-F2)
    assert math.isnan(p1["qi"][g - 299])
    # 08:30:02 .. 08:35:00 (299 marks): qb~ = 4, qa~ = 3 -> (4 - 3)/(4 + 3) = 1/7; F10.8 skips
    # the invalid mark (the virtual-state reading gave 08:30:01 a value of (4 - 0)/(4 + 0) = 1)
    assert np.allclose(p1["qi"][g - 298:g + 1], 1 / 7)
    assert fv(vals, oks, 0, "F10_8") == pytest.approx(1 / 7, rel=1e-12)
    assert fv(vals, oks, 0, "F10_7") == pytest.approx(1 / 7, rel=1e-12)
    rows2 = [pre,
             R(W(8, 30, 0, 200 * MS), P, 5, P + 2 * T, 4),
             R(W(8, 30, 0, 500 * MS), P - T, 3, P + 3 * T, 2),  # bid fell, ask rose: open-time
             R(W(8, 30, 0, 700 * MS), P - T, 2, P + 3 * T, 6)]
    vals, oks, p1 = stream_feats(rows2)
    g = int(p1["grid_sec"][0])
    # open-time changes inside the first second do not rescue 08:30:01: its one-second range
    # starts from the pause-time state (the ruling's chosen reading FeatureCoder2-8)
    assert math.isnan(p1["qi"][g - 299])
    # 08:30:02: both sides' last changes (08:30:00.5) lie before t - 1 s; t_c = 08:30:01; the
    # state as of t_c holds qb 2, qa 6 -> (2 - 6)/(2 + 6) = -0.5
    assert p1["qi"][g - 298] == pytest.approx(-0.5)


def test_f10_8_qibar5_and_the_150_valid_marks_rule():
    def rows(two_sided_again: int) -> list[dict]:
        return [R(W(8, 59), P, 6, P + T, 2),
                R(W(8, 59, 30), P, 6, UNDEF, 0),  # one-sided: M_ZL undefined (FA-9)
                R(two_sided_again, P, 6, P + T, 2)]
    vals, oks, _ = stream_feats(rows(W(9, 2, 29, 500 * MS)))
    # t = 09:05: marks 09:00:01..09:02:29 invalid (149: M_ZL undefined at the instant); 09:02:30:
    # the ask changed from undefined within the last second (qa~ = 0) but the bid's minimum holds
    # the state as of t_c = 09:02:29, the one-sided one -> invalid (READING R-S5-B2; before it,
    # QI = 1 there); 09:02:31..09:05:00 (150 marks): (6 - 2)/(6 + 2) = 0.5
    assert fv(vals, oks, 30, "F10_8") == pytest.approx(0.5)
    assert fv(vals, oks, 30, "F10_7") == pytest.approx(0.5)
    vals, oks, _ = stream_feats(rows(W(9, 2, 30, 500 * MS)))
    assert fv(vals, oks, 30, "F10_8") is None  # 09:02:32..09:05:00: 149 valid marks < 150


def _cr5_rows(post_fill_on_trade: bool) -> list[dict]:
    fill_state = (P, 7) if post_fill_on_trade else (P, 10)
    return [R(W(9, 0, 10), P, 10, P + T, 6),
            R(W(9, 1), *fill_state, P + T, 6, act=ACT_T, side=SA, px=P, sz=3, last=False),
            R(W(9, 1, 0, 1 * MS), P, 6, P + T, 6, act=ACT_C),
            R(W(9, 2), P - T, 8, P + T, 6, act=ACT_C),  # the bid fell from P: 6 removed at P
            R(W(9, 3), P - T, 8, P + T, 4, act=ACT_C),  # 2 cancelled at the ask
            R(W(9, 4), P - T, 6, P + T, 4, act=ACT_F, sz=2)]  # an F record: its state counts


def test_f10_9_both_placements_of_the_post_fill_reduction_lt12():
    out = []
    for placement in (True, False):
        vals, oks, p1 = stream_feats(_cr5_rows(placement))
        out.append((fv(vals, oks, 30, "F10_9"), int(F.win(p1["zl_cnt"][F.CI["crb"]],
                                                          int(p1["map_pos"][30]), 5))))
        assert int(F.win(p1["zl_cnt"][F.CI["vol"]], int(p1["map_pos"][30]), 5)) == 3  # T only
    # placement 1: pairs 10 -> 7 (on the T) and 7 -> 6: D(P) = 4; placement 2: 10 -> 10, 10 -> 6:
    # D(P) = 4; T_b(P) = 3 (side A) -> 1 removal either way (MathReview B2). Then 6 (price fell)
    # and 2 (the F record's state, 8 -> 6 at P - T): Cb_5 = 1 + 6 + 2 = 9; Ca_5 = 2
    # -> CR5 = (2 - 9)/(2 + 9)
    assert out[0] == out[1]
    assert out[0][0] == pytest.approx(-7 / 11) and out[0][1] == 9


def test_f10_9_one_sided_pair_makes_the_window_invalid():
    rows = [R(W(9, 0, 10), P, 10, P + T, 6),
            R(W(9, 1), P, 10, UNDEF, 0, act=ACT_C),  # one-sided state in an open-time batch
            R(W(9, 1, 30), P, 10, P + T, 6, act=ACT_A),
            R(W(9, 3), P, 7, P + T, 6, act=ACT_C)]
    vals, oks, _ = stream_feats(rows)
    assert fv(vals, oks, 30, "F10_9") is None  # (09:00, 09:05] holds the non-computable pairs
    assert fv(vals, oks, 32, "F10_9") == pytest.approx(-1.0)  # (09:02, 09:07]: Cb 3, Ca 0


def test_f10_10_f10_11_sweeps_and_refills_by_hand():
    e1, e2, e3 = W(9, 1), W(9, 2), W(9, 3)
    rows = [R(W(9, 0, 10), P, 5, P + T, 2),
            R(e1, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=1, last=False, ev=e1),
            R(e1 + MS, P, 5, P + T, 2, act=ACT_T, side=SB, px=P + T, sz=1, last=False, ev=e1),
            R(e1 + 2 * MS, P, 5, P + 2 * T, 3, act=ACT_C, ev=e1),  # ask_1 rose: a buy sweep
            R(e1 + 52 * MS, P, 5, P + T, 1, act=ACT_A, side=SA, px=P + T, sz=1),  # refill (50 ms)
            R(e2, P, 5, P + T, 1, act=ACT_T, side=SA, px=P, sz=5, last=False, ev=e2),
            R(e2 + MS, P - T, 4, P + T, 1, act=ACT_C, ev=e2),  # bid_1 fell: a sell sweep
            R(e2 + 150 * MS, P, 2, P + T, 1, act=ACT_A, side=SB, px=P, sz=2),  # 149 ms: no refill
            R(e3, P, 2, P + T, 1, act=ACT_T, side=SB, px=P + T, sz=1, last=False, ev=e3),
            R(e3 + MS, P, 2, P + 3 * T, 2, act=ACT_C, ev=e3),  # a second buy sweep
            # READING R-S5-A3 (v): the record of another ts_event that closes the last set (a set
            # with none in its open interval is not counted)
            R(e3 + 30_000 * MS, P, 2, P + 3 * T, 3, act=ACT_M)]
    vals, oks, p1 = stream_feats(rows)
    # (08:50, 09:05]: buy sweeps 2, sell sweeps 1 -> SW15 = (2 - 1)/sbar_15 4 = 0.25
    assert fv(vals, oks, 30, "F10_10") == pytest.approx(0.25)
    # refills: ask 1, bid 0 -> RF15 = (0 - 1)/rbar_15 2 = -0.5
    assert fv(vals, oks, 30, "F10_11") == pytest.approx(-0.5)
    vals, oks, _ = stream_feats(rows, ref=refs(sbar15=0.0, rbar15=None))
    assert fv(vals, oks, 30, "F10_10") is None and fv(vals, oks, 30, "F10_11") is None


def _lam_rows(n_trade: int) -> list[dict]:
    b, a = P, P + T
    rows = [R(W(8, 59), b, 5, a, 5)]
    for k in range(60):  # interval k ends at 09:01 + k min
        base = W(9, 0) + k * F.MIN_NS
        up = k % 2 == 0
        if k < n_trade:
            rows.append(R(base + 20 * F.NS, b, 5, a, 5, act=ACT_T, side=SB if up else SA,
                          px=a if up else b, sz=2, last=False))
            sh = T if up else -T  # dM = +1 tick with sv = +2, -1 tick with sv = -2
            b, a = b + sh, a + sh
            rows.append(R(base + 20 * F.NS + 500 * MS, b, 5, a, 5))
        else:
            sh = 3 * T if up else -3 * T  # mid changes without trades: never in the fit
            b, a = b + sh, a + sh
            rows.append(R(base + 20 * F.NS, b, 5, a, 5))
    return rows


def test_f10_12_lam60_by_hand():
    vals, oks, _ = stream_feats(_lam_rows(40))
    # 40 trade intervals: (sv, dM) = (+2, +1) or (-2, -1) -> slope 0.5; / |median| 0.25 = 2
    assert fv(vals, oks, 85, "F10_12") == pytest.approx(2.0, rel=1e-12)
    vals, oks, _ = stream_feats(_lam_rows(40), ref=refs(lam_med=-0.25))
    assert fv(vals, oks, 85, "F10_12") == pytest.approx(2.0, rel=1e-12)  # keeps the sign
    vals, oks, _ = stream_feats(_lam_rows(29))
    assert fv(vals, oks, 85, "F10_12") is None  # 29 < 30 intervals
    vals, oks, _ = stream_feats(_lam_rows(40), ref=refs(lam_med=0.0))
    assert fv(vals, oks, 85, "F10_12") is None  # median 0 (ProtocolReview N3)


# ------------------------------------------------------------------ G4 ----
def test_g4_clipped_and_unclipped_ids_exactly():
    clipped = (["C_5", "L1_1", "L1_2", "L1_3", "F10_1", "F10_2", "F10_3", "F10_10", "F10_11",
                "F10_12"] + [f"L2_{k}" for k in range(1, 10)] + ["L1_4", "L1_6", "L1_8"])
    unclipped = ([f"C_{k}" for k in (1, 2, 3, 4)] + [f"C_{k}" for k in range(6, 14)] + ["C_15"]
                 + ["L1_5", "L1_7"] + [f"F10_{k}" for k in range(4, 10)])
    assert sorted(F.CLIPPED) == sorted(clipped) and sorted(F.UNCLIPPED) == sorted(unclipped)
    assert len(F.CLIPPED) == 22 and len(F.UNCLIPPED) == 21 and len(F.FEATURES) == 43
    assert list(F.FEATURES[:14]) == [f"C_{k}" for k in range(1, 14)] + ["C_15"]  # no C.14
    assert list(F.FEATURES[14:22]) == [f"L1_{k}" for k in range(1, 9)]  # INTERFACE36 2 order
    assert list(F.FEATURES[22:31]) == [f"L2_{k}" for k in range(1, 10)]
    assert list(F.FEATURES[31:]) == [f"F10_{k}" for k in range(1, 13)]
    p1 = fresh_p1()
    p1["zl_cnt"][F.CI["vol"]][int(p1["map_pos"][3]) - 1:] += 20000
    vals, oks = F.features_day(p1, info(), refs(vbar=np.zeros(F.N_GRID)))
    assert fv(vals, oks, 3, "C_5") == 5.0  # log(20001) = 9.9 -> clipped


# ------------------------------------------------------------------ G1 and G6 ----
def _random_day(seed: int = 7) -> tuple[list[dict], dict[str, np.ndarray]]:
    """A synthetic day with book events every ~3 s (06:00-07:45 and 08:30-10:30) and bars."""
    rng = np.random.default_rng(seed)
    b, a, qb, qa = P, P + T, 5, 5
    rows: list[dict] = []
    for lo, hi in ((W(6, 0), W(7, 45)), (W(8, 30, 1), W(10, 30))):
        ts = lo
        while ts < hi:
            ts += int(rng.integers(500, 6000)) * MS
            u = rng.random()
            ev = ts - 3 * MS
            if u < 0.3:  # a trade set: T records then the post-fill state on a C record
                buy = rng.random() < 0.5
                sz = int(rng.integers(1, 4))
                rows.append(R(ts, b, qb, a, qa, act=ACT_T, side=SB if buy else SA,
                              px=a if buy else b, sz=sz, last=False, ev=ev))
                if buy:
                    qa -= sz
                    if qa <= 0:
                        a, qa = a + T, int(rng.integers(1, 9))
                else:
                    qb -= sz
                    if qb <= 0:
                        b, qb = b - T, int(rng.integers(1, 9))
                rows.append(R(ts + MS, b, qb, a, qa, act=ACT_C, ev=ev))
            elif u < 0.65:
                qb = max(1, qb + int(rng.integers(-2, 3)))
                rows.append(R(ts, b, qb, a, qa, act=ACT_A if u < 0.5 else ACT_C, ev=ev))
            elif u < 0.9:
                qa = max(1, qa + int(rng.integers(-2, 3)))
                rows.append(R(ts, b, qb, a, qa, act=ACT_M, ev=ev))
            else:  # a price move
                sh = T if rng.random() < 0.5 else -T
                if a + sh > b + sh:
                    b, a = b + sh, a + sh
                rows.append(R(ts, b, qb, a, qa, act=ACT_A, side=SN, ev=ev))
            ts += MS
    ax = F.axis(DAY)
    st = [int(s) for s in ax.marks - F.MIN_NS if W(5, 0) <= s < W(10, 30)]
    out = {}
    for root, base, tick, iid in (("ZL", PZ, T, FRONT), ("ZS", ZS0, TS9, ZS_ID),
                                  ("ZM", ZM0, TM9, ZM_ID)):
        walk = base + np.cumsum(rng.integers(-2, 3, len(st))) * tick
        out[root] = bars([(s, int(c), int(rng.integers(1, 20)), iid)
                          for s, c in zip(st, walk, strict=True) if rng.random() < 0.9])
    return rows, out


def test_g1_nothing_after_t_changes_a_feature_at_or_before_t():
    rows, b = _random_day()
    cut = W(10, 0)  # t = 10:00:00 is row 85
    vf, of, _ = stream_feats(rows, bars_=b)
    tr_rows = [r for r in rows if r["ts_recv"] <= cut]
    tr_bars = {k: v[v["ts_event"] <= cut - F.MIN_NS] for k, v in b.items()}  # rule B at cut
    vt, ot, _ = stream_feats(tr_rows, bars_=tr_bars)
    wild = [R(cut + 1, P - 50 * T, 999, P + 50 * T, 999, act=ACT_T, side=SB, px=P + 50 * T,
              sz=500, bad=True),
            R(cut + 2, P + 40 * T, 1, P + 41 * T, 1)]
    wild_bars = {k: np.concatenate([v, bars([(cut, 7 * 10**12, 10**6, ZS_ID)])])
                 for k, v in tr_bars.items()}  # a bar stamped t: not usable at t (rule B)
    vw, ow, _ = stream_feats(tr_rows + wild, bars_=wild_bars)
    k = 86  # rows 0..85
    assert np.array_equal(vf[:k], vt[:k]) and np.array_equal(of[:k], ot[:k])
    assert np.array_equal(vt[:k], vw[:k]) and np.array_equal(ot[:k], ow[:k])
    assert of[:k].sum() > 0.8 * of[:k].size  # most features are defined on this synthetic day
    assert not np.array_equal(vf[k:k + 20], vw[k:k + 20])  # the wild records do matter later


def test_g6_features_read_ts_event_only_as_a_trade_set_key():
    rows, b = _random_day(seed=11)
    v0, o0, p0 = stream_feats(rows, bars_=b)
    shifted = [dict(r, ts_event=3 * r["ts_event"] + 12_345) for r in rows]  # order and ties kept
    v1, o1, p1 = stream_feats(shifted, bars_=b)
    assert np.array_equal(v0, v1) and np.array_equal(o0, o1)
    assert all(np.array_equal(p0[key], p1[key], equal_nan=True) for key in p0)


# ------------------------------------------------------------------ builder ----
def test_builder_history_of_the_first_date_is_empty_and_day_json_schema():
    import build_features36 as B

    assert B.history(date(2020, 12, 1)) == [None] * F.N_HIST  # P1.5 rule 9 (LT10)
    h = B.history(date(2020, 12, 15))  # 10 trade dates before it: 12-01..12-04, 12-07..12-11, 12-14
    assert len(h) == F.N_HIST and h[:10] == [None] * 10 and h[10] == date(2020, 12, 1)
    assert h[-1] == date(2020, 12, 14)
    ref = refs()
    j = B.day_json(DAY, info(), ref, 20, None)
    assert {"sigma_zl", "sigma_zs", "sigma_zm", "fronts", "segment", "l13"} <= set(j)
    assert j["fronts"] == {"ZL": FRONT, "ZS": [ZS_ID], "ZM": [ZM_ID]} and j["segment"] == 7
    assert set(j["l13"]) >= {"a", "b_S", "b_M", "sd_e", "n_dates"}
