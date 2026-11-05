"""Hand values of the E.36 labels on planted price paths (P4.2 "labels on planted price paths equal hand values").

The input is a planted window's steps (absolute times, ZL tick prices, bad marks) as synth_streams36 wrote them in
the date's info json: inside the window those steps are the only price-changing book updates (keep-alive updates
change sizes only and are good), so every label whose span lies inside the window is a function of the steps. The
code below is written from protocol v1.1 P3.2-P3.7 and E.32 P3.2-P3.4 with the inherited readings named inline; it
imports neither builder. Scope (stated): rows whose whole span [t, t + 2L + h] (TB) or [t, t + L + h] (FH) lies
inside the window, plus LP3's exits up to 13:20; TB side outcomes are checked only where no entry fallback fired.
Not computed: w (it depends on every row of the date)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

NS = 1_000_000_000
MIN_NS = 60 * NS
MS = 1_000_000
L_NS = NS
FEE = 0.880
LABELS = {"F15": ("FH", 15), "F30": ("FH", 30), "F60": ("FH", 60), "T15": ("TB", 15), "T30": ("TB", 30)}
FL_ENTRY_FB, FL_EXIT_FB, FL_EXIT_LIMIT, FL_EXIT_LAST, FL_NOT_MADE, FL_TB_NOT_MADE = 1, 2, 4, 8, 16, 32


@dataclass(frozen=True)
class State:
    ts: int
    bid: int | None
    ask: int | None
    bad: bool

    @property
    def two_sided(self) -> bool:
        return self.bid is not None and self.ask is not None

    @property
    def mid2(self) -> int | None:
        """[quote removed: 18 words]"""
        if self.bad or not self.two_sided or not self.bid < self.ask:
            return None
        return self.bid + self.ask


class Path:
    def __init__(self, steps: list[dict]) -> None:
        self.s = [State(int(x["ts"]), x["bid"], x["ask"], bool(x["bad"])) for x in steps]
        self.lo = self.s[0].ts

    def asof(self, u: int) -> State:
        """[quote removed: 21 words]"""
        if u < self.lo:
            raise ValueError("instant before the planted window")
        k = max(j for j, st in enumerate(self.s) if st.ts <= u)
        return self.s[k]

    def updates(self, lo: int, hi: int, lo_open: bool = True) -> list[State]:
        return [st for st in self.s if (st.ts > lo if lo_open else st.ts >= lo) and st.ts <= hi]


def near_limit(mid2: int, limits: tuple[int, int] | None) -> bool:
    """[quote removed: 27 words]"""
    if limits is None:
        return False
    hl, ll = limits
    m = Fraction(mid2, 2)
    band = Fraction(2, 100) * Fraction(hl + ll, 2)
    return m >= hl - band or m <= ll + band


@dataclass
class Side:
    made: bool = False
    net: float = math.nan
    entry_ns: int = -1
    exit_ns: int = -1
    flags: int = 0


def _fill(path: Path, u: int, buy: bool, stop: int) -> tuple[int | None, int | None, bool]:
    """P3.2: a market order at u fills at the needed touch as of u if that side exists and the update is not bad,
    else at the first later update (ts_recv < stop) where it does (fallback). Returns (price, fill time, fallback);
    price None when no such update exists before stop. READING E33:L08: the fill time is u without a fallback, the
    fallback update's ts_recv otherwise."""
    st = path.asof(u)
    px = st.ask if buy else st.bid
    if px is not None and not st.bad:
        return px, u, False
    for nx in path.updates(u, stop - 1):
        p2 = nx.ask if buy else nx.bid
        if p2 is not None and not nx.bad:
            return p2, nx.ts, True
    return None, None, True


def _exit(path: Path, u: int, buy: bool, session_end: int, limits: tuple[int, int] | None) -> tuple[float, int, int]:
    """Exit at u with the P3.2 fallback; no update before 13:20:00 -> marked at the limit on the blocked side
    (long exit: LL; short exit: HL; flags 2|4), or with no limits at the last valid touch on that side before it
    emptied or went bad (flags 2|8). READING E33:L07: a marked exit's time is 13:20:00 CT."""
    px, ts, fb = _fill(path, u, buy, session_end)
    if px is not None:
        return float(px), ts, (FL_EXIT_FB if fb else 0)
    if limits is not None:
        return float(limits[0] if buy else limits[1]), session_end, FL_EXIT_FB | FL_EXIT_LIMIT
    last = None
    for st in path.s:
        if st.ts > u:
            break
        p2 = st.ask if buy else st.bid
        if p2 is not None and not st.bad:
            last = p2
    if last is None:
        raise ValueError("no valid touch before the exit")
    return float(last), session_end, FL_EXIT_FB | FL_EXIT_LAST


def hand_row(path: Path, label: str, t: int, *, sigma: float | None, limits: tuple[int, int] | None,
             session_end: int, release_hit: bool = False) -> dict:
    """[quote removed: 19 words]"""
    kind, h = LABELS[label]
    H = h * MIN_NS
    at_t = path.asof(t)
    m_t = at_t.mid2
    # entry rules (P3.6 first paragraph): book at t two-sided and not bad; READING E33:R-B3-D2: M_ZL(t) defined;
    # rule 5 limit part at t; rule 3 on the possible span [t, t + L + h]
    entry_ok = at_t.two_sided and not at_t.bad and m_t is not None and not near_limit(m_t, limits) \
        and not release_hit
    out = {"entry_ok": entry_ok, "row_ok": False, "y": 0, "n_long": math.nan, "n_short": math.nan,
           "span_end_ns": -1}
    m1, m2 = path.asof(t + L_NS).mid2, path.asof(t + L_NS + H).mid2
    out["mid_move"] = (m2 - m1) / 2 if m1 is not None and m2 is not None else math.nan
    b = None if sigma is None or sigma <= 0 else 1.0 * sigma * math.sqrt(h)
    # row rule 5 (locked part, READING E33:L03 literal: a missing side or a bad mark; crossed/locked allowed) over
    # the span updates; TB rows use the whole possible span [t, t + 2L + h] (READING E33:R-L10)
    span_hi = t + L_NS + H if kind == "FH" else t + 2 * L_NS + H
    span_ok = all(st.two_sided and not st.bad for st in path.updates(t, span_hi))
    row_base = entry_ok and span_ok and m_t is not None
    if kind == "FH":
        a_in, b_in = path.asof(t + L_NS), path.asof(t + L_NS + H)
        if row_base:
            n_long = b_in.bid - a_in.ask - FEE
            n_short = a_in.bid - b_in.ask - FEE
            assert not (n_long > 0 and n_short > 0)
            cls = 1 if n_long > 0 else (-1 if n_short > 0 else 0)
            out.update(row_ok=True, y=cls, n_long=n_long, n_short=n_short, span_end_ns=t + L_NS + H)
    else:
        m0 = path.asof(t + L_NS).mid2
        if row_base and m0 is not None and b is not None:  # READING E33:L04: m0 undefined -> row removed
            tau, cls = _tb_tau(path, m0, t + L_NS, H, b)
            a_in, b_ex = path.asof(t + L_NS), path.asof(tau + L_NS)
            n_long = b_ex.bid - a_in.ask - FEE
            n_short = a_in.bid - b_ex.ask - FEE
            out.update(row_ok=True, y=cls, n_long=n_long, n_short=n_short, span_end_ns=tau + L_NS)
    if not entry_ok:
        for s in ("long", "short"):
            out.update({f"{s}_made": False, f"{s}_net": math.nan, f"{s}_entry_ns": -1, f"{s}_exit_ns": -1,
                        f"{s}_flags": 0})
        return out
    for s, buy_in in (("long", True), ("short", False)):
        side = Side()
        stop = t + H if kind == "FH" else t + L_NS + H  # READING E33:L05 (planned exit bounds the fallback)
        px_in, ts_in, fb_in = _fill(path, t + L_NS, buy_in, stop)
        if px_in is None:
            side.flags = FL_ENTRY_FB | FL_NOT_MADE
            out.update({f"{s}_made": False, f"{s}_net": math.nan, f"{s}_entry_ns": -1, f"{s}_exit_ns": -1,
                        f"{s}_flags": side.flags})
            continue
        side.flags |= FL_ENTRY_FB if fb_in else 0
        if kind == "FH":
            u_exit = t + L_NS + H
        else:
            m0s = path.asof(ts_in).mid2  # P3.2: m0 = M_ZL as of the entry fill update
            if fb_in or b is None:
                out.update({f"{s}_made": None})  # out of the oracle's scope (TB with an entry fallback)
                continue
            if m0s is None:
                out.update({f"{s}_made": False, f"{s}_net": math.nan, f"{s}_entry_ns": -1, f"{s}_exit_ns": -1,
                            f"{s}_flags": FL_TB_NOT_MADE})
                continue
            tau_s, _ = _tb_tau(path, m0s, t + L_NS, H, b)
            u_exit = tau_s + L_NS
        px_out, ts_out, fl_out = _exit(path, u_exit, not buy_in, session_end, limits)
        net = (px_out - px_in - FEE) if buy_in else (px_in - px_out - FEE)
        side = Side(True, net, ts_in, ts_out, side.flags | fl_out)
        out.update({f"{s}_made": True, f"{s}_net": side.net, f"{s}_entry_ns": side.entry_ns,
                    f"{s}_exit_ns": side.exit_ns, f"{s}_flags": side.flags})
    return out


def _tb_tau(path: Path, m0: int, start: int, H: int, b: float) -> tuple[int, int]:
    """P3.4: the first update in (start, start + h] whose defined mid reaches m0 +- b (undefined mids ignored;
    READING E33:L09 update order; READING E33:L10 integer test (S - S0) >= 2b); else the vertical barrier."""
    for st in path.updates(start, start + H):
        s2 = st.mid2
        if s2 is None:
            continue
        if s2 - m0 >= 2 * b:
            return st.ts, 1
        if m0 - s2 >= 2 * b:
            return st.ts, -1
    return start + H, 0


def rows_in_window(window: dict, label: str, t0: int, n_grid: int) -> list[int]:
    """Grid indices i whose decision time and whole possible span lie inside the window (TB: [t, t + 2L + h]),
    for LP3 also those whose exit may fall back to 13:20 (the window runs to 13:26)."""
    kind, h = LABELS[label]
    lo, hi = int(window["lo"]), int(window["hi"])
    out = []
    for i in range(n_grid):
        t = t0 + i * MIN_NS
        end = t + 2 * L_NS + h * MIN_NS
        if t >= lo and end < hi:
            out.append(i)
    return out
