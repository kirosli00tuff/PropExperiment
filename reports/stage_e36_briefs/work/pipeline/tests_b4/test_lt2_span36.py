"""LT2 checker (lt2_span36.py) on synthetic books, calendars and label tables with planted violations."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt2_span36 as lt  # noqa: E402

NS, MIN, L = lt.NS, lt.MIN, lt.L
T0 = 1_678_714_500 * NS  # 08:35 CT on 2023-03-13 (CDT)
CAL = lt.Cal(t0=T0, close=T0 + 278 * MIN, lo=T0 - (16 * 60 + 35) * MIN, hi=T0 + (7 * 60 + 25) * MIN,
             releases=(), limits=None, excluded=False, front=42)


def flat_book(bid: int = 1000, ask: int = 1001) -> lt.Book:
    t = np.array([T0 - 3600 * NS], dtype=np.int64)
    return lt.Book.of(t, [bid], [ask], [True], [True], [False])


def table(label: str) -> pd.DataFrame:
    h = lt.H[label]
    i = np.arange(278 - h)
    t = T0 + i * MIN
    end = t + L + h * MIN + (L if label.startswith("T") else 0) - (NS // 2 if label.startswith("T") else 0)
    return pd.DataFrame({"i": i, "t_ns": t, "entry_ok": True, "row_ok": True, "span_end_ns": end})


def test_clean_table_has_no_violation() -> None:
    for lab in ("F15", "F30", "F60", "T15", "T30"):
        r = lt.check_table(table(lab), lab, CAL, flat_book(), 42)
        assert sum(r["row"].values()) == 0 and sum(r["entry"].values()) == 0, lab
        assert r["unexplained_removed"] == 0 and r["unexplained_nonentry"] == 0


def test_each_planted_row_violation_is_counted() -> None:
    df = table("F15")
    df.loc[3, "t_ns"] += 1  # grid_time (and span end no longer exact)
    df.loc[10, "span_end_ns"] += 1  # span_end_exact_fh
    df.loc[20, "entry_ok"] = False  # row_not_entry (and an entry minute fewer)
    r = lt.check_table(df, "F15", CAL, flat_book(), 42)
    assert r["row"]["grid_time"] == 1 and r["row"]["span_end_exact_fh"] == 2 and r["row"]["row_not_entry"] == 1
    # minute 20 is not an entry minute although every entry rule holds there
    assert r["unexplained_nonentry"] == 1


def test_close_open_and_trade_date() -> None:
    df = table("F15").copy()
    extra = pd.DataFrame({"i": [263, -1], "t_ns": [T0 + 263 * MIN, T0 - MIN], "entry_ok": [True, True],
                          "row_ok": [True, True], "span_end_ns": [T0 + 263 * MIN + L + 15 * MIN, T0 + L + 14 * MIN]})
    r = lt.check_table(pd.concat([df, extra], ignore_index=True), "F15", CAL, flat_book(), 42)
    assert r["row"]["close_1313"] == 1 and r["row"]["open_0835"] == 1 and r["row"]["grid_time"] == 2
    assert r["entry"]["e_close"] == 1 and r["entry"]["e_open"] == 1
    late = lt.Cal(**{**CAL.__dict__, "hi": T0 + 100 * MIN})
    r2 = lt.check_table(table("F15"), "F15", late, flat_book(), 42)
    assert r2["row"]["outside_trade_date"] == 263 - 85  # i = 85..262: span end t + 15 m + 1 s >= the shifted D 16:00


def test_release_window_closed_edges() -> None:
    rel = T0 + 100 * MIN  # [R - 2, R + 30] = minutes 98..130
    cal = lt.Cal(**{**CAL.__dict__, "releases": (rel,)})
    r = lt.check_table(table("F15"), "F15", cal, flat_book(), 42)
    # span [t, t + 15 min + 1 s] meets [R - 2, R + 30] for t from minute 98 - 16 + 1 = 83 (t + 15m1s >= 98) to 130
    assert r["row"]["release_window"] == 130 - 83 + 1
    assert r["entry"]["e_release"] == 130 - 83 + 1


def test_book_rules_side_bad_mid_limit_and_tb_m0() -> None:
    t = np.array([T0 - 3600 * NS, T0 + 5 * MIN + NS // 2, T0 + 5 * MIN + NS, T0 + 50 * MIN, T0 + 51 * MIN,
                  T0 + 100 * MIN, T0 + 101 * MIN], dtype=np.int64)
    bid = np.array([1000, 1000, 1000, 1001, 1000, 1000, 1000])
    ask = np.array([1001, 1001, 1001, 1001, 1001, 1001, 1001])
    has_ask = np.array([True, False, True, True, True, True, True])  # one-sided update at 08:40:00.5
    bad = np.array([False, False, False, False, False, True, False])  # bad update at 10:15
    book = lt.Book.of(t, bid, ask, [True] * 7, has_ask, bad)
    r = lt.check_table(table("F15"), "F15", CAL, book, 42)
    # one-sided update at minute 5 + 0.5 s: spans [t, t + 15 m + 1 s] containing it: t in minute -10..5 -> i 0..5
    # bad update at minute 100: i 85..100 -> 16 rows; the locked state (bid = ask) holds over [50, 51) -> M undefined
    # at t = minute 50 only; the bad state at minute 100 makes M undefined at t = 100
    assert r["row"]["book_side_or_bad_in_span"] == 6 + 16
    assert r["row"]["mid_undefined_at_t"] == 2
    assert r["entry"]["e_mid_undefined_at_t"] == 2
    lim = lt.Cal(**{**CAL.__dict__, "limits": (Fraction(1020), Fraction(1000))})  # c = 1010, LL + 0.02c = 1020.2
    r2 = lt.check_table(table("F15"), "F15", lim, flat_book(), 42)
    assert r2["row"]["limit_band_at_t"] == 263 and r2["entry"]["e_limit_band_at_t"] == 263
    lim_far = lt.Cal(**{**CAL.__dict__, "limits": (Fraction(2000), Fraction(100))})
    assert lt.check_table(table("F15"), "F15", lim_far, flat_book(), 42)["row"]["limit_band_at_t"] == 0
    # TB: m0 = M(t + L) undefined when the locked state starts at t + 0.5 s
    tt = np.array([T0 - 3600 * NS, T0 + 7 * MIN + NS // 2, T0 + 7 * MIN + 2 * NS], dtype=np.int64)
    bk = lt.Book.of(tt, [1000, 1001, 1000], [1001, 1001, 1001], [True] * 3, [True] * 3, [False] * 3)
    r3 = lt.check_table(table("T15"), "T15", CAL, bk, 42)
    assert r3["row"]["tb_m0_undefined"] == 1


def test_near_limit_exact_boundary() -> None:
    # HL 1100, LL 900: c = 1000, HL - 0.02c = 1080 exactly; M = 1080 is near, 1079.5 is not
    lim = (Fraction(1100), Fraction(900))
    on = lt.Book.of([0], [1080], [1080], [True], [True], [False])
    off = lt.Book.of([0], [1079], [1080], [True], [True], [False])
    assert lt.near_limit(on, 0, lim) and not lt.near_limit(off, 0, lim)
    low_on = lt.Book.of([0], [919], [921], [True], [True], [False])  # M = 920 = LL + 20
    assert lt.near_limit(low_on, 0, lim)


def test_excluded_and_front() -> None:
    exc = lt.Cal(**{**CAL.__dict__, "excluded": True})
    r = lt.check_table(table("F30"), "F30", exc, flat_book(), 42)
    assert r["row"]["excluded_date"] == 248 and r["entry"]["e_excluded"] == 248
    r2 = lt.check_table(table("F30"), "F30", CAL, flat_book(), 43)
    assert r2["row"]["front_mismatch"] == 248
    assert lt.check_table(table("F30"), "F30", CAL, flat_book(), None)["row"]["front_mismatch"] == 248


def test_tb_span_end_range() -> None:
    df = table("T15")
    df.loc[0, "span_end_ns"] = int(df.loc[0, "t_ns"]) + L  # tau + L = t + L: not after t + L
    df.loc[1, "span_end_ns"] = int(df.loc[1, "t_ns"]) + 2 * L + 15 * MIN + 1  # beyond t + 2L + h
    r = lt.check_table(df, "T15", CAL, flat_book(), 42)
    assert r["row"]["span_end_range_tb"] == 2


def test_removed_rows_are_explained() -> None:
    rel = T0 + 100 * MIN
    cal = lt.Cal(**{**CAL.__dict__, "releases": (rel,)})
    df = table("F15")
    hit = (df["i"] >= 83) & (df["i"] <= 130)
    df.loc[hit, ["row_ok", "entry_ok"]] = False
    df.loc[5, ["row_ok", "entry_ok"]] = False  # removed without any cause
    r = lt.check_table(df, "F15", cal, flat_book(), 42)
    assert sum(r["row"].values()) == 0 and sum(r["entry"].values()) == 0
    assert r["unexplained_removed"] == 1 and r["unexplained_nonentry"] == 1


def test_book_rejects_unsorted_times() -> None:
    with pytest.raises(ValueError):
        lt.Book.of([2, 1], [1, 1], [2, 2], [True, True], [True, True], [False, False])
