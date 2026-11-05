"""E.36 pipeline A, Coder-A labels (LabelCoder): the ZL book from MBP-1 (protocol v1.1 0.3 with the FA-4
bad-batch rule), executable prices (P3.2), the fixed-horizon labels FH15, FH30, FH60 (P3.3), the triple-barrier
labels TB15, TB30 (P3.4), the exclusion rules (P3.6), rows and uniqueness weights (P3.7) and the per-minute,
per-side simulated trade outcome fields of INTERFACE36 3.2 (the per-trade inputs of P3.5 and P3.8).

Binding text: reports/stage_e34_zl_protocol_v1.1.md ("P<n>"; every "as E.32 P<n>" rule is read in
reports/stage_e32_discovery_protocol.md after the mirror substitutions of P0.4), then
reports/stage_e36_briefs/RULES36.md and INTERFACE36.md. Inherited E.33 readings (INTERFACE36 section 0) are cited
``# READING E33:<id>``; new ones ``# READING LabelCoder-<n>``, logged in
reports/stage_e36_briefs/work/LabelCoder_readings.md.

Event-loop style:
1. ``replay_mbp1`` walks the ZL front's MBP-1 records in ts_recv order. Every record carrying F_LAST, of any
   action (T, F, R and N records included, as feat33.stream_mbp1), ends one event batch and makes one book
   update (0.3): (that record's ts_recv, its bid_px_00, its ask_px_00, good). The batch of an update is the
   records after the previous F_LAST record up to and including its own; the update is bad iff a record of its
   batch carries F_MAYBE_BAD_BOOK (E.33 reading FA-4). The mark belongs to that update only. Nothing is
   de-duplicated: several updates at one ts_recv are all kept, in record order.
2. Everything else steps through that update history by index; "as of u" is the last update, good or bad, with
   ts_recv <= u. M_ZL(u) is defined only when that update has both sides, bid_1 < ask_1 and is not bad.

Prices are integer ZL ticks (fixed-point price / tick, exact); a net is float(integer tick difference) - 0.880,
so equal inputs give bit-equal nets. The clock is ts_recv only (0.3, LT4): ts_event is never read here.
This module reads no files; every real-data read happens in build_labels36.py through data36 and cal36
(guard36).
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[2] / "stage_e31_briefs" / "work" / "pilot"  # E.31 library (P1.2); never pilot/runs/
if str(PILOT) not in sys.path:
    sys.path.insert(0, str(PILOT))

import mbo_book31 as mb  # noqa: E402  (flag and action constants only; imports bisect and numpy)

NS = 1_000_000_000
L_NS = 1 * NS  # L = 1.000 s (selection; 0.3)
MIN_NS = 60 * NS
FEE_TICKS = 0.880  # f, ZL ticks per round trip (0.3: Topstep USD 5.28 / USD 6.00)
KAPPA = 1.0  # TB half-width multiplier (P3.4)
I64_MAX = int(np.iinfo(np.int64).max)  # Databento UNDEF_PRICE
I64_MIN = int(np.iinfo(np.int64).min)
NO_PX = I64_MIN  # empty side in the tick arrays
LAST_GRID_OFFSET = 277  # G_h(D) = {i : 0 <= i <= 277 - h} (INTERFACE36 2; LT13: 278 - h minutes)
OPEN_HHMM, CLOSE_HHMM, SESSION_END_HHMM = (8, 35), (13, 13), (13, 20)

LABELS: dict[str, tuple[str, int]] = {
    "F15": ("FH", 15),
    "F30": ("FH", 30),
    "F60": ("FH", 60),
    "T15": ("TB", 15),
    "T30": ("TB", 30),
}

# s_flags bits (INTERFACE36 3.2)
FLAG_ENTRY_FALLBACK = 1
FLAG_EXIT_FALLBACK = 2
FLAG_EXIT_LIMIT = 4
FLAG_EXIT_LAST_TOUCH = 8
FLAG_ENTRY_NOT_MADE = 16
FLAG_TB_NOT_MADE = 32
FLAG_NAMES = {
    FLAG_ENTRY_FALLBACK: "entry_fallback",
    FLAG_EXIT_FALLBACK: "exit_fallback",
    FLAG_EXIT_LIMIT: "exit_limit_mark",
    FLAG_EXIT_LAST_TOUCH: "exit_last_touch_mark",
    FLAG_ENTRY_NOT_MADE: "entry_not_made",
    FLAG_TB_NOT_MADE: "tb_entry_not_made",
}

LONG, SHORT = 1, -1
SIDE_NAMES = {LONG: "long", SHORT: "short"}

# exclusion-rule keys, in the order used for the first-failing-rule attribution
ENTRY_RULES = ("r4_roll_calendar", "r1_open", "r2_close", "r3_release", "r5_book_at_t", "r5_limit")
ROW_RULES = ("p37_mid_t", "tb_m0", "r5_locked_span")
ALL_RULES = ENTRY_RULES + ROW_RULES

COLUMNS = (
    "i",
    "t_ns",
    "entry_ok",
    "row_ok",
    "y",
    "n_long",
    "n_short",
    "w",
    "span_end_ns",
    "long_made",
    "long_net",
    "long_entry_ns",
    "long_exit_ns",
    "long_flags",
    "short_made",
    "short_net",
    "short_entry_ns",
    "short_exit_ns",
    "short_flags",
    "mid_move",
)
DTYPES = {
    "i": np.int16,
    "t_ns": np.int64,
    "entry_ok": np.bool_,
    "row_ok": np.bool_,
    "y": np.int8,
    "n_long": np.float64,
    "n_short": np.float64,
    "w": np.float64,
    "span_end_ns": np.int64,
    "mid_move": np.float64,
}
for _s in ("long", "short"):
    DTYPES.update(
        {
            f"{_s}_made": np.bool_,
            f"{_s}_net": np.float64,
            f"{_s}_entry_ns": np.int64,
            f"{_s}_exit_ns": np.int64,
            f"{_s}_flags": np.int16,
        }
    )

REPLAY_FIELDS = ("ts_recv", "instrument_id", "action", "flags", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00")


class LabelError(RuntimeError):
    """A protocol assertion failed (stop the build; the lead decides)."""


# ---------------------------------------------------------------------------------------- book replay --
@dataclass(frozen=True)
class BookHistory:
    """The book updates of the ZL front (protocol 0.3), with lookup helpers.

    t: ts_recv (int64 ns) of each F_LAST record, non-decreasing; bid, ask: bid_1 / ask_1 in integer ticks or
    NO_PX when that side is empty; good: no record of the update's batch carries F_MAYBE_BAD_BOOK.
    """

    t: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    good: np.ndarray
    stats: dict[str, Any] = field(default_factory=dict)
    # derived (filled by ``of``)
    bid_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    ask_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    both_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    mid_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    s2: np.ndarray = field(default=None)  # type: ignore[assignment]  # bid + ask (ticks) = 2 M_ZL
    bad_cum: np.ndarray = field(default=None)  # type: ignore[assignment]  # prefix count of not both_ok
    next_bid_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    next_ask_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    prev_bid_ok: np.ndarray = field(default=None)  # type: ignore[assignment]
    prev_ask_ok: np.ndarray = field(default=None)  # type: ignore[assignment]

    @classmethod
    def of(
        cls,
        t: np.ndarray,
        bid: np.ndarray,
        ask: np.ndarray,
        good: np.ndarray,
        stats: Mapping[str, Any] | None = None,
    ) -> BookHistory:
        t = np.asarray(t, dtype=np.int64)
        bid = np.asarray(bid, dtype=np.int64)
        ask = np.asarray(ask, dtype=np.int64)
        good = np.asarray(good, dtype=bool)
        n = len(t)
        if not (len(bid) == len(ask) == len(good) == n):
            raise ValueError("history arrays differ in length")
        if n > 1 and np.any(np.diff(t) < 0):
            raise ValueError("book update times must be non-decreasing (ts_recv order)")
        bid_ok = good & (bid != NO_PX)
        ask_ok = good & (ask != NO_PX)
        both_ok = bid_ok & ask_ok
        mid_ok = both_ok & (np.where(both_ok, bid, 0) < np.where(both_ok, ask, 1))
        s2 = np.where(both_ok, np.where(both_ok, bid, 0) + np.where(both_ok, ask, 0), 0).astype(np.int64)
        bad_cum = np.concatenate(([0], np.cumsum(~both_ok, dtype=np.int64))).astype(np.int64)
        return cls(
            t,
            bid,
            ask,
            good,
            dict(stats or {}),
            bid_ok,
            ask_ok,
            both_ok,
            mid_ok,
            s2,
            bad_cum,
            _next_true(bid_ok),
            _next_true(ask_ok),
            _prev_true(bid_ok),
            _prev_true(ask_ok),
        )

    @property
    def n(self) -> int:
        return len(self.t)

    def asof(self, u: int) -> int:
        """Index of the last update (good or bad) with ts_recv <= u (-1 when none)."""
        return int(np.searchsorted(self.t, u, side="right")) - 1

    def first_from(self, u: int) -> int:
        """Index of the first update with ts_recv >= u (n when none)."""
        return int(np.searchsorted(self.t, u, side="left"))

    def mid_defined_at(self, u: int) -> bool:
        """Is M_ZL(u) defined (0.3: the as-of update has both sides, bid_1 < ask_1, not bad)?"""
        k = self.asof(u)
        return k >= 0 and bool(self.mid_ok[k])

    def any_not_both_ok(self, lo_ns: int, hi_ns: int) -> bool:
        """Is there a book update with ts_recv in the closed [lo_ns, hi_ns] that lacks a bid or an ask or is
        marked bad (P3.6 rule 5, row part)? READING E33:L03 (LOCKED-LITERAL): the literal text, so a crossed or
        locked but two-sided good update inside the span does not remove the row; the state as of lo_ns (an
        update before lo_ns) is covered by the M_ZL(t) rule."""
        a = self.first_from(lo_ns)
        b = self.asof(hi_ns) + 1
        if b <= a:
            return False
        return bool(self.bad_cum[b] - self.bad_cum[a] > 0)


def _next_true(mask: np.ndarray) -> np.ndarray:
    """[quote removed: 17 words]"""
    n = len(mask)
    idx = np.where(mask, np.arange(n, dtype=np.int64), n)
    out = np.minimum.accumulate(idx[::-1])[::-1] if n else idx
    return np.concatenate((out, [n])).astype(np.int64)


def _prev_true(mask: np.ndarray) -> np.ndarray:
    """prev[k] = largest j <= k with mask[j], or -1."""
    n = len(mask)
    idx = np.where(mask, np.arange(n, dtype=np.int64), -1)
    return (np.maximum.accumulate(idx) if n else idx).astype(np.int64)


def px_defined(px: np.ndarray) -> np.ndarray:
    """A side exists iff its price is neither UNDEF_PRICE (2^63 - 1) nor INT64_MIN. READING E33:F04 (FA-4, as
    adopted for the ZL MBP-1 book) and LabelCoder-3: a defined price with displayed size 0 counts as present
    (feat33._px_defined); such updates are counted in the replay stats."""
    px = np.asarray(px, dtype=np.int64)
    return (px != I64_MAX) & (px != I64_MIN)


def _to_ticks(px: np.ndarray, tick: int) -> np.ndarray:
    px = np.asarray(px, dtype=np.int64)
    have = px_defined(px)
    if np.any(px[have] % tick != 0):
        raise LabelError("a book price is not a whole number of ticks")
    out = np.full(len(px), NO_PX, dtype=np.int64)
    out[have] = px[have] // tick
    return out


def _field(records: Any, name: str) -> np.ndarray:
    return np.asarray(records[name])


def replay_mbp1(records: Any, front_iid: int, tick: int, end_ns: int | None = None) -> BookHistory:
    """The ZL front's book updates from MBP-1 records (a structured array or a mapping of arrays with the fields
    REPLAY_FIELDS; data36.load_zl's kept records, after the P1.2 drops). Only records with instrument_id ==
    front_iid are used (P1.2 rule 3 already drops the others; any left are counted and ignored), and, when
    ``end_ns`` is given, ts_recv <= end_ns (truncation; READING E33:L16 REPLAY-END uses 13:20:00 CT - 1 ns).
    Records are taken in ts_recv order; if the input is not in that order a stable sort is applied and counted,
    so ties keep file order and records with ts_recv < ts_event keep their ts_recv position (LT4).

    READING LabelCoder-1: the book is built from the records left after the P1.2 drops (P1.2: drops are
    "applied on load, before any feature or label"); a dropped record's F_LAST or F_MAYBE_BAD_BOOK flag
    therefore never shapes a batch here (build_labels36 counts such records per date).
    READING LabelCoder-4: records after the last F_LAST record (an unfinished batch at the cut-off) make no
    update; they are counted."""
    if tick <= 0:
        raise ValueError("tick must be positive")
    iid = _field(records, "instrument_id")
    mask = iid == front_iid
    other = int(len(iid) - int(np.count_nonzero(mask)))
    ts = _field(records, "ts_recv")[mask].astype(np.int64)
    cols = {k: _field(records, k)[mask] for k in REPLAY_FIELDS[2:]}
    decreases = int(np.count_nonzero(np.diff(ts) < 0)) if len(ts) > 1 else 0
    if decreases:
        order = np.argsort(ts, kind="stable")
        ts = ts[order]
        cols = {k: v[order] for k, v in cols.items()}
    after_end = 0
    if end_ns is not None:
        keep = int(np.searchsorted(ts, end_ns, side="right"))
        after_end = len(ts) - keep
        ts = ts[:keep]
        cols = {k: v[:keep] for k, v in cols.items()}
    fl = cols["flags"].astype(np.int64)
    is_last = (fl & mb.F_LAST) != 0
    is_bad = (fl & mb.F_MAYBE_BAD_BOOK) != 0
    last_idx = np.flatnonzero(is_last)
    bad_prefix = np.concatenate(([0], np.cumsum(is_bad, dtype=np.int64)))
    starts = np.concatenate(([0], last_idx[:-1] + 1)).astype(np.int64) if len(last_idx) else last_idx
    batch_bad = (bad_prefix[last_idx + 1] - bad_prefix[starts]) > 0
    bpx = cols["bid_px_00"].astype(np.int64)[last_idx]
    apx = cols["ask_px_00"].astype(np.int64)[last_idx]
    bid = _to_ticks(bpx, tick)
    ask = _to_ticks(apx, tick)
    good = ~batch_bad
    stats = _replay_stats(cols, ts, last_idx, is_bad, batch_bad, bid, ask, bpx, apx)
    stats.update(
        {
            "front_iid": int(front_iid),
            "other_instrument_records": other,
            "ts_recv_decreases": decreases,
            "records_after_end": int(after_end),
        }
    )
    return BookHistory.of(ts[last_idx], bid, ask, good, stats)


def _replay_stats(
    cols: Mapping[str, np.ndarray],
    ts: np.ndarray,
    last_idx: np.ndarray,
    is_bad: np.ndarray,
    batch_bad: np.ndarray,
    bid: np.ndarray,
    ask: np.ndarray,
    bpx: np.ndarray,
    apx: np.ndarray,
) -> dict[str, Any]:
    """Counts of records and book states only (RULES36 rule 4 allows them)."""
    acts = cols["action"].astype(np.int64)[last_idx]
    by_act = {chr(int(a)): int(c) for a, c in zip(*np.unique(acts, return_counts=True), strict=True)}
    have_b, have_a = bid != NO_PX, ask != NO_PX
    good = ~batch_bad
    crossed = good & have_b & have_a & (np.where(have_b, bid, 0) >= np.where(have_a, ask, 0))
    bsz = cols["bid_sz_00"].astype(np.int64)[last_idx]
    asz = cols["ask_sz_00"].astype(np.int64)[last_idx]
    return {
        "front_records": int(len(ts)),
        "updates": int(len(last_idx)),
        "updates_by_action": by_act,
        "bad_flag_records": int(np.count_nonzero(is_bad)),
        "bad_updates": int(np.count_nonzero(batch_bad)),
        "trailing_records_without_f_last": int(len(ts) - (int(last_idx[-1]) + 1 if len(last_idx) else 0)),
        "updates_bid_missing": int(np.count_nonzero(~have_b)),
        "updates_ask_missing": int(np.count_nonzero(~have_a)),
        "updates_crossed_or_locked_good": int(np.count_nonzero(crossed)),
        "updates_size0_at_defined_bid": int(np.count_nonzero(px_defined(bpx) & (bsz == 0))),
        "updates_size0_at_defined_ask": int(np.count_nonzero(px_defined(apx) & (asz == 0))),
        "updates_nonpositive_defined_price": int(
            np.count_nonzero((have_b & (bid <= 0)) | (have_a & (ask <= 0)))
        ),
    }


# ------------------------------------------------------------------------------------------ day inputs --
@dataclass(frozen=True)
class DayInputs:
    """Everything a label computation needs about trade date D besides the book (all times UTC ns).

    t0_ns: 08:35:00 CT on D (grid minute i = 0 and the rule 1 bound); close_ns: 13:13:00 CT (rule 2);
    session_end_ns: 13:20:00 CT (end of D's day session, the P3.2 exit-fallback bound); releases: release
    instants R on D (P3.6 rule 3); limits: (HL, LL) fixed-point int64 of the ZL front's last definition with
    ts_recv <= 08:30 CT on D, or None (rule 5 skip case); tick: fixed-point units per ZL tick; excluded: P1.4
    exclusion of D (rule 4); sigma_zl: sigma_ZL(D) in ZL ticks (TB only; INTERFACE36 3.1 _day json)."""

    date: str
    t0_ns: int
    close_ns: int
    session_end_ns: int
    releases: tuple[int, ...]
    limits: tuple[int, int] | None
    tick: int
    excluded: bool
    sigma_zl: float | None = None

    def __post_init__(self) -> None:
        if self.tick <= 0:
            raise ValueError("tick must be positive")
        if self.close_ns - self.t0_ns != _minutes(CLOSE_HHMM) - _minutes(OPEN_HHMM):
            raise ValueError("close_ns must be 13:13:00 CT when t0_ns is 08:35:00 CT")
        if self.session_end_ns - self.t0_ns != _minutes(SESSION_END_HHMM) - _minutes(OPEN_HHMM):
            raise ValueError("session_end_ns must be 13:20:00 CT when t0_ns is 08:35:00 CT")
        if self.limits is not None:
            hl, ll = self.limits
            # READING E33:L18 (LIMIT-ORDER): a malformed pair stops rather than mis-excluding
            if hl in (0, mb.UNDEF_PRICE) or ll in (0, mb.UNDEF_PRICE):
                raise ValueError("limits with UNDEF_PRICE or 0 must be passed as None (P3.6 rule 5)")
            if not hl > ll:
                raise ValueError("high limit must exceed low limit")


def _minutes(hhmm: tuple[int, int]) -> int:
    return (hhmm[0] * 60 + hhmm[1]) * MIN_NS


def grid(h: int) -> np.ndarray:
    """[quote removed: 25 words]"""
    return np.arange(0, LAST_GRID_OFFSET - h + 1, dtype=np.int64)


def limit_ticks(day: DayInputs) -> tuple[int, int] | None:
    """(HL, LL) in integer ticks for the P3.2 limit mark."""
    if day.limits is None:
        return None
    hl, ll = day.limits
    if hl % day.tick or ll % day.tick:
        raise LabelError(f"{day.date}: a price limit is not a whole number of ticks")
    return hl // day.tick, ll // day.tick


# --------------------------------------------------------------------------------------- entry rules --
def release_hit(t: int, end: int, releases: Sequence[int]) -> bool:
    """P3.6 rule 3: the closed span [t, end] intersects the closed window [R - 2 min, R + 30 min].
    READING E33:L20 (LB-6): both edges closed (more minutes removed at the edges)."""
    return any(t <= r + 30 * MIN_NS and end >= r - 2 * MIN_NS for r in releases)


def near_limit(hist: BookHistory, k: int, day: DayInputs) -> bool:
    """P3.6 rule 5 limit part at book update k, exact integer arithmetic in fixed point (READING E33:L23):
    M >= HL - 0.02c  <=>  100 (bid + ask) >= 198 HL - 2 LL;  M <= LL + 0.02c  <=>  100 (bid + ask) <= 202 LL + 2 HL,
    with bid, ask in fixed point and c = (HL + LL)/2."""
    hl, ll = day.limits  # type: ignore[misc]
    s_fp = (int(hist.bid[k]) + int(hist.ask[k])) * day.tick
    return 100 * s_fp >= 198 * hl - 2 * ll or 100 * s_fp <= 202 * ll + 2 * hl


def entry_rule_fails(hist: BookHistory | None, day: DayInputs, h: int, t: int) -> dict[str, bool]:
    """Which entry rules (P3.6 first paragraph) fail at decision time t for horizon h. The possible span is
    [t, t + L + h min] for both label kinds (P3.6). On an excluded date the book rules are not evaluated (rule 4
    already fails). Each rule is evaluated where it can be; the first-failing attribution uses ENTRY_RULES order."""
    end = t + L_NS + h * MIN_NS
    out = dict.fromkeys(ENTRY_RULES, False)
    out["r4_roll_calendar"] = bool(day.excluded)
    out["r1_open"] = t < day.t0_ns
    out["r2_close"] = end > day.close_ns
    out["r3_release"] = release_hit(t, end, day.releases)
    if day.excluded:
        return out
    if hist is None:
        raise ValueError("the book rules need the book history on a date that is not excluded")
    k = hist.asof(t)
    # READING E33:R-B3-D2: the entry needs M_ZL(t) defined (both sides, bid_1 < ask_1, update not bad) on every
    # date, with or without limit prices; a crossed or locked book at t fails r5_book_at_t.
    book_ok = k >= 0 and bool(hist.mid_ok[k])
    out["r5_book_at_t"] = not book_ok
    if day.limits is not None and book_ok:
        out["r5_limit"] = near_limit(hist, k, day)
    return out


# ----------------------------------------------------------------------------------- trade simulation --
@dataclass(frozen=True)
class EntryFill:
    made: bool
    fill_ns: int  # -1 when not made
    k: int  # index of the entry fill update (-1 when not made)
    price: int  # ticks (ask for a long, bid for a short); NO_PX when not made
    flags: int


def planned_exit_ns(kind: str, h: int, t: int) -> int:
    """READING E33:L05 (ENTRY-WINDOW): the planned exit time that bounds the P3.2 entry fallback. FH: the exit
    decision time t + h (P3.8 "FH at t + h"); TB: the vertical barrier t + L + h (the latest exit decision; tau
    depends on the fill itself). The fallback fill update must have ts_recv strictly before it."""
    return t + h * MIN_NS if kind == "FH" else t + L_NS + h * MIN_NS


def entry_fill(hist: BookHistory, kind: str, h: int, t: int, side: int) -> EntryFill:
    """P3.2 entry of one side decided at t: a buy fills at ask_1 as of t + L, a sell at bid_1 as of t + L (one
    contract, no depth walk); if that side is empty or the as-of update is bad, at the first later update at which
    that side exists and the update is not bad, strictly before the planned exit (else not made, flags 1|16).
    For TB the entry also needs M_ZL defined at the entry fill update (else not made, flag 32; 1|32 with a
    fallback). READING E33:L08 (FILL-TIME): the fill time is t + L without a fallback, the fallback update's
    ts_recv otherwise. READING E33:L06 (ENTRY-FLAGS): bit 1 marks every invocation of the fallback rule."""
    u = t + L_NS
    ok = hist.ask_ok if side == LONG else hist.bid_ok
    nxt = hist.next_ask_ok if side == LONG else hist.next_bid_ok
    px = hist.ask if side == LONG else hist.bid
    k = hist.asof(u)
    flags = 0
    if k >= 0 and ok[k]:
        ke, fill_ns = k, u
    else:
        flags |= FLAG_ENTRY_FALLBACK
        j = int(nxt[k + 1])  # every update after index k has ts_recv > u
        if j >= hist.n or hist.t[j] >= planned_exit_ns(kind, h, t):
            return EntryFill(False, -1, -1, NO_PX, flags | FLAG_ENTRY_NOT_MADE)
        ke, fill_ns = j, int(hist.t[j])
    if kind == "TB" and not hist.mid_ok[ke]:
        return EntryFill(False, -1, -1, NO_PX, flags | FLAG_TB_NOT_MADE)
    return EntryFill(True, int(fill_ns), int(ke), int(px[ke]), flags)


def entry_fill_from_records(
    records: Any, front_iid: int, tick: int, cutoff_ns: int, kind: str, h: int, t: int, side: int
) -> EntryFill:
    """LT7 hook: one side's entry fill recomputed from the given records truncated at ts_recv <= cutoff_ns (the
    production fill time: t + L, or the fallback fill update)."""
    return entry_fill(replay_mbp1(records, front_iid, tick, end_ns=cutoff_ns), kind, h, t, side)


@dataclass(frozen=True)
class ExitFill:
    fill_ns: int
    price: int  # ticks
    flags: int


def exit_fill(hist: BookHistory, day: DayInputs, u: int, side: int) -> ExitFill:
    """P3.2 exit of a position of ``side`` whose exit order fills as of u (= exit decision + L): a long sells at
    bid_1, a short buys at ask_1; fallback to the first later update with that side present and the update not
    bad, strictly before 13:20:00 CT; else the limit mark (the low limit for a long, the high limit for a short)
    or, with no limits on D, the last valid touch on that side before it emptied or the book was marked bad.
    READING E33:L07 (EXIT-MARK-TIME): a marked exit has no fill update; its time is 13:20:00 CT."""
    ok = hist.bid_ok if side == LONG else hist.ask_ok
    nxt = hist.next_bid_ok if side == LONG else hist.next_ask_ok
    prv = hist.prev_bid_ok if side == LONG else hist.prev_ask_ok
    px = hist.bid if side == LONG else hist.ask
    k = hist.asof(u)
    if k >= 0 and ok[k]:
        return ExitFill(int(u), int(px[k]), 0)
    j = int(nxt[k + 1])
    if j < hist.n and hist.t[j] < day.session_end_ns:
        return ExitFill(int(hist.t[j]), int(px[j]), FLAG_EXIT_FALLBACK)
    lim = limit_ticks(day)
    if lim is not None:
        hl, ll = lim
        return ExitFill(day.session_end_ns, ll if side == LONG else hl, FLAG_EXIT_FALLBACK | FLAG_EXIT_LIMIT)
    j = int(prv[k]) if k >= 0 else -1
    if j < 0:
        raise LabelError(f"{day.date}: exit at {u} needs a last valid touch and none exists")
    return ExitFill(day.session_end_ns, int(px[j]), FLAG_EXIT_FALLBACK | FLAG_EXIT_LAST_TOUCH)


def barrier_half_width(sigma_zl: float | None, h: int) -> float:
    """b = kappa x sigma_ZL(D) x sqrt(h) ZL ticks (P3.4). READING E33:R-B3-D5: an undefined (or non-positive)
    sigma_ZL(D) on a date that is not excluded stops the TB label build."""
    if sigma_zl is None or not math.isfinite(sigma_zl) or not sigma_zl > 0:
        raise LabelError("TB needs a finite positive sigma_ZL(D)")
    return KAPPA * float(sigma_zl) * math.sqrt(h)


def first_barrier(hist: BookHistory, k0: int, hi_ns: int, b: float) -> tuple[int, int]:
    """First book update after index k0 with ts_recv <= hi_ns at which M_ZL is defined and M - m0 >= b (up, +1)
    or M - m0 <= -b (down, -1), m0 = M_ZL at update k0. Returns (index, direction) or (-1, 0). Updates with M_ZL
    undefined are ignored (P3.4). READING E33:L10 (TB-EXACT): (S - S0) >= 2b with S = bid + ask integer ticks
    (doubling is exact in float64). READING E33:L09 (TB-TIE): by update order, so a later update with the same
    ts_recv never pre-empts an earlier one."""
    hi = hist.asof(hi_ns)
    lo = k0 + 1
    if hi < lo:
        return -1, 0
    d = (hist.s2[lo : hi + 1] - hist.s2[k0]).astype(np.float64)
    defined = hist.mid_ok[lo : hi + 1]
    two_b = 2.0 * b
    up = defined & (d >= two_b)
    dn = defined & (d <= -two_b)
    if np.any(up & dn):
        raise LabelError("one book update reached both barriers (P3.4 assertion)")
    hit = up | dn
    if not np.any(hit):
        return -1, 0
    j = int(np.argmax(hit))
    return lo + j, (1 if up[j] else -1)


@dataclass(frozen=True)
class SideOutcome:
    made: bool
    net: float
    entry_ns: int
    exit_ns: int
    flags: int


def simulate_side(
    hist: BookHistory, day: DayInputs, kind: str, h: int, t: int, side: int, b: float | None = None
) -> SideOutcome:
    """One side's simulated trade entered at decision time t (P3.2-P3.4 and P3.8's per-trade part): FH exits by
    a market order decided at t + h (fill as of t + h + L); TB exits at tau + L, tau from the barrier test that
    starts at the entry fill update (m0 = M_ZL there, P3.2) and ends at the vertical t + L + h."""
    ent = entry_fill(hist, kind, h, t, side)
    if not ent.made:
        return SideOutcome(False, math.nan, -1, -1, ent.flags)
    if kind == "FH":
        ex = exit_fill(hist, day, t + h * MIN_NS + L_NS, side)
    else:
        if b is None:
            b = barrier_half_width(day.sigma_zl, h)
        kh, _ = first_barrier(hist, ent.k, t + L_NS + h * MIN_NS, b)
        tau = int(hist.t[kh]) if kh >= 0 else t + L_NS + h * MIN_NS
        ex = exit_fill(hist, day, tau + L_NS, side)
    diff = ex.price - ent.price if side == LONG else ent.price - ex.price
    return SideOutcome(True, float(diff) - FEE_TICKS, ent.fill_ns, ex.fill_ns, ent.flags | ex.flags)


# -------------------------------------------------------------------------------------------- labels --
@dataclass(frozen=True)
class RowLabel:
    ok: bool
    fail: str  # the row-only rule that removed it ("" when ok)
    y: int
    n_long: float
    n_short: float
    span_end_ns: int


def _row_removed(rule: str) -> RowLabel:
    return RowLabel(False, rule, 0, math.nan, math.nan, -1)


def tb_row_end(h: int, t: int) -> int:
    """[quote removed: 18 words]"""
    return t + 2 * L_NS + h * MIN_NS


def tb_row_rule_fail(day: DayInputs, h: int, t: int) -> str:
    """READING E33:R-L10: P3.6 rules 2 and 3 as row rules of a TB row on its whole possible span [t, t + 2L + h]
    (their entry part stays on [t, t + L + h]). Returns the failing rule or "". On the whole-minute grid they
    cannot fail where the entry part holds (READING E33:L17); kept for the rule's literal scope."""
    end = tb_row_end(h, t)
    if end > day.close_ns:
        return "r2_close"
    if release_hit(t, end, day.releases):
        return "r3_release"
    return ""


def label_row(hist: BookHistory, kind: str, h: int, t: int, b: float | None) -> RowLabel:
    """P3.3 / P3.4 label at t for a minute that passes the entry rules, with the row-only rules (P3.7 valid
    M_ZL(t); P3.6 rule 5's locked-book row rule over the span)."""
    k_t = hist.asof(t)
    if not (k_t >= 0 and hist.mid_ok[k_t]):
        return _row_removed("p37_mid_t")
    poss_end = t + L_NS + h * MIN_NS
    k1 = hist.asof(t + L_NS)
    if kind == "FH":
        if hist.any_not_both_ok(t, poss_end):
            return _row_removed("r5_locked_span")
        k2 = hist.asof(t + h * MIN_NS + L_NS)
        _check_both(hist, (k1, k2))
        n_long = float(int(hist.bid[k2]) - int(hist.ask[k1])) - FEE_TICKS
        n_short = float(int(hist.bid[k1]) - int(hist.ask[k2])) - FEE_TICKS
        if n_long > 0 and n_short > 0:
            raise LabelError(f"N_long and N_short both positive at t={t} (P3.3 assertion)")
        y = 1 if n_long > 0 else (-1 if n_short > 0 else 0)
        return RowLabel(True, "", y, n_long, n_short, poss_end)
    if b is None:
        raise ValueError("TB needs the barrier half-width")
    # READING E33:R-L10: every P3.6 row rule of a TB row checks the whole possible span [t, t + 2L + h] (every
    # span [t, tau + L] the label can have, tau <= t + L + h), so the keep decision never depends on the realised
    # tau; the entry rules stay on [t, t + L + h] (entry_rule_fails).
    row_end = tb_row_end(h, t)
    if not (k1 >= 0 and hist.mid_ok[k1]):
        # READING E33:L04 (TB-M0): m0 = M_ZL(t + L) undefined -> no TB label -> the row is removed
        if hist.any_not_both_ok(t, row_end):
            return _row_removed("r5_locked_span")
        return _row_removed("tb_m0")
    if hist.any_not_both_ok(t, row_end):
        return _row_removed("r5_locked_span")
    kh, direction = first_barrier(hist, k1, poss_end, b)
    tau = int(hist.t[kh]) if kh >= 0 else poss_end
    span_end = tau + L_NS
    kx = hist.asof(span_end)
    _check_both(hist, (k1, kx))
    n_long = float(int(hist.bid[kx]) - int(hist.ask[k1])) - FEE_TICKS
    n_short = float(int(hist.bid[k1]) - int(hist.ask[kx])) - FEE_TICKS
    return RowLabel(True, "", direction, n_long, n_short, span_end)


def _check_both(hist: BookHistory, ks: Sequence[int]) -> None:
    for k in ks:
        if k < 0 or not hist.both_ok[k]:
            raise LabelError("a label price lookup hit an invalid book inside a kept span (internal error)")


# ------------------------------------------------------------------------------------------- weights --
def interval_set(start_ns: int, end_ns: int) -> list[int]:
    """One-minute intervals m (absolute UTC minute numbers; CT minute marks coincide with UTC ones) that the
    span [start_ns, end_ns] intersects by more than one second (P3.7)."""
    out = []
    for m in range(start_ns // MIN_NS, end_ns // MIN_NS + 1):
        overlap = min(end_ns, (m + 1) * MIN_NS) - max(start_ns, m * MIN_NS)
        if overlap > NS:
            out.append(m)
    return out


def uniqueness_weights(starts: Sequence[int], ends: Sequence[int]) -> np.ndarray:
    """P3.7 average uniqueness: c_m = kept rows whose span meets interval m by > 1 s; u_i = the mean of 1/c_m
    over the intervals span_i meets by > 1 s; raw (no renormalisation). READING E33:L15 (W-SUM): the mean is
    math.fsum(1/c_m) / n (correctly rounded, order-free); only kept rows of the same label and date enter c_m."""
    sets = [interval_set(int(a), int(e)) for a, e in zip(starts, ends, strict=True)]
    count: dict[int, int] = {}
    for s in sets:
        for m in s:
            count[m] = count.get(m, 0) + 1
    w = np.empty(len(sets), dtype=np.float64)
    for i, s in enumerate(sets):
        if not s:
            raise LabelError("a span meets no one-minute interval by more than one second")
        w[i] = math.fsum(1.0 / count[m] for m in s) / len(s)
    return w


def mid_move(hist: BookHistory, t: int, h: int) -> float:
    """Reported only (P6.2), never used by P8: M_ZL(t + L + h) - M_ZL(t + L) in ZL ticks; TB labels use the
    vertical h; NaN when either mid is undefined. Exact: (S2 - S1) / 2 with S = bid_1 + ask_1 integer ticks.
    READING LabelCoder-2: each mid is M_ZL as protocol 0.3 defines it (the as-of update, good or bad; undefined
    when that update is bad, one-sided, crossed or locked), not the mid of the last good update before a bad one
    (INTERFACE36 3.2's "last good update" wording; the protocol governs, difference reported)."""
    k1 = hist.asof(t + L_NS)
    k2 = hist.asof(t + L_NS + h * MIN_NS)
    if k1 < 0 or k2 < 0 or not (hist.mid_ok[k1] and hist.mid_ok[k2]):
        return math.nan
    return float(int(hist.s2[k2]) - int(hist.s2[k1])) / 2.0


# ---------------------------------------------------------------------------------------- one label --
def empty_table(t_ns: np.ndarray, idx: np.ndarray) -> dict[str, np.ndarray]:
    """[quote removed: 16 words]"""
    n = len(idx)
    cols: dict[str, np.ndarray] = {
        "i": idx.astype(np.int16),
        "t_ns": np.asarray(t_ns, dtype=np.int64),
        "entry_ok": np.zeros(n, bool),
        "row_ok": np.zeros(n, bool),
        "y": np.zeros(n, np.int8),
        "n_long": np.full(n, np.nan),
        "n_short": np.full(n, np.nan),
        "w": np.full(n, np.nan),
        "span_end_ns": np.full(n, -1, np.int64),
    }
    for s in ("long", "short"):
        cols[f"{s}_made"] = np.zeros(n, bool)
        cols[f"{s}_net"] = np.full(n, np.nan)
        cols[f"{s}_entry_ns"] = np.full(n, -1, np.int64)
        cols[f"{s}_exit_ns"] = np.full(n, -1, np.int64)
        cols[f"{s}_flags"] = np.zeros(n, np.int16)
    cols["mid_move"] = np.full(n, np.nan)
    return cols


def compute_label(
    hist: BookHistory | None, day: DayInputs, label: str
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """The INTERFACE36 3.2 table of one (label, date) and its exclusion counts (counts only). ``hist`` may be
    None only on an excluded date (every flag is false; mid_move is then NaN). READING E33:L19 (MIDMOVE-EXCL):
    mid_move is filled for every grid minute whenever a book history is given, excluded dates included."""
    kind, h = LABELS[label]
    idx = grid(h)
    n = len(idx)
    t_ns = day.t0_ns + idx * MIN_NS
    cols = empty_table(t_ns, idx)
    if hist is not None:
        cols["mid_move"] = np.array([mid_move(hist, int(x), h) for x in t_ns], dtype=np.float64)
    if not day.excluded and hist is None:
        raise ValueError("a non-excluded date needs the book history")
    any_fail = dict.fromkeys(ALL_RULES, 0)
    first_fail = dict.fromkeys(ALL_RULES, 0)
    crossed_at_t = 0
    b = barrier_half_width(day.sigma_zl, h) if kind == "TB" and not day.excluded else None
    for r in range(n):
        t = int(t_ns[r])
        fails = entry_rule_fails(hist, day, h, t)
        for k, v in fails.items():
            any_fail[k] += int(v)
        first = next((k for k in ENTRY_RULES if fails[k]), "")
        if not day.excluded:
            k_t = hist.asof(t)  # type: ignore[union-attr]
            crossed_at_t += int(k_t >= 0 and hist.both_ok[k_t] and not hist.mid_ok[k_t])  # type: ignore[union-attr]
        if first:
            first_fail[first] += 1
            continue
        cols["entry_ok"][r] = True
        for side in (LONG, SHORT):
            o = simulate_side(hist, day, kind, h, t, side, b)  # type: ignore[arg-type]
            s = SIDE_NAMES[side]
            cols[f"{s}_made"][r] = o.made
            cols[f"{s}_net"][r] = o.net
            cols[f"{s}_entry_ns"][r] = o.entry_ns
            cols[f"{s}_exit_ns"][r] = o.exit_ns
            cols[f"{s}_flags"][r] = o.flags
        row_fail = tb_row_rule_fail(day, h, t) if kind == "TB" else ""
        lab = _row_removed(row_fail) if row_fail else label_row(hist, kind, h, t, b)  # type: ignore[arg-type]
        if not lab.ok:
            any_fail[lab.fail] += 1
            first_fail[lab.fail] += 1
            continue
        cols["row_ok"][r] = True
        cols["y"][r] = lab.y
        cols["n_long"][r] = lab.n_long
        cols["n_short"][r] = lab.n_short
        cols["span_end_ns"][r] = lab.span_end_ns
    keep = cols["row_ok"]
    if np.any(keep):
        cols["w"][keep] = uniqueness_weights(t_ns[keep], cols["span_end_ns"][keep])
    check_invariants(cols)
    violations = span_violations(cols, hist, day, label)
    if violations:
        raise LabelError(f"{day.date} {label}: {violations} kept rows violate LT2")
    excl = _exclusion_report(cols, day, label, any_fail, first_fail, crossed_at_t, hist, b)
    return cols, excl


def _exclusion_report(
    cols: Mapping[str, np.ndarray],
    day: DayInputs,
    label: str,
    any_fail: Mapping[str, int],
    first_fail: Mapping[str, int],
    crossed_at_t: int,
    hist: BookHistory | None,
    b: float | None,
) -> dict[str, Any]:
    """[quote removed: 18 words]"""
    kind, h = LABELS[label]
    return {
        "date": day.date,
        "label": label,
        "kind": kind,
        "h": h,
        "grid_minutes": int(len(cols["i"])),
        "entry_ok_minutes": int(cols["entry_ok"].sum()),
        "rows_kept": int(cols["row_ok"].sum()),
        "excluded_date": bool(day.excluded),
        "limits_none": day.limits is None,
        "releases_on_date": len(day.releases),
        "sigma_zl": (None if day.sigma_zl is None else float(day.sigma_zl)) if kind == "TB" else None,
        "barrier_half_width_ticks": b,
        "rows_removed_by_rule": dict(any_fail),
        "rows_removed_first_rule": dict(first_fail),
        "entry_minutes_removed_by_rule": {k: int(any_fail[k]) for k in ENTRY_RULES},
        "entry_minutes_removed_first_rule": {k: int(first_fail[k]) for k in ENTRY_RULES},
        "note": "rows_removed_by_rule counts each rule where it can be evaluated (entry rules on every grid "
        "[quote removed: 17 words]"
        "r5_locked_span only on minutes that pass the entry rules, in that order); *_first_rule attributes "
        "[quote removed: 17 words]"
        "p37_mid_t, tb_m0, r5_locked_span. Under ruling R-B3-D2 r5_book_at_t fails whenever M_ZL(t) is "
        "[quote removed: 18 words]"
        "book_crossed_or_locked_at_t), so p37_mid_t cannot fire. Counts only: no label value, class share, "
        "net or mean (RULES36 rule 4).",
        "book_crossed_or_locked_at_t": int(crossed_at_t),
        "lt2_span_violations": 0,
        "made_counts": {s: int(cols[f"{s}_made"].sum()) for s in ("long", "short")},
        "flag_counts": {s: flag_counts(cols[f"{s}_flags"]) for s in ("long", "short")},
        "book_stats": dict(hist.stats) if hist is not None else {},
    }


def span_violations(
    cols: Mapping[str, np.ndarray], hist: BookHistory | None, day: DayInputs, label: str
) -> int:
    """LT2 (P4.1): re-check every kept row from the table's own t_ns and span_end_ns: t a minute of G_h(D);
    the span inside [08:35:00, 13:13:00] on D; clear of every release window; no book update in
    [t, max(t + L + h, span_end)] (FH) or [t, t + 2L + h] (TB, READING E33:R-L10) lacking a side or marked bad;
    M_ZL(t) defined and not within 2% of a price limit; D not excluded; FH spans end at t + L + h exactly, TB
    spans in (t + L, t + 2L + h]. One ZL front holds by construction (the history holds the front's updates
    only). Returns the number of violating rows (must be 0)."""
    kind, h = LABELS[label]
    bad = 0
    for r in np.flatnonzero(cols["row_ok"]):
        t, e = int(cols["t_ns"][r]), int(cols["span_end_ns"][r])
        poss = tb_row_end(h, t) if kind == "TB" else t + L_NS + h * MIN_NS
        hi = max(poss, e)
        on_grid = (t - day.t0_ns) % MIN_NS == 0 and 0 <= (t - day.t0_ns) // MIN_NS <= LAST_GRID_OFFSET - h
        if kind == "FH":
            end_ok = e == t + L_NS + h * MIN_NS
        else:
            end_ok = t + L_NS < e <= tb_row_end(h, t)
        if (
            day.excluded
            or hist is None
            or not on_grid
            or not end_ok
            or t < day.t0_ns
            or hi > day.close_ns
            or release_hit(t, hi, day.releases)
            or hist.any_not_both_ok(t, hi)
            or not hist.mid_defined_at(t)
            or (day.limits is not None and near_limit(hist, hist.asof(t), day))
        ):
            bad += 1
    return bad


def flag_counts(flags: np.ndarray) -> dict[str, int]:
    """Counts of each s_flags bit."""
    f = np.asarray(flags).astype(np.int64)
    return {name: int(np.count_nonzero(f & bit)) for bit, name in FLAG_NAMES.items()}


def check_invariants(cols: Mapping[str, np.ndarray]) -> None:
    """Schema invariants (INTERFACE36 3.2); raises LabelError. Compares values only for equality (RULES36 4)."""
    row, ent = cols["row_ok"], cols["entry_ok"]
    if np.any(row & ~ent):
        raise LabelError("a row is kept at a minute whose entry rules fail")
    if (
        np.any(cols["y"][~row] != 0)
        or np.any(~np.isnan(cols["n_long"][~row]))
        or np.any(~np.isnan(cols["n_short"][~row]))
        or np.any(cols["span_end_ns"][~row] != -1)
        or np.any(~np.isnan(cols["w"][~row]))
    ):
        raise LabelError("non-row minutes must carry y = 0, NaN nets and weights, span_end -1")
    if (
        np.any(np.isnan(cols["n_long"][row]))
        or np.any(np.isnan(cols["n_short"][row]))
        or np.any(np.isnan(cols["w"][row]))
        or np.any(cols["span_end_ns"][row] <= cols["t_ns"][row])
        or not np.all(np.isin(cols["y"][row], (-1, 0, 1)))
    ):
        raise LabelError("[quote removed: 20 words]")
    for s, name in ((LONG, "long"), (SHORT, "short")):
        _check_side(cols, row, ent, s, name)


def _check_side(cols: Mapping[str, np.ndarray], row: np.ndarray, ent: np.ndarray, s: int, name: str) -> None:
    made = cols[f"{name}_made"]
    flags = cols[f"{name}_flags"].astype(np.int64)
    net = cols[f"{name}_net"]
    e_ns, x_ns = cols[f"{name}_entry_ns"], cols[f"{name}_exit_ns"]
    if np.any(made & ~ent) or np.any(flags[~ent] != 0):
        raise LabelError("a trade or a flag at a minute whose entry rules fail")
    if np.any(np.isnan(net[made])) or np.any(~np.isnan(net[~made])):
        raise LabelError("s_net must be set exactly where s_made")
    if np.any(e_ns[~made] != -1) or np.any(x_ns[~made] != -1):
        raise LabelError("fill times must be -1 where no trade is made")
    if np.any(e_ns[made] < cols["t_ns"][made] + L_NS) or np.any(x_ns[made] < e_ns[made]):
        raise LabelError("an entry fills before t + L or an exit before its entry")
    not_made_bits = FLAG_ENTRY_NOT_MADE | FLAG_TB_NOT_MADE
    if np.any((flags[made] & not_made_bits) != 0) or np.any((flags[ent & ~made] & not_made_bits) == 0):
        raise LabelError("not-made flags must be set exactly on entry minutes without a trade")
    nofb = row & ((flags & (FLAG_ENTRY_FALLBACK | FLAG_EXIT_FALLBACK)) == 0)
    nlab = cols["n_long"] if s == LONG else cols["n_short"]
    if np.any(~made[nofb]) or not np.array_equal(net[nofb], nlab[nofb]):
        raise LabelError(f"invariant s_net == n_s failed for {name} (row_ok, no fallback)")
