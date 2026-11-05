"""Tests for cost36 (Stage E.36 StatsCostCoder, prompt B6). Hand-built and synthetic ZL books and prints only (RULES36
rule 4 does not bind synthetic data); E.28's fee files; lab36 imported as is (never edited) for the equality check of
the overlapping per-minute outcome fields (market round trip at L = 1 s).

Prices are integer ZL ticks (1 tick = 0.01 cents/lb = USD 6.00 = 10,000,000 fixed-point units); f = 0.880. Every
expected value is worked out by hand in the comments.

Run: uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests/test_cost36.py
"""
from __future__ import annotations

import dataclasses
import math
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
REPO = PIPE.parents[3]
for _p in (str(REPO), str(PIPE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cost36 as c  # noqa: E402
import lab36 as lb  # noqa: E402
import mbo_book31 as mb  # noqa: E402  (flag constants; on sys.path through cost36 / lab36)

NS, MIN = c.NS, c.MIN_NS
T0 = 1_000 * NS  # decision time t in the hand-built cases
H15 = 15 * MIN  # FH15's exit decision is t + 15 min
SESSION_END = 5_000 * NS
FEE = 0.880
TICK = c.ZL_TICK_PX
E28 = REPO / "reports" / "stage_e28_briefs"


# ------------------------------------------------------------------------------------------- fees --
def test_e28_topstep_zl_fee_matches_protocol_f():
    fee = c.load_topstep_fee()
    rep = c.fee_report(fee)
    assert rep["differences"] == [] and rep["p03_difference"] == []
    assert (fee.firm, fee.product, fee.fee_rt_usd) == ("topstep", "ZL", 5.28)
    assert fee.fee_rt_ticks == pytest.approx(0.880, abs=1e-12)  # USD 5.28 / USD 6.00 per tick
    assert fee.a3_products_ticks == pytest.approx(0.88, abs=1e-12)
    assert fee.a3_econ_ticks == pytest.approx(0.88, abs=1e-12) and fee.a3_econ_tick_usd == 6.0
    assert fee.per_fill_ticks == pytest.approx(0.44, abs=1e-12)  # "Each side ... incurs half the total"
    assert fee.source_file == "reports/stage_e28_briefs/pages/A2_topstep/ts_8284213.html.txt"
    assert fee.quote == "$5.28" and c.P03_FEE_TICKS == lb.FEE_TICKS == 0.880


def test_fee_chain_quotes_are_in_the_saved_pages():
    """[quote removed: 16 words]"""
    page = (REPO / c.load_topstep_fee().source_file).read_text(encoding="utf-8").splitlines()
    k = page.index("Soybean Oil (ZL)")
    assert [x for x in page[k + 1:k + 4] if x.strip() not in ("", "|")][0] == "$5.28"
    assert "Product" in page and "Total Round-Turn Cost (RT)" in page
    rule = " ".join((E28 / "pages" / "A1_grains" / "cbot_rulebook_ch12.txt").read_text().split())
    assert [quote removed: 22 words] in rule


def test_fee_report_flags_differences():
    fee = c.load_topstep_fee()
    rep = c.fee_report(dataclasses.replace(fee, a3_products_ticks=0.89, a3_econ_tick_usd=6.5))
    assert any("A3_firm_products" in d for d in rep["differences"])
    assert any("A3_econ v" in d for d in rep["differences"])
    assert c.fee_report(dataclasses.replace(fee, fee_rt_ticks=0.9))["p03_difference"]


def test_e28_flags_are_reported_not_applied():
    rep = c.fee_report(c.load_topstep_fee())
    assert any(f.startswith("fee conflict: LFA-costs page says $3.70/lot") for f in rep["e28_flags"])
    assert rep["fee_rt_ticks"] == 0.88  # the protocol's 5.28 figure stays (0.3)


def test_g2_edge_threshold_in_ticks_and_usd():
    import select36  # noqa: PLC0415

    assert c.g2_usd_check() == pytest.approx(c.G2_MIN_NET_USD, abs=1e-12)  # 0.50 tick x USD 6.00 = USD 3.00
    assert select36.G2_MIN_NET == c.G2_MIN_NET_TICKS


# ----------------------------------------------------------------------------- (i) market round trip --
def _touch_basic() -> c.Touch:
    """Valid book throughout: the touch before t, before t + L, before t + 60 s, before t + h and before
    t + h + L (h = 15 min)."""
    return c.Touch.of(
        [T0 - 10 * NS, T0 + NS // 2, T0 + 30 * NS, T0 + 600 * NS, T0 + 900 * NS + NS // 2],
        [5000, 5001, 5004, 5007, 5010],
        [5001, 5002, 5005, 5008, 5011])


def test_market_round_trip_p33_long_short_and_identity():
    tch = _touch_basic()
    lo = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    sh = c.market_round_trip(tch, T0, T0 + H15, c.SHORT, FEE, session_end=SESSION_END)
    # N_long = bid_1(t + h + L) - ask_1(t + L) - f = 5010 - 5002 - 0.880 (the default fee is 0.3's f)
    assert (lo.entry_px, lo.exit_px, lo.flags) == (5002, 5010, 0)
    assert lo.net == 8.0 - 0.880 and lo.gross == 8.0
    # N_short = bid_1(t + L) - ask_1(t + h + L) - f = 5001 - 5011 - 0.880
    assert (sh.entry_px, sh.exit_px) == (5001, 5011) and sh.net == -10.0 - 0.880
    # P3.3: N_long + N_short = -s(t + L) - s(t + h + L) - 2 f
    assert lo.net + sh.net == pytest.approx(-1 - 1 - 2 * FEE)
    assert lo.entry_ns == T0 + NS and lo.exit_ns == T0 + 901 * NS


def test_market_round_trip_fast_latency_variant():
    """P6.4 (i) at L = 0.300 s: entry as of t + 0.3 s (the update at t + 0.5 s is not yet known), exit as of
    t + h + 0.3 s (the update at t + h + 0.5 s is not yet known)."""
    lo = c.market_round_trip(_touch_basic(), T0, T0 + H15, c.LONG, latency=c.L_FAST_NS, session_end=SESSION_END)
    assert (lo.entry_px, lo.exit_px) == (5001, 5007) and lo.net == 6.0 - FEE
    assert (lo.entry_ns, lo.exit_ns) == (T0 + c.L_FAST_NS, T0 + H15 + c.L_FAST_NS)
    sh = c.market_round_trip(_touch_basic(), T0, T0 + H15, c.SHORT, latency=c.L_FAST_NS, session_end=SESSION_END)
    assert (sh.entry_px, sh.exit_px) == (5000, 5008) and sh.net == -8.0 - FEE


def test_market_entry_fallback_and_not_made():
    tch = c.Touch.of([T0 - 10 * NS, T0 + NS // 2, T0 + 5 * NS, T0 + 900 * NS + NS // 2],
                     [5000, 5001, 5003, 5010], [5001, c.NO_PX, 5004, 5011])
    lo = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert lo.flags == c.FLAG_ENTRY_FALLBACK and (lo.entry_px, lo.entry_ns) == (5004, T0 + 5 * NS)
    assert lo.net == 5010 - 5004 - FEE
    sh = c.market_round_trip(tch, T0, T0 + H15, c.SHORT, session_end=SESSION_END)
    assert sh.flags == 0 and sh.entry_px == 5001  # the bid side exists at t + L
    bad = c.Touch.of([T0 - 10 * NS, T0 + NS // 2, T0 + H15], [5000, 5001, 5002], [5001, 5002, 5003],
                     bad=[False, True, False])  # bad from t + L until exactly the planned exit t + h
    out = c.market_round_trip(bad, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert out == c.NOT_MADE and out.flags == c.FLAG_ENTRY_FALLBACK | c.FLAG_ENTRY_NOT_MADE  # E36 CHANGE: 1 | 16


def test_market_exit_fallback_limit_mark_and_last_touch():
    tch = c.Touch.of([T0 - 10 * NS, T0 + 900 * NS + NS // 2, T0 + 920 * NS],
                     [5000, c.NO_PX, 5006], [5001, 5012, 5007])
    lo = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert lo.flags == c.FLAG_EXIT_FALLBACK and (lo.exit_px, lo.exit_ns) == (5006, T0 + 920 * NS)
    end = T0 + 910 * NS  # the session ends before the bid returns
    lim = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=end, limit_px={c.LONG: 4900, c.SHORT: 5100})
    assert lim.flags == c.FLAG_EXIT_FALLBACK | c.FLAG_EXIT_LIMIT and lim.exit_px == 4900 and lim.exit_ns == end
    assert lim.net == 4900 - 5001 - FEE
    last = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=end)
    assert last.flags == c.FLAG_EXIT_FALLBACK | c.FLAG_EXIT_LAST_TOUCH and last.exit_px == 5000
    assert last.net == 5000 - 5001 - FEE and last.exit_ns == end


def test_exit_at_the_session_end_is_strict():
    """P3.2: an exit with no valid update "before 13:20:00" is marked. An update exactly at the session end is
    not before it (marked at the limit, time = session end); one nanosecond earlier it fills."""
    end = T0 + 920 * NS
    tch = c.Touch.of([T0 - 10 * NS, T0 + 900 * NS + NS // 2, end], [5000, c.NO_PX, 5006], [5001, 5012, 5007])
    sh_lim = {c.LONG: 4900, c.SHORT: 5100}
    at_end = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=end, limit_px=sh_lim)
    assert at_end.flags == c.FLAG_EXIT_FALLBACK | c.FLAG_EXIT_LIMIT and at_end.exit_ns == end
    before = c.market_round_trip(tch, T0, T0 + H15, c.LONG, session_end=end + 1, limit_px=sh_lim)
    assert before.flags == c.FLAG_EXIT_FALLBACK and (before.exit_px, before.exit_ns) == (5006, end)
    # a short whose exit buy finds the ask empty to the end is marked at the HIGH limit
    tch2 = c.Touch.of([T0 - 10 * NS, T0 + 900 * NS + NS // 2], [5000, 5009], [5001, c.NO_PX])
    sh = c.market_round_trip(tch2, T0, T0 + H15, c.SHORT, session_end=end, limit_px=sh_lim)
    assert sh.exit_px == 5100 and sh.net == 5000 - 5100 - FEE and sh.flags == c.FLAG_EXIT_FALLBACK | c.FLAG_EXIT_LIMIT


def test_tb_entry_deadline_bounds_the_fallback_not_the_exit_decision():
    """READING E33:L05: a TB entry fallback is bounded by t + L + h, not by tau. Here the entry falls back to an
    update at t + 40 s and a later update at the same ts_recv is the barrier hit (tau = t + 40 s)."""
    tch = c.Touch.of([T0 - 10 * NS, T0 + NS // 2, T0 + 40 * NS, T0 + 40 * NS],
                     [5000, 5001, 5003, 5020], [5001, c.NO_PX, 5004, 5021])
    tau = T0 + 40 * NS
    assert c.market_round_trip(tch, T0, tau, c.LONG, session_end=SESSION_END) == c.NOT_MADE  # deadline tau
    tb = c.market_round_trip(tch, T0, tau, c.LONG, entry_deadline=T0 + NS + H15, session_end=SESSION_END)
    assert tb.flags == c.FLAG_ENTRY_FALLBACK and (tb.entry_px, tb.exit_px) == (5004, 5020)
    assert tb.net == 16.0 - FEE and (tb.entry_ns, tb.exit_ns) == (T0 + 40 * NS, T0 + 41 * NS)


# -------------------------------------------------------------------- (ii) trade-through limit entry --
def _trades_basic() -> c.Trades:
    return c.Trades.of(
        [T0 + NS // 2, T0 + NS, T0 + 5 * NS, T0 + 10 * NS, T0 + 20 * NS, T0 + 61 * NS + NS // 2],
        [5000, 5000, 5001, 5000, 5000, 5003],
        ["A", "A", "A", "N", "B", "B"])


def test_limit_cancel_decision_is_min_t_plus_60s_exit_decision_for_every_horizon():
    """[quote removed: 20 words]"""
    assert [c.limit_cancel_decision(T0, T0 + h * MIN) for h in (15, 30, 60)] == [T0 + 60 * NS] * 3
    assert c.limit_cancel_decision(T0, T0 + 30 * NS) == T0 + 30 * NS
    assert c.LIMIT_TIMEOUT_NS == 60 * NS


def test_limit_long_fills_only_strictly_through_after_placement_by_a_or_b():
    out = c.limit_entry_through(_touch_basic(), _trades_basic(), T0, T0 + H15, c.LONG, session_end=SESSION_END)
    # rests at bid_1(t + L) = 5001; 5000 at t + 0.5 s is before placement, 5000 at exactly t + L is not a fill
    # (open window), 5001 at t + 5 s is at the price, 5000 'N' at t + 10 s is side N; 5000 'B' at t + 20 s fills
    assert out.placed and out.filled and out.limit_px == 5001 and out.fill_ns == T0 + 20 * NS
    assert out.exit_px == 5010 and out.net == 5010 - 5001 - FEE and out.cancel_ns == T0 + 60 * NS
    assert out.market.net == 8.0 - FEE and out.net_iib == out.net and out.converted is None


def test_side_n_and_at_price_prints_never_fill():
    tr = c.Trades.of([T0 + 2 * NS, T0 + 3 * NS, T0 + 4 * NS], [4990, 5001, 5002], ["N", "B", "A"])
    lo = c.limit_entry_through(_touch_basic(), tr, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert lo.placed and not lo.filled  # 4990 'N' is through but side N; 5001 is at the price
    sh = c.limit_entry_through(_touch_basic(), tr, T0, T0 + H15, c.SHORT, session_end=SESSION_END)
    assert sh.placed and sh.limit_px == 5002 and not sh.filled  # 5002 'A' is at the short's price, not above


def test_limit_short_unfilled_window_closes_then_iib_converts_at_timeout():
    out = c.limit_entry_through(_touch_basic(), _trades_basic(), T0, T0 + H15, c.SHORT, session_end=SESSION_END)
    # rests at ask_1(t + L) = 5002; the only print above it (5003 at t + 61.5 s) is after t + L + 60 s
    assert out.placed and not out.filled and out.limit_px == 5002 and math.isnan(out.net)
    conv = out.converted
    # (ii-b): market sell decided at t + 60 s fills as of t + 61 s at bid 5004; exit buy as of t + h + L at 5011
    assert conv.made and conv.flags & c.FLAG_CONVERTED and (conv.entry_px, conv.exit_px) == (5004, 5011)
    assert conv.entry_ns == T0 + 61 * NS and out.net_iib == 5004 - 5011 - FEE
    assert out.market.net == -10.0 - FEE


def test_limit_window_end_is_inclusive_at_t_plus_l_plus_60s():
    tr = c.Trades.of([T0 + 61 * NS, T0 + 61 * NS + 1], [5003, 5003], ["B", "B"])
    out = c.limit_entry_through(_touch_basic(), tr, T0, T0 + H15, c.SHORT, session_end=SESSION_END)
    assert out.filled and out.fill_ns == T0 + 61 * NS
    late = c.Trades.of([T0 + 61 * NS + 1], [5003], ["B"])
    for h in (15, 30, 60):  # the same window at every horizon (E36 CHANGE)
        assert not c.limit_entry_through(_touch_basic(), late, T0, T0 + h * MIN, c.SHORT,
                                         session_end=SESSION_END).filled


def test_limit_exit_decision_before_timeout_cuts_window_and_iib_is_zero_length():
    """P6.4 (ii) "min(t + 60 s, exit decision) + L" (a TB barrier inside the first minute; READING E33:K05)."""
    tr = c.Trades.of([T0 + 40 * NS], [5000], ["A"])
    out = c.limit_entry_through(_touch_basic(), tr, T0, T0 + 30 * NS, c.LONG, session_end=SESSION_END)
    assert not out.filled and out.cancel_ns == T0 + 30 * NS
    conv = out.converted  # entry and exit both as of t + 31 s: ask 5005, bid 5004
    assert (conv.entry_px, conv.exit_px) == (5005, 5004) and out.net_iib == -1 - FEE
    tr_in = c.Trades.of([T0 + 31 * NS], [5000], ["A"])  # a print at exactly c + L is inside the window
    assert c.limit_entry_through(_touch_basic(), tr_in, T0, T0 + 30 * NS, c.LONG, session_end=SESSION_END).filled


def test_iib_conversion_fallback_must_fill_before_the_exit_decision():
    """READING StatsCostCoder-2: the converted entry's P3.2 fallback is bounded by the exit decision. Exit decision
    t + 30 s (a TB barrier): the short's conversion sells as of t + 31 s, where the bid is empty; every later update
    is after the exit decision, so the converted entry is not made and (ii-b) has no trade."""
    tch = c.Touch.of([T0 - 10 * NS, T0 + 30 * NS + NS // 2, T0 + 40 * NS], [5000, c.NO_PX, 5003], [5001, 5002, 5004])
    out = c.limit_entry_through(tch, c.Trades.of([], [], []), T0, T0 + 30 * NS, c.SHORT, session_end=SESSION_END)
    assert out.placed and not out.filled and out.cancel_ns == T0 + 30 * NS
    assert not out.converted.made and out.converted.flags & c.FLAG_CONVERTED and math.isnan(out.net_iib)


def test_limit_not_placed_without_own_touch_or_on_a_bad_update():
    tch = c.Touch.of([T0 - 10 * NS, T0 + NS // 2, T0 + 30 * NS, T0 + 900 * NS + NS // 2],
                     [5000, c.NO_PX, 5004, 5010], [5001, 5002, 5005, 5011])
    out = c.limit_entry_through(tch, _trades_basic(), T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert not out.placed and not out.filled and out.flags == c.FLAG_LIMIT_NOT_PLACED
    assert out.converted.made and out.converted.entry_px == 5005  # converted at t + 60 s: ask as of t + 61 s
    bad = c.Touch.of(tch.t, [5000, 5001, 5004, 5010], [5001, 5002, 5005, 5011], bad=[False, True, False, False])
    assert not c.limit_entry_through(bad, _trades_basic(), T0, T0 + H15, c.SHORT, session_end=SESSION_END).placed


def test_limit_summary_fields():
    tch, tr = _touch_basic(), _trades_basic()
    outs = [c.limit_entry_through(tch, tr, T0, T0 + H15, s, session_end=SESSION_END) for s in (c.LONG, c.SHORT)]
    sm = c.limit_summary(outs)
    assert (sm["n_signals"], sm["n_fills"], sm["p_fill"], sm["n_not_placed"]) == (2, 1, 0.5, 0)
    assert sm["mean_net_fill"] == pytest.approx(9 - FEE)
    assert sm["mean_net_mkt_nofill"] == pytest.approx(-10 - FEE)
    assert sm["opportunity_cost"] == pytest.approx(0.5 * (-10 - FEE))
    assert sm["mean_net_iib"] == pytest.approx(((9 - FEE) + (-7 - FEE)) / 2)


def test_limit_market_comparison_uses_the_tb_entry_deadline():
    """E36 CHANGE: limit_entry_through passes entry_deadline to its market comparison (the selection trade)."""
    tch = c.Touch.of([T0 - 10 * NS, T0 + NS // 2, T0 + 40 * NS, T0 + 40 * NS],
                     [5000, 5001, 5003, 5020], [5001, c.NO_PX, 5004, 5021])
    tau = T0 + 40 * NS
    out = c.limit_entry_through(tch, c.Trades.of([], [], []), T0, tau, c.LONG, session_end=SESSION_END,
                                entry_deadline=T0 + NS + H15)
    assert out.placed and out.market.made and out.market.net == 16.0 - FEE
    assert c.limit_entry_through(tch, c.Trades.of([], [], []), T0, tau, c.LONG,
                                 session_end=SESSION_END).market == c.NOT_MADE


def test_round_trip_net_decomposes_into_entry_and_exit_fills():
    tch, tr = _touch_basic(), _trades_basic()
    out = c.limit_entry_through(tch, tr, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    entry = c.entry_leg_net(tch, c.LONG, out.limit_px, out.fill_ns, out.exit_ns - out.fill_ns)
    exit_ = c.exit_leg_net(tch, c.LONG, out.exit_px, out.exit_ns)
    assert entry + exit_ == pytest.approx(out.net, abs=1e-12)


def test_bad_inputs_raise():
    with pytest.raises(ValueError):
        c.Touch.of([2, 1], [1, 1], [2, 2])
    with pytest.raises(ValueError):
        c.Trades.of([2, 1], [1, 1], ["A", "A"])
    with pytest.raises(ValueError):
        c.through_fill(_trades_basic(), 5000, 0, 0, 1)
    with pytest.raises(ValueError):
        c.limit_summary([])
    with pytest.raises(ValueError):
        c.market_round_trip(_touch_basic(), T0, T0 + H15, 2, session_end=SESSION_END)


# ------------------------------------------------------------- MBP-1 prints and the lab36 touch --
MBP1 = np.dtype([("ts_recv", "<i8"), ("instrument_id", "<u4"), ("action", "u1"), ("side", "u1"),
                 ("price", "<i8"), ("flags", "u1"), ("bid_px_00", "<i8"), ("ask_px_00", "<i8"),
                 ("bid_sz_00", "<u4"), ("ask_sz_00", "<u4")])
FRONT = 42
LAST, BADF = mb.F_LAST, mb.F_MAYBE_BAD_BOOK


def _rec(ts, action, side, px, flags, bid, ask, iid=FRONT):
    return (ts, iid, ord(action), ord(side), px * TICK if px is not None else mb.UNDEF_PRICE, flags,
            bid * TICK, ask * TICK, 5, 5)


def _records() -> np.ndarray:
    rows = [
        _rec(T0 - 10 * NS, "A", "B", 5000, LAST, 5000, 5001),  # batch 0: book only
        _rec(T0 + 2 * NS, "T", "B", 5000, 0, 5000, 5001),  # batch 1: a print and its book update
        _rec(T0 + 2 * NS, "C", "B", 5000, LAST, 4999, 5001),
        _rec(T0 + 3 * NS, "T", "A", 5002, 0, 4999, 5001),  # batch 2: bad (its F_LAST record carries the mark)
        _rec(T0 + 3 * NS, "A", "A", 5002, LAST | BADF, 4999, 5002),
        _rec(T0 + 4 * NS, "T", "B", 4990, LAST, 4999, 5002, iid=7),  # another instrument
        _rec(T0 + 5 * NS, "T", "N", 4998, 0, 4999, 5002),  # batch 3: side-N print (kept; never fills)
        _rec(T0 + 5 * NS, "T", "B", None, 0, 4999, 5002),  # undefined price
        _rec(T0 + 5 * NS, "A", "B", 4999, LAST, 4999, 5002),
        _rec(T0 + 6 * NS, "T", "B", 4997, 0, 4999, 5002),  # unfinished batch (no F_LAST after it)
    ]
    return np.array(rows, dtype=MBP1)


def test_trades_from_mbp1_front_batches_and_counts():
    tr, counts = c.trades_from_mbp1(_records(), FRONT)
    assert tr.t.tolist() == [T0 + 2 * NS, T0 + 5 * NS] and tr.px.tolist() == [5000, 4998]
    assert tr.side.tolist() == [ord("B"), ord("N")]
    assert counts == {"other_instrument_records": 1, "prints": 5, "kept": 2, "in_bad_batch": 1,
                      "unfinished_batch": 1, "undefined_price": 1}
    cut, _ = c.trades_from_mbp1(_records(), FRONT, end_ns=T0 + 4 * NS)
    assert cut.t.tolist() == [T0 + 2 * NS]


def test_touch_from_lab36_replay_is_the_same_book():
    hist = lb.replay_mbp1(_records(), FRONT, TICK)
    tch = c.Touch.from_history(hist)
    assert tch.t.tolist() == [T0 - 10 * NS, T0 + 2 * NS, T0 + 3 * NS, T0 + 5 * NS]
    assert tch.bid.tolist() == [5000, 4999, 4999, 4999] and tch.ask.tolist() == [5001, 5001, 5002, 5002]
    assert tch.bad.tolist() == [False, False, True, False]
    # the long rests at bid 5000 as of t + L (update at t - 10 s); the 5000 'B' print at t + 2 s is at its price,
    # the bad-batch print never fills, and the side-N 4998 print never fills: unfilled
    tr, _ = c.trades_from_mbp1(_records(), FRONT)
    out = c.limit_entry_through(tch, tr, T0, T0 + H15, c.LONG, session_end=SESSION_END)
    assert out.placed and out.limit_px == 5000 and not out.filled


# ------------------------------------------------------- equality with lab36's per-minute outcome fields --
CT = ZoneInfo("America/Chicago")
D = date(2023, 3, 15)  # CDT


def ct(hh: int, mm: int, ss: int = 0, d: date = D) -> int:
    return int(datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=CT).timestamp()) * NS


HL_T, LL_T = 5400, 4600  # limit prices in ticks; c = 5000, the 2% band is 100 ticks


def _day(limits=True, releases=(), sigma=2.0) -> lb.DayInputs:
    return lb.DayInputs(date=D.isoformat(), t0_ns=ct(8, 35), close_ns=ct(13, 13), session_end_ns=ct(13, 20),
                        releases=tuple(releases), limits=(HL_T * TICK, LL_T * TICK) if limits else None,
                        tick=TICK, excluded=False, sigma_zl=sigma)


def _limit_px(day: lb.DayInputs):
    if day.limits is None:
        return None
    hl, ll = day.limits
    return {c.LONG: ll // TICK, c.SHORT: hl // TICK}


def _cost_fh(touch, day, h, t, side):
    """[quote removed: 20 words]"""
    return c.market_round_trip(touch, t, t + h * MIN, side, session_end=day.session_end_ns, limit_px=_limit_px(day))


def _compare(cols, touch, day, label, hist) -> dict[str, int]:
    kind, h = lb.LABELS[label]
    n = {"rows": 0, "made": 0, "not_made": 0, "fallback": 0, "marked": 0, "tb_m0_skipped": 0}
    b = lb.barrier_half_width(day.sigma_zl, h) if kind == "TB" else None
    for r in np.flatnonzero(cols["entry_ok"]):
        t = int(cols["t_ns"][r])
        n["rows"] += 1
        for side, s in ((c.LONG, "long"), (c.SHORT, "short")):
            flags = int(cols[f"{s}_flags"][r])
            if kind == "FH":
                got = _cost_fh(touch, day, h, t, side)
            else:
                if flags & lb.FLAG_TB_NOT_MADE:  # P3.2's TB m0 rule is lab36's alone (not in the overlap)
                    n["tb_m0_skipped"] += 1
                    continue
                ent = lb.entry_fill(hist, "TB", h, t, side)
                vertical = t + lb.L_NS + h * MIN
                tau = vertical
                if ent.made:
                    kh, _ = lb.first_barrier(hist, ent.k, vertical, b)
                    tau = int(hist.t[kh]) if kh >= 0 else vertical
                got = c.market_round_trip(touch, t, tau, side, entry_deadline=vertical,
                                          session_end=day.session_end_ns, limit_px=_limit_px(day))
            made = bool(cols[f"{s}_made"][r])
            where = (label, int(cols["i"][r]), s)
            assert got.made == made, where
            assert got.flags == flags, (where, got.flags, flags)
            assert got.entry_ns == int(cols[f"{s}_entry_ns"][r]) and got.exit_ns == int(cols[f"{s}_exit_ns"][r]), where
            if made:
                assert got.net == float(cols[f"{s}_net"][r]), (where, got.net, cols[f"{s}_net"][r])  # bit-equal
                n["made"] += 1
            else:
                assert math.isnan(float(cols[f"{s}_net"][r])) and math.isnan(got.net), where
                n["not_made"] += 1
            n["fallback"] += int(bool(flags & (c.FLAG_ENTRY_FALLBACK | c.FLAG_EXIT_FALLBACK)))
            n["marked"] += int(bool(flags & (c.FLAG_EXIT_LIMIT | c.FLAG_EXIT_LAST_TOUCH)))
    return n


def _hand_book(case: str) -> lb.BookHistory:
    """[quote removed: 18 words]"""
    t = ct(9, 0)
    base = [(ct(8, 30), 5000, 5001, True)]
    tail = [(ct(13, 19, 59), 5003, 5004, True)]
    rows = {
        "normal": [(t + NS // 2, 5001, 5002, True), (t + 15 * MIN + NS // 2, 5010, 5011, True)],
        "entry_fallback": [(t + NS // 2, 5001, lb.NO_PX, True), (t + 5 * NS, 5002, 5003, True)],
        "entry_not_made": [(t + NS // 2, 5001, 5002, False), (t + 15 * MIN, 5003, 5004, True)],
        "exit_fallback": [(t + 15 * MIN + NS // 2, lb.NO_PX, lb.NO_PX, True),
                          (t + 15 * MIN + 9 * NS, 5006, 5007, True)],
        "exit_bad_to_end": [(t + 15 * MIN + NS // 2, 5006, 5007, False)],
    }[case]
    pts = base + rows + ([] if case == "exit_bad_to_end" else tail)
    t_, b_, a_, g_ = zip(*pts, strict=True)
    return lb.BookHistory.of(np.array(t_), np.array(b_), np.array(a_), np.array(g_))


@pytest.mark.parametrize("limits", [True, False])
@pytest.mark.parametrize("case", ["normal", "entry_fallback", "entry_not_made", "exit_fallback", "exit_bad_to_end"])
def test_hand_built_books_equal_lab36_simulate_side(case, limits):
    hist = _hand_book(case)
    day = _day(limits=limits)
    touch = c.Touch.from_history(hist)
    t = ct(9, 0)
    for side in (c.LONG, c.SHORT):
        o = lb.simulate_side(hist, day, "FH", 15, t, side)
        got = _cost_fh(touch, day, 15, t, side)
        assert (got.made, got.flags, got.entry_ns, got.exit_ns) == (o.made, o.flags, o.entry_ns, o.exit_ns), (
            case, side, got, o)
        assert (math.isnan(got.net) and math.isnan(o.net)) or got.net == o.net
    if case == "exit_bad_to_end":  # the marks: limit (with limits) or last valid touch, at 13:20:00 CT
        o = lb.simulate_side(hist, day, "FH", 15, t, c.LONG)
        assert o.exit_ns == day.session_end_ns
        assert o.flags & (c.FLAG_EXIT_LIMIT if limits else c.FLAG_EXIT_LAST_TOUCH)


def _synthetic_book(seed: int, tail: str = "") -> lb.BookHistory:
    """A random ZL book over 08:30-13:20 CT: an update every ~2 s (10% share a ts_recv with the previous one),
    the bid walking by 0 or 1 tick, spread 1 or 2 ticks, and rare empty sides (2% each), bad updates (1%) and
    locked books (0.5%; never crossed, so P3.3's both-positive assertion cannot fire). tail: from 13:05 CT on
    the bid ("bid") or the ask ("ask") is empty, or every update is bad ("bad"), to force exit fallbacks and marks;
    "hole": every update in [10:59:00.5, 11:20:00) CT is bad (one is inserted at 10:59:00.5), so the FH15 entries
    decided at 10:59 find no valid update before t + 15 min (not made) and the FH30 ones fall back to 11:20."""
    rng = np.random.default_rng(seed)
    start, end = ct(8, 30), ct(13, 20)
    gaps = rng.exponential(2.0, size=20_000) * NS
    gaps[rng.random(20_000) < 0.10] = 0
    t = start + np.cumsum(gaps.astype(np.int64))
    t = t[t < end]
    if tail == "hole":
        t = np.sort(np.append(t, ct(10, 59) + NS // 2))
    n = len(t)
    bid = 5000 + np.cumsum(rng.choice([-1, 0, 0, 1], size=n))
    ask = bid + rng.choice([1, 1, 1, 2], size=n)
    u = rng.random(n)
    ask = np.where(u < 0.005, bid, ask)  # locked
    bid = np.where((u >= 0.01) & (u < 0.03), lb.NO_PX, bid)
    ask = np.where((u >= 0.03) & (u < 0.05), lb.NO_PX, ask)
    good = ~((u >= 0.05) & (u < 0.06))
    late = t >= ct(13, 5)
    if tail == "bid":
        bid = np.where(late, lb.NO_PX, bid)
    elif tail == "ask":
        ask = np.where(late, lb.NO_PX, ask)
    elif tail == "bad":
        good = good & ~late
    elif tail == "hole":
        good = good & ~((t >= ct(10, 59) + NS // 2) & (t < ct(11, 20)))
    return lb.BookHistory.of(t, bid, ask, good)


SYNTH_CASES = [(1, "", True, ()), (2, "bid", True, ()), (3, "ask", False, ()), (4, "bad", False, ()),
               (5, "", True, (ct(10, 0),)), (6, "hole", True, ())]


@pytest.mark.parametrize(("seed", "tail", "limits", "releases"), SYNTH_CASES)
def test_synthetic_days_equal_lab36_compute_label_outcome_fields(seed, tail, limits, releases):
    """The INTERFACE36 3.2 per-minute fields s_made, s_net, s_entry_ns, s_exit_ns, s_flags of lab36.compute_label
    equal cost36's market round trip at L = 1 s with Topstep's f on every entry minute, both sides: FH15, FH30,
    FH60 (exit decision t + h), and TB15, TB30 given lab36's tau (entry deadline t + L + h; minutes where lab36's
    TB m0 rule, flag 32, removes the entry are outside the overlap and only counted)."""
    hist = _synthetic_book(seed, tail)
    day = _day(limits=limits, releases=releases)
    touch = c.Touch.from_history(hist)
    totals = {}
    for label in ("F15", "F30", "F60", "T15", "T30"):
        cols, _ = lb.compute_label(hist, day, label)
        n = _compare(cols, touch, day, label, hist)
        assert n["rows"] > 100 and n["made"] > 100, (label, n)
        totals[label] = n
    if tail in ("bid", "ask", "bad"):  # forced tails: exit fallbacks, and marks (an empty tail to 13:20)
        assert sum(v["fallback"] for v in totals.values()) > 0
        assert sum(v["marked"] for v in totals.values()) > 0
    if tail == "hole":  # entries not made (flags 1 | 16) on both sides at FH15 and TB15
        assert totals["F15"]["not_made"] > 0 and totals["T15"]["not_made"] > 0
