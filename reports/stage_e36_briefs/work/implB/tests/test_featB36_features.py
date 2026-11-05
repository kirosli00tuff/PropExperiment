"""Hand cases for implementation B's features (featB36 over dayB36): F09c, F09p, C, F10 normalisation,
rule B, G2 segments, G3 flags, G4 clipping. Synthetic book and bars on the real grains calendar; every
expected value is recomputed here from the synthetic paths (not from the code's arrays)."""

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

D = date(2021, 8, 4)  # Wednesday, August (C.15 = 1), no P3.6 release (C.8 = 0)
NS, MIN = 1_000_000_000, 60_000_000_000
COL = {k: j for j, k in enumerate(feat.NAMES)}


def bid_t(u: int) -> int:  # ZL bid in ticks at minute-of-day u (ask = bid + 1)
    return 5000 + (u * 7) % 13


def s_px(u: int) -> int:  # ZS close of the bar stamped at minute u (1e-9 units; tick 2.5e8)
    return (130000 + ((u * 5) % 17) * 25) * 10**7


def m_px(u: int) -> int:  # ZM close (tick 1e8)
    return (38000 + ((u * 3) % 11) * 10) * 10**7


def _minutes(lo: str, hi: str) -> range:
    h0, m0 = (int(x) for x in lo.split(":"))
    h1, m1 = (int(x) for x in hi.split(":"))
    return range(h0 * 60 + m0, h1 * 60 + m1 + 1)


OPEN_MIN = [u for u in _minutes("04:00", "13:19") if not (7 * 60 + 45 <= u < 8 * 60 + 30)]


def _hhmm(u: int) -> str:
    return f"{u // 60:02d}:{u % 60:02d}:00"


def _inputs(drop_zs: tuple[int, ...] = (), jump_at: int | None = None) -> day.DayInputs:
    rows = []
    for u in OPEN_MIN:  # one book update at every open minute hh:mm:00.000
        b = bid_t(u) + (500 if jump_at is not None and u >= jump_at else 0)
        rows.append(dict(ts=ct(D, _hhmm(u)), bid=b, ask=b + 1, bq=2 + u % 3, aq=1 + u % 2))
    bmap = {"ZS": bars([(ct(D, _hhmm(u)), 11, s_px(u), 10 + u % 4) for u in OPEN_MIN if u not in drop_zs]),
            "ZM": bars([(ct(D, _hhmm(u)), 22, m_px(u), 5 + u % 3) for u in OPEN_MIN]),
            "ZL": bars([(ct(D, _hhmm(u)), 1, bid_t(u) * 10**7, 7) for u in OPEN_MIN])}
    exp = ct(date(2021, 8, 13), "12:01:00")
    return day_inputs(D, rec(rows), bmap, expiration=exp)


def _crush(u_book: int, u_bar: int, jump: int = 0) -> float:
    """[quote removed: 22 words]"""
    o = (bid_t(u_book) + jump + 0.5) * 0.01
    return 11 * o + 2.2 * m_px(u_bar) / 1e9 - s_px(u_bar) / 1e9


def _samples(u_t: int, k: int) -> list[float]:
    """C at the k open-axis sample points before the day-session minute u_t, by hand: axis minute
    a(u) = u - 45 in the day session (07:45 and 08:30 are one point), wall(a) = 07:45 at the junction
    (E33:F01); the book as of wall (no update at 07:45:00, so the 07:44 update); the rule-B bar is the
    latest bar at axis minute <= a - 1 (axis minute 465 holds the 08:30 bar, 464 the 07:44 bar)."""
    out = []
    a_t = u_t - 45 if u_t >= 510 else u_t
    for j in range(1, k + 1):
        a = a_t - j
        wall = a if a <= 465 else a + 45
        book = 464 if wall == 465 else wall
        b = a - 1
        bar = 510 if b == 465 else (b if b < 465 else b + 45)
        out.append(_crush(book, bar))
    return out


def _z(c_t: float, samples: list[float]) -> float:
    mu = sum(samples) / len(samples)
    sd = math.sqrt(sum((x - mu) ** 2 for x in samples) / len(samples))
    return (c_t - mu) / sd


def _run(inp: day.DayInputs, hist_seg: list[dict] | None = None, seg_of: dict | None = None):  # noqa: ANN202
    raw = day.compute_day(inp)
    seg_of = seg_of if seg_of is not None else {D.toordinal(): 7}
    return feat.features(D, raw, [raw] * 20, hist_seg or [], 7, seg_of) + (raw,)


U1000 = 600  # 10:00 as minute-of-day; row 85


def test_zc30_zc120_at_10_00_by_hand() -> None:
    table, _, ok, _ = _run(_inputs())
    c_t = _crush(U1000, U1000 - 1)  # O as of 10:00 (update at 10:00:00), bars stamped 09:59 (rule B)
    s30 = _samples(U1000, 30)
    s120 = _samples(U1000, 120)  # reaches 07:15 across the pause
    assert ok["L1_1"][85] and abs(table[85, COL["L1_1"]] - _z(c_t, s30)) < 1e-9
    assert ok["L1_2"][85] and abs(table[85, COL["L1_2"]] - _z(c_t, s120)) < 1e-9


def test_zc30_at_08_35_crosses_the_pause_at_07_45() -> None:
    table, _, ok, _ = _run(_inputs())
    u835 = 515
    samples = _samples(u835, 30)  # 08:34 .. 08:31, 07:45 (book of 07:44, bar 07:44), 07:44 .. 07:20
    c_t = _crush(u835, u835 - 1)
    assert ok["L1_1"][0] and abs(table[0, COL["L1_1"]] - _z(c_t, samples)) < 1e-9


def test_l15_l17_l14_l16_l18_by_hand() -> None:
    table, _, ok, raw = _run(_inputs())
    r = 85
    d_o = 11 * (bid_t(U1000) - bid_t(U1000 - 30)) * 0.01
    d_m = 2.2 * (m_px(U1000 - 1) - m_px(U1000 - 31)) / 1e9
    d_s = (s_px(U1000 - 1) - s_px(U1000 - 31)) / 1e9
    ol = d_o / (abs(d_o) + abs(d_m) + abs(d_s))
    assert ok["L1_5"][r] and abs(table[r, COL["L1_5"]] - ol) < 1e-12
    vl = 7 * 15  # 15 ZL bars of volume 7, stamped 09:45 .. 09:59
    vs = sum(10 + u % 4 for u in range(U1000 - 15, U1000))
    vm = sum(5 + u % 3 for u in range(U1000 - 15, U1000))
    vrel = vl / (vl + vs + vm)
    assert ok["L1_7"][r] and abs(table[r, COL["L1_7"]] - vrel) < 1e-12
    z30 = table[r, COL["L1_1"]]
    c5 = _crush(U1000 - 5, U1000 - 6)
    z30b = _z(c5, _samples(U1000 - 5, 30))
    clip = lambda x: max(-5.0, min(5.0, x))  # noqa: E731
    assert abs(table[r, COL["L1_4"]] - clip(clip(z30) - clip(z30b))) < 1e-9
    assert abs(table[r, COL["L1_6"]] - clip(z30 * (1 - abs(ol)))) < 1e-12
    assert abs(table[r, COL["L1_8"]] - clip(z30 * vrel)) < 1e-12


def _fit_raw(delta: float) -> dict:
    """Paired samples: S, M equal within a pair; O = a + b_S S + b_M M +- delta (residual orthogonal to
    the regressors), so OLS gives a, b_S, b_M exactly and residual SD delta."""
    a, b_s, b_m = 5.0, 0.09, -0.2
    o = np.zeros(day.N_MARKS)
    s = np.zeros(day.N_MARKS)
    m = np.zeros(day.N_MARKS)
    for k in range(day.N_MARKS // 2):
        s_k, m_k = 1300.0 + 3 * (k % 7), 380.0 + 2 * (k % 5) + 0.1 * (k % 3)
        for j, sign in ((2 * k, 1), (2 * k + 1, -1)):
            s[j], m[j] = s_k, m_k
            o[j] = a + b_s * s_k + b_m * m_k + sign * delta
    ok = np.zeros(day.N_MARKS, bool)
    ok[: 2 * (day.N_MARKS // 2)] = True
    return {"m_mid2": np.round(o * 2e9).astype(np.int64), "m_ok": ok,
            "m_zs": np.round(s * 1e9).astype(np.int64), "m_zs_ok": ok,
            "m_zm": np.round(m * 1e9).astype(np.int64), "m_zm_ok": ok, "release_clear": ok.copy()}


def test_l13_fit_and_zrl_and_gr_by_hand() -> None:
    hist_seg = [_fit_raw(0.04)] * 3
    fit = feat.fit_l13(hist_seg)
    assert fit is not None and fit["n_dates"] == 3
    assert abs(fit["b_S"] - 0.09) < 1e-9 and abs(fit["b_M"] + 0.2) < 1e-9 and abs(fit["a"] - 5.0) < 1e-6
    assert abs(fit["sd_e"] - 4.0) < 1e-6  # 0.04 cents/lb = 4 ZL ticks
    assert feat.fit_l13(hist_seg[:2]) is None  # fewer than 3 dates
    table, stats, ok, _ = _run(_inputs(), hist_seg=hist_seg)
    o_t, s_t, m_t = (bid_t(U1000) + 0.5) * 0.01, s_px(U1000 - 1) / 1e9, m_px(U1000 - 1) / 1e9
    e = (o_t - fit["a"] - fit["b_S"] * s_t - fit["b_M"] * m_t) / 0.01
    expect = max(-5.0, min(5.0, e / fit["sd_e"]))
    assert ok["L1_3"][85] and abs(table[85, COL["L1_3"]] - expect) < 1e-6
    sig = stats["sigma_zl"]
    for n, k in enumerate((5, 15, 30)):
        d_s = (s_px(U1000 - 1) - s_px(U1000 - 1 - k)) / 1e9
        d_m = (m_px(U1000 - 1) - m_px(U1000 - 1 - k)) / 1e9
        d_o = (bid_t(U1000) - bid_t(U1000 - k)) * 0.01
        gap = (fit["b_S"] * d_s + fit["b_M"] * d_m - d_o) / 0.01 / (sig * math.sqrt(k))
        assert ok[f"L2_{7 + n}"][85] and abs(table[85, COL[f"L2_{7 + n}"]] - max(-5, min(5, gap))) < 1e-9


def test_leader_returns_by_hand_and_rule_b_ignores_the_bar_stamped_t() -> None:
    table, stats, ok, _ = _run(_inputs())
    for n, k in enumerate((5, 15, 30)):
        rs = (s_px(U1000 - 1) - s_px(U1000 - 1 - k)) / 2.5e8 / (stats["sigma_zs"] * math.sqrt(k))
        rm = (m_px(U1000 - 1) - m_px(U1000 - 1 - k)) / 1e8 / (stats["sigma_zm"] * math.sqrt(k))
        assert abs(table[85, COL[f"L2_{1 + n}"]] - max(-5, min(5, rs))) < 1e-12
        assert abs(table[85, COL[f"L2_{4 + n}"]] - max(-5, min(5, rm))) < 1e-12
    # the bar stamped 10:00 is not usable at 10:00: S(10:00) is the close of the 09:59 bar
    raw = day.compute_day(_inputs())
    assert raw["m_zs"][85] == s_px(U1000 - 1)


def test_stale_zs_invalidates_only_the_features_that_use_zs() -> None:
    # ZS bars 09:57-09:59 missing: at 10:00 the last ZS bar (09:56) is older than t - 2 min -> stale
    table, _, ok, _ = _run(_inputs(drop_zs=(597, 598, 599)))
    r = 85
    for k in ("L1_1", "L1_3", "L1_5", "L1_7", "L2_1", "L2_2", "L2_3"):
        assert not ok[k][r] and table[r, COL[k]] == 0.0, k
    for k in ("L2_4", "L2_5", "L2_6"):
        assert ok[k][r], k
    assert table[r, COL["C_11"]] == 0.0 and table[r, COL["C_12"]] == 0.0
    # at 10:01 the 10:00 bar is usable again, but the samples 09:58 .. 10:00 read ZS stale -> zC30 invalid
    assert not ok["L1_1"][r + 1]


def test_segment_rule_and_family_flags() -> None:
    table, _, ok, _ = _run(_inputs())
    assert not ok["L1_3"][85] and table[85, COL["C_11"]] == 0.0  # no L1.3 fit -> family flags 0
    assert table[85, COL["C_12"]] == 0.0  # gR_k invalid with L1.3 (FeatureCoder2-17)
    table, _, ok, _ = _run(_inputs(), hist_seg=[_fit_raw(0.04)] * 3)
    assert table[85, COL["C_11"]] == 1.0 and table[85, COL["C_12"]] == 1.0
    # D's own samples moved to another segment: every F09 level or difference is invalid (P4 G2)
    table2, _, ok2, _ = _run(_inputs(), seg_of={D.toordinal(): 8})
    for k in ("L1_1", "L1_2", "L1_4", "L1_5", "L2_1", "L2_4"):
        assert not ok2[k][85], k
    assert ok2["L1_7"][85]  # L1.7 carries no segment rule (FeatureCoder2-19)
    assert table2[85, COL["C_11"]] == 0.0 and table2[85, COL["C_12"]] == 0.0


def test_g4_clipping_of_l11_and_l14() -> None:
    table, _, ok, _ = _run(_inputs(jump_at=U1000))  # the ZL bid jumps 500 ticks at 10:00
    assert ok["L1_1"][85] and table[85, COL["L1_1"]] == 5.0
    z30b = _z(_crush(U1000 - 5, U1000 - 6), _samples(U1000 - 5, 30))  # before the jump
    assert ok["L1_4"][85] and abs(table[85, COL["L1_4"]] - max(-5.0, min(5.0, 5.0 - z30b))) < 1e-9
    assert ok["L1_1"][86] and table[86, COL["L1_1"]] == 5.0  # one jumped sample of 30 still z > 5
    clipped = [COL[k] for k in feat.CLIPPED]
    assert np.all(np.abs(table[:, clipped]) <= 5.0)


def test_context_features_by_hand() -> None:
    table, stats, ok, _ = _run(_inputs())
    r = 85
    assert table[r, COL["C_1"]] == 85 / 278 and table[r, COL["C_2"]] == (85 / 278) ** 2
    assert table[r, COL["C_3"]] == 1.0  # spread 1 tick
    u = U1000
    assert abs(table[r, COL["C_4"]] - math.log(1 + (2 + u % 3) + (1 + u % 2))) < 1e-15
    assert ok["C_5"][r] and table[r, COL["C_5"]] == 0.0  # V = Vbar when the history is D itself
    assert abs(table[r, COL["C_6"]] - math.log(stats["sigma_zl"])) < 1e-15
    assert table[r, COL["C_7"]] == 7 / 60  # Aug 5, 6, 9, 10, 11, 12, 13 (D < x <= E)
    assert table[r, COL["C_8"]] == 0.0 and table[r, COL["C_9"]] == 0.0
    assert table[r, COL["C_10"]] == 0.0 and table[r, COL["C_15"]] == 1.0


def test_f10_normalisation_by_the_history_reference() -> None:
    table, stats, ok, raw = _run(_inputs())
    obar = float(np.mean(np.abs(raw["ofi5"][raw["ofi_ok5"]])))
    assert abs(stats["refs"]["obar5"] - obar) < 1e-12
    r = 85
    assert abs(table[r, COL["F10_1"]] - max(-5, min(5, raw["ofi5"][r] / obar))) < 1e-12
    # one update a minute, no trades: TI and lam60 have no trades -> invalid; family flag 0
    for k in ("F10_4", "F10_12"):
        assert not ok[k][r], k
    assert table[r, COL["C_13"]] == 0.0
    # F10.9 by hand: removals of the updates at 09:56 .. 10:00 (window (09:55, 10:00]), no fills
    cb = ca = 0
    for u in range(596, 601):
        b0, b1, a0, a1 = bid_t(u - 1), bid_t(u), bid_t(u - 1) + 1, bid_t(u) + 1
        qb0, qb1, qa0, qa1 = 2 + (u - 1) % 3, 2 + u % 3, 1 + (u - 1) % 2, 1 + u % 2
        cb += max(qb0 - qb1, 0) if b1 == b0 else (qb0 if b1 < b0 else 0)
        ca += max(qa0 - qa1, 0) if a1 == a0 else (qa0 if a1 > a0 else 0)
    assert ok["F10_9"][r] and abs(table[r, COL["F10_9"]] - (ca - cb) / (ca + cb)) < 1e-15
