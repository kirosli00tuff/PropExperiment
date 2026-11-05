"""G2 and LT11 on a scheduled late open (READING E33:F30): on 2021-07-06 the windows at 08:35 reach into the
previous trade date's (2021-07-02) day session; the samples there count only inside D's segment, and a
window reaching before the loaded records is invalid (READING FeatureCoder2-15)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import calB36 as cal  # noqa: E402
import dayB36 as day  # noqa: E402
import featB36 as feat  # noqa: E402
from synthB36 import bars, ct, day_inputs, rec  # noqa: E402

D, P = date(2021, 7, 6), date(2021, 7, 2)
COL = {k: j for j, k in enumerate(feat.NAMES)}


def _o(d: date, u: int) -> int:
    return 4000 + (u * 7 + d.day) % 11


def _s(d: date, u: int) -> int:
    return (140000 + ((u * 5 + d.day) % 13) * 25) * 10**7


def _m(d: date, u: int) -> int:
    return (40000 + ((u * 3 + d.day) % 7) * 10) * 10**7


def _hhmm(u: int) -> str:
    return f"{u // 60:02d}:{u % 60:02d}:00"


def _inputs(cover_prev: bool) -> day.DayInputs:
    rows, zs, zm = [], [], []
    for d, lo, hi in ((P, 510, 799), (D, 510, 799)):  # day sessions 08:30-13:19 only
        for u in range(lo, hi + 1):
            rows.append(dict(ts=ct(d, _hhmm(u)), bid=_o(d, u), ask=_o(d, u) + 1, bq=1, aq=1))
            zs.append((ct(d, _hhmm(u)), 11, _s(d, u), 3))
            zm.append((ct(d, _hhmm(u)), 22, _m(d, u), 3))
    bmap = {"ZS": bars(zs), "ZM": bars(zm), "ZL": bars([])}
    return day_inputs(D, rec(rows), bmap, prev=P if cover_prev else None)


def _c(d: date, u_book: int, d_bar: date, u_bar: int) -> float:
    return 11 * (_o(d, u_book) + 0.5) * 0.01 + 2.2 * _m(d_bar, u_bar) / 1e9 - _s(d_bar, u_bar) / 1e9


def test_late_open_windows_reach_the_previous_day_session_inside_the_segment() -> None:
    assert cal.Axis.for_dates([D]).lo[0] == ct(D, "08:30:00")  # no overnight session on D
    raw = day.compute_day(_inputs(cover_prev=True))
    same = {D.toordinal(): 4, P.toordinal(): 4}
    table, _, ok = feat.features(D, raw, [raw] * 20, [], 4, same)
    # samples of 08:35: 08:34 .. 08:31 on D, then 13:20 on P (junction; book of 13:19, bar 13:19), 13:19 ..
    samples = [_c(D, 515 - j, D, 514 - j) for j in range(1, 5)]
    samples[3] = _c(D, 511, D, 510)
    samples.append(_c(P, 799, P, 799))  # the 13:20 mark: book as of 13:20:00 = 13:19 update; bar <= 13:19
    samples += [_c(P, 800 - j, P, 799 - j) for j in range(1, 26)]  # 13:19 .. 12:55 (bars one minute earlier)
    c_t = _c(D, 515, D, 514)
    mu = sum(samples) / 30
    z = (c_t - mu) / math.sqrt(sum((x - mu) ** 2 for x in samples) / 30)
    assert ok["L1_1"][0] and abs(table[0, COL["L1_1"]] - max(-5, min(5, z))) < 1e-9
    assert raw["ofi_ok15"][0]  # the stream holds P's records (same front)
    other = {D.toordinal(): 5, P.toordinal(): 4}  # P in another segment: samples there are invalid
    _, _, ok2 = feat.features(D, raw, [raw] * 20, [], 5, other)
    assert not ok2["L1_1"][0] and ok2["L1_1"][30]  # at 09:05 all 30 samples lie on D


def test_late_open_window_before_the_loaded_records_is_invalid() -> None:
    raw = day.compute_day(_inputs(cover_prev=False))  # P not loaded (e.g. a ZL front change)
    # (P(08:35) - 15 min, P(08:35)] reaches into P: invalid; the 5-minute window starts at D's open: valid
    assert not raw["ofi_ok15"][0] and not raw["ti_ok15"][0] and raw["ti_ok5"][0]
    assert raw["ofi_ok15"][10]  # at 08:45 the 15-minute window lies on D
    same = {D.toordinal(): 4, P.toordinal(): 4}
    _, _, ok = feat.features(D, raw, [raw] * 20, [], 4, same)
    assert not ok["L1_1"][0]  # samples before D's records are undefined
