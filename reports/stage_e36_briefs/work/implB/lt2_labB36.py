"""LT2 (E.32 P4.1 via ZL v1.1 P4.1) for implementation B's label tables: "for every row the span
lies in [08:35, 13:13] on D, on one ZL front, clear of P3.6 ... Violations must be 0."

A brute-force recheck, built differently from labB36's vectorised masks: Python bisect for every
as-of index, a direct scan of the updates inside each span (no prefix counts), exact Fraction
arithmetic for the limit band, and the entry rules rechecked on every entry_ok minute. Returns
violation counts only (RULES36 rule 4). The "no feature window reaches past t" half of LT2
belongs to the feature builders.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import time
from fractions import Fraction

import numpy as np

from labB36 import L_NS, LABELS, MIN_NS, DayContext, Updates, ct_ns

OPEN, CLOSE = time(8, 35), time(13, 13)
RELEASE_BEFORE, RELEASE_AFTER = 2 * MIN_NS, 30 * MIN_NS


def _mid_defined(u: Updates, j: int) -> bool:
    return (j >= 0 and bool(u.has_bid[j]) and bool(u.has_ask[j]) and not bool(u.bad[j])
            and int(u.bid[j]) < int(u.ask[j]))


def _near_limit(u: Updates, j: int, limits: tuple[int, int]) -> bool:
    hl, ll = Fraction(int(limits[0])), Fraction(int(limits[1]))
    c = (hl + ll) / 2
    m = Fraction(int(u.bid[j]) + int(u.ask[j]), 2)
    return m >= hl - c / 50 or m <= ll + c / 50  # 0.02 c = c / 50


def _release(t: int, end: int, releases: tuple[int, ...]) -> bool:
    return any(t <= r + RELEASE_AFTER and end >= r - RELEASE_BEFORE for r in releases)


def lt2_violations(u: Updates, ctx: DayContext, label: str,
                   cols: dict[str, np.ndarray]) -> dict[str, int]:
    kind, h = LABELS[label]
    v: Counter[str] = Counter()
    times = u.t.tolist()
    bothq = (np.asarray(u.has_bid) & np.asarray(u.has_ask) & ~np.asarray(u.bad))
    open_ns, close_ns = ct_ns(ctx.day, OPEN), ct_ns(ctx.day, CLOSE)
    t_ns = cols["t_ns"].tolist()
    for k in np.flatnonzero(cols["row_ok"]).tolist():
        t = t_ns[k]
        poss = t + L_NS + h * MIN_NS + (L_NS if kind == "TB" else 0)
        real = int(cols["span_end_ns"][k])
        if t < open_ns:
            v["row_starts_before_0835"] += 1
        if poss > close_ns or real > close_ns:
            v["row_ends_after_1313"] += 1
        if not t + L_NS < real <= poss:
            v["row_realised_span_outside_possible"] += 1
        if ctx.excluded:
            v["row_on_excluded_date"] += 1
        if _release(t, poss, ctx.releases_ns):
            v["row_meets_release_window"] += 1
        j = bisect_right(times, t) - 1
        if not _mid_defined(u, j):
            v["row_without_mid_at_t"] += 1
        elif ctx.limits is not None and _near_limit(u, j, ctx.limits):
            v["row_near_limit"] += 1
        a, b = bisect_left(times, t), bisect_right(times, poss)
        if b > a and not bool(bothq[a:b].all()):
            v["row_span_has_one_sided_or_bad_update"] += 1
        if kind == "TB" and not _mid_defined(u, bisect_right(times, t + L_NS) - 1):
            v["tb_row_without_anchor"] += 1
        if int(cols["y"][k]) not in (-1, 0, 1) or np.isnan(cols["w"][k]):
            v["row_fields_missing"] += 1
    for k in np.flatnonzero(cols["entry_ok"]).tolist():
        t = t_ns[k]
        end = t + L_NS + h * MIN_NS
        j = bisect_right(times, t) - 1
        bad_entry = (t < open_ns or end > close_ns or ctx.excluded
                     or _release(t, end, ctx.releases_ns) or not _mid_defined(u, j)
                     or (ctx.limits is not None and _near_limit(u, j, ctx.limits)))
        if bad_entry:
            v["entry_minute_breaks_entry_rules"] += 1
    not_entry = ~cols["entry_ok"]
    for s in ("long", "short"):
        if bool(np.any(not_entry & (cols[f"{s}_made"] | (cols[f"{s}_flags"] != 0)))):
            v[f"{s}_filled_off_entry"] += 1
        made = cols[f"{s}_made"]
        e, x = cols[f"{s}_entry_ns"], cols[f"{s}_exit_ns"]
        if bool(np.any(made & ~((e > cols["t_ns"]) & (x > e)))):
            v[f"{s}_fill_times_out_of_order"] += 1
    return dict(v)
