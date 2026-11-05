"""Hand-built books with hand-computed answers for implementation B's labels (labB36).

Every expected number is computed by hand in the test (integer tick differences, then the fee
f = 0.880 subtracted once), never by calling the code under test. Prices are ZL ticks.
"""

from __future__ import annotations

import math
import sys
from datetime import UTC, date, datetime, time
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import labB36 as lb  # noqa: E402

DAY = date(2023, 6, 7)  # a Wednesday in CDT
S = lb.NS
F = 0.880
FAR = (1000, 10)  # limits bracketing the prices used (c = 505: bands 989.9 / 20.1)


def at(hh: int, mm: int, sec: float = 0.0, day: date = DAY) -> int:
    return lb.ct_ns(day, time(hh, mm)) + int(round(sec * S))


def book(rows: list[tuple]) -> lb.Updates:
    """rows: (ts_ns, bid or None, ask or None[, bad])."""
    t, b, a, hb, ha, bad = [], [], [], [], [], []
    for r in rows:
        t.append(r[0])
        b.append(0 if r[1] is None else r[1])
        a.append(0 if r[2] is None else r[2])
        hb.append(r[1] is not None)
        ha.append(r[2] is not None)
        bad.append(bool(r[3]) if len(r) > 3 else False)
    return lb.Updates(np.array(t, dtype=np.int64), np.array(b, dtype=np.int64),
                      np.array(a, dtype=np.int64), np.array(hb), np.array(ha), np.array(bad))


def ctx(**kw) -> lb.DayContext:
    base = {"day": DAY, "limits": FAR}
    base.update(kw)
    return lb.DayContext(**base)


def table(u: lb.Updates, c: lb.DayContext, label: str) -> tuple[dict, dict]:
    return lb.label_table(u, c, label)


def row(cols: dict, i: int) -> dict:
    k = int(np.flatnonzero(cols["i"] == i)[0])
    return {name: cols[name][k] for name in cols}


# ------------------------------------------------------------------ grid and clock ----
@pytest.mark.parametrize(("label", "n"), [("F15", 263), ("F30", 248), ("F60", 218),
                                          ("T15", 263), ("T30", 248)])
def test_grid_sizes_are_278_minus_h(label: str, n: int) -> None:
    h = lb.LABELS[label][1]
    i, t = lb.grid(DAY, h)
    assert len(i) == n == 278 - h
    assert i[0] == 0 and i[-1] == 277 - h
    assert t[0] == at(8, 35)
    assert t[-1] == at(13, 12) - h * 60 * S


def test_clock_is_america_chicago_across_dst() -> None:
    # 08:35 CT = 14:35 UTC in CST (UTC-6) and 13:35 UTC in CDT (UTC-5)
    def utc(y: int, m: int, d: int, hh: int, mm: int) -> int:
        return int(datetime(y, m, d, hh, mm, tzinfo=UTC).timestamp()) * S
    assert lb.ct_ns(date(2023, 3, 10), time(8, 35)) == utc(2023, 3, 10, 14, 35)
    assert lb.ct_ns(date(2023, 3, 13), time(8, 35)) == utc(2023, 3, 13, 13, 35)
    assert lb.ct_ns(date(2023, 11, 3), time(8, 35)) == utc(2023, 11, 3, 13, 35)
    assert lb.ct_ns(date(2023, 11, 6), time(8, 35)) == utc(2023, 11, 6, 14, 35)
    for d in (date(2023, 3, 10), date(2023, 3, 13), date(2023, 11, 3), date(2023, 11, 6)):
        i, t = lb.grid(d, 15)
        assert len(t) == 263 and bool(np.all(np.diff(t) == 60 * S))


# ------------------------------------------------------------------ FH labels ----
def fh_book() -> lb.Updates:
    return book([(at(8, 30), 100, 101),
                 (at(8, 35, 1.0), 102, 103),  # exactly t + L for t = 08:35
                 (at(8, 50, 0.5), 104, 105),
                 (at(8, 50, 1.0), 110, 111),  # exactly t + h + L
                 (at(8, 50, 1.5), 120, 121)])


def test_fh_prices_are_asof_t_plus_latency_inclusive() -> None:
    cols, _ = table(fh_book(), ctx(), "F15")
    r0 = row(cols, 0)
    assert r0["row_ok"] and r0["entry_ok"]
    assert r0["n_long"] == (110 - 103) - F  # bid(08:50:01) - ask(08:35:01) - f
    assert r0["n_short"] == (102 - 111) - F
    assert r0["y"] == 1
    assert r0["span_end_ns"] == at(8, 50, 1.0)
    r1 = row(cols, 1)  # t = 08:36: ask as of 08:36:01 = 103, bid as of 08:51:01 = 120
    assert r1["n_long"] == (120 - 103) - F and r1["n_short"] == (102 - 121) - F


def test_fh_dead_zone_and_short_label() -> None:
    flat = book([(at(8, 30), 100, 101)])
    r = row(table(flat, ctx(), "F30")[0], 10)
    assert r["n_long"] == (100 - 101) - F and r["n_short"] == (100 - 101) - F and r["y"] == 0
    down = book([(at(8, 30), 100, 101), (at(8, 50), 97, 98)])
    r = row(table(down, ctx(), "F15")[0], 0)  # entry bid 100, exit ask 98
    assert r["n_short"] == (100 - 98) - F and r["y"] == -1
    assert r["n_long"] == (97 - 101) - F


def test_clean_row_simulation_equals_label_exactly() -> None:
    cols, _ = table(fh_book(), ctx(), "F15")
    r = row(cols, 0)
    assert r["long_made"] and r["short_made"]
    assert r["long_net"] == r["n_long"] and r["short_net"] == r["n_short"]
    assert r["long_flags"] == 0 and r["short_flags"] == 0
    assert r["long_entry_ns"] == at(8, 35, 1.0) and r["long_exit_ns"] == at(8, 50, 1.0)


def test_fh_both_positive_stops_the_build() -> None:
    # crossed but two-sided, not-bad states inside the span are not removed by rule 5 (E33:L03);
    # N_long = 103 - 101 - f > 0 and N_short = 103 - 101 - f > 0: P3.3's assertion fires.
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 103, 101)])
    with pytest.raises(lb.LabelStop, match="both positive"):
        table(u, ctx(), "F15")


# ------------------------------------------------------------------ fallbacks ----
def test_entry_fallback_fills_at_first_valid_update() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 100, None), (at(8, 35, 3.0), 100, 104),
              (at(8, 50, 1.0), 110, 111)])
    r = row(table(u, ctx(), "F15")[0], 0)
    assert r["entry_ok"] and not r["row_ok"]  # the one-sided update inside the span: rule 5 row
    assert r["long_made"] and r["long_flags"] == lb.FL_ENTRY_FALLBACK
    assert r["long_entry_ns"] == at(8, 35, 3.0)  # the fallback update's ts_recv (E33:L08)
    assert r["long_net"] == (110 - 104) - F and r["long_exit_ns"] == at(8, 50, 1.0)
    assert r["short_made"] and r["short_flags"] == 0  # bid exists at t + L
    assert r["short_net"] == (100 - 111) - F


def test_entry_fallback_on_bad_update() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 100, 101, True), (at(8, 35, 3.0), 99, 104),
              (at(8, 50, 1.0), 110, 111)])
    r = row(table(u, ctx(), "F15")[0], 0)
    assert r["long_flags"] == lb.FL_ENTRY_FALLBACK and r["short_flags"] == lb.FL_ENTRY_FALLBACK
    assert r["long_net"] == (110 - 104) - F
    assert r["short_net"] == (99 - 111) - F
    assert r["short_entry_ns"] == at(8, 35, 3.0)


def test_entry_not_made_when_first_valid_update_is_at_planned_exit() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 100, None), (at(8, 50), 100, 101),
              (at(8, 50, 1.0), 110, 111)])
    r = row(table(u, ctx(), "F15")[0], 0)  # FH planned exit t + h = 08:50:00, strict
    assert not r["long_made"] and math.isnan(r["long_net"])
    assert r["long_flags"] == lb.FL_ENTRY_FALLBACK | lb.FL_ENTRY_NOT_MADE
    assert r["long_entry_ns"] == -1 and r["long_exit_ns"] == -1
    assert r["short_made"] and r["short_net"] == (100 - 111) - F
    # TB's planned exit is t + L + h = 08:50:01, so the 08:50:00 update is in time
    rt = row(table(u, ctx(sigma_ticks=1.0), "T15")[0], 0)
    assert rt["long_made"] and rt["long_flags"] == lb.FL_ENTRY_FALLBACK
    assert rt["long_entry_ns"] == at(8, 50)
    # m0 = 100.5 at the fill; the 08:50:01 update has 2 x mid 221: +20 >= 2b = 2 sqrt(15),
    # an up touch at 08:50:01; exit as of 08:50:02 at bid 110
    assert rt["long_exit_ns"] == at(8, 50, 2.0) and rt["long_net"] == (110 - 101) - F


def exit_book(last_bid_at: tuple[int, int, float] | None) -> lb.Updates:
    rows = [(at(8, 30), 100, 101), (at(8, 50, 0.5), None, 101)]
    if last_bid_at is not None:
        rows.append((at(*last_bid_at), 107, 108))
    return book(rows)


def test_exit_fallback_fills_at_first_valid_update_before_1320() -> None:
    r = row(table(exit_book((8, 50, 5.0)), ctx(), "F15")[0], 0)
    assert r["long_flags"] == lb.FL_EXIT_FALLBACK
    assert r["long_exit_ns"] == at(8, 50, 5.0) and r["long_net"] == (107 - 101) - F


def test_exit_marked_at_low_limit_when_no_valid_update_before_1320() -> None:
    r = row(table(exit_book((13, 20, 0.0)), ctx(), "F15")[0], 0)  # 13:20:00 is too late
    assert r["long_flags"] == lb.FL_EXIT_FALLBACK | lb.FL_EXIT_LIMIT
    assert r["long_net"] == (10 - 101) - F  # LL for a long's exit
    assert r["long_exit_ns"] == at(13, 20)  # E33:L07


def test_short_exit_marked_at_high_limit() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 50, 0.5), 100, None)])
    r = row(table(u, ctx(), "F15")[0], 0)
    assert r["short_flags"] == lb.FL_EXIT_FALLBACK | lb.FL_EXIT_LIMIT
    assert r["short_net"] == (100 - 1000) - F  # HL for a short's exit


def test_exit_marked_at_last_valid_touch_without_limits() -> None:
    r = row(table(exit_book(None), ctx(limits=None, limit_skip="no_definition_record"),
                  "F15")[0], 0)
    assert r["long_flags"] == lb.FL_EXIT_FALLBACK | lb.FL_EXIT_LAST_TOUCH
    assert r["long_net"] == (100 - 101) - F  # last valid bid before it emptied: 100


# ------------------------------------------------------------------ TB labels ----
SIG = 1.0  # b = sqrt(15) = 3.873 ticks at h = 15: 2b = 7.746 on 2 x mid integers


def test_tb_up_barrier() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 36), 103, 104), (at(8, 37), 104, 105),
              (at(8, 37, 0.5), 105, 106)])
    r = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)
    # m0 2x = 201; 08:36 gives +6 < 7.746; 08:37 gives +8: tau = 08:37:00, exit as of 08:37:01
    assert r["row_ok"] and r["y"] == 1
    assert r["n_long"] == (105 - 101) - F and r["n_short"] == (100 - 106) - F
    assert r["span_end_ns"] == at(8, 37, 1.0)
    assert r["long_net"] == r["n_long"] and r["long_flags"] == 0
    assert r["long_exit_ns"] == at(8, 37, 1.0)


def test_tb_down_barrier() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 37), 96, 97), (at(8, 37, 0.5), 95, 96)])
    r = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)  # 2x mid 193: -8 <= -7.746
    assert r["y"] == -1
    assert r["n_long"] == (95 - 101) - F and r["n_short"] == (100 - 96) - F


def test_tb_vertical_barrier() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 36), 103, 104)])
    r = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)
    assert r["y"] == 0
    assert r["span_end_ns"] == at(8, 50, 2.0)  # tau = t + L + h, exit fill at tau + L
    assert r["n_long"] == (103 - 101) - F and r["n_short"] == (100 - 104) - F


def test_tb_barrier_ignores_crossed_updates() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 36), 110, 109), (at(8, 40), 101, 102)])
    r = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)
    assert r["row_ok"] and r["y"] == 0  # the crossed state (2x 219) never triggers
    assert r["n_long"] == (101 - 101) - F


def test_tb_simulation_ignores_bad_and_one_sided_updates() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 36), 110, 111, True), (at(8, 37), None, 120),
              (at(8, 40), 101, 102)])
    cols, _ = table(u, ctx(sigma_ticks=SIG), "T15")
    r = row(cols, 0)
    assert r["entry_ok"] and not r["row_ok"]  # bad and one-sided updates in the span: rule 5
    assert r["long_made"] and r["long_flags"] == 0
    assert r["long_exit_ns"] == at(8, 50, 2.0)  # vertical: no barrier from those updates
    assert r["long_net"] == (101 - 101) - F


def test_tb_entry_not_made_when_mid_undefined_at_fill_update() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 101, 101), (at(8, 40), 100, 101)])
    cols, _ = table(u, ctx(sigma_ticks=SIG), "T15")
    r = row(cols, 0)  # locked book at t + L: M_ZL undefined at the entry fill update
    assert r["entry_ok"] and not r["row_ok"]  # TB anchor undefined (E33:L04)
    assert not r["long_made"] and r["long_flags"] == lb.FL_TB_NOT_MADE
    assert not r["short_made"] and r["short_flags"] == lb.FL_TB_NOT_MADE
    fh = row(table(u, ctx(), "F15")[0], 0)
    assert fh["row_ok"]  # a locked two-sided state in the span is not a rule 5 removal


def test_tb_fallback_then_mid_undefined_carries_both_flags() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 35, 0.5), 100, None), (at(8, 35, 2.0), 102, 101),
              (at(8, 40), 100, 101)])
    r = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)
    assert r["long_flags"] == lb.FL_ENTRY_FALLBACK | lb.FL_TB_NOT_MADE and not r["long_made"]


def test_tb_same_ts_opposite_touch_first_in_record_order() -> None:
    u = book([(at(8, 30), 100, 101), (at(8, 37), 104, 105), (at(8, 37), 96, 97),
              (at(8, 37, 0.5), 100, 101)])
    cols, ex = table(u, ctx(sigma_ticks=SIG), "T15")
    assert row(cols, 0)["y"] == 1  # up first in record order (E33:L09)
    assert ex["tb_same_ts_opposite_touches"] >= 1


def test_tb_sigma_undefined_on_kept_date_stops() -> None:
    u = book([(at(8, 30), 100, 101)])
    with pytest.raises(lb.LabelStop, match="sigma"):
        table(u, ctx(sigma_ticks=None), "T15")
    cols, _ = table(u, ctx(sigma_ticks=None, excluded=True, exclusion_reasons=("roll_day",)),
                    "T30")
    assert not bool(np.any(cols["entry_ok"]))


# ------------------------------------------------------------------ P3.6 rules ----
def steady() -> lb.Updates:
    return book([(at(8, 30), 500, 501)])


def test_rule3_release_window_closed_edges() -> None:
    r_ns = at(11, 0)
    cols, ex = table(steady(), ctx(releases_ns=(r_ns,)), "F15")
    ok = dict(zip(cols["i"].tolist(), cols["entry_ok"].tolist(), strict=True))
    i_of = {(hh, mm): (hh * 60 + mm) - (8 * 60 + 35) for hh, mm in
            [(10, 42), (10, 43), (11, 30), (11, 31)]}
    # F15 span [t, t + 15 min + 1 s] meets [10:58, 11:30]: t from 10:42:59, so 10:43..11:30
    assert ok[i_of[(10, 42)]] and not ok[i_of[(10, 43)]]
    assert not ok[i_of[(11, 30)]] and ok[i_of[(11, 31)]]
    assert ex["removed_any_rule"]["r3_release"] == 48
    ex60 = table(steady(), ctx(releases_ns=(r_ns,)), "F60")[1]
    assert ex60["removed_any_rule"]["r3_release"] == 93  # 09:58..11:30
    ext = table(steady(), ctx(releases_ns=(r_ns,), sigma_ticks=SIG), "T15")[1]
    assert ext["removed_any_rule"]["r3_release"] == 48
    assert ext["removed_any_rule"]["span_row"] == 0  # t + 2L + h adds nothing on the grid


def test_rule4_excluded_date_every_flag_false_mid_move_kept() -> None:
    cols, ex = table(fh_book(), ctx(excluded=True, exclusion_reasons=("roll_day",)), "F15")
    assert not cols["entry_ok"].any() and not cols["row_ok"].any()
    assert not cols["long_made"].any() and not cols["short_made"].any()
    assert (cols["long_flags"] == 0).all() and (cols["y"] == 0).all()
    assert np.isnan(cols["n_long"]).all() and np.isnan(cols["w"]).all()
    assert (cols["span_end_ns"] == -1).all() and (cols["long_entry_ns"] == -1).all()
    assert row(cols, 0)["mid_move"] == ((110 + 111) - (102 + 103)) / 2  # E33:L19 (b)
    assert ex["removed_first_entry_rule"]["p14_excluded"] == 263


def test_rule5_limit_proximity_exact_boundaries() -> None:
    lim = (10000, 8000)  # c = 9000: HL - 0.02 c = 9820, LL + 0.02 c = 8180
    cases = [((9819, 9821), True), ((9819, 9820), False), ((8179, 8181), True),
             ((8180, 8181), False)]
    for (bid, ask), removed in cases:
        cols, _ = table(book([(at(8, 30), bid, ask)]), ctx(limits=lim), "F15")
        assert bool(cols["entry_ok"][0]) is (not removed), (bid, ask)
    s2 = np.array([19640, 19639, 16360, 16361])
    m = s2 / 2.0
    fl = (m >= 10000 - 0.02 * 9000) | (m <= 8000 + 0.02 * 9000)
    assert (lb.near_limit(s2, lim) == fl).all()


def test_rule5_skip_case_has_no_limit_removal() -> None:
    cols, ex = table(book([(at(8, 30), 9819, 9821)]), ctx(limits=None, limit_skip="x"), "F15")
    assert cols["entry_ok"].all() and ex["limit_skip_reason"] == "x"


def test_rule5_row_part_closed_span_edges() -> None:
    t0 = at(8, 35)
    # a one-sided update exactly at t, exactly at t + L + h, and just after
    for when, fh_removed, tb_removed in [(t0, True, True), (at(8, 50, 1.0), True, True),
                                         (at(8, 50, 1.5), False, True),
                                         (at(8, 50, 2.0), False, True),
                                         (at(8, 50, 2.5), False, False)]:
        u = book([(at(8, 30), 100, 101), (when, None, 101), (when + 1, 100, 101)])
        fh = row(table(u, ctx(), "F15")[0], 0)
        tb = row(table(u, ctx(sigma_ticks=SIG), "T15")[0], 0)
        assert bool(fh["row_ok"]) is (not fh_removed), when
        assert bool(tb["row_ok"]) is (not tb_removed), when


def test_book_at_t_rules_block_entries() -> None:
    crossed = book([(at(8, 30), 101, 100)])
    one_sided = book([(at(8, 30), 100, None)])
    bad = book([(at(8, 30), 100, 101, True)])
    nothing = book([(at(13, 0), 100, 101)])
    for u, rule in ((crossed, "mid_t"), (one_sided, "book_t"), (bad, "book_t"),
                    (nothing, "book_t")):
        cols, ex = table(u, ctx(), "F15")
        assert not cols["entry_ok"][0] and not cols["row_ok"][0]
        assert ex["removed_first_entry_rule"][rule] >= 1


# ------------------------------------------------------------------ weights ----
def test_weights_hand_values_two_overlapping_fh_rows() -> None:
    # only i = 0 and i = 1 kept: the ask vanishes at 08:51:30 for good, so the span of 08:37
    # holds a one-sided update (rule 5 row part) and later minutes have no two-sided book.
    # Intervals: row 0 covers 0..14, row 1 covers 1..15, so c = 1, 2 x 14, 1.
    u = book([(at(8, 30), 100, 101), (at(8, 51, 30.0), 100, None)])
    cols, _ = table(u, ctx(), "F15")
    rows = np.flatnonzero(cols["row_ok"])
    assert cols["i"][rows].tolist() == [0, 1]
    assert cols["w"][rows].tolist() == [8 / 15, 8 / 15]  # (1 + 14/2) / 15


def test_tb_realised_span_interval_count() -> None:
    t = np.array([0, 0, 0], dtype=np.int64)
    ends = np.array([31, 61, 62], dtype=np.int64) * S  # tau + L at t + 31 s, 61 s, 62 s
    assert lb.n_intervals(t, ends).tolist() == [1, 1, 2]
    assert lb.n_intervals(np.array([0]), np.array([15 * 60 * S + S])).tolist() == [15]


def test_weights_match_brute_force_and_use_rows_only() -> None:
    rng = np.random.default_rng(7)
    i = np.sort(rng.choice(200, size=40, replace=False))
    n_int = rng.integers(1, 17, size=40)
    w = lb.uniqueness(i, n_int)
    for r in range(len(i)):
        cover = [m for m in range(i[r], i[r] + n_int[r])]
        c = [sum(1 for q in range(len(i)) if i[q] <= m < i[q] + n_int[q]) for m in cover]
        assert abs(w[r] - sum(1.0 / x for x in c) / len(c)) < 1e-15


# ------------------------------------------------------------------ mid_move and schema ----
def test_mid_move_values_and_undefined_cases() -> None:
    u = book([(at(8, 30), 100, 102), (at(8, 50), 104, 106)])
    assert row(table(u, ctx(), "F15")[0], 0)["mid_move"] == 4.0  # 105 - 101
    bad_end = book([(at(8, 30), 100, 102), (at(8, 50), 104, 106, True)])
    assert math.isnan(row(table(bad_end, ctx(), "F15")[0], 0)["mid_move"])
    crossed_end = book([(at(8, 30), 100, 102), (at(8, 50), 106, 104)])
    assert math.isnan(row(table(crossed_end, ctx(), "F15")[0], 0)["mid_move"])


def test_columns_dtypes_and_counts() -> None:
    cols, ex = table(fh_book(), ctx(), "F15")
    assert tuple(cols) == lb.COLUMNS
    dt = {k: v.dtype for k, v in cols.items()}
    assert dt["i"] == np.int16 and dt["t_ns"] == np.int64 and dt["y"] == np.int8
    assert dt["entry_ok"] == bool and dt["row_ok"] == bool
    assert dt["long_flags"] == np.int16 and dt["short_entry_ns"] == np.int64
    assert dt["n_long"] == np.float64 and dt["w"] == np.float64 and dt["mid_move"] == np.float64
    assert ex["rows"] == int(cols["row_ok"].sum()) and ex["grid_minutes"] == 263
    assert sum(ex["removed_first_row_rule"].values()) == 263 - ex["rows"]
    assert sum(ex["removed_first_entry_rule"].values()) == 263 - ex["entry_minutes"]
