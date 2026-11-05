"""E.36 implementation B (Coder-B, LabelCoder2): labels, sampling, exclusions, weights and the
per-side simulated outcomes of P3 of the ZL discovery protocol v1.1
(reports/stage_e34_zl_protocol_v1.1.md, sha256 4c37e4b7...; P3 inherits E.32 P3.2-P3.8, sha256
c4ffb9d7..., after the P0.4 mirror substitutions), written from the protocol text in a vectorised
style: every "as of" is one ``searchsorted(..., side="right") - 1`` over the update times, prices
are integer ZL ticks, the fee f = 0.880 is subtracted once, and first passages are array scans.

Pure functions only (no I/O). labB36_book builds the update arrays from MBP-1 records (P1.2 drops,
0.3 book), labB36_cal the date context (fronts, P1.4, P3.6 rules 3 and 5), build_labB36 writes the
INTERFACE36 3.2 tables. Readings: ``# READING E33:<id>`` (E.33 rulings inherited under INTERFACE36
section 0) and ``# READING LabelCoder2-<n>`` (logged in reports/stage_e36_briefs/work/
LabelCoder2_readings.md).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo

import numpy as np

CT = ZoneInfo("America/Chicago")
NS = 1_000_000_000
MIN_NS = 60 * NS
L_NS = NS  # latency L = 1.000 s (0.3, selection variant)
FEE = 0.880  # f, ZL ticks per round trip (0.3: Topstep USD 5.28 / USD 6.00)
KAPPA = 1.0  # TB half-width multiplier (E.32 P3.4)
GRID_FIRST = time(8, 35)  # P1.3, rule 1
GRID_LAST_PLUS_H = 277  # G_h(D) = {i : 0 <= i <= 277 - h} (INTERFACE36 2; LT13: 278 - h minutes)
SPAN_END_LIMIT = time(13, 13)  # rule 2
EXIT_DEADLINE = time(13, 20)  # E.32 P3.2: an exit with no valid update before 13:20:00 is marked
RELEASE_BEFORE_NS = 2 * MIN_NS  # rule 3: [R - 2 min, R + 30 min]
RELEASE_AFTER_NS = 30 * MIN_NS
N_SLOTS = 300  # 1-minute intervals counted from 08:35 (P3.7 weights)
_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)

LABELS: dict[str, tuple[str, int]] = {
    "F15": ("FH", 15), "F30": ("FH", 30), "F60": ("FH", 60),
    "T15": ("TB", 15), "T30": ("TB", 30),
}
SIDES = ("long", "short")

# s_flags bits (INTERFACE36 3.2)
FL_ENTRY_FALLBACK = 1
FL_EXIT_FALLBACK = 2
FL_EXIT_LIMIT = 4
FL_EXIT_LAST_TOUCH = 8
FL_ENTRY_NOT_MADE = 16
FL_TB_NOT_MADE = 32
FLAG_NAMES = {FL_ENTRY_FALLBACK: "entry_fallback", FL_EXIT_FALLBACK: "exit_fallback",
              FL_EXIT_LIMIT: "exit_limit_mark", FL_EXIT_LAST_TOUCH: "exit_last_touch_mark",
              FL_ENTRY_NOT_MADE: "entry_not_made", FL_TB_NOT_MADE: "tb_entry_not_made"}

ENTRY_RULES = ("p14_excluded", "r1_open", "r2_close", "r3_release", "book_t", "mid_t",
               "r5_limit")
ROW_ONLY_RULES = ("span_row", "r5_row", "label_undef")
ROW_RULES = ENTRY_RULES + ROW_ONLY_RULES

COLUMNS = ("i", "t_ns", "entry_ok", "row_ok", "y", "n_long", "n_short", "w", "span_end_ns",
           "long_made", "long_net", "long_entry_ns", "long_exit_ns", "long_flags",
           "short_made", "short_net", "short_entry_ns", "short_exit_ns", "short_flags",
           "mid_move")


class LabelStop(RuntimeError):
    """A condition the protocol says stops the label build (assertions, R-B3-D5)."""


def ct_ns(day: date, at: time) -> int:
    """UTC ns of wall-clock ``at`` (America/Chicago, DST-aware) on ``day``, exact integers."""
    delta = datetime.combine(day, at, tzinfo=CT) - _EPOCH
    return (delta.days * 86_400 + delta.seconds) * NS + delta.microseconds * 1_000


# ------------------------------------------------------------------ inputs ----
@dataclass(frozen=True)
class Updates:
    """The ZL front's book updates of one trade date in ts_recv order (0.3): one entry per record
    carrying F_LAST. t: int64 ts_recv; bid/ask: int64 touch prices in ZL ticks (0 where the side
    is missing); has_bid/has_ask: the side exists; bad: some record of the update's batch carries
    F_MAYBE_BAD_BOOK (the mark belongs to that update only)."""

    t: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    has_bid: np.ndarray
    has_ask: np.ndarray
    bad: np.ndarray

    def __post_init__(self) -> None:
        n = len(self.t)
        for name in ("bid", "ask", "has_bid", "has_ask", "bad"):
            if len(getattr(self, name)) != n:
                raise ValueError(f"Updates.{name} length differs from t")
        if n > 1 and bool(np.any(np.diff(np.asarray(self.t, dtype=np.int64)) < 0)):
            raise ValueError("Updates.t must be non-decreasing (ts_recv order, LT4)")


@dataclass(frozen=True)
class DayContext:
    """Date facts the rules need besides the book. limits: (HL, LL) in ZL ticks of the front's
    last definition with ts_recv <= 08:30 CT on D, or None (rule 5 skip case, reason in
    limit_skip); sigma_ticks: sigma_ZL(D) in ZL ticks or None."""

    day: date
    excluded: bool = False
    exclusion_reasons: tuple[str, ...] = ()
    releases_ns: tuple[int, ...] = ()
    limits: tuple[int, int] | None = None
    limit_skip: str = ""
    sigma_ticks: float | None = None


@dataclass(frozen=True)
class BookView:
    """Validity arrays and index helpers over one Updates (all vectorised, built once)."""

    n: int
    t: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    ok_bid: np.ndarray  # bid exists and update not bad: an executable sell price
    ok_ask: np.ndarray  # ask exists and update not bad: an executable buy price
    both: np.ndarray  # both sides and not bad (rule 5 row part; entry rule)
    mid_ok: np.ndarray  # both, not bad and bid < ask: M_ZL defined (0.3)
    s2: np.ndarray  # bid + ask = 2 x mid in ticks (int64; meaningful where mid_ok)
    not_both_cum: np.ndarray  # prefix count of updates failing ``both`` (length n + 1)
    next_ok_bid: np.ndarray  # smallest j >= k with ok_bid[j], n if none (length n + 1)
    next_ok_ask: np.ndarray
    prev_ok_bid: np.ndarray  # largest j <= k with ok_bid[j], -1 if none (length n)
    prev_ok_ask: np.ndarray


def _next_true(mask: np.ndarray) -> np.ndarray:
    n = len(mask)
    out = np.full(n + 1, n, dtype=np.int64)
    if n:
        idx = np.where(mask, np.arange(n, dtype=np.int64), n)
        out[:n] = np.minimum.accumulate(idx[::-1])[::-1]
    return out


def _prev_true(mask: np.ndarray) -> np.ndarray:
    n = len(mask)
    idx = np.where(mask, np.arange(n, dtype=np.int64), -1)
    return np.maximum.accumulate(idx) if n else idx.astype(np.int64)


def view(u: Updates) -> BookView:
    n = len(u.t)
    good = ~np.asarray(u.bad, dtype=bool)
    ok_bid = np.asarray(u.has_bid, dtype=bool) & good
    ok_ask = np.asarray(u.has_ask, dtype=bool) & good
    both = ok_bid & ok_ask
    bid = np.asarray(u.bid, dtype=np.int64)
    ask = np.asarray(u.ask, dtype=np.int64)
    cum = np.zeros(n + 1, dtype=np.int64)
    np.cumsum(~both, out=cum[1:])
    return BookView(n=n, t=np.asarray(u.t, dtype=np.int64), bid=bid, ask=ask, ok_bid=ok_bid,
                    ok_ask=ok_ask, both=both, mid_ok=both & (bid < ask), s2=bid + ask,
                    not_both_cum=cum, next_ok_bid=_next_true(ok_bid),
                    next_ok_ask=_next_true(ok_ask), prev_ok_bid=_prev_true(ok_bid),
                    prev_ok_ask=_prev_true(ok_ask))


def asof(times: np.ndarray, when: np.ndarray | int) -> np.ndarray:
    """Index of the last update with ts_recv <= when (-1 if none): "as of" (0.3). Updates that
    share a ts_recv keep record order; the last one is the state as of that instant.
    READING E33:L13 (every F_LAST record is an update)."""
    return np.searchsorted(times, when, side="right") - 1


def _take(arr: np.ndarray, idx: np.ndarray, fill: object) -> np.ndarray:
    """arr[idx] where 0 <= idx < len(arr), else ``fill`` (vectorised, safe on an empty arr)."""
    idx = np.asarray(idx, dtype=np.int64)
    if not len(arr):
        return np.full(len(idx), fill, dtype=arr.dtype)
    val = arr[np.clip(idx, 0, len(arr) - 1)]
    return np.where((idx >= 0) & (idx < len(arr)), val, np.asarray(fill, dtype=arr.dtype))


def grid(day: date, h: int) -> tuple[np.ndarray, np.ndarray]:
    """G_h(D): i = 0..277 - h and t_i = 08:35:00 CT + i minutes on D (LT13: built per date in
    CT; 08:35-13:12 never contains a DST change, so whole minutes added in UTC are CT minutes)."""
    i = np.arange(GRID_LAST_PLUS_H - h + 1, dtype=np.int64)
    return i, ct_ns(day, GRID_FIRST) + i * MIN_NS


def tb_two_b(sigma: float | None, h: int) -> float | None:
    """2 b(t), b = kappa x sigma_ZL(D) x sqrt(h) ticks (P3.4); None when sigma is undefined
    (None, not finite or not > 0)."""
    if sigma is None or not math.isfinite(float(sigma)) or float(sigma) <= 0.0:
        return None
    return 2.0 * (KAPPA * float(sigma) * math.sqrt(h))


# ------------------------------------------------------------------ rules ----
def possible_end(t: np.ndarray, kind: str, h: int) -> np.ndarray:
    """End of the row's whole possible span: FH t + L + h; TB t + 2L + h, every span a TB label
    can have (tau <= t + L + h, exit fill at tau + L). READING E33:R-L10 (d)."""
    end = t + L_NS + h * MIN_NS
    return end + L_NS if kind == "TB" else end


def release_hit(t: np.ndarray, end: np.ndarray, releases_ns: tuple[int, ...]) -> np.ndarray:
    """Rule 3: [t, end] intersects [R - 2 min, R + 30 min] for some R; closed at both ends.
    READING E33:L20 (LB-6)."""
    hit = np.zeros(len(t), dtype=bool)
    for r in releases_ns:
        hit |= (t <= int(r) + RELEASE_AFTER_NS) & (end >= int(r) - RELEASE_BEFORE_NS)
    return hit


def near_limit(s2: np.ndarray, limits: tuple[int, int]) -> np.ndarray:
    """Rule 5 limit proximity: M >= HL - 0.02 c or M <= LL + 0.02 c, c = (HL + LL)/2, M = s2/2.
    Times 100: 50 s2 >= 99 HL - LL, or 50 s2 <= 101 LL + HL; exact in integers.
    READING E33:L23 (LB-19)."""
    hl, ll = int(limits[0]), int(limits[1])
    m100 = 50 * np.asarray(s2, dtype=np.int64)
    return (m100 >= 99 * hl - ll) | (m100 <= 101 * ll + hl)


def rule_masks(bv: BookView, ctx: DayContext, kind: str, h: int,
               t: np.ndarray) -> dict[str, np.ndarray]:
    """Per-minute masks (True = the rule removes the minute). Entry rules are tested on the
    possible span [t, t + L + h] (P3.6 first paragraph); row-only rules on the row's whole
    possible span (READING E33:R-L10 (d))."""
    n = len(t)
    k_t = asof(bv.t, t)
    both_t = _take(bv.both, k_t, False)
    mid_t = _take(bv.mid_ok, k_t, False)
    entry_end = t + L_NS + h * MIN_NS
    row_end = possible_end(t, kind, h)
    close_ns = ct_ns(ctx.day, SPAN_END_LIMIT)
    r2_entry = entry_end > close_ns
    r3_entry = release_hit(t, entry_end, ctx.releases_ns)
    r2_row = row_end > close_ns
    r3_row = release_hit(t, row_end, ctx.releases_ns)
    if ctx.limits is not None:
        # READING E33:R-B3-D2: a minute without a defined M_ZL(t) is removed by mid_t already;
        # the proximity test is evaluated where M_ZL(t) is defined.
        r5_limit = mid_t & near_limit(_take(bv.s2, k_t, 0), ctx.limits)
    else:
        r5_limit = np.zeros(n, dtype=bool)  # rule 5 skip case (counted per date)
    # Rule 5 row part: an update with ts_recv in the closed [t, possible end] that lacks a side
    # or is bad (the state as of t is covered by mid_t). READING E33:L03 (LB-17).
    lo = np.searchsorted(bv.t, t, side="left")
    hi = np.searchsorted(bv.t, row_end, side="right")
    r5_row = (bv.not_both_cum[hi] - bv.not_both_cum[lo]) > 0
    if kind == "TB":  # no TB row without its anchor m0 = M_ZL(t + L). READING E33:L04 (LB-7)
        label_undef = ~_take(bv.mid_ok, asof(bv.t, t + L_NS), False)
    else:
        label_undef = np.zeros(n, dtype=bool)
    return {
        "p14_excluded": np.full(n, bool(ctx.excluded)),  # rule 4 (P1.4 exclusions)
        "r1_open": t < ct_ns(ctx.day, GRID_FIRST),
        "r2_close": r2_entry,
        "r3_release": r3_entry,
        "book_t": ~both_t,  # the ZL book at t lacks a side or is bad (P3.6 first paragraph)
        "mid_t": ~mid_t,  # M_ZL(t) undefined: P3.7 row rule; entry by READING E33:R-B3-D2
        "r5_limit": r5_limit,
        "span_row": (r2_row | r3_row) & ~(r2_entry | r3_entry),
        "r5_row": r5_row,
        "label_undef": label_undef,
    }


def combine(masks: dict[str, np.ndarray], names: tuple[str, ...]) -> np.ndarray:
    out = np.zeros(len(next(iter(masks.values()))), dtype=bool)
    for name in names:
        out |= masks[name]
    return out


# ------------------------------------------------------------------ labels ----
def fh_labels(bv: BookView, t: np.ndarray, h: int
              ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """P3.3 at rows t (as-of prices valid there by rules 5 and P3.7): N_long, N_short, y and the
    span end t + L + h. Integer tick differences first, f subtracted once."""
    k1 = asof(bv.t, t + L_NS)
    k2 = asof(bv.t, t + L_NS + h * MIN_NS)
    if len(t) and (int(k1.min()) < 0 or int(k2.min()) < 0):
        raise LabelStop("FH row without an as-of update (rules 5 / P3.7 violated)")
    n_long = (bv.bid[k2] - bv.ask[k1]).astype(np.float64) - FEE
    n_short = (bv.bid[k1] - bv.ask[k2]).astype(np.float64) - FEE
    y = np.where(n_long > 0, 1, np.where(n_short > 0, -1, 0)).astype(np.int8)
    return n_long, n_short, y, t + L_NS + h * MIN_NS


def first_passage(bv: BookView, lo: int, hi: int, s2_0: int, two_b: float
                  ) -> tuple[int, int, bool]:
    """P3.4 first touch over update indices [lo, hi) by an array scan: the first update with
    M_ZL defined and M - m0 >= b (+1) or <= -b (-1), tested as (s2 - s2_0) >= 2b on the
    2 x mid integers (exact; READING E33:L10). Undefined mids never trigger (E.32 P3.4). Returns
    (index, direction, same_ts_opposite) or (-1, 0, False). Opposite barriers at one ts_recv:
    the first in record order wins and the case is reported (READING E33:L09)."""
    if hi <= lo:
        return -1, 0, False
    diff = bv.s2[lo:hi] - int(s2_0)
    ok = bv.mid_ok[lo:hi]
    up = ok & (diff >= two_b)
    dn = ok & (diff <= -two_b)
    if bool(np.any(up & dn)):
        raise LabelStop("one update reached both barriers (b must be > 0; E.32 P3.4)")
    hits = np.flatnonzero(up | dn)
    if not len(hits):
        return -1, 0, False
    j = int(hits[0])
    direction = 1 if bool(up[j]) else -1
    same = hits[bv.t[lo + hits] == bv.t[lo + j]]
    opposite = dn[same] if direction > 0 else up[same]
    return lo + j, direction, bool(np.any(opposite))


def tb_labels(bv: BookView, t: np.ndarray, h: int, two_b: float
              ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    """P3.4 at rows t (M_ZL(t + L) defined): N_long^TB, N_short^TB, y^TB, the realised span end
    tau + L, and the count of same-ts_recv opposite touches."""
    n = len(t)
    k1 = asof(bv.t, t + L_NS)
    kend = asof(bv.t, t + L_NS + h * MIN_NS)
    tau = t + L_NS + h * MIN_NS  # vertical barrier unless a barrier update comes first
    y = np.zeros(n, dtype=np.int8)
    ties = 0
    for r in range(n):
        j, direction, tie = first_passage(bv, int(k1[r]) + 1, int(kend[r]) + 1,
                                          int(bv.s2[k1[r]]), two_b)
        if j >= 0:
            tau[r] = bv.t[j]
            y[r] = direction
        ties += int(tie)
    kx = asof(bv.t, tau + L_NS)
    n_long = (bv.bid[kx] - bv.ask[k1]).astype(np.float64) - FEE
    n_short = (bv.bid[k1] - bv.ask[kx]).astype(np.float64) - FEE
    return n_long, n_short, y, tau + L_NS, ties


def mid_move(bv: BookView, t: np.ndarray, h: int) -> np.ndarray:
    """INTERFACE36 3.2 (reported only, P6.2): M_ZL(t + L + h) - M_ZL(t + L) in ticks, both mids
    per 0.3 (as of each instant; undefined when that update is bad, one-sided or crossed); TB
    uses the vertical h; NaN when either mid is undefined. Every grid minute of every date.
    READING LabelCoder2-1; READING E33:L19 (b)."""
    ka = asof(bv.t, t + L_NS)
    kb = asof(bv.t, t + L_NS + h * MIN_NS)
    ok = _take(bv.mid_ok, ka, False) & _take(bv.mid_ok, kb, False)
    diff = (_take(bv.s2, kb, 0) - _take(bv.s2, ka, 0)).astype(np.float64) / 2.0
    return np.where(ok, diff, np.nan)


# ------------------------------------------------------------------ weights ----
def n_intervals(t: np.ndarray, span_end: np.ndarray) -> np.ndarray:
    """P3.7: intervals [t + k min, t + (k + 1) min) that [t, end] intersects by more than one
    second: k x 60 s < (end - t) - 1 s, so ceil(((end - t) - 1 s) / 60 s) (t on a minute mark).
    An FH span covers h intervals; a TB span ending at the vertical barrier, [t, t + h + 2L],
    covers h + 1. READING LabelCoder2-6."""
    x = (np.asarray(span_end, dtype=np.int64) - np.asarray(t, dtype=np.int64)) - NS
    if bool(np.any(x <= 0)):
        raise LabelStop("a span of at most one second has no interval (P3.7)")
    return (x + MIN_NS - 1) // MIN_NS


def uniqueness(i: np.ndarray, n_int: np.ndarray) -> np.ndarray:
    """P3.7 raw average uniqueness at 1-minute resolution: c_m by a difference array over the
    rows' intervals; u_i = fsum(1/c_m) / n_i over the row's intervals. Only row_ok rows are
    passed in. READING E33:L15 (LB-18)."""
    i = np.asarray(i, dtype=np.int64)
    n_int = np.asarray(n_int, dtype=np.int64)
    if len(i) and int((i + n_int).max()) > N_SLOTS:
        raise LabelStop("span beyond the weight slots")
    diff = np.zeros(N_SLOTS + 1, dtype=np.int64)
    np.add.at(diff, i, 1)
    np.add.at(diff, i + n_int, -1)
    c = np.cumsum(diff)[:N_SLOTS]
    inv = np.zeros(N_SLOTS, dtype=np.float64)
    inv[c > 0] = 1.0 / c[c > 0].astype(np.float64)
    out = np.empty(len(i), dtype=np.float64)
    for r, (a, m) in enumerate(zip(i.tolist(), n_int.tolist(), strict=True)):
        out[r] = math.fsum(inv[a:a + m].tolist()) / m
    return out


# ------------------------------------------------------------------ simulation ----
def simulate_side(bv: BookView, ctx: DayContext, kind: str, h: int, t: np.ndarray, side: str,
                  two_b: float | None) -> dict[str, np.ndarray]:
    """E.32 P3.2 executable fills with the fallback and P3.3 / P3.4 exits, one side, at the
    entry minutes t (vectorised; the TB barrier scan is per minute). A market buy decided at u
    fills at ask_1 as of u + L, a sell at bid_1 as of u + L, one contract."""
    n = len(t)
    out = {"made": np.zeros(n, dtype=bool), "net": np.full(n, np.nan),
           "entry_ns": np.full(n, -1, dtype=np.int64), "exit_ns": np.full(n, -1, dtype=np.int64),
           "flags": np.zeros(n, dtype=np.int64)}
    if n == 0:
        return out
    if bv.n == 0:
        raise LabelStop("entry minute on a date without book updates")
    is_long = side == "long"
    ok_e, nxt_e, px_e = ((bv.ok_ask, bv.next_ok_ask, bv.ask) if is_long
                         else (bv.ok_bid, bv.next_ok_bid, bv.bid))
    ok_x, nxt_x, prv_x, px_x = ((bv.ok_bid, bv.next_ok_bid, bv.prev_ok_bid, bv.bid) if is_long
                                else (bv.ok_ask, bv.next_ok_ask, bv.prev_ok_ask, bv.ask))
    flags = out["flags"]
    deadline = ct_ns(ctx.day, EXIT_DEADLINE)
    last = bv.n - 1

    # entry: the as-of state at t + L, else the first later valid update strictly before the
    # planned exit time (FH t + h, TB t + L + h). READING E33:L05 (LB-4), E33:L06 (LB-10).
    k1 = asof(bv.t, t + L_NS)
    normal = _take(ok_e, k1, False)
    jf = nxt_e[k1 + 1]
    planned = t + h * MIN_NS if kind == "FH" else t + L_NS + h * MIN_NS
    fb_ok = (jf <= last) & (bv.t[np.minimum(jf, last)] < planned)
    flags[~normal] |= FL_ENTRY_FALLBACK
    entered = normal | fb_ok
    flags[~entered] |= FL_ENTRY_NOT_MADE
    je = np.where(normal, k1, np.minimum(jf, last))
    # READING E33:L08 (LB-5): a normal fill is timed at u + L, a fallback fill at its update
    entry_ns = np.where(normal, t + L_NS, bv.t[je])

    if kind == "TB":
        if two_b is None:
            raise LabelStop("TB simulation without sigma_ZL(D) (READING E33:R-B3-D5)")
        # m0 = M_ZL as of the entry fill update; undefined there: entry not made (E.32 P3.2)
        tb_nm = entered & ~bv.mid_ok[je]
        flags[tb_nm] |= FL_TB_NOT_MADE
        entered &= ~tb_nm
        kend = asof(bv.t, t + L_NS + h * MIN_NS)
        xd = t + L_NS + h * MIN_NS  # vertical barrier: tau = t + L + h
        for r in np.flatnonzero(entered).tolist():
            # updates between the as-of(t + L) update and a fallback fill lack the entry side
            # or are bad, so M_ZL is undefined there and starting after je changes nothing.
            j, _d, _tie = first_passage(bv, int(je[r]) + 1, int(kend[r]) + 1,
                                        int(bv.s2[je[r]]), two_b)
            if j >= 0:
                xd[r] = bv.t[j]
    else:
        xd = t + h * MIN_NS  # FH: exit decided at t + h (E.32 P3.8)

    # exit: the as-of state at xd + L, else the first later valid update before 13:20:00,
    # else the limit mark (low limit for a long, high limit for a short), else the last valid
    # touch on that side. READING E33:L07 (LB-11): a marked exit is timed at 13:20:00.
    ux = xd + L_NS
    kx = asof(bv.t, ux)
    normal_x = _take(ok_x, kx, False)
    jx = nxt_x[kx + 1]
    fbx = (jx <= last) & (bv.t[np.minimum(jx, last)] < deadline)
    exit_px = np.zeros(n, dtype=np.int64)
    exit_ns = np.full(n, -1, dtype=np.int64)
    sel = entered & normal_x
    exit_px[sel], exit_ns[sel] = px_x[kx[sel]], ux[sel]
    sel = entered & ~normal_x & fbx
    exit_px[sel], exit_ns[sel] = px_x[jx[sel]], bv.t[jx[sel]]
    flags[entered & ~normal_x] |= FL_EXIT_FALLBACK
    mark = entered & ~normal_x & ~fbx
    if bool(np.any(mark)):
        if ctx.limits is not None:
            exit_px[mark] = int(ctx.limits[1]) if is_long else int(ctx.limits[0])
            flags[mark] |= FL_EXIT_LIMIT
        else:
            jp = _take(prv_x, kx, -1)[mark]
            if bool(np.any(jp < 0)):
                raise LabelStop("no valid touch on the exit side before the exit")
            exit_px[mark] = px_x[jp]
            flags[mark] |= FL_EXIT_LAST_TOUCH
        exit_ns[mark] = deadline

    entry_px = px_e[je]
    net = ((exit_px - entry_px) if is_long else (entry_px - exit_px)).astype(np.float64) - FEE
    out["made"] = entered
    out["net"] = np.where(entered, net, np.nan)
    out["entry_ns"] = np.where(entered, entry_ns, -1)
    out["exit_ns"] = np.where(entered, exit_ns, -1)
    return out


# ------------------------------------------------------------------ the table ----
def label_table(u: Updates, ctx: DayContext, label: str) -> tuple[dict[str, np.ndarray], dict]:
    """The INTERFACE36 3.2 columns for one (label, OOF date) and the date's counts (no label
    value, class share or net statistic: RULES36 rule 4)."""
    kind, h = LABELS[label]
    bv = view(u)
    i, t = grid(ctx.day, h)
    n = len(t)
    masks = rule_masks(bv, ctx, kind, h, t)
    entry_ok = ~combine(masks, ENTRY_RULES)
    row_ok = entry_ok & ~combine(masks, ROW_ONLY_RULES)
    two_b = None
    if kind == "TB" and not ctx.excluded:
        two_b = tb_two_b(ctx.sigma_ticks, h)
        if two_b is None:  # READING E33:R-B3-D5: sigma undefined on a kept date stops the build
            raise LabelStop(f"{ctx.day} {label}: sigma_ZL(D) undefined on a non-excluded date")

    y = np.zeros(n, dtype=np.int8)
    n_long = np.full(n, np.nan)
    n_short = np.full(n, np.nan)
    span_end = np.full(n, -1, dtype=np.int64)
    ties = 0
    rows = np.flatnonzero(row_ok)
    if len(rows):
        if kind == "FH":
            a, b, yy, end = fh_labels(bv, t[rows], h)
            both_pos = (a > 0) & (b > 0)
            if bool(np.any(both_pos)):  # P3.3: "the run stage asserts that both are never positive"
                where = i[rows][both_pos].tolist()[:5]
                raise LabelStop(f"{ctx.day} {label}: N_long and N_short both positive at i={where}")
        else:
            a, b, yy, end, ties = tb_labels(bv, t[rows], h, float(two_b))
        n_long[rows], n_short[rows], y[rows], span_end[rows] = a, b, yy, end
    w = np.full(n, np.nan)
    if len(rows):
        w[rows] = uniqueness(i[rows], n_intervals(t[rows], span_end[rows]))

    cols: dict[str, np.ndarray] = {
        "i": i.astype(np.int16), "t_ns": t.astype(np.int64), "entry_ok": entry_ok,
        "row_ok": row_ok, "y": y, "n_long": n_long, "n_short": n_short, "w": w,
        "span_end_ns": span_end}
    ent = np.flatnonzero(entry_ok)
    for s in SIDES:
        res = simulate_side(bv, ctx, kind, h, t[ent], s, two_b)
        made = np.zeros(n, dtype=bool)
        net = np.full(n, np.nan)
        e_ns = np.full(n, -1, dtype=np.int64)
        x_ns = np.full(n, -1, dtype=np.int64)
        fl = np.zeros(n, dtype=np.int16)
        made[ent], net[ent], e_ns[ent], x_ns[ent] = (res["made"], res["net"], res["entry_ns"],
                                                     res["exit_ns"])
        fl[ent] = res["flags"].astype(np.int16)
        cols.update({f"{s}_made": made, f"{s}_net": net, f"{s}_entry_ns": e_ns,
                     f"{s}_exit_ns": x_ns, f"{s}_flags": fl})
    cols["mid_move"] = mid_move(bv, t, h)
    check_invariants(cols)
    return ({c: cols[c] for c in COLUMNS},
            exclusion_counts(masks, cols, ctx, label, ties))


def check_invariants(cols: dict[str, np.ndarray]) -> None:
    """INTERFACE36 3.2: where row_ok and no fallback fired, s_net equals n_s exactly; row_ok
    implies entry_ok; a not-made entry carries a flag; nothing is filled off entry_ok."""
    row_ok, entry_ok = cols["row_ok"], cols["entry_ok"]
    if bool(np.any(row_ok & ~entry_ok)):
        raise LabelStop("row_ok without entry_ok")
    for s, lab in (("long", cols["n_long"]), ("short", cols["n_short"])):
        made, fl = cols[f"{s}_made"], cols[f"{s}_flags"]
        # rule 5's row part and P3.7 make every as-of state a row's fills use two-sided, not
        # bad (and, for TB, M_ZL(t + L) defined), so a kept row never needs a fallback
        if bool(np.any(row_ok & (~made | (fl != 0)))):
            raise LabelStop(f"{s}: a kept row needed a fallback or was not entered")
        clean = row_ok & made & (fl == 0)
        if bool(np.any(cols[f"{s}_net"][clean] != lab[clean])):
            raise LabelStop(f"{s}: simulated net differs from the label on a clean row")
        if bool(np.any(row_ok & ~made & (fl == 0))):
            raise LabelStop(f"{s}: an entry not made on a row carries no flag")
        if bool(np.any(~entry_ok & (made | (fl != 0)))):
            raise LabelStop(f"{s}: simulation filled outside entry_ok")


def exclusion_counts(masks: dict[str, np.ndarray], cols: dict[str, np.ndarray],
                     ctx: DayContext, label: str, ties: int) -> dict:
    """Counts only (RULES36 rule 4): minutes each rule removes (every failing rule, and the
    first failing rule in rule order, for entries and for rows), entry and row totals, and the
    simulation's flag bits per side. P3.6 last line."""
    n = len(cols["row_ok"])

    def first_fail(names: tuple[str, ...]) -> dict[str, int]:
        left = np.ones(n, dtype=bool)
        out: dict[str, int] = {}
        for name in names:
            hit = left & masks[name]
            out[name] = int(np.count_nonzero(hit))
            left &= ~hit
        return out

    sim: dict[str, dict[str, int]] = {}
    for s in SIDES:
        fl = cols[f"{s}_flags"].astype(np.int64)
        sim[s] = {"made": int(np.count_nonzero(cols[f"{s}_made"])),
                  **{name: int(np.count_nonzero(fl & bit)) for bit, name in FLAG_NAMES.items()},
                  "flags_zero_on_entry": int(np.count_nonzero(cols["entry_ok"] & (fl == 0)))}
    kind, h = LABELS[label]
    return {
        "date": ctx.day.isoformat(), "label": label, "kind": kind, "h": h,
        "grid_minutes": n, "excluded_date": bool(ctx.excluded),
        "exclusion_reasons": list(ctx.exclusion_reasons),
        "limits_present": ctx.limits is not None, "limit_skip_reason": ctx.limit_skip,
        "n_releases_on_date": len(ctx.releases_ns),
        "entry_minutes": int(np.count_nonzero(cols["entry_ok"])),
        "rows": int(np.count_nonzero(cols["row_ok"])),
        "removed_any_rule": {k: int(np.count_nonzero(masks[k])) for k in ROW_RULES},
        "removed_first_entry_rule": first_fail(ENTRY_RULES),
        "removed_first_row_rule": first_fail(ROW_RULES),
        "entry_rules": list(ENTRY_RULES), "row_only_rules": list(ROW_ONLY_RULES),
        "tb_same_ts_opposite_touches": int(ties),
        "mid_move_defined": int(np.count_nonzero(~np.isnan(cols["mid_move"]))),
        "sim": sim,
    }
