"""Unit tests for lab36 (Coder-A labels) on hand-built ZL MBP-1 books. Every expected value is worked out by
hand in the comments (ZL ticks; 1 tick = 10,000,000 fixed-point units; f = 0.880). Synthetic data only
(RULES36 rule 4 does not bind synthetic data)."""

from __future__ import annotations

import math
import sys
from dataclasses import fields, replace
from datetime import date, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lab36 as lb  # noqa: E402
import mbo_book31 as mb  # noqa: E402

NS, MIN, L = lb.NS, lb.MIN_NS, lb.L_NS
TICK = 10_000_000  # ZL 0.01 cents/lb in Databento fixed point (1e-9 cents)
UNDEF = mb.UNDEF_PRICE
LAST, BADF = mb.F_LAST, mb.F_MAYBE_BAD_BOOK
CT = ZoneInfo("America/Chicago")
D = date(2023, 3, 15)  # CDT: 08:35 CT = 13:35 UTC
F = lb.FEE_TICKS

MBP1 = np.dtype(  # E.33's MBP1_SPLIT layout (the split store data36 reads)
    [
        ("ts_recv", "<i8"), ("ts_event", "<i8"), ("rtype", "u1"), ("publisher_id", "<u2"),
        ("instrument_id", "<u4"), ("action", "u1"), ("side", "u1"), ("depth", "u1"),
        ("price", "<i8"), ("size", "<u4"), ("flags", "u1"), ("ts_in_delta", "<i4"),
        ("sequence", "<u4"), ("bid_px_00", "<i8"), ("ask_px_00", "<i8"), ("bid_sz_00", "<u4"),
        ("ask_sz_00", "<u4"), ("bid_ct_00", "<u4"), ("ask_ct_00", "<u4"),
    ]
)


def ct(hh: int, mm: int, ss: float = 0.0, d: date = D) -> int:
    whole = int(ss)
    base = int(datetime(d.year, d.month, d.day, hh, mm, whole, tzinfo=CT).timestamp()) * NS
    return base + round((ss - whole) * NS)


T0 = ct(8, 35)
HL_T, LL_T = 5450, 4550  # limit prices in ticks: c = 5000, 2% of c = 100 ticks


def day(**kw) -> lb.DayInputs:
    args = dict(
        date=D.isoformat(),
        t0_ns=T0,
        close_ns=ct(13, 13),
        session_end_ns=ct(13, 20),
        releases=(),
        limits=None,
        tick=TICK,
        excluded=False,
        sigma_zl=2.0,
    )
    args.update(kw)
    return lb.DayInputs(**args)


LIMITS = (HL_T * TICK, LL_T * TICK)


def hist(states) -> lb.BookHistory:
    """states: (ts, bid ticks or None, ask ticks or None[, good]); one update per state."""
    t, b, a, g = [], [], [], []
    for s in states:
        t.append(s[0])
        b.append(lb.NO_PX if s[1] is None else s[1])
        a.append(lb.NO_PX if s[2] is None else s[2])
        g.append(s[3] if len(s) > 3 else True)
    return lb.BookHistory.of(np.array(t), np.array(b), np.array(a), np.array(g))


BASE = (ct(8, 0), 5000, 5001)  # bid 5000, ask 5001 from 08:00


# ------------------------------------------------------------------------------- record tapes (replay) --
class Tape:
    """Hand-built MBP-1 records of one instrument; prices in ticks, None = side empty (UNDEF_PRICE)."""

    def __init__(self, iid: int = 7) -> None:
        self.iid = iid
        self.rows: list[dict] = []

    def rec(self, ts, bid, ask, act="A", flags=LAST, ts_event=None, iid=None, bsz=10, asz=10, raw=None):
        row = dict(
            ts_recv=ts,
            ts_event=ts if ts_event is None else ts_event,
            instrument_id=self.iid if iid is None else iid,
            action=ord(act),
            side=ord("N"),
            flags=flags,
            bid_px_00=UNDEF if bid is None else bid * TICK,
            ask_px_00=UNDEF if ask is None else ask * TICK,
            bid_sz_00=0 if bid is None else bsz,
            ask_sz_00=0 if ask is None else asz,
        )
        row.update(raw or {})
        self.rows.append(row)
        return self

    def records(self) -> np.ndarray:
        arr = np.zeros(len(self.rows), dtype=MBP1)
        for k, row in enumerate(self.rows):
            for name, v in row.items():
                arr[name][k] = v
        return arr


def reference_replay(arr: np.ndarray, iid: int, tick: int) -> list[tuple[int, int, int, bool]]:
    """Plain loop of protocol 0.3 (independent of lab36's vectorised code): one update per F_LAST record,
    bad iff a record of its batch carries F_MAYBE_BAD_BOOK; arr already in ts_recv order."""
    out, batch_bad = [], False
    for r in arr:
        if int(r["instrument_id"]) != iid:
            continue
        if int(r["flags"]) & BADF:
            batch_bad = True
        if int(r["flags"]) & LAST:
            b, a = int(r["bid_px_00"]), int(r["ask_px_00"])
            b = lb.NO_PX if b in (UNDEF, lb.I64_MIN) else b // tick
            a = lb.NO_PX if a in (UNDEF, lb.I64_MIN) else a // tick
            out.append((int(r["ts_recv"]), b, a, not batch_bad))
            batch_bad = False
    return out


def as_tuples(h: lb.BookHistory) -> list[tuple[int, int, int, bool]]:
    return [(int(t), int(b), int(a), bool(g)) for t, b, a, g in zip(h.t, h.bid, h.ask, h.good, strict=True)]


def test_replay_one_update_per_f_last_record_of_any_action():
    # A (no F_LAST) then C (F_LAST): one update with C's top of book; T, F, R, N records with F_LAST each make
    # an update with their own bid_px_00 / ask_px_00 (0.3: "of any action, F and R records included").
    tape = (
        Tape()
        .rec(ct(8, 0), 4999, 5001, act="A", flags=0)
        .rec(ct(8, 0), 5000, 5001, act="C")
        .rec(ct(8, 1), 5000, 5002, act="T")
        .rec(ct(8, 2), 5001, 5002, act="F")
        .rec(ct(8, 3), 5001, 5003, act="R")
        .rec(ct(8, 4), 5002, 5003, act="N")
        .rec(ct(8, 5), 5002, 5004, act="M")
    )
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert as_tuples(h) == [
        (ct(8, 0), 5000, 5001, True),
        (ct(8, 1), 5000, 5002, True),
        (ct(8, 2), 5001, 5002, True),
        (ct(8, 3), 5001, 5003, True),
        (ct(8, 4), 5002, 5003, True),
        (ct(8, 5), 5002, 5004, True),
    ]
    assert h.stats["updates_by_action"] == {"C": 1, "T": 1, "F": 1, "R": 1, "N": 1, "M": 1}
    assert h.stats["front_records"] == 7 and h.stats["updates"] == 6


def test_replay_bad_batch_marks_only_its_own_update():
    # batch 1: a flagged record without F_LAST, then the F_LAST record -> update 1 bad (FA-4: any record of the
    # batch); batch 2 clean -> good (the mark does not persist); batch 3: the F_LAST record itself flagged -> bad;
    # batch 4 -> good. An R record carrying the flag is bad only for its own update (no "until the next R").
    tape = (
        Tape()
        .rec(ct(8, 0), 5000, 5001, flags=BADF)
        .rec(ct(8, 0, 0.1), 5000, 5001)
        .rec(ct(8, 1), 5000, 5001)
        .rec(ct(8, 2), 5000, 5001, act="R", flags=LAST | BADF)
        .rec(ct(8, 3), 5000, 5001)
    )
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert list(h.good) == [False, True, False, True]
    assert h.stats["bad_flag_records"] == 2 and h.stats["bad_updates"] == 2
    assert list(h.mid_ok) == [False, True, False, True]
    assert as_tuples(h) == reference_replay(tape.records(), 7, TICK)


def test_replay_trailing_records_without_f_last_make_no_update():
    tape = Tape().rec(ct(8, 0), 5000, 5001).rec(ct(8, 1), 5003, 5004, flags=0).rec(ct(8, 2), 5005, 5006, flags=0)
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert h.n == 1 and int(h.bid[0]) == 5000
    assert h.stats["trailing_records_without_f_last"] == 2


def test_replay_keeps_every_update_at_one_ts_recv_in_record_order():
    ts = ct(9, 0)
    tape = Tape().rec(ts, 5000, 5001).rec(ts, 5001, 5002).rec(ts, 5002, 5003)
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert h.n == 3 and list(h.bid) == [5000, 5001, 5002]
    assert h.asof(ts) == 2  # "as of u" = the last of them


def test_replay_end_ns_truncates_at_ts_recv_inclusive():
    tape = Tape().rec(ct(8, 0), 5000, 5001).rec(ct(13, 19, 59.999999999), 5001, 5002).rec(ct(13, 20), 5002, 5003)
    h = lb.replay_mbp1(tape.records(), 7, TICK, end_ns=ct(13, 20) - 1)
    assert h.n == 2 and h.stats["records_after_end"] == 1
    h2 = lb.replay_mbp1(tape.records(), 7, TICK, end_ns=ct(13, 20))
    assert h2.n == 3


def test_replay_side_presence_undef_int64_min_and_size_zero():
    # UNDEF_PRICE and INT64_MIN mean "side empty"; a defined price with displayed size 0 counts as present
    # (READING LabelCoder-3 / E33:F04) and is counted.
    tape = (
        Tape()
        .rec(ct(8, 0), None, 5001)
        .rec(ct(8, 1), 5000, None)
        .rec(ct(8, 2), 5000, 5001, raw={"bid_px_00": lb.I64_MIN})
        .rec(ct(8, 3), 5000, 5001, bsz=0)
    )
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert list(h.bid_ok) == [False, True, False, True]
    assert list(h.ask_ok) == [True, False, True, True]
    assert h.stats["updates_bid_missing"] == 2 and h.stats["updates_ask_missing"] == 1
    assert h.stats["updates_size0_at_defined_bid"] == 1


def test_replay_rejects_off_tick_prices():
    tape = Tape().rec(ct(8, 0), 5000, 5001, raw={"bid_px_00": 5000 * TICK + 1})
    with pytest.raises(lb.LabelError):
        lb.replay_mbp1(tape.records(), 7, TICK)


def test_replay_uses_the_front_only_and_counts_other_instruments():
    tape = Tape().rec(ct(8, 0), 5000, 5001).rec(ct(8, 1), 6000, 6001, iid=99).rec(ct(8, 2), 5001, 5002)
    h = lb.replay_mbp1(tape.records(), 7, TICK)
    assert list(h.bid) == [5000, 5001] and h.stats["other_instrument_records"] == 1


def test_lt4_ts_recv_clock_and_order():
    # (a) ts_event is never read: the replay of a mapping without ts_event equals the replay of the records with
    # ts_event > ts_recv on some of them; (b) records with ts_recv < ts_event keep their ts_recv position;
    # (c) an input out of ts_recv order is stably sorted by ts_recv (ties keep file order) and counted.
    tape = (
        Tape()
        .rec(ct(8, 0), 5000, 5001, ts_event=ct(8, 0, 5))  # ts_recv < ts_event
        .rec(ct(8, 0, 1), 5001, 5002, ts_event=ct(7, 59))
        .rec(ct(8, 0, 2), 5002, 5003, ts_event=ct(8, 0, 30))  # ts_recv < ts_event
    )
    arr = tape.records()
    h = lb.replay_mbp1(arr, 7, TICK)
    no_te = {k: arr[k] for k in lb.REPLAY_FIELDS}
    h_no = lb.replay_mbp1(no_te, 7, TICK)
    assert as_tuples(h) == as_tuples(h_no) == [
        (ct(8, 0), 5000, 5001, True),
        (ct(8, 0, 1), 5001, 5002, True),
        (ct(8, 0, 2), 5002, 5003, True),
    ]
    shuffled = arr[[2, 0, 1]]
    h_s = lb.replay_mbp1(shuffled, 7, TICK)
    assert as_tuples(h_s) == as_tuples(h) and h_s.stats["ts_recv_decreases"] == 1
    # the label clock: t + L as of ts_recv; an update whose ts_event lies after t + L but ts_recv before it counts
    tape2 = Tape().rec(ct(8, 0), 5000, 5001).rec(T0 + L - 1, 5002, 5003, ts_event=T0 + 5 * L)
    h2 = lb.replay_mbp1(tape2.records(), 7, TICK)
    ent = lb.entry_fill(h2, "FH", 15, T0, lb.LONG)
    assert ent.made and ent.price == 5003 and ent.fill_ns == T0 + L


def test_replay_matches_the_reference_loop_on_random_tapes():
    rng = np.random.default_rng(36)
    for _ in range(30):
        tape = Tape()
        ts = ct(8, 0)
        for _ in range(int(rng.integers(1, 60))):
            ts += int(rng.integers(0, 3)) * NS // 2  # repeats of one ts_recv included
            fl = (LAST if rng.random() < 0.6 else 0) | (BADF if rng.random() < 0.1 else 0)
            bid = None if rng.random() < 0.1 else int(5000 + rng.integers(-3, 3))
            ask = None if rng.random() < 0.1 else int(5002 + rng.integers(-3, 3))
            tape.rec(ts, bid, ask, act="ACMTFRN"[int(rng.integers(0, 7))], flags=fl)
        arr = tape.records()
        assert as_tuples(lb.replay_mbp1(arr, 7, TICK)) == reference_replay(arr, 7, TICK)


def test_dropped_f_last_record_merges_its_batch_into_the_next():
    # READING LabelCoder-1: the replay sees only the records kept after the P1.2 drops. If a dropped record had
    # carried F_LAST, its batch joins the next one, so a bad flag earlier in that batch reaches the next update.
    full = Tape().rec(ct(8, 0), 5000, 5001, flags=BADF).rec(ct(8, 0, 1), 5000, 5001).rec(ct(8, 1), 5001, 5002)
    kept_records = full.records()[[0, 2]]  # the F_LAST record at 08:00:01 was dropped
    h = lb.replay_mbp1(kept_records, 7, TICK)
    assert h.n == 1 and not h.good[0]


# ------------------------------------------------------------------------------------ executable prices --
def test_entry_fills_as_of_t_plus_L_inclusive():
    # update at exactly t + L counts for "as of t + L"; one 1 ns later does not
    h = hist([BASE, (T0 + L, 5002, 5003), (T0 + L + 1, 5004, 5005)])
    e_long = lb.entry_fill(h, "FH", 15, T0, lb.LONG)
    e_short = lb.entry_fill(h, "FH", 15, T0, lb.SHORT)
    assert (e_long.made, e_long.fill_ns, e_long.price, e_long.flags) == (True, T0 + L, 5003, 0)
    assert (e_short.made, e_short.fill_ns, e_short.price, e_short.flags) == (True, T0 + L, 5002, 0)


def test_entry_and_exit_fallback_fills():
    # ask empty at t + L (as of 08:35:00.5) -> the long fills at the next update with an ask, 08:35:03, ask 5005
    # (flag 1). Exit at t + h + L = 08:50:01: the bid is empty there (08:50:00 update) -> the next update with a
    # bid, 08:52, bid 5010 (flag 2). Net long = 5010 - 5005 - 0.88 = 4.12.
    h = hist(
        [
            BASE,
            (T0 + NS // 2, 5002, None),
            (T0 + 3 * NS, 5004, 5005),
            (ct(8, 50), None, 5006),
            (ct(8, 52), 5010, 5011),
        ]
    )
    o = lb.simulate_side(h, day(), "FH", 15, T0, lb.LONG)
    assert o.made and o.entry_ns == T0 + 3 * NS and o.exit_ns == ct(8, 52)
    assert o.flags == lb.FLAG_ENTRY_FALLBACK | lb.FLAG_EXIT_FALLBACK
    assert o.net == 5010 - 5005 - F
    # the short sells at the bid as of t + L (5002, no fallback) and buys back at the ask as of 08:50:01 (5006)
    s = lb.simulate_side(h, day(), "FH", 15, T0, lb.SHORT)
    assert (s.made, s.entry_ns, s.exit_ns, s.flags) == (True, T0 + L, ct(8, 50, 1), 0)
    assert s.net == 5002 - 5006 - F


def test_bad_update_triggers_the_fallback_even_with_both_sides_shown():
    # the update as of t + L shows both sides but its batch was flagged: fills skip it (P3.2 "or the book is
    # marked bad"); the long fills at 08:35:02 (ask 5007)
    h = hist([BASE, (T0 + NS // 2, 5002, 5003, False), (T0 + 2 * NS, 5006, 5007)])
    e = lb.entry_fill(h, "FH", 15, T0, lb.LONG)
    assert (e.made, e.fill_ns, e.price, e.flags) == (True, T0 + 2 * NS, 5007, lb.FLAG_ENTRY_FALLBACK)


def test_entry_not_made_and_planned_exit_by_label_kind():
    # ask empty from 08:35:00.5; the next update with an ask is at exactly t + h = 08:50:00.
    # FH15: planned exit t + h; the fallback update must come strictly before -> not made, flags 1|16.
    # TB15: planned exit t + L + h = 08:50:01 -> made at 08:50:00 (ask 5005), flag 1; no update after it, so the
    # vertical exit as of t + 2L + h = 08:50:02 sells at bid 5004: net 5004 - 5005 - 0.88 = -1.88.
    # The short fills at bid 5002 as of t + L, but M_ZL is undefined at that update (ask empty): TB entry not made
    # (flag 32, no fallback bit); the FH short is made.
    h = hist([BASE, (T0 + NS // 2, 5002, None), (ct(8, 50), 5004, 5005)])
    fh_long = lb.simulate_side(h, day(), "FH", 15, T0, lb.LONG)
    assert not fh_long.made and fh_long.flags == lb.FLAG_ENTRY_FALLBACK | lb.FLAG_ENTRY_NOT_MADE
    assert (fh_long.entry_ns, fh_long.exit_ns) == (-1, -1) and math.isnan(fh_long.net)
    tb_long = lb.simulate_side(h, day(), "TB", 15, T0, lb.LONG, b=4.0)
    assert tb_long.made and tb_long.flags == lb.FLAG_ENTRY_FALLBACK
    assert (tb_long.entry_ns, tb_long.exit_ns) == (ct(8, 50), ct(8, 50, 2))
    assert tb_long.net == 5004 - 5005 - F
    tb_short = lb.simulate_side(h, day(), "TB", 15, T0, lb.SHORT, b=4.0)
    assert not tb_short.made and tb_short.flags == lb.FLAG_TB_NOT_MADE
    fh_short = lb.simulate_side(h, day(), "FH", 15, T0, lb.SHORT)
    assert fh_short.made and fh_short.net == 5002 - 5005 - F


def test_tb_entry_not_made_after_a_fallback_to_a_crossed_update():
    # ask empty at t + L; the next update with an ask (08:36) is crossed (bid 5006 > ask 5005): the long fills
    # there for FH, but TB needs M_ZL defined at the fill update -> not made, flags 1|32
    h = hist([BASE, (T0 + NS // 2, 5002, None), (ct(8, 36), 5006, 5005), (ct(8, 37), 5004, 5005)])
    assert lb.simulate_side(h, day(), "FH", 15, T0, lb.LONG).made
    tb = lb.simulate_side(h, day(), "TB", 15, T0, lb.LONG, b=4.0)
    assert not tb.made and tb.flags == lb.FLAG_ENTRY_FALLBACK | lb.FLAG_TB_NOT_MADE


def test_exit_limit_mark_long_low_limit_short_high_limit():
    # long enters at ask 5001 (BASE); the bid empties at 08:49 and never returns before 13:20 -> marked at the low
    # limit 4550 at 13:20:00, flags 2|4: net 4550 - 5001 - 0.88 = -451.88
    h = hist([BASE, (ct(8, 49), None, 5001)])
    o = lb.simulate_side(h, day(limits=LIMITS), "FH", 15, T0, lb.LONG)
    assert (o.exit_ns, o.flags) == (ct(13, 20), lb.FLAG_EXIT_FALLBACK | lb.FLAG_EXIT_LIMIT)
    assert o.net == LL_T - 5001 - F
    # short: the ask empties -> marked at the high limit 5450: net 5000 - 5450 - 0.88 = -450.88
    h2 = hist([BASE, (ct(8, 49), 5000, None)])
    s = lb.simulate_side(h2, day(limits=LIMITS), "FH", 15, T0, lb.SHORT)
    assert (s.exit_ns, s.flags) == (ct(13, 20), lb.FLAG_EXIT_FALLBACK | lb.FLAG_EXIT_LIMIT)
    assert s.net == 5000 - HL_T - F


def test_exit_fallback_window_ends_strictly_before_1320():
    h_at = hist([BASE, (ct(8, 49), None, 5001), (ct(13, 20), 5003, 5004)])
    o = lb.simulate_side(h_at, day(limits=LIMITS), "FH", 15, T0, lb.LONG)
    assert o.flags == lb.FLAG_EXIT_FALLBACK | lb.FLAG_EXIT_LIMIT  # the 13:20:00 update is too late
    h_before = hist([BASE, (ct(8, 49), None, 5001), (ct(13, 20) - 1, 5003, 5004)])
    o2 = lb.simulate_side(h_before, day(limits=LIMITS), "FH", 15, T0, lb.LONG)
    assert (o2.exit_ns, o2.flags, o2.net) == (ct(13, 20) - 1, lb.FLAG_EXIT_FALLBACK, 5003 - 5001 - F)


def test_exit_last_touch_mark_without_limits():
    # no limits on D: the long's exit is marked at the last valid bid before the side emptied (5003 at 08:45),
    # flags 2|8, at 13:20:00: net 5003 - 5001 - 0.88 = 1.12. A bad update showing a bid (08:48) is not valid.
    h = hist([BASE, (ct(8, 45), 5003, 5004), (ct(8, 48), 5010, 5011, False), (ct(8, 49), None, 5004)])
    o = lb.simulate_side(h, day(limits=None), "FH", 15, T0, lb.LONG)
    assert (o.exit_ns, o.flags) == (ct(13, 20), lb.FLAG_EXIT_FALLBACK | lb.FLAG_EXIT_LAST_TOUCH)
    assert o.net == 5003 - 5001 - F


def test_exit_last_touch_is_the_last_valid_touch_before_the_as_of_state():
    # bid valid only at T0 + 1 (5000); empty from T0 + 2 to the end: the mark is that bid, at 13:20:00
    h = hist([(ct(8, 0), None, 5001), (T0 + 1, 5000, 5001), (T0 + 2, None, 5001)])
    ex = lb.exit_fill(h, day(limits=None), T0 + 2, lb.LONG)
    assert ex == lb.ExitFill(ct(13, 20), 5000, lb.FLAG_EXIT_FALLBACK | lb.FLAG_EXIT_LAST_TOUCH)


def test_exit_last_touch_with_no_valid_touch_ever_raises():
    h = hist([(ct(8, 0), None, 5001), (T0 + 2, None, 5001)])
    with pytest.raises(lb.LabelError):
        lb.exit_fill(h, day(limits=None), T0 + 3, lb.LONG)


# ------------------------------------------------------------------------------------------ FH labels --
def _fh_book(exit_bid: int, exit_ask: int) -> lb.BookHistory:
    # as of t + L = 08:35:01: bid 5002, ask 5003 (update 08:35:00.5); as of t + h + L = 08:50:01: the 08:49:30 update
    return hist([BASE, (T0 + NS // 2, 5002, 5003), (ct(8, 49, 30), exit_bid, exit_ask)])


@pytest.mark.parametrize(
    "exit_bid,exit_ask,n_long,n_short,y",
    [
        (5010, 5011, 5010 - 5003 - F, 5002 - 5011 - F, 1),  # 6.12 > 0
        (4990, 4991, 4990 - 5003 - F, 5002 - 4991 - F, -1),  # N_short = 10.12 > 0
        (5003, 5004, 5003 - 5003 - F, 5002 - 5004 - F, 0),  # -0.88 and -2.88: dead zone
        (5004, 5005, 5004 - 5003 - F, 5002 - 5005 - F, 1),  # a 1-tick move nets 0.12 > 0
    ],
)
def test_fh_label_long_short_dead_zone(exit_bid, exit_ask, n_long, n_short, y):
    lab = lb.label_row(_fh_book(exit_bid, exit_ask), "FH", 15, T0, None)
    assert lab.ok and (lab.n_long, lab.n_short, lab.y) == (n_long, n_short, y)
    assert lab.span_end_ns == T0 + L + 15 * MIN
    assert not (lab.n_long > 0 and lab.n_short > 0)


def test_fh_both_positive_is_asserted():
    # crossed but two-sided good updates inside the span are not removed (READING E33:L03): at t + L bid 5010 >
    # ask 5004 and at t + h + L bid 5010 > ask 5004 -> N_long = 5010 - 5004 - 0.88 > 0 and N_short = 5010 - 5004
    # - 0.88 > 0: the P3.3 assertion stops the build
    h = hist([BASE, (T0 + NS // 2, 5010, 5004), (ct(8, 49), 5010, 5004)])
    with pytest.raises(lb.LabelError, match="both positive"):
        lb.label_row(h, "FH", 15, T0, None)


def test_fh_uses_ask_at_entry_and_bid_at_exit_not_mids():
    # spread 3 ticks at entry and exit: mid move +2 but N_long = 5004 - 5005 - 0.88 = -1.88 (spread paid)
    h = hist([(ct(8, 0), 5002, 5005), (ct(8, 40), 5004, 5007)])
    lab = lb.label_row(h, "FH", 15, T0, None)
    assert lab.n_long == 5004 - 5005 - F and lab.n_short == 5002 - 5007 - F and lab.y == 0


# ------------------------------------------------------------------------------------------ TB labels --
def _tb_book(*later) -> lb.BookHistory:
    # m0: as of t + L = 08:35:01 -> the 08:35:00.5 update, S0 = 5002 + 5003 = 10005
    return hist([BASE, (T0 + NS // 2, 5002, 5003), *later])


def test_tb_up_down_and_vertical_exits():
    b = 4.0  # 2b = 8 in S = bid + ask units
    # up: 08:40 update S = 10013, d = 8 >= 8 -> tau = 08:40; exit as of 08:40:01 = the 08:40:00.5 update (bid
    # 5008, ask 5009): N_long = 5008 - 5003 - 0.88 = 4.12, N_short = 5002 - 5009 - 0.88 = -7.88, y = +1
    up = lb.label_row(_tb_book((ct(8, 40), 5006, 5007), (ct(8, 40, 0.5), 5008, 5009)), "TB", 15, T0, b)
    assert (up.ok, up.y, up.span_end_ns) == (True, 1, ct(8, 40, 1))
    assert (up.n_long, up.n_short) == (5008 - 5003 - F, 5002 - 5009 - F)
    # down: 08:40 S = 9997, d = -8 -> tau = 08:40, y = -1; exit as of 08:40:01 at the same update
    dn = lb.label_row(_tb_book((ct(8, 40), 4998, 4999)), "TB", 15, T0, b)
    assert (dn.y, dn.span_end_ns) == (-1, ct(8, 40, 1))
    assert (dn.n_long, dn.n_short) == (4998 - 5003 - F, 5002 - 4999 - F)
    # vertical: d = 4 only -> tau = t + L + h = 08:50:01, exit as of 08:50:02; y = 0 although N_long = 0.12 > 0
    vt = lb.label_row(_tb_book((ct(8, 40), 5004, 5005)), "TB", 15, T0, b)
    assert (vt.y, vt.span_end_ns) == (0, ct(8, 50, 2))
    assert (vt.n_long, vt.n_short) == (5004 - 5003 - F, 5002 - 5005 - F)


def test_tb_barrier_inclusive_at_m0_plus_b_and_one_tick_short():
    b = 4.0
    hit = lb.label_row(_tb_book((ct(8, 40), 5006, 5007)), "TB", 15, T0, b)  # d = 8 -> hit
    miss = lb.label_row(_tb_book((ct(8, 40), 5005, 5007)), "TB", 15, T0, b)  # d = 7 -> no hit
    assert hit.y == 1 and miss.y == 0


def test_tb_barrier_hit_exactly_at_the_vertical_counts_and_just_after_does_not():
    b = 4.0
    at = lb.label_row(_tb_book((ct(8, 50, 1), 5006, 5007)), "TB", 15, T0, b)
    assert (at.y, at.span_end_ns) == (1, ct(8, 50, 2))
    after = lb.label_row(_tb_book((ct(8, 50, 1) + 1, 5006, 5007)), "TB", 15, T0, b)
    # vertical; the exit as of 08:50:02 is that later update (bid 5006): N_long = 5006 - 5003 - 0.88
    assert (after.y, after.span_end_ns, after.n_long) == (0, ct(8, 50, 2), 5006 - 5003 - F)


def test_tb_update_at_t_plus_L_is_the_anchor_not_a_candidate():
    # an update at exactly t + L is m0's update (as of t + L), so it cannot trigger a barrier
    h = hist([BASE, (T0 + L, 5010, 5011)])
    lab = lb.label_row(h, "TB", 15, T0, 4.0)
    assert lab.y == 0 and lab.n_long == 5010 - 5011 - F


def test_tb_barrier_ignores_undefined_mids():
    b = 4.0
    # a crossed two-sided good update (S = 10014, mid undefined) does not trigger; the row is kept (L03) and the
    # first valid hit is at 08:45 (S = 10013, d = 8): y = +1, span ends 08:45:01
    lab = lb.label_row(_tb_book((ct(8, 40), 5008, 5006), (ct(8, 45), 5006, 5007)), "TB", 15, T0, b)
    assert (lab.ok, lab.y, lab.span_end_ns) == (True, 1, ct(8, 45, 1))
    # a bad update or a one-sided update would also be ignored by the barrier test (direct check; such updates
    # remove the row under rule 5, but the trade simulation steps over them)
    h = _tb_book((ct(8, 40), 5010, 5011, False), (ct(8, 41), 5020, None), (ct(8, 45), 4998, 4999))
    assert lb.first_barrier(h, 1, ct(8, 50, 1), b) == (4, -1)
    o = lb.simulate_side(h, day(), "TB", 15, T0, lb.LONG, b=b)
    assert o.made and o.exit_ns == ct(8, 45, 1) and o.net == 4998 - 5003 - F


def test_tb_tie_at_one_ts_recv_goes_to_the_first_update_in_record_order():
    b = 4.0
    ts = ct(8, 40)
    # up first, then down at the same ts_recv: tau = 08:40 (the up update), y = +1; the exit as of 08:40:01 is the
    # later update at that ts (4998/4999): N_long = 4998 - 5003 - 0.88 = -5.88
    up_first = lb.label_row(_tb_book((ts, 5006, 5007), (ts, 4998, 4999)), "TB", 15, T0, b)
    assert (up_first.y, up_first.n_long) == (1, 4998 - 5003 - F)
    dn_first = lb.label_row(_tb_book((ts, 4998, 4999), (ts, 5006, 5007)), "TB", 15, T0, b)
    assert (dn_first.y, dn_first.n_short) == (-1, 5002 - 5007 - F)


def test_one_update_cannot_hit_both_barriers_assertion():
    # with b > 0 it cannot happen; with b = 0 an unchanged mid meets both inequalities -> LabelError
    h = _tb_book((ct(8, 40), 5002, 5003))
    with pytest.raises(lb.LabelError, match="both barriers"):
        lb.first_barrier(h, 1, ct(8, 50, 1), 0.0)


def test_tb_m0_is_the_mid_at_each_sides_entry_fill_update():
    # long: ask empty at t + L -> fallback fill at 08:35:03 (5004/5005, S0 = 10009). 08:37 S = 10010 is d = 1
    # from that anchor (no hit; it would be d = 9 from the 08:00 book), 08:40 S = 10017 is d = 8 -> tau = 08:40,
    # exit as of 08:40:01 bid 5008: net 5008 - 5005 - 0.88 = 2.12, flag 1.
    h = hist(
        [
            BASE,
            (T0 + NS // 2, 5002, None),
            (T0 + 3 * NS, 5004, 5005),
            (ct(8, 37), 5004, 5006),
            (ct(8, 40), 5008, 5009),
        ]
    )
    o = lb.simulate_side(h, day(), "TB", 15, T0, lb.LONG, b=4.0)
    assert (o.made, o.entry_ns, o.exit_ns, o.flags) == (True, T0 + 3 * NS, ct(8, 40, 1), lb.FLAG_ENTRY_FALLBACK)
    assert o.net == 5008 - 5005 - F


def test_tb_sigma_rules():
    assert lb.barrier_half_width(2.0, 15) == 2.0 * math.sqrt(15)
    for bad in (None, 0.0, -1.0, math.nan, math.inf):
        with pytest.raises(lb.LabelError):
            lb.barrier_half_width(bad, 15)
    h = _tb_book()
    with pytest.raises(lb.LabelError):  # READING E33:R-B3-D5: undefined sigma on a kept date stops the build
        lb.compute_label(h, day(sigma_zl=None), "T15")
    cols, _ = lb.compute_label(h, day(sigma_zl=None, excluded=True), "T15")  # excluded: not needed
    assert not cols["entry_ok"].any()
    cols_fh, _ = lb.compute_label(h, day(sigma_zl=None), "F15")  # FH never reads sigma
    assert cols_fh["row_ok"].all()


# ----------------------------------------------------------------------------------- P3.6 rules --
def fails(h_min=15, t=T0, book=None, **kw):
    return lb.entry_rule_fails(book or hist([BASE]), day(**kw), h_min, t)


def test_rule1_open_and_rule2_close():
    assert fails(t=T0 - MIN)["r1_open"] and not fails(t=T0)["r1_open"]
    # possible span end t + L + h: 12:57 + 15 min + 1 s = 13:12:01 <= 13:13; 12:58 -> 13:13:01 > 13:13
    assert not fails(t=ct(12, 57))["r2_close"] and fails(t=ct(12, 58))["r2_close"]
    assert not fails(h_min=60, t=ct(12, 12))["r2_close"] and fails(h_min=60, t=ct(12, 13))["r2_close"]


@pytest.mark.parametrize("h_min,first_bad", [(15, (10, 43)), (30, (10, 28)), (60, (9, 58))])
def test_rule3_release_window_closed_edges(h_min, first_bad):
    # R = 11:00 CT: [t, t + h + 1 s] meets [10:58, 11:30] iff 10:58 - h <= t <= 11:30 on the minute grid
    rel = (ct(11, 0),)
    fh, fm = first_bad
    first = ct(fh, fm)
    assert fails(h_min=h_min, t=first, releases=rel)["r3_release"]
    assert not fails(h_min=h_min, t=first - MIN, releases=rel)["r3_release"]
    assert fails(h_min=h_min, t=ct(11, 30), releases=rel)["r3_release"]
    assert not fails(h_min=h_min, t=ct(11, 31), releases=rel)["r3_release"]
    cols, excl = lb.compute_label(hist([BASE]), day(releases=rel), f"F{h_min}")
    n_bad = (ct(11, 30) - first) // MIN + 1  # 48, 63, 93 minutes
    assert excl["entry_minutes_removed_by_rule"]["r3_release"] == n_bad
    assert int((~cols["entry_ok"]).sum()) == n_bad


def test_rule4_excluded_date_every_flag_false_mid_move_still_filled():
    h = hist([BASE])
    cols, excl = lb.compute_label(h, day(excluded=True), "F15")
    assert not cols["entry_ok"].any() and not cols["row_ok"].any()
    assert np.all(cols["long_flags"] == 0) and np.all(np.isnan(cols["n_long"])) and np.all(np.isnan(cols["w"]))
    assert np.all(cols["mid_move"] == 0.0)  # flat book: the reported mid move is 0 (READING E33:L19)
    assert excl["rows_removed_first_rule"]["r4_roll_calendar"] == 263 and excl["rows_kept"] == 0
    cols_none, _ = lb.compute_label(None, day(excluded=True), "T30")
    assert len(cols_none["i"]) == 248 and np.all(np.isnan(cols_none["mid_move"]))
    with pytest.raises(ValueError):
        lb.compute_label(None, day(), "F15")


@pytest.mark.parametrize(
    "state,fail",
    [
        ((T0 - NS, 5000, 5001), False),
        ((T0 - NS, None, 5001), True),  # bid empty
        ((T0 - NS, 5000, None), True),  # ask empty
        ((T0 - NS, 5000, 5001, False), True),  # bad update
        ((T0 - NS, 5001, 5001), True),  # locked: M_ZL(t) undefined (READING E33:R-B3-D2)
        ((T0 - NS, 5002, 5001), True),  # crossed
        ((T0, None, 5001), True),  # an update at exactly t is the state as of t
        ((T0 + 1, None, 5001), False),  # 1 ns after t: not known at t
    ],
)
def test_rule5_book_at_t(state, fail):
    f = fails(book=hist([BASE, state]))
    assert f["r5_book_at_t"] is fail


def test_rule5_book_at_t_without_any_update():
    assert fails(book=hist([(T0 + 1, 5000, 5001)]))["r5_book_at_t"]


def test_rule5_limit_proximity_exact_and_skip():
    # c = 5000 ticks, 2% = 100: M >= 5350 or M <= 4650 fails. 5349/5351 (M = 5350) fails; 5349/5350 passes.
    def lim(bid, ask, limits=LIMITS):
        return fails(book=hist([(T0 - NS, bid, ask)]), limits=limits)["r5_limit"]

    assert lim(5349, 5351) and not lim(5349, 5350)
    assert lim(4649, 4651) and not lim(4650, 4651)
    assert not lim(5349, 5351, limits=None)  # skip case: no limit part on D
    # a book that fails r5_book_at_t is not also counted under r5_limit
    f = fails(book=hist([(T0 - NS, 5360, 5360)]), limits=LIMITS)
    assert f["r5_book_at_t"] and not f["r5_limit"]


def test_rule5_locked_span_is_a_row_rule_only_fh():
    # a one-sided update at 08:40 inside [t, t + L + h]: the entry rules hold (entry_ok), the row is removed and
    # the trade is simulated (no fallback here: entry as of 08:35:01, exit as of 08:50:01 at the 08:41 update)
    h = hist([BASE, (ct(8, 40), None, 5001), (ct(8, 41), 5000, 5001)])
    lab = lb.label_row(h, "FH", 15, T0, None)
    assert (lab.ok, lab.fail) == (False, "r5_locked_span")
    cols, excl = lb.compute_label(h, day(), "F15")
    assert cols["entry_ok"][0] and not cols["row_ok"][0] and cols["long_made"][0]
    assert excl["rows_removed_first_rule"]["r5_locked_span"] >= 1


@pytest.mark.parametrize(
    "label,ts,kept",
    [
        ("F15", ct(8, 50, 1), False),  # at t + L + h (closed end)
        ("F15", ct(8, 50, 1) + 1, True),  # after the FH span
        ("T15", ct(8, 50, 1) + 1, False),  # inside the TB row span [t, t + 2L + h] (READING E33:R-L10)
        ("T15", ct(8, 50, 2), False),  # at t + 2L + h
        ("T15", ct(8, 50, 2) + 1, True),  # after it
    ],
)
def test_rule5_locked_span_edges(label, ts, kept):
    h = hist([BASE, (ts, None, 5001), (ts + 1, 5000, 5001)])
    cols, _ = lb.compute_label(h, day(), label)
    assert bool(cols["row_ok"][0]) is kept


@pytest.mark.parametrize("label", ["F15", "T15"])
def test_rule5_locked_span_closed_start(label):
    # two updates at exactly t: a one-sided one, then a valid one. As of t the book is the valid one (entry rules
    # hold), but the span [t, ...] is closed at t, so the one-sided update at t removes the row.
    h = hist([BASE, (T0, None, 5001), (T0, 5000, 5001)])
    cols, _ = lb.compute_label(h, day(), label)
    assert cols["entry_ok"][0] and not cols["row_ok"][0]
    assert cols["row_ok"][1]  # 08:36: the update at 08:35 lies before its span


def test_rule5_bad_update_in_span_removes_row_and_tb_m0_attribution():
    # TB: as of t + L the update is crossed (M undefined, two-sided, good) and nothing invalid lies in
    # [t, t + 2L + h] -> removed under tb_m0 (READING E33:L04); with a bad update in the span -> r5_locked_span
    crossed = hist([BASE, (T0 + NS // 2, 5003, 5002), (ct(8, 36), 5002, 5003)])
    assert lb.label_row(crossed, "TB", 15, T0, 4.0).fail == "tb_m0"
    bad_too = hist([BASE, (T0 + NS // 2, 5003, 5002), (ct(8, 36), 5002, 5003, False), (ct(8, 37), 5002, 5003)])
    assert lb.label_row(bad_too, "TB", 15, T0, 4.0).fail == "r5_locked_span"


def test_rule6_label_code_takes_no_zs_or_zm_input():
    names = {f.name for f in fields(lb.DayInputs)}
    assert not any("zs" in n or "zm" in n for n in names)


# ------------------------------------------------------------------------------- rows and weights --
@pytest.mark.parametrize("label,n", [("F15", 263), ("F30", 248), ("F60", 218), ("T15", 263), ("T30", 248)])
def test_grid_sizes_lt13(label, n):
    assert len(lb.grid(lb.LABELS[label][1])) == n == 278 - lb.LABELS[label][1]


@pytest.mark.parametrize("d", [date(2021, 3, 12), date(2021, 3, 15), date(2021, 11, 5), date(2021, 11, 8)])
def test_grid_in_chicago_time_across_dst_lt13(d):
    # the grid starts 08:35 CT and its last start is 13:12 - h CT local time, in CST and in CDT
    dy = day(date=d.isoformat(), t0_ns=ct(8, 35, d=d), close_ns=ct(13, 13, d=d), session_end_ns=ct(13, 20, d=d))
    for label, (_, h) in lb.LABELS.items():
        cols, _ = lb.compute_label(None, replace(dy, excluded=True), label)
        first = datetime.fromtimestamp(int(cols["t_ns"][0]) / NS, tz=CT)
        last = datetime.fromtimestamp(int(cols["t_ns"][-1]) / NS, tz=CT)
        assert (first.hour, first.minute) == (8, 35)
        assert last + timedelta(minutes=h) == datetime(d.year, d.month, d.day, 13, 12, tzinfo=CT)
        assert len(cols["i"]) == 278 - h


def test_interval_set_more_than_one_second():
    m0 = ct(9, 0)
    assert lb.interval_set(m0, m0 + 15 * MIN + NS) == list(range(m0 // MIN, m0 // MIN + 15))  # 1 s: not more
    assert lb.interval_set(m0, m0 + 15 * MIN + NS + 1) == list(range(m0 // MIN, m0 // MIN + 16))
    assert lb.interval_set(m0, m0 + NS) == []  # meets interval m0 by exactly 1 s


def test_uniqueness_weights_hand_example():
    # spans (minutes from 09:00): a [0, 15m + 1s] -> intervals 0..14; b [1m, 16m + 1s] -> 1..15;
    # c [2m, 5m + 30s] -> 2..5 (30 s into interval 5); d [20m, 20m + 1.5s] -> 20.
    # c_m: 0:1, 1:2, 2-5:3, 6-14:2, 15:1, 20:1.
    # u_a = (1 + 1/2 + 4/3 + 9/2)/15 = 22/45; u_b = (1/2 + 4/3 + 9/2 + 1)/15 = 22/45; u_c = 1/3; u_d = 1.
    m0 = ct(9, 0)
    starts = [m0, m0 + MIN, m0 + 2 * MIN, m0 + 20 * MIN]
    ends = [m0 + 15 * MIN + NS, m0 + 16 * MIN + NS, m0 + 5 * MIN + 30 * NS, m0 + 20 * MIN + 3 * NS // 2]
    w = lb.uniqueness_weights(starts, ends)
    expect = [Fraction(22, 45), Fraction(22, 45), Fraction(1, 3), Fraction(1)]
    for got, want in zip(w, expect, strict=True):
        assert got == pytest.approx(float(want), rel=1e-15, abs=0)


def test_weights_in_compute_label_flat_book_brute_force():
    # flat valid book: every F15 minute is a row with span [t, t + 15m + 1s] -> intervals i..i+14 (relative);
    # c_m counted by brute force here, independently of interval_set
    cols, _ = lb.compute_label(hist([BASE]), day(), "F15")
    assert cols["row_ok"].all()
    n = 263
    cover = {}
    for i in range(n):
        for m in range(i, i + 15):
            cover[m] = cover.get(m, 0) + 1
    want = [sum(Fraction(1, cover[m]) for m in range(i, i + 15)) / 15 for i in range(n)]
    np.testing.assert_allclose(cols["w"], [float(x) for x in want], rtol=1e-15, atol=0)
    assert cols["w"][0] == pytest.approx(float(sum(Fraction(1, k) for k in range(1, 16)) / 15), rel=1e-15)


# ------------------------------------------------------------------------------- invariants and LT2 --
def _busy_history(seed: int = 7) -> lb.BookHistory:
    """A busy synthetic day: updates every 0.2-4 s from 08:00 to 13:20, a 1-3 tick spread on a random walk;
    rare one-sided, bad and locked updates (so the fallback and rule 5 paths run)."""
    rng = np.random.default_rng(seed)
    t, mid, out = ct(8, 0), 5000, []
    end = ct(13, 20)
    windows = ((ct(9, 30), ct(9, 40)), (ct(11, 45), ct(11, 50)))  # one-sided and bad updates only here
    while t < end:
        t += int(rng.integers(200, 4000)) * 1_000_000
        mid += int(rng.integers(-1, 2))
        spread = int(rng.integers(1, 4))
        bid, ask, good = mid, mid + spread, True
        u = rng.random()
        if any(a <= t < e for a, e in windows) and u < 0.15:
            bid, ask, good = ((None, ask, good), (bid, None, good), (bid, ask, False))[int(rng.integers(0, 3))]
        elif u < 0.002:
            bid, ask = mid, mid  # locked, two-sided, good: M_ZL undefined, never both nets positive
        out.append((t, bid, ask, good))
    return hist(out)


@pytest.mark.parametrize("label", list(lb.LABELS))
def test_s_net_equals_n_s_where_row_ok_and_no_fallback(label):
    h = _busy_history()
    cols, excl = lb.compute_label(h, day(sigma_zl=1.5, limits=LIMITS), label)
    row = cols["row_ok"]
    assert row.any() and (~row & cols["entry_ok"]).any()  # both paths ran
    for s, nlab in (("long", "n_long"), ("short", "n_short")):
        nofb = row & ((cols[f"{s}_flags"].astype(int) & 3) == 0)
        assert cols[f"{s}_made"][nofb].all()
        assert np.array_equal(cols[f"{s}_net"][nofb], cols[nlab][nofb])  # bit-equal
    assert excl["lt2_span_violations"] == 0
    assert lb.span_violations(cols, h, day(sigma_zl=1.5, limits=LIMITS), label) == 0


def test_fallbacks_fire_only_off_rows():
    # on kept rows no fallback can fire (rule 5's row part and M_ZL(t) cover every price the trade reads)
    h = _busy_history(11)
    for label in lb.LABELS:
        cols, _ = lb.compute_label(h, day(sigma_zl=1.5), label)
        for s in ("long", "short"):
            assert np.all((cols[f"{s}_flags"][cols["row_ok"]].astype(int) & 3) == 0)


def test_check_invariants_catches_tampering():
    h = _busy_history()
    cols, _ = lb.compute_label(h, day(sigma_zl=1.5), "F15")
    r = int(np.flatnonzero(cols["row_ok"])[0])
    bad = {k: v.copy() for k, v in cols.items()}
    bad["long_net"][r] += 1e-9
    with pytest.raises(lb.LabelError, match="invariant"):
        lb.check_invariants(bad)
    bad2 = {k: v.copy() for k, v in cols.items()}
    q = int(np.flatnonzero(~cols["entry_ok"])[0]) if (~cols["entry_ok"]).any() else None
    if q is not None:
        bad2["short_flags"][q] = 1
        with pytest.raises(lb.LabelError):
            lb.check_invariants(bad2)
    bad3 = {k: v.copy() for k, v in cols.items()}
    bad3["y"][r] = 2
    with pytest.raises(lb.LabelError):
        lb.check_invariants(bad3)


def test_lt2_span_check_counts_tampered_rows():
    h = hist([BASE, (ct(10, 0), None, 5001), (ct(10, 0, 1), 5000, 5001)])
    dy = day(releases=(ct(11, 0),))
    cols, _ = lb.compute_label(h, dy, "F15")
    assert lb.span_violations(cols, h, dy, "F15") == 0
    tampered = {k: v.copy() for k, v in cols.items()}
    r_rel = int((ct(11, 0) - T0) // MIN)  # 11:00 is inside the release window
    r_bad = int((ct(9, 50) - T0) // MIN)  # its span meets the one-sided update at 10:00
    for r in (r_rel, r_bad):
        tampered["row_ok"][r] = True
        tampered["span_end_ns"][r] = int(tampered["t_ns"][r]) + L + 15 * MIN
    assert lb.span_violations(tampered, h, dy, "F15") == 2
    assert lb.span_violations(cols, h, day(releases=(ct(11, 0),), excluded=True), "F15") == int(cols["row_ok"].sum())


def test_nets_are_bit_equal_integer_difference_minus_fee():
    lab = lb.label_row(_fh_book(5010, 5011), "FH", 15, T0, None)
    assert lab.n_long == float(5010 - 5003) - 0.880 and lab.n_long == 7 - F


def test_mid_move_hand_example_and_protocol_mid():
    # as of 08:35:01: S = 10005; as of 08:50:01: S = 10021 -> (10021 - 10005)/2 = 8.0 ticks
    h = _fh_book(5010, 5011)
    assert lb.mid_move(h, T0, 15) == 8.0
    # a bad update at 08:50:00.5 (showing both sides) makes M_ZL(t + L + h) undefined (READING LabelCoder-2)
    hb = hist([BASE, (T0 + NS // 2, 5002, 5003), (ct(8, 49, 30), 5010, 5011), (ct(8, 50, 0.5), 5010, 5011, False)])
    assert math.isnan(lb.mid_move(hb, T0, 15))
    hc = hist([BASE, (T0 + NS // 2, 5002, 5003), (ct(8, 50, 0.5), 5011, 5011)])  # locked -> undefined
    assert math.isnan(lb.mid_move(hc, T0, 15))
    cols, _ = lb.compute_label(h, day(), "T15")  # TB uses the vertical h
    assert cols["mid_move"][0] == 8.0


def test_entry_fill_from_records_lt7_hook():
    tape = Tape().rec(ct(8, 0), 5000, 5001).rec(T0 + NS // 2, 5002, None).rec(T0 + 3 * NS, 5004, 5005)
    tape.rec(ct(8, 40), 5008, 5009)
    arr = tape.records()
    prod = lb.entry_fill(lb.replay_mbp1(arr, 7, TICK), "FH", 15, T0, lb.LONG)
    trunc = lb.entry_fill_from_records(arr, 7, TICK, prod.fill_ns, "FH", 15, T0, lb.LONG)
    assert prod == trunc and prod.fill_ns == T0 + 3 * NS
    short = lb.entry_fill_from_records(arr, 7, TICK, T0 + L, "FH", 15, T0, lb.SHORT)
    assert short == lb.entry_fill(lb.replay_mbp1(arr, 7, TICK), "FH", 15, T0, lb.SHORT)


def test_exclusion_report_holds_counts_only():
    cols, excl = lb.compute_label(_busy_history(), day(sigma_zl=1.5), "T15")
    forbidden = ("y_", "class", "mean", "share", "sum_net", "hit", "up", "down", "vertical")
    flat = json_keys(excl)
    assert not [k for k in flat if any(k.startswith(f) or f in k.split("_") for f in forbidden)]
    assert set(excl["flag_counts"]["long"]) == set(lb.FLAG_NAMES.values())
    assert excl["entry_ok_minutes"] == int(cols["entry_ok"].sum())


def json_keys(obj, prefix="") -> list[str]:
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.append(str(k))
            out.extend(json_keys(v, prefix + str(k) + "."))
    return out


def test_dtypes_and_columns_match_interface():
    cols, _ = lb.compute_label(_busy_history(), day(sigma_zl=1.5), "F30")
    assert tuple(cols) == lb.COLUMNS
    for k, v in cols.items():
        assert v.dtype == np.dtype(lb.DTYPES[k]), k
        assert len(v) == 248


# ------------------------------------------------------------- brute-force reference (independent code) --
def _ref_table(states, dy: lb.DayInputs, label: str) -> dict[str, list]:
    """A deliberately naive re-statement of P3.2-P3.7 from the text (linear scans over the update list, Fractions
    for the weights); shares nothing with lab36 except the constants. states: (ts, bid|None, ask|None, good)."""
    kind, h = lb.LABELS[label]
    Ln, H = L, h * MIN
    ts = [s[0] for s in states]

    def asof(u):
        k = -1
        for j, x in enumerate(ts):
            if x <= u:
                k = j
        return k

    def side_ok(k, side_px):  # side_px 1 = bid, 2 = ask
        return k >= 0 and states[k][3] and states[k][side_px] is not None

    def both(k):
        return side_ok(k, 1) and side_ok(k, 2)

    def mid_def(k):
        return both(k) and states[k][1] < states[k][2]

    def invalid_in(lo, hi):
        return any(lo <= ts[j] <= hi and not both(j) for j in range(len(states)))

    def entry(t, side):
        px = 2 if side == 1 else 1
        k = asof(t + Ln)
        planned = t + H if kind == "FH" else t + Ln + H
        fl = 0
        if side_ok(k, px):
            ke, fill = k, t + Ln
        else:
            fl = 1
            ke = next((j for j in range(k + 1, len(states)) if side_ok(j, px)), None)
            if ke is None or ts[ke] >= planned:
                return None, fl | 16
            fill = ts[ke]
        if kind == "TB" and not mid_def(ke):
            return None, fl | 32
        return (ke, fill, states[ke][px]), fl

    def exit_(u, side):
        px = 1 if side == 1 else 2
        k = asof(u)
        if side_ok(k, px):
            return u, states[k][px], 0
        j = next((j for j in range(k + 1, len(states)) if side_ok(j, px)), None)
        if j is not None and ts[j] < dy.session_end_ns:
            return ts[j], states[j][px], 2
        if dy.limits is not None:
            return dy.session_end_ns, (dy.limits[1] if side == 1 else dy.limits[0]) // dy.tick, 6
        j = max(j for j in range(k + 1) if side_ok(j, px))
        return dy.session_end_ns, states[j][px], 10

    def barrier(k0, hi, b):
        s0 = states[k0][1] + states[k0][2]
        for j in range(k0 + 1, len(states)):
            if ts[j] > hi:
                break
            if mid_def(j):
                dd = states[j][1] + states[j][2] - s0
                if dd >= 2 * b:
                    return j, 1
                if dd <= -2 * b:
                    return j, -1
        return None, 0

    b = None if dy.excluded or kind == "FH" else dy.sigma_zl * math.sqrt(h)
    out = {k: [] for k in ("entry_ok", "row_ok", "y", "n_long", "n_short", "end", "long", "short")}
    for i in range(278 - h):
        t = dy.t0_ns + i * MIN
        k_t = asof(t)
        ok = not dy.excluded and not lb.release_hit(t, t + Ln + H, dy.releases) and mid_def(k_t)
        if ok and dy.limits is not None:
            hl, ll = (Fraction(x) for x in dy.limits)
            m = Fraction(states[k_t][1] + states[k_t][2], 2) * dy.tick
            ok = not (m >= hl - Fraction(2, 100) * (hl + ll) / 2 or m <= ll + Fraction(2, 100) * (hl + ll) / 2)
        out["entry_ok"].append(ok)
        sides = {}
        for side, name in ((1, "long"), (-1, "short")):
            if not ok:
                sides[name] = (False, None, -1, -1, 0)
                continue
            ent, fl = entry(t, side)
            if ent is None:
                sides[name] = (False, None, -1, -1, fl)
                continue
            ke, fill, epx = ent
            if kind == "FH":
                xt, xpx, xf = exit_(t + H + Ln, side)
            else:
                j, _ = barrier(ke, t + Ln + H, b)
                tau = ts[j] if j is not None else t + Ln + H
                xt, xpx, xf = exit_(tau + Ln, side)
            net = (xpx - epx if side == 1 else epx - xpx) - F
            sides[name] = (True, net, fill, xt, fl | xf)
        out["long"].append(sides["long"])
        out["short"].append(sides["short"])
        row = None
        if ok:
            k1 = asof(t + Ln)
            if kind == "FH" and not invalid_in(t, t + Ln + H):
                k2 = asof(t + H + Ln)
                nl = (states[k2][1] - states[k1][2]) - F
                ns = (states[k1][1] - states[k2][2]) - F
                row = (1 if nl > 0 else (-1 if ns > 0 else 0), nl, ns, t + Ln + H)
            elif kind == "TB" and mid_def(k1) and not invalid_in(t, t + 2 * Ln + H):
                j, dirn = barrier(k1, t + Ln + H, b)
                tau = ts[j] if j is not None else t + Ln + H
                kx = asof(tau + Ln)
                row = (dirn, (states[kx][1] - states[k1][2]) - F, (states[k1][1] - states[kx][2]) - F, tau + Ln)
        out["row_ok"].append(row is not None)
        out["y"].append(0 if row is None else row[0])
        out["n_long"].append(None if row is None else row[1])
        out["n_short"].append(None if row is None else row[2])
        out["end"].append(-1 if row is None else row[3])
    # weights: overlap of [t, end] with each clock minute, > 1 s, Fractions
    rows = [(dy.t0_ns + i * MIN, e) for i, e in enumerate(out["end"]) if e != -1]
    cover, mins = {}, []
    for a, e in rows:
        ms = [m for m in range(a // MIN, e // MIN + 1) if min(e, (m + 1) * MIN) - max(a, m * MIN) > NS]
        mins.append(ms)
        for m in ms:
            cover[m] = cover.get(m, 0) + 1
    out["w"] = [sum(Fraction(1, cover[m]) for m in ms) / len(ms) for ms in mins]
    return out


@pytest.mark.parametrize("seed,limits", [(7, LIMITS), (11, None), (23, LIMITS)])
@pytest.mark.parametrize("label", list(lb.LABELS))
def test_compute_label_equals_the_brute_force_reference(seed, limits, label):
    rng = np.random.default_rng(seed)
    states, tt, mid = [], ct(8, 0), 5000
    while tt < ct(13, 20):  # a coarser busy day (the reference is quadratic)
        tt += int(rng.integers(5, 90)) * NS // 2
        mid += int(rng.integers(-2, 3))
        bid, ask, good = mid, mid + int(rng.integers(1, 3)), True
        u = rng.random()
        in_win = ct(9, 0) <= tt < ct(9, 10) or ct(12, 50) <= tt < ct(13, 0)  # one-sided / bad only here
        if in_win and u < 0.1:
            bid = None
        elif in_win and u < 0.2:
            ask = None
        elif in_win and u < 0.3:
            good = False
        elif u < 0.01:
            bid, ask = mid, mid  # locked (two-sided, good)
        states.append((tt, bid, ask, good))
    dy = day(sigma_zl=1.7, limits=limits, releases=(ct(11, 0),))
    cols, _ = lb.compute_label(hist(states), dy, label)
    ref = _ref_table(states, dy, label)
    assert list(cols["entry_ok"]) == ref["entry_ok"]
    assert list(cols["row_ok"]) == ref["row_ok"]
    assert [int(x) for x in cols["y"]] == ref["y"]
    for name in ("n_long", "n_short"):
        got = [None if math.isnan(x) else float(x) for x in cols[name]]
        assert got == ref[name]
    assert [int(x) for x in cols["span_end_ns"]] == ref["end"]
    np.testing.assert_allclose(cols["w"][cols["row_ok"]], [float(x) for x in ref["w"]], rtol=1e-15, atol=0)
    for s in ("long", "short"):
        got = list(
            zip(
                (bool(x) for x in cols[f"{s}_made"]),
                (None if math.isnan(x) else float(x) for x in cols[f"{s}_net"]),
                (int(x) for x in cols[f"{s}_entry_ns"]),
                (int(x) for x in cols[f"{s}_exit_ns"]),
                (int(x) for x in cols[f"{s}_flags"]),
                strict=True,
            )
        )
        assert got == ref[s]
    assert any(ref["row_ok"]) and not all(ref["row_ok"])


# ------------------------------------------------------------- end to end: MBP-1 record tape -> labels --
def _e2e_records() -> np.ndarray:
    """A hand-built MBP-1 day of instrument 7 (prices in ticks). Book updates, one per F_LAST record (0.3):
      U0 08:00:00     5000/5001  (the A record before it, without F_LAST, makes no update)
      U1 08:35:00.4   5002/5003  a T record whose ts_event 08:35:03 lies after its ts_recv (LT4: placed by ts_recv)
      U2 08:35:00.8   5004/5005  BAD: the F record of its batch (08:35:00.7, no F_LAST) carries F_MAYBE_BAD_BOOK
      U3 08:35:02     5006/5007
      U4 08:36:00.5   5006/--    ask empty
      U5 08:36:03     5006/5008
      U6 08:52:00     5010/5011
      U7 09:30:00     5018/5019
      U8 10:30:00     5009/5010
    plus one record of another instrument (8) at 08:40, flagged bad, which the replay ignores (one ZL front)."""
    return (
        Tape()
        .rec(ct(8, 0), 4999, 5001, act="A", flags=0)
        .rec(ct(8, 0), 5000, 5001, act="C")
        .rec(ct(8, 35, 0.4), 5002, 5003, act="T", ts_event=ct(8, 35, 3))
        .rec(ct(8, 35, 0.7), 5004, 5005, act="F", flags=BADF)
        .rec(ct(8, 35, 0.8), 5004, 5005, act="C")
        .rec(ct(8, 35, 2), 5006, 5007, act="A")
        .rec(ct(8, 36, 0.5), 5006, None, act="C")
        .rec(ct(8, 36, 3), 5006, 5008, act="A")
        .rec(ct(8, 40), 1, 2, act="A", flags=LAST | BADF, iid=8)
        .rec(ct(8, 52), 5010, 5011, act="A")
        .rec(ct(9, 30), 5018, 5019, act="A")
        .rec(ct(10, 30), 5009, 5010, act="A")
        .records()
    )


def _harmonic(n: int) -> Fraction:
    return sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0))


def _side(cols, s: str, r: int) -> tuple:
    net = float(cols[f"{s}_net"][r])
    return (
        bool(cols[f"{s}_made"][r]),
        None if math.isnan(net) else net,
        int(cols[f"{s}_entry_ns"][r]),
        int(cols[f"{s}_exit_ns"][r]),
        int(cols[f"{s}_flags"][r]),
    )


def _e2e_common(label: str):
    hst = lb.replay_mbp1(_e2e_records(), 7, TICK)
    assert hst.n == 9 and hst.stats["other_instrument_records"] == 1
    assert list(hst.good) == [True, True, False, True, True, True, True, True, True]
    assert int(hst.ask[4]) == lb.NO_PX and hst.stats["bad_updates"] == 1
    cols, excl = lb.compute_label(hst, day(sigma_zl=2.0), label)
    # every grid minute passes the entry rules (no limits, no releases; M_ZL(t) defined at every t: U0 at 08:35,
    # U3 at 08:36, later U5..U8); minutes 0 and 1 lose their rows to rule 5's row part (U2 bad, U4 one-sided)
    assert cols["entry_ok"].all() and list(np.flatnonzero(~cols["row_ok"])) == [0, 1]
    assert excl["rows_removed_first_rule"]["r5_locked_span"] == 2 and excl["rows_kept"] == len(cols["i"]) - 2
    return cols, excl


def test_end_to_end_mbp1_tape_fh15_hand_values():
    cols, excl = _e2e_common("F15")
    # i = 0 (08:35): as of t + L = 08:35:01 the update is U2 (bad) -> both sides fall back to U3 (08:35:02, before
    # the planned exit t + h = 08:50:00), flag 1; exit as of 08:50:01 = U5: long 5006 - 5007 - 0.88 = -1.88,
    # short 5006 - 5008 - 0.88 = -2.88
    assert _side(cols, "long", 0) == (True, 5006 - 5007 - F, ct(8, 35, 2), ct(8, 50, 1), lb.FLAG_ENTRY_FALLBACK)
    assert _side(cols, "short", 0) == (True, 5006 - 5008 - F, ct(8, 35, 2), ct(8, 50, 1), lb.FLAG_ENTRY_FALLBACK)
    # i = 1 (08:36): as of 08:36:01 = U4 (ask empty): the long falls back to U5 (08:36:03, ask 5008), the short
    # sells the bid 5006 of U4 (no fallback); exit as of 08:51:01 = U5: both -2.88
    assert _side(cols, "long", 1) == (True, 5006 - 5008 - F, ct(8, 36, 3), ct(8, 51, 1), lb.FLAG_ENTRY_FALLBACK)
    assert _side(cols, "short", 1) == (True, 5006 - 5008 - F, ct(8, 36, 1), ct(8, 51, 1), 0)
    # rows: entry as of t + L, exit as of t + h + L
    #   i = 2..16  (08:37..08:51): U5 -> U6: N_long = 5010 - 5008 - 0.88 = 1.12 (y +1), N_short = 5006 - 5011 - 0.88
    #   i = 40..54 (09:15..09:29): U6 -> U7: N_long = 5018 - 5011 - 0.88 = 6.12 (y +1), N_short = 5010 - 5019 - 0.88
    #   i = 100..114 (10:15..10:29): U7 -> U8: N_long = 5009 - 5019 - 0.88, N_short = 5018 - 5010 - 0.88 = 7.12 (-1)
    #   every other kept minute: one update for both prices: N_long = N_short = -1 - 0.88 = -1.88 (y 0)
    want = {2: (1, 5010 - 5008 - F, 5006 - 5011 - F), 16: (1, 5010 - 5008 - F, 5006 - 5011 - F),
            17: (0, 5010 - 5011 - F, 5010 - 5011 - F), 39: (0, 5010 - 5011 - F, 5010 - 5011 - F),
            40: (1, 5018 - 5011 - F, 5010 - 5019 - F), 54: (1, 5018 - 5011 - F, 5010 - 5019 - F),
            55: (0, 5018 - 5019 - F, 5018 - 5019 - F), 99: (0, 5018 - 5019 - F, 5018 - 5019 - F),
            100: (-1, 5009 - 5019 - F, 5018 - 5010 - F), 114: (-1, 5009 - 5019 - F, 5018 - 5010 - F),
            115: (0, 5009 - 5010 - F, 5009 - 5010 - F), 262: (0, 5009 - 5010 - F, 5009 - 5010 - F)}
    for r, (y, nl, ns) in want.items():
        assert (int(cols["y"][r]), float(cols["n_long"][r]), float(cols["n_short"][r])) == (y, nl, ns), r
        assert int(cols["span_end_ns"][r]) == int(cols["t_ns"][r]) + L + 15 * MIN
    y = np.zeros(263, dtype=np.int64)
    y[2:17], y[40:55], y[100:115] = 1, 1, -1
    assert np.array_equal(cols["y"].astype(np.int64), y)
    # weights: every kept span covers 15 intervals; c_m counts kept rows (2..262) meeting minute m by > 1 s
    #   row 2: c = 1, 2, ..., 15 -> H_15 / 15; row 3: c = 2, ..., 15, 15 -> (H_15 - 1 + 1/15) / 15
    #   row 100: c = 15 throughout -> 1/15; row 262: c = 15, 14, ..., 1 -> H_15 / 15
    h15 = _harmonic(15)
    for r, u in {2: h15 / 15, 3: (h15 - 1 + Fraction(1, 15)) / 15, 100: Fraction(1, 15), 262: h15 / 15}.items():
        assert cols["w"][r] == pytest.approx(float(u), rel=1e-15, abs=0), r
    # the invariant: where row_ok and no fallback fired, s_net equals n_s exactly (rows 2..262 have no fallback)
    rows = np.flatnonzero(cols["row_ok"])
    assert np.array_equal(cols["long_net"][rows], cols["n_long"][rows])
    assert np.array_equal(cols["short_net"][rows], cols["n_short"][rows])
    # mid_move (protocol mid, READING LabelCoder-2): i = 40: (10037 - 10021) / 2 = 8.0; i = 0 and 1: the mid as
    # of t + L is undefined (U2 bad; U4 one-sided) -> NaN
    assert cols["mid_move"][40] == 8.0 and math.isnan(cols["mid_move"][0]) and math.isnan(cols["mid_move"][1])
    fc = excl["flag_counts"]
    assert fc["long"]["entry_fallback"] == 2 and fc["short"]["entry_fallback"] == 1
    assert sum(fc["long"].values()) + sum(fc["short"].values()) == 3
    assert excl["made_counts"] == {"long": 263, "short": 263}


def test_end_to_end_mbp1_tape_tb15_hand_values():
    # sigma_ZL 2.0 -> b = 2 sqrt(15) = 7.746 ticks: a barrier needs |S - S0| >= 15.49 with S = bid + ask
    cols, excl = _e2e_common("T15")
    # i = 0: both sides fall back to U3 (08:35:02 < the TB planned exit t + L + h = 08:50:01), M_ZL defined there
    # (S0 = 10013); no later defined mid moves 15.49 (U5: S = 10014) -> vertical tau = 08:50:01, exit as of
    # 08:50:02 = U5: long 5006 - 5007 - 0.88, short 5006 - 5008 - 0.88
    assert _side(cols, "long", 0) == (True, 5006 - 5007 - F, ct(8, 35, 2), ct(8, 50, 2), lb.FLAG_ENTRY_FALLBACK)
    assert _side(cols, "short", 0) == (True, 5006 - 5008 - F, ct(8, 35, 2), ct(8, 50, 2), lb.FLAG_ENTRY_FALLBACK)
    # i = 1: the long falls back to U5 (08:36:03); the short's fill update U4 has no mid (ask empty) -> TB entry not
    # made, flag 32 without the fallback bit
    assert _side(cols, "long", 1) == (True, 5006 - 5008 - F, ct(8, 36, 3), ct(8, 51, 2), lb.FLAG_ENTRY_FALLBACK)
    assert _side(cols, "short", 1) == (False, None, -1, -1, lb.FLAG_TB_NOT_MADE)
    # rows (m0 = M_ZL as of t + L; barrier candidates in (t + L, t + L + h]):
    #   i = 2 (08:37): m0 at U5 (S0 10014), U6 S 10021 moves 7 < 15.49 -> vertical, exit as of 08:52:02 = U6
    #   i = 40..54: m0 at U6 (S0 10021), U7 at 09:30:00 S 10037 (+16) -> up, tau 09:30:00, exit as of 09:30:01
    #   i = 100..114: m0 at U7 (S0 10037), U8 at 10:30:00 S 10019 (-18) -> down, exit as of 10:30:01
    #   i = 39, 55, 99, 115: no update reaches a barrier -> vertical (y 0, although N_long > 0 at i = 2)
    want = {2: (0, 5010 - 5008 - F, 5006 - 5011 - F, ct(8, 52, 2)),
            39: (0, 5010 - 5011 - F, 5010 - 5011 - F, ct(9, 29, 2)),
            40: (1, 5018 - 5011 - F, 5010 - 5019 - F, ct(9, 30, 1)),
            54: (1, 5018 - 5011 - F, 5010 - 5019 - F, ct(9, 30, 1)),
            55: (0, 5018 - 5019 - F, 5018 - 5019 - F, ct(9, 45, 2)),
            99: (0, 5018 - 5019 - F, 5018 - 5019 - F, ct(10, 29, 2)),
            100: (-1, 5009 - 5019 - F, 5018 - 5010 - F, ct(10, 30, 1)),
            114: (-1, 5009 - 5019 - F, 5018 - 5010 - F, ct(10, 30, 1)),
            115: (0, 5009 - 5010 - F, 5009 - 5010 - F, ct(10, 45, 2))}
    for r, (y, nl, ns, end) in want.items():
        got = (int(cols["y"][r]), float(cols["n_long"][r]), float(cols["n_short"][r]), int(cols["span_end_ns"][r]))
        assert got == (y, nl, ns, end), r
    y = np.zeros(263, dtype=np.int64)
    y[40:55], y[100:115] = 1, -1
    assert np.array_equal(cols["y"].astype(np.int64), y)
    # weights on the realised spans: a vertical span [t, t + 2L + h] meets 16 intervals (2 s of the 16th); a
    # barrier span [t, 09:30:01] meets t..09:29 (1 s of 09:30 is not more than one second)
    #   rows 40..54: c = 16 on every minute they meet (vertical rows 24..39 plus barrier rows 40..m) -> 1/16
    #   row 55 (09:30): no earlier span meets 09:30 -> c = 1, 2, ..., 16 -> H_16 / 16; rows 2 and 262 likewise
    #   row 150 (11:05): c = 16 throughout -> 1/16
    h16 = _harmonic(16)
    for r, u in {2: h16 / 16, 40: Fraction(1, 16), 54: Fraction(1, 16), 55: h16 / 16, 150: Fraction(1, 16),
                 262: h16 / 16}.items():
        assert cols["w"][r] == pytest.approx(float(u), rel=1e-15, abs=0), r
    rows = np.flatnonzero(cols["row_ok"])
    assert np.array_equal(cols["long_net"][rows], cols["n_long"][rows])
    assert np.array_equal(cols["short_net"][rows], cols["n_short"][rows])
    fc = excl["flag_counts"]
    assert fc["long"]["entry_fallback"] == 2 and fc["short"]["entry_fallback"] == 1
    assert fc["short"]["tb_entry_not_made"] == 1 and fc["long"]["tb_entry_not_made"] == 0
    assert excl["made_counts"] == {"long": 263, "short": 262}
