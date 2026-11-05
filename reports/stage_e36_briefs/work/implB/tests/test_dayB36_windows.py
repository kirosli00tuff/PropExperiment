"""Hand cases for implementation B's day pass (dayB36): window bounds (t - k, t] on the open-time axis (G1,
E33:F33), TI and V(15), the OFI first-update rule across the 07:45-08:30 pause (E33:R-B3-FD3a), F10.12 by
hand, F10.8 counting, and G1 point-in-time invariance (records after t never change a value at t)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import dayB36 as day  # noqa: E402
from synthB36 import bars, ct, day_inputs, rec  # noqa: E402

D = date(2021, 8, 4)  # a Wednesday (CDT)
MS = 1_000_000
M_1000 = 85  # 08:35 + 85 min = 10:00


def test_ti_and_v15_windows_are_half_open_on_the_left() -> None:
    q = dict(bid=100, ask=101, bq=1, aq=1)
    r = rec([
        dict(ts=ct(D, "09:40:00"), **q),
        dict(ts=ct(D, "09:55:00"), act="T", side="B", px=100, sz=2, **q),          # = t - 5 min: out of TI5
        dict(ts=ct(D, "09:55:00", 1), act="T", side="A", px=100, sz=3, **q),
        dict(ts=ct(D, "09:58:00"), act="T", side="N", px=100, sz=11, **q),          # side N: V only
        dict(ts=ct(D, "10:00:00"), act="T", side="B", px=101, sz=5, **q),          # = t: in (G1)
        dict(ts=ct(D, "10:00:00", 1), act="T", side="A", px=100, sz=7, **q),       # after t: out
    ])
    raw = day.compute_day(day_inputs(D, r))
    m = M_1000
    assert raw["tib5"][m] == 5 and raw["tis5"][m] == 3  # TI5 = (5 - 3)/8
    assert raw["tib15"][m] == 7 and raw["tis15"][m] == 3
    assert raw["v15"][m] == 2 + 3 + 11 + 5  # all sides, (09:45, 10:00]
    assert raw["tis5"][m + 1] == 7  # (09:56, 10:01] holds only the 10:00:00.000000001 sell


def test_ofi_first_update_after_the_pause_has_no_term() -> None:
    r = rec([
        dict(ts=ct(D, "07:40:00"), bid=100, ask=101, bq=5, aq=5),      # stream's first update: no term
        dict(ts=ct(D, "07:44:00"), bid=100, ask=101, bq=8, aq=5),      # e = 8 - 5 - 5 + 5 = 3
        dict(ts=ct(D, "07:44:30"), bid=100, ask=101, bq=8, aq=2),      # e = 8 - 8 - 2 + 5 = 3
        dict(ts=ct(D, "08:29:59"), bid=99, ask=103, bq=1, aq=1),       # pre-open (closed): in no window
        dict(ts=ct(D, "08:30:00", 500 * MS), bid=100, ask=101, bq=4, aq=4),  # first of the interval: no term
        dict(ts=ct(D, "08:31:00"), bid=100, ask=101, bq=6, aq=4),      # e = 6 - 4 - 4 + 4 = 2
    ])
    raw = day.compute_day(day_inputs(D, r))
    assert raw["ofi5"][0] == 2  # (P(08:30), P(08:35)] holds only the 08:31 term
    assert raw["ofi15"][0] == 3 + 3 + 2  # reaches back to 07:35 across the pause
    assert raw["ofi_zero5"][0] == 0


def _lam_rows() -> list[dict]:
    rows = [dict(ts=ct(D, "08:59:30"), bid=100, ask=101, bq=1, aq=1)]
    bid = 100
    for n in range(1, 61):  # interval n = (09:00 + n - 1, 09:00 + n]
        up = n % 2 == 1
        lvl = dict(bid=bid, ask=bid + 1, bq=1, aq=1)
        t_end = ct(D, "09:00:00") + n * 60 * 1_000_000_000
        rows.append(dict(ts=t_end - 30_000 * MS, act="T", side="B" if up else "A", px=bid, sz=1, **lvl))
        bid = bid + 3 if up else bid - 3
        rows.append(dict(ts=t_end, bid=bid, ask=bid + 1, bq=1, aq=1))  # the mid moves +-3 ticks at L_n
    return rows


def test_lam60_slope_by_hand() -> None:
    raw = day.compute_day(day_inputs(D, rec(_lam_rows())))
    m = M_1000  # intervals (09:00, 09:01] .. (09:59, 10:00]: sv = +1/-1, dM = +3/-3 ticks -> slope 3
    assert raw["lam_ok"][m] and raw["lam_n"][m] == 60
    assert abs(raw["lam_slope"][m] - 3.0) < 1e-12
    # at 09:29 only 29 trade-bearing intervals (09:00..09:29) lie in the window: invalid (< 30)
    assert raw["lam_n"][54] == 29 and not raw["lam_ok"][54]


def test_qibar5_mean_and_valid_count() -> None:
    r = rec([dict(ts=ct(D, "09:00:00"), bid=100, ask=101, bq=3, aq=1)])  # constant book after 09:00
    raw = day.compute_day(day_inputs(D, r))
    m = M_1000
    assert raw["qibar_n"][m] == 300 and raw["qibar_ok"][m]
    assert abs(raw["qibar5"][m] - 0.5) < 1e-15  # (3 - 1)/(3 + 1) at every mark
    assert raw["qi1s_ok"][m] and abs(raw["qi1s"][m] - 0.5) < 1e-15
    r2 = rec([dict(ts=ct(D, "09:00:00"), bid=100, ask=101, bq=3, aq=1),
              dict(ts=ct(D, "09:57:00"), bid=100, ask=101, bq=3, aq=1, bad=True)])  # bad from 09:57
    raw2 = day.compute_day(day_inputs(D, r2))
    # marks 09:55:01 .. 09:56:59 stay valid (119); from 09:57:00 every state is bad -> 119 < 150
    assert raw2["qibar_n"][m] == 119 and not raw2["qibar_ok"][m]


def _random_day(seed: int) -> tuple[np.ndarray, dict]:
    rng = np.random.default_rng(seed)
    t0, t1 = ct(D, "07:00:00"), ct(D, "13:20:00")
    n = 6000
    ts = np.sort(rng.integers(t0, t1, n))
    rows, bid = [], 500
    te = 0
    for k in range(n):
        if rng.random() < 0.7:
            te += 1
        bid += int(rng.integers(-1, 2))
        ask = bid + int(rng.integers(0, 3))  # locked states included
        act = "ATCMF"[int(rng.integers(0, 5))]
        side = "ABN"[int(rng.integers(0, 3))]
        rows.append(dict(ts=int(ts[k]), te=te, act=act, side=side, px=bid + int(rng.integers(0, 2)),
                         sz=int(rng.integers(1, 5)), last=bool(rng.random() < 0.8),
                         bad=bool(rng.random() < 0.002), bid=None if rng.random() < 0.01 else bid,
                         ask=ask, bq=int(rng.integers(0, 9)), aq=int(rng.integers(0, 9))))
    m0 = ct(D, "07:00:00")
    bmap = {}
    for root, base, step in (("ZL", 500, 1), ("ZS", 1300, 2), ("ZM", 380, 3)):
        mins = [k for k in range(380) if rng.random() < 0.85]
        bmap[root] = bars([(m0 + k * 60 * 1_000_000_000, 7, (base + step * int(rng.integers(-3, 4))) * 10**7,
                            int(rng.integers(1, 40))) for k in mins])
    return rec(rows), bmap


KEYS_AT_T = ("m_mid2", "m_ok", "m_spread", "m_depth", "m_zs", "m_zs_ok", "m_zm", "m_zm_ok", "v15", "tib5",
             "tis15", "tib30", "ofi5", "ofi15", "ofi30", "ofi_zero30", "qi1s", "qi1s_ok", "qibar_n",
             "qibar_sum", "cb5", "ca5", "swb15", "sws15", "rfb15", "rfa15", "lam_slope", "lam_ok",
             "vb_zl", "vb_zs", "vb_zm")


def test_g1_values_at_t_ignore_every_record_and_bar_after_t() -> None:
    r, bmap = _random_day(20261029)
    full = day.compute_day(day_inputs(D, r, bmap))
    for m in (0, 3, 40, 85, 200, 262):
        t = int(full["g"][m])
        r_cut = r[r["ts_recv"].astype(np.int64) <= t]
        b_cut = {k: v[v["ts_event"].astype(np.int64) <= t - 60 * 1_000_000_000] for k, v in bmap.items()}
        cut = day.compute_day(day_inputs(D, r_cut, b_cut))
        for key in KEYS_AT_T:
            assert np.array_equal(full[key][m], cut[key][m]), (m, key)
        n_t = int(full["m_idx"][m]) - int(full["lat_n"][0])  # lattice points up to t
        for key in ("lat_o2", "lat_o_ok", "lat_zs", "lat_zs_ok", "lat_zm", "lat_zm_ok"):
            assert np.array_equal(full[key][: n_t + 1], cut[key][: n_t + 1]), (m, key)
