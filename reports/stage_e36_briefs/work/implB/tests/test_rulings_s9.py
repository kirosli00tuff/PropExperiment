"""Rulings of the FD2 session on implementation B (reports/stage_e36_protocol_readings.md 424-432): R-S9-6
(O(t) undefined at a closed wall minute), R-S9-7 (i), (ii) (sigma_ZL and the L1.3 fit lose closed-time book
states), R-S9-8 with R-S9-11 (c) (L1.4's lagged term is L1.1 as known at t - 5, so R-S3-FC19 applies at that
instant). Pins, passing before and after the change: R-S9-5, R-S9-9, R-S5-A4, CodeRead_Rest N15, a regular date.

Hand values were written before any run. Synthetic data on the real calendar: 2021-11-26 is an early close
(one interval, [08:30, 12:05) CT), 2021-07-06 a single-interval date (previous trade date 2021-07-02), and
2021-11-16 a regular date ([19:00, 07:45) and [08:30, 13:20) CT).
Marks: m = 0..278 is 08:35 + m min, so m = 210 is 12:05:00 (the close instant, open by READING FixCoderB2-2),
m = 211 is 12:06. Below, u is a minute of day: 510 = 08:30, 515 = 08:35, 724 = 12:04, 799 = 13:19.

Expected on the old modules (code d9190daf0083): FAIL test_a_*_at_1206, test_b_sigma_*, test_c_*,
test_d_l14_at_i0_*, test_d_lagged_term_needs_a_zl_bar_*. PASS: every test named pin_* in its docstring.
"""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import dayB36 as day  # noqa: E402
import featB36 as feat  # noqa: E402
from synthB36 import bars, ct, day_inputs, rec  # noqa: E402

E = date(2021, 11, 26)  # early close 12:05 CT, single interval
D, P = date(2021, 7, 6), date(2021, 7, 2)  # single-interval date and its previous trade date
R = date(2021, 11, 16)  # regular date
COL = {k: j for j, k in enumerate(feat.NAMES)}
M_CLOSE, M_1206 = 210, 211
CLOSED_MS = 256_000_000  # the closed-time update 0.256 s after the halt

# R-S9-6: the features that use O(t) (the 25 cells' columns of FD2Trace K2, with L1_3 and the flags) and those
# that do not (L1.7 reads bar volumes; L2.1-L2.6 read S or M only).
USES_O = ("L1_1", "L1_2", "L1_3", "L1_4", "L1_5", "L1_6", "L1_8", "L2_7", "L2_8", "L2_9")
NO_O = ("L1_7", "L2_1", "L2_2", "L2_3", "L2_4", "L2_5", "L2_6")


def _hhmm(u: int) -> str:
    return f"{u // 60:02d}:{u % 60:02d}:00"


def _o(d: date, u: int) -> int:
    return 4000 + (u * 7 + d.day) % 11


def _s(d: date, u: int) -> int:
    return (140000 + ((u * 5 + d.day) % 13) * 25) * 10**7


def _m(d: date, u: int) -> int:
    return (40000 + ((u * 3 + d.day) % 7) * 10) * 10**7


def _c(d: date, u_book: int, d_bar: date, u_bar: int) -> float:
    """[quote removed: 24 words]"""
    return 11 * (_o(d, u_book) + 0.5) * 0.01 + 2.2 * _m(d_bar, u_bar) / 1e9 - _s(d_bar, u_bar) / 1e9


def _z(c_ref: float, samples: list[float]) -> float:
    mu = sum(samples) / len(samples)
    return (c_ref - mu) / math.sqrt(sum((x - mu) ** 2 for x in samples) / len(samples))


def _clip(x: float) -> float:
    return max(-5.0, min(5.0, x))


# ------------------------------------------------------------------ the early-close day ----
def _early_rows(extra: list[dict] | None = None) -> list[dict]:
    """A minute book u = 510..724 (08:30..12:04), the last open update at 12:04:00, then one closed-time cancel
    0.256 s after the halt that leaves a wide book (+39 ticks, spread 96: [removed]'s shape, FD2Trace K2)."""
    rows = [dict(ts=ct(E, _hhmm(u)), bid=_o(E, u), ask=_o(E, u) + 1, bq=4, aq=2) for u in range(510, 725)]
    last = _o(E, 724) + 0.5
    rows.append(dict(ts=ct(E, "12:05:00", CLOSED_MS), act="C", side="N", bid=last + 39 - 48, ask=last + 39 + 48,
                     bq=1, aq=1))
    rows += extra or []
    return sorted(rows, key=lambda r: r["ts"])


def _early_bars() -> dict:
    """[quote removed: 19 words]"""
    us = range(510, 725)
    return {"ZS": bars([(ct(E, _hhmm(u)), 11, _s(E, u), 3) for u in us]),
            "ZM": bars([(ct(E, _hhmm(u)), 22, _m(E, u), 3) for u in us]),
            "ZL": bars([(ct(E, _hhmm(u)), 1, 5000 * 10**7, 3) for u in us])}


def _early_raw(extra: list[dict] | None = None) -> dict:
    return day.compute_day(day_inputs(E, rec(_early_rows(extra)), _early_bars()))


def _early_table(raw: dict) -> tuple[np.ndarray, dict, dict]:
    same = {E.toordinal(): 4}
    return feat.features(E, raw, [raw] * 20, [raw] * 3, 4, same)


# ------------------------------------------------------------------ (a) R-S9-6 ----
def test_a_o_undefined_at_1206_even_with_fresh_zs_and_zm_bars() -> None:
    raw = _early_raw()
    # S(12:06), M(12:06): the 12:04 bar is t - 2 min, not stale. The state as of 12:06 is a good two-sided book
    # (the closed-time cancel), and it is not a valid O(t).
    assert raw["m_zs_ok"][M_1206] and raw["m_zm_ok"][M_1206]
    assert not raw["m_open"][M_1206]
    assert not raw["m_ok"][M_1206] and raw["m_mid2"][M_1206] == 0
    assert raw["m_ok"][M_CLOSE] and raw["m_open"][M_CLOSE]


def test_a_every_feature_using_o_is_invalid_at_1206() -> None:
    raw = _early_raw()
    table, stats, ok = _early_table(raw)
    assert stats["l13"] is not None and stats["sigma_zl"]  # L1.3, L2.7-L2.9 are not invalid for another reason
    for k in USES_O:
        assert not ok[k][M_1206], k
        assert table[M_1206, COL[k]] == 0.0, k
    assert table[M_1206, COL["C_11"]] == 0.0 and table[M_1206, COL["C_12"]] == 0.0


def test_a_pin_features_without_o_stay_valid_at_1206_and_control_at_1205() -> None:
    """[quote removed: 18 words]"""
    raw = _early_raw()
    table, _, ok = _early_table(raw)
    for k in NO_O:
        assert ok[k][M_1206], k
    # at 12:05:00: book of the 12:04 update, bar 12:04; samples n = 209 .. 180 at book u = 515 + n, bar u - 1
    c_t = _c(E, 724, E, 724)
    samples = [_c(E, 515 + n, E, 514 + n) for n in range(180, 210)]
    assert ok["L1_1"][M_CLOSE] and abs(table[M_CLOSE, COL["L1_1"]] - _clip(_z(c_t, samples))) < 1e-9
    assert table[M_CLOSE, COL["C_11"]] == 1.0 and table[M_CLOSE, COL["C_12"]] == 1.0


# ------------------------------------------------------------------ (b) R-S9-7 (i) ----
def _alternating_early_raw() -> dict:
    """Mid alternates by mark: bid = 100 + (m % 2), ask = bid + 1, updated at each mark m = 0..209, and at
    12:04:30 for m = 210 (nothing is stamped exactly at the close). Then the closed cancel: mid 138 (bid 90, ask
    186, spread 96), against 100.5 at m = 210: +37.5 ticks at (12:05, 12:06]."""
    rows = [dict(ts=ct(E, _hhmm(515 + m)), bid=100 + m % 2, ask=101 + m % 2, bq=1, aq=1) for m in range(210)]
    rows.append(dict(ts=ct(E, "12:04:30"), bid=100, ask=101, bq=1, aq=1))
    rows.append(dict(ts=ct(E, "12:05:00", CLOSED_MS), act="C", side="N", bid=90, ask=186, bq=1, aq=1))
    return day.compute_day(day_inputs(E, rec(rows)))


def _one_change_raw() -> dict:
    """[quote removed: 19 words]"""
    m2 = np.zeros(day.N_MARKS, np.int64)
    ok = np.zeros(day.N_MARKS, bool)
    m2[0], m2[1] = 2 * 10 * day.ZL_TICK, 2 * 12 * day.ZL_TICK
    ok[0] = ok[1] = True
    return {"m_mid2": m2, "m_ok": ok}


def test_b_sigma_zl_pools_210_intervals_of_an_early_close_date_by_hand() -> None:
    e = _alternating_early_raw()
    use = e["m_ok"][1:] & e["m_ok"][:-1]
    assert int(use.sum()) == 210 and use[:210].all()  # intervals (m - 1, m], m = 1..210
    assert not use[210]  # (12:05, 12:06] leaves too
    assert not use[211:].any()
    hist = [e] + [_one_change_raw() for _ in range(19)]
    # changes: +1 x 105 (m odd), -1 x 105 (m even), +2 x 19: n = 229, sum 38, sum of squares 210 + 76 = 286
    expected = math.sqrt(286 / 229 - (38 / 229) ** 2)
    assert abs(feat.sigma_zl(hist) - expected) < 1e-12
    # with (12:05, 12:06] kept, +37.5 enters: n = 230, sum 75.5, squares 286 + 1406.25. With all 278: 67 zeros too.
    kept_one = math.sqrt(1692.25 / 230 - (75.5 / 230) ** 2)
    kept_all = math.sqrt(1692.25 / 297 - (75.5 / 297) ** 2)
    assert abs(feat.sigma_zl(hist) - kept_one) > 0.1 and abs(feat.sigma_zl(hist) - kept_all) > 0.1


# ------------------------------------------------------------------ (c) R-S9-7 (ii) ----
def _point_raw(d: date, bid: int, s: float, m: float) -> dict:
    """A regular date giving the L1.3 fit two equal samples: one book update, one ZS and one ZM bar stamped
    10:00, so S and M are usable and not stale at the marks 10:01 and 10:02 only."""
    r = rec([dict(ts=ct(d, "09:59:00"), bid=bid, ask=bid + 2, bq=1, aq=1)])
    b = {"ZS": bars([(ct(d, "10:00:00"), 11, int(s * 10**9), 3)]),
         "ZM": bars([(ct(d, "10:00:00"), 22, int(m * 10**9), 3)])}
    return day.compute_day(day_inputs(d, r, b))


def _early_point_raw() -> dict:
    """The early-close date at S = 1002, M = 304, O = 50.34 (bid 5033, ask 5035) with bars stamped 12:03 and 12:04:
    usable and not stale at 12:04, 12:05 and 12:06. The closed cancel moves the state to O = 50.73."""
    r = rec([dict(ts=ct(E, "12:00:00"), bid=5033, ask=5035, bq=1, aq=1),
             dict(ts=ct(E, "12:05:00", CLOSED_MS), act="C", side="N", bid=5000, ask=5146, bq=1, aq=1)])
    us = ("12:03:00", "12:04:00")
    b = {"ZS": bars([(ct(E, u), 11, 1002 * 10**9, 3) for u in us]),
         "ZM": bars([(ct(E, u), 22, 304 * 10**9, 3) for u in us])}
    return day.compute_day(day_inputs(E, r, b))


def test_c_a_fit_sample_at_a_closed_wall_minute_leaves_the_l13_fit_by_hand() -> None:
    e = _early_point_raw()
    assert e["m_zs_ok"][M_1206] and e["m_zm_ok"][M_1206]  # the closed mark would have S and M
    hist = [_point_raw(date(2021, 11, 15), 4999, 1000.0, 300.0),  # O = 50.00
            _point_raw(date(2021, 11, 16), 5009, 1002.0, 300.0),  # O = 50.10
            _point_raw(date(2021, 11, 17), 5019, 1000.0, 304.0),  # O = 50.20
            e]                                                    # O = 50.34: marks 12:04, 12:05 only
    fit = feat.fit_l13(hist)
    # Balanced 2 x 2 (2 samples each corner), x1 = S - 1001 = -+1, x2 = M - 302 = -+2:
    # b_S = (-50.00 + 50.10 - 50.20 + 50.34) / 4 = 0.06; b_M = 2 (-50.00 - 50.10 + 50.20 + 50.34) / 16 = 0.055;
    # fitted 49.99, 50.11, 50.21, 50.33: residuals +-0.01, sd 0.01 = 1 tick. With the closed sample: n = 9.
    assert fit is not None
    assert fit["n_dates"] == 4 and fit["n_samples"] == 8
    assert abs(fit["mean_O"] - 50.16) < 1e-9 and abs(fit["mean_S"] - 1001.0) < 1e-9
    assert abs(fit["mean_M"] - 302.0) < 1e-9
    assert abs(fit["b_S"] - 0.06) < 1e-9 and abs(fit["b_M"] - 0.055) < 1e-9
    assert abs(fit["sd_e"] - 1.0) < 1e-9


# ------------------------------------------------------------------ (d) R-S9-8, R-S9-11 (c) ----
def _fd2_inputs(zl_rows: list[tuple[int, int]] | None = None) -> day.DayInputs:
    """Day sessions 08:30-13:19 of P and D, a book update and ZS, ZM bars each minute. ZL bars: (minute, id) rows
    on D plus P's whole session; None gives D's whole session with the front's id (1)."""
    rows, zs, zm, zl = [], [], [], []
    for d in (P, D):
        for u in range(510, 800):
            rows.append(dict(ts=ct(d, _hhmm(u)), bid=_o(d, u), ask=_o(d, u) + 1, bq=1, aq=1))
            zs.append((ct(d, _hhmm(u)), 11, _s(d, u), 3))
            zm.append((ct(d, _hhmm(u)), 22, _m(d, u), 3))
    zl += [(ct(P, _hhmm(u)), 1, 5000 * 10**7, 3) for u in range(510, 800)]
    for u, iid in zl_rows if zl_rows is not None else [(u, 1) for u in range(510, 800)]:
        zl.append((ct(D, _hhmm(u)), iid, 5000 * 10**7, 3))
    bmap = {"ZS": bars(zs), "ZM": bars(zm), "ZL": bars(zl)}
    return day_inputs(D, rec(rows), bmap, prev=P)


def _fd2_table(raw: dict) -> tuple[np.ndarray, dict, dict]:
    same = {D.toordinal(): 4, P.toordinal(): 4}
    return feat.features(D, raw, [raw] * 20, [raw] * 3, 4, same)


def _fd2_lat(n: int) -> float:
    """C at the lattice sample n (08:35 + n min): on D from n = -4 (08:31; the 08:30 bar); n = -5 is the junction,
    P's 13:20 (book of 13:19, bar 13:19); below it P's minutes, wall u = 805 + n, bar u - 1."""
    if n >= -4:
        return _c(D, 515 + n, D, 514 + n)
    if n == -5:
        return _c(P, 799, P, 799)
    return _c(P, 805 + n, P, 804 + n)


def _fd2_z30(i: int) -> float:
    """[quote removed: 30 words]"""
    return _z(_c(D, 515 + i, D, 514 + i), [_fd2_lat(i - j) for j in range(1, 31)])


def _fd2_z30_lag(i: int) -> float:
    """[quote removed: 24 words]"""
    return _z(_fd2_lat(i - 5), [_fd2_lat(i - 5 - j) for j in range(1, 31)])


def test_d_l14_at_i0_invalid_on_an_fd2_axis_with_a_valid_l11_at_t() -> None:
    raw = day.compute_day(_fd2_inputs())
    table, stats, ok = _fd2_table(raw)
    assert stats["l13"] is not None
    # L1.1 at t = 08:35: valid by hand (bars of all roots stamped 08:30-08:34 are usable at t)
    assert ok["L1_1"][0] and abs(table[0, COL["L1_1"]] - _clip(_fd2_z30(0))) < 1e-9
    # t - 5 = 08:30: the lagged mark is the junction; no bar on D is usable there (the first is stamped 08:30)
    assert not ok["L1_4"][0] and table[0, COL["L1_4"]] == 0.0
    for k in ("L1_1", "L1_2", "L1_3", "L1_5", "L1_6", "L1_7", "L1_8"):
        assert ok[k][0], k  # L1.4 alone sets the flag to 0
    assert table[0, COL["C_11"]] == 0.0


def test_d_pin_l14_at_i1_to_4_is_the_value_as_known_at_t_minus_5_by_hand() -> None:
    """pin_: R-S9-11 (c). From i = 1 the 08:30 bars of all roots are usable at t - 5, on D: valid, the lagged
    window reaching into P as before."""
    raw = day.compute_day(_fd2_inputs())
    table, _, ok = _fd2_table(raw)
    for i in range(1, 5):
        expected = _clip(_clip(_fd2_z30(i)) - _clip(_fd2_z30_lag(i)))
        assert ok["L1_4"][i], i
        assert abs(table[i, COL["L1_4"]] - expected) < 1e-9, i
    assert table[1, COL["C_11"]] == 1.0


def test_d_lagged_term_needs_a_zl_bar_on_d_carrying_the_front_id_at_t_minus_5() -> None:
    # ZL's first bar on D with the front's id is stamped 08:32 (08:30 and 08:31 carry another id): usable from
    # 08:33. t - 5 = 08:30 + i: i = 0, 1, 2 invalid, i = 3, 4 valid. L1.1 at t is valid throughout.
    rows = [(510, 99), (511, 99)] + [(u, 1) for u in range(512, 800)]
    raw = day.compute_day(_fd2_inputs(rows))
    table, _, ok = _fd2_table(raw)
    assert [bool(ok["L1_4"][i]) for i in range(5)] == [False, False, False, True, True]
    assert all(ok["L1_1"][i] for i in range(5))
    for i in (3, 4):
        expected = _clip(_clip(_fd2_z30(i)) - _clip(_fd2_z30_lag(i)))
        assert abs(table[i, COL["L1_4"]] - expected) < 1e-9


def test_d_pin_a_window_on_d_alone_needs_no_evidence_about_the_previous_date() -> None:
    """pin_: FC19 binds a window reaching into the previous date. At i = 31 the lagged window (n = -4 .. 26) lies
    on D, so L1.4 stands even with no ZL bar on D at all."""
    raw = day.compute_day(_fd2_inputs([]))
    table, _, ok = _fd2_table(raw)
    expected = _clip(_clip(_fd2_z30(31)) - _clip(_fd2_z30_lag(31)))
    assert ok["L1_4"][31] and abs(table[31, COL["L1_4"]] - expected) < 1e-9


# ------------------------------------------------------------------ (e) pins ----
def test_e_pin_f09_at_closed_rows_212_to_262_is_zero_with_flags_zero() -> None:
    """[quote removed: 16 words]"""
    raw = _early_raw()
    table, _, ok = _early_table(raw)
    assert not raw["m_zs_ok"][212] and not raw["m_zm_ok"][212]
    f09 = [f"L1_{k}" for k in range(1, 9)] + [f"L2_{k}" for k in range(1, 10)]
    for i in (212, 213, 230, 262):
        for k in f09:
            assert not ok[k][i] and table[i, COL[k]] == 0.0, (i, k)
        assert table[i, COL["C_11"]] == 0.0 and table[i, COL["C_12"]] == 0.0, i


WINDOW_KEYS = ("v15", "v15_ok", "tib5", "tis5", "ti_ok5", "tib15", "tis15", "ti_ok15", "tib30", "tis30", "ti_ok30",
               "ofi5", "ofi15", "ofi30", "ofi_ok5", "ofi_ok15", "ofi_ok30", "cb5", "ca5", "cr_ok",
               "swb15", "sws15", "sw_ok", "rfb15", "rfa15", "rf_ok", "lam_slope", "lam_ok",
               "qibar5", "qibar_ok", "vb_zl", "vb_zs", "vb_zm")


def _trade_rows() -> list[dict]:
    q = dict(bid=_o(E, 724), ask=_o(E, 724) + 1, bq=4, aq=2)
    return [dict(ts=ct(E, "12:00:10"), act="T", side="B", px=4000, sz=3, **q),
            dict(ts=ct(E, "12:04:50"), act="T", side="A", px=4000, sz=4, **q),
            dict(ts=ct(E, "12:05:00", 500_000_000), act="T", side="B", px=4000, sz=100, **q)]  # closed time


def test_e_pin_window_references_at_a_closed_mark_equal_the_1205_window() -> None:
    """pin_: R-S9-9. Every window at a closed mark is the window ending at the halt; a closed-time trade and the
    closed-time cancel enter none of them."""
    raw = _early_raw(_trade_rows())
    for k in WINDOW_KEYS:
        assert (raw[k][M_1206:] == raw[k][M_CLOSE]).all(), k
    assert raw["v15"][M_CLOSE] == 7 and raw["tib5"][M_CLOSE] == 3 and raw["tis5"][M_CLOSE] == 4
    ref = feat.references([raw] * 20)
    assert ref["vbar"][M_1206] == 7.0 and ref["vbar"][278] == 7.0 and ref["vbar"][M_CLOSE] == 7.0
    # Obar_5 pools the 279 marks of each date, the 68 closed marks among them as copies of the 12:05 window
    good = raw["ofi_ok5"]
    assert good[M_CLOSE]
    expected = (np.abs(raw["ofi5"][:M_CLOSE + 1])[good[:M_CLOSE + 1]].sum() + 68 * abs(raw["ofi5"][M_CLOSE])) / (
        good[:M_CLOSE + 1].sum() + 68)
    assert abs(ref["obar5"] - expected) < 1e-12


def test_e_pin_a4_masks_of_c3_c4_and_f10_7() -> None:
    """pin_: R-S5-A4 with a closed-time update in the book: spread 1 tick, depth 6 until the close, F10.7 at
    12:05:00 has no change in the last second: (4 - 2)/6 = 1/3."""
    raw = _early_raw()
    table, _, ok = _early_table(raw)
    for m in (209, M_CLOSE):
        assert ok["C_3"][m] and table[m, COL["C_3"]] == 1.0
        assert ok["C_4"][m] and abs(table[m, COL["C_4"]] - np.log(7.0)) < 1e-15
    assert ok["F10_7"][M_CLOSE] and abs(table[M_CLOSE, COL["F10_7"]] - 1 / 3) < 1e-15
    for m in (M_1206, 215, 262):
        for k in ("C_3", "C_4", "F10_7"):
            assert not ok[k][m] and table[m, COL[k]] == 0.0, (m, k)


# ------------------------------------------------------------------ regular date pin ----
def _regular_raw() -> dict:
    """[quote removed: 21 words]"""
    us = list(range(360, 465)) + list(range(510, 800))
    r = rec([dict(ts=ct(R, _hhmm(u)), bid=_o(R, u), ask=_o(R, u) + 1, bq=4, aq=2) for u in us])
    b = {"ZS": bars([(ct(R, _hhmm(u)), 11, _s(R, u), 3) for u in us]),
         "ZM": bars([(ct(R, _hhmm(u)), 22, _m(R, u), 3) for u in us])}
    return day.compute_day(day_inputs(R, r, b))


def _reg_lat(n: int) -> float:
    """C at lattice n on R: from 08:31 (n = -4) as on the clock; n = -5 is the pause's junction, wall 07:45 (book and
    bar of 07:44); below it wall u = 470 + n, bar u - 1."""
    if n >= -4:
        return _c(R, 515 + n, R, 514 + n)
    if n == -5:
        return _c(R, 464, R, 464)
    return _c(R, 470 + n, R, 469 + n)


def test_regular_pin_values_do_not_change() -> None:
    """pin_: every mark open, 278 intervals, L1.1 and L1.4 at 08:35 by hand with no ZL bar, the lagged mark across
    the pause is on R."""
    raw = _regular_raw()
    assert raw["m_open"].all() and raw["m_ok"].all()
    same = {R.toordinal(): 4}
    table, stats, ok = feat.features(R, raw, [raw] * 20, [raw] * 3, 4, same)
    changes = [(_o(R, 515 + m) - _o(R, 514 + m)) * 1.0 for m in range(1, 279)]
    assert abs(stats["sigma_zl"] - float(np.std(changes))) < 1e-12
    assert stats["l13"]["n_samples"] == 3 * 279 and stats["l13"]["n_dates"] == 3
    z_t = _z(_c(R, 515, R, 514), [_reg_lat(-j) for j in range(1, 31)])
    z_lag = _z(_reg_lat(-5), [_reg_lat(-5 - j) for j in range(1, 31)])
    assert ok["L1_1"][0] and abs(table[0, COL["L1_1"]] - _clip(z_t)) < 1e-9
    assert ok["L1_4"][0] and abs(table[0, COL["L1_4"]] - _clip(_clip(z_t) - _clip(z_lag))) < 1e-9
    assert table[0, COL["C_3"]] == 1.0 and abs(table[0, COL["C_4"]] - np.log(7.0)) < 1e-15


# ------------------------------------------------------------------ step 4: N15 ----
def test_n15_pin_no_closed_minute_enters_the_sigma_zs_or_zm_pool() -> None:
    """pin_: closes alternate by one tick at the bars 08:34..12:04; bars planted in closed time (12:05..13:12, a big
    jump, volume > 0) are dropped. 210 intervals, +-1 tick: SD 1. The last interval is (12:04, 12:05]."""
    t = day.ZS_TICK
    open_b = [(ct(E, _hhmm(u)), 11, (4000 + u % 2) * t, 3) for u in range(514, 725)]
    plants = [(ct(E, _hhmm(u)), 11, 9000 * t, 3) for u in range(725, 793)]
    rows = [dict(ts=ct(E, "08:30:00"), bid=100, ask=101, bq=1, aq=1)]
    raw = day.compute_day(day_inputs(E, rec(rows), {"ZS": bars(open_b + plants), "ZM": bars(open_b + plants)}))
    for key in ("zs", "zm"):
        ok = raw[f"sg_{key}_ok"]
        assert ok[:M_CLOSE + 1].all() and not ok[M_1206:].any(), key
    assert abs(feat.sigma_bar([raw] * 20, "zs") - 1.0) < 1e-12
