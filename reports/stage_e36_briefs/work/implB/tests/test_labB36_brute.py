"""A brute-force recomputation of every label-table column, written from P3 directly and built
unlike labB36: one Python loop per grid minute, bisect for every as-of index, the TB barrier
scanned over the literal window (t + L, t + L + h] from the first update after t + L (labB36
starts after the entry fill update), a direct scan of every update inside each span, Fraction
arithmetic for the limit band and the weights. Random synthetic books force entry and exit
fallbacks, limit and last-touch marks, transient one-sided, bad and crossed updates at a shared
ts_recv, locked states, limits near the price and release windows.
"""

from __future__ import annotations

import math
import sys
from bisect import bisect_left, bisect_right
from datetime import date, time
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import labB36 as lb  # noqa: E402

DAY = date(2022, 10, 10)
S = 1_000_000_000
MN = 60 * S
LAT = S
FEE = 0.880
NAN = float("nan")


def at(hh: int, mm: int, sec: float = 0.0) -> int:
    return lb.ct_ns(DAY, time(hh, mm)) + int(round(sec * S))


class Book:
    def __init__(self, u: lb.Updates) -> None:
        self.t = [int(x) for x in u.t]
        self.px = {"bid": [int(x) for x in u.bid], "ask": [int(x) for x in u.ask]}
        self.has = {"bid": [bool(x) for x in u.has_bid], "ask": [bool(x) for x in u.has_ask]}
        self.bad = [bool(x) for x in u.bad]

    def asof(self, x: int) -> int:
        return bisect_right(self.t, x) - 1

    def ok(self, j: int, side: str) -> bool:
        return 0 <= j < len(self.t) and self.has[side][j] and not self.bad[j]

    def both(self, j: int) -> bool:
        return self.ok(j, "bid") and self.ok(j, "ask")

    def mid_ok(self, j: int) -> bool:
        return self.both(j) and self.px["bid"][j] < self.px["ask"][j]

    def s2(self, j: int) -> int:
        return self.px["bid"][j] + self.px["ask"][j]


def barrier(bk: Book, start: int, end_ns: int, s0: int, two_b: float) -> tuple[int | None, int]:
    """[quote removed: 16 words]"""
    for k in range(start, len(bk.t)):
        if bk.t[k] > end_ns:
            break
        if bk.mid_ok(k):
            d = bk.s2(k) - s0
            if d >= two_b:
                return k, 1
            if d <= -two_b:
                return k, -1
    return None, 0


def simulate(bk: Book, c: lb.DayContext, kind: str, h: int, t: int, side: str) -> tuple:
    is_long = side == "long"
    e_side, x_side = ("ask", "bid") if is_long else ("bid", "ask")
    deadline = at(13, 20)
    flags = 0
    k1 = bk.asof(t + LAT)
    planned = t + h * MN if kind == "FH" else t + LAT + h * MN
    if bk.ok(k1, e_side):
        je, e_ns = k1, t + LAT
    else:
        flags |= 1
        je = next((k for k in range(k1 + 1, len(bk.t)) if bk.ok(k, e_side)), None)
        if je is None or bk.t[je] >= planned:
            return False, NAN, -1, -1, flags | 16
        e_ns = bk.t[je]
    e_px = bk.px[e_side][je]
    if kind == "TB":
        if not bk.mid_ok(je):
            return False, NAN, -1, -1, flags | 32
        two_b = 2.0 * (c.sigma_ticks * math.sqrt(h))
        k, _ = barrier(bk, k1 + 1, t + LAT + h * MN, bk.s2(je), two_b)  # literal window
        xd = bk.t[k] if k is not None else t + LAT + h * MN
    else:
        xd = t + h * MN
    ux = xd + LAT
    kx = bk.asof(ux)
    if bk.ok(kx, x_side):
        x_px, x_ns = bk.px[x_side][kx], ux
    else:
        flags |= 2
        jx = next((k for k in range(kx + 1, len(bk.t)) if bk.ok(k, x_side)), None)
        if jx is not None and bk.t[jx] < deadline:
            x_px, x_ns = bk.px[x_side][jx], bk.t[jx]
        else:
            x_ns = deadline
            if c.limits is not None:
                x_px = c.limits[1] if is_long else c.limits[0]
                flags |= 4
            else:
                jp = max(k for k in range(kx + 1) if bk.ok(k, x_side))
                x_px = bk.px[x_side][jp]
                flags |= 8
    net = ((x_px - e_px) if is_long else (e_px - x_px)) - FEE
    return True, net, e_ns, x_ns, flags


def naive_table(u: lb.Updates, c: lb.DayContext, label: str) -> dict[str, list]:
    kind, h = lb.LABELS[label]
    bk = Book(u)
    open_ns, close_ns = at(8, 35), at(13, 13)
    cols: dict[str, list] = {name: [] for name in lb.COLUMNS}

    def released(t: int, end: int) -> bool:
        return any(t <= r + 30 * MN and end >= r - 2 * MN for r in c.releases_ns)

    for i in range(278 - h):
        t = open_ns + i * MN
        j = bk.asof(t)
        near = False
        if c.limits is not None and bk.mid_ok(j):
            hl, ll = Fraction(c.limits[0]), Fraction(c.limits[1])
            band = (hl + ll) / 2 * Fraction(2, 100)
            near = Fraction(bk.s2(j), 2) >= hl - band or Fraction(bk.s2(j), 2) <= ll + band
        end_e = t + LAT + h * MN
        entry_ok = (not c.excluded and t >= open_ns and end_e <= close_ns
                    and not released(t, end_e) and bk.both(j) and bk.mid_ok(j) and not near)
        end_r = end_e + (LAT if kind == "TB" else 0)
        row_ok = entry_ok and end_r <= close_ns and not released(t, end_r)
        if row_ok:
            row_ok = all(bk.both(k) for k in range(bisect_left(bk.t, t),
                                                   bisect_right(bk.t, end_r)))
        if row_ok and kind == "TB":
            row_ok = bk.mid_ok(bk.asof(t + LAT))
        y, nl, ns, span_end = 0, NAN, NAN, -1
        if row_ok:
            k1 = bk.asof(t + LAT)
            if kind == "FH":
                k2 = bk.asof(t + LAT + h * MN)
                nl = (bk.px["bid"][k2] - bk.px["ask"][k1]) - FEE
                ns = (bk.px["bid"][k1] - bk.px["ask"][k2]) - FEE
                y = 1 if nl > 0 else (-1 if ns > 0 else 0)
                span_end = t + LAT + h * MN
            else:
                two_b = 2.0 * (c.sigma_ticks * math.sqrt(h))
                k, y = barrier(bk, k1 + 1, t + LAT + h * MN, bk.s2(k1), two_b)
                tau = bk.t[k] if k is not None else t + LAT + h * MN
                kx = bk.asof(tau + LAT)
                nl = (bk.px["bid"][kx] - bk.px["ask"][k1]) - FEE
                ns = (bk.px["bid"][k1] - bk.px["ask"][kx]) - FEE
                span_end = tau + LAT
        cols["i"].append(i)
        cols["t_ns"].append(t)
        cols["entry_ok"].append(entry_ok)
        cols["row_ok"].append(row_ok)
        cols["y"].append(y)
        cols["n_long"].append(nl)
        cols["n_short"].append(ns)
        cols["span_end_ns"].append(span_end)
        for s in ("long", "short"):
            made, net, e_ns, x_ns, fl = (simulate(bk, c, kind, h, t, s) if entry_ok
                                         else (False, NAN, -1, -1, 0))
            cols[f"{s}_made"].append(made)
            cols[f"{s}_net"].append(net)
            cols[f"{s}_entry_ns"].append(e_ns)
            cols[f"{s}_exit_ns"].append(x_ns)
            cols[f"{s}_flags"].append(fl)
        ka, kb = bk.asof(t + LAT), bk.asof(t + LAT + h * MN)
        cols["mid_move"].append((bk.s2(kb) - bk.s2(ka)) / 2
                                if bk.mid_ok(ka) and bk.mid_ok(kb) else NAN)
    # P3.7 weights over the kept rows: c_m and the mean of 1/c_m, exact
    count = [0] * 400
    covered: dict[int, list[int]] = {}
    for i, ok in enumerate(cols["row_ok"]):
        if not ok:
            continue
        t, end = cols["t_ns"][i], cols["span_end_ns"][i]
        ms = [i + k for k in range(400) if (end - t) - k * MN > S]
        covered[i] = ms
        for m in ms:
            count[m] += 1
    cols["w"] = [float(sum(Fraction(1, count[m]) for m in covered[i]) / len(covered[i]))
                 if i in covered else NAN for i in range(278 - h)]
    return cols


def random_book(seed: int) -> lb.Updates:
    """Updates 08:20-13:30 on a random walk (spreads 1-2, some locked). Noise only inside
    09:12-09:20 and 10:05-10:11: one-sided and bad updates, and transient one-sided, bad or
    crossed states sharing a ts_recv with the normal state after them. A missing ask from
    08:50:00.5 to 09:05:00.5 (entries at 08:50: F15 not made, F30 by fallback). Six latency gaps
    in 09:25-11:25: one side missing at m + 0.3 s, two-sided again at m + 2.5 s (entry and exit
    fallbacks). On odd seeds no bid from 13:04 to the end (long exits marked). 11:30-13:04 is
    clean, so F60 and T30 rows exist."""
    rng = np.random.default_rng(seed)
    times = np.sort(rng.integers(at(8, 20), at(13, 30), 2600)).tolist()
    walk = (5000 + np.cumsum(rng.integers(-1, 2, len(times)))).tolist()
    spreads = rng.choice([1, 2, 0], len(times), p=[0.85, 0.13, 0.02]).tolist()
    noisy = ((at(9, 12), at(9, 20)), (at(10, 5), at(10, 11)))
    # first valid ask at 09:05:00.5, inside [t + h, t + h + L) for t = 08:50 at h = 15
    no_ask = (at(8, 50, 0.5), at(9, 5, 0.5))

    def level(x: int) -> int:
        return walk[max(bisect_right(times, x) - 1, 0)]

    rows: list[tuple] = []
    for tt, bid, spread in zip(times, walk, spreads, strict=True):
        late = bool(seed % 2) and tt >= at(13, 4)
        hb, ha, bad = not late, not (no_ask[0] <= tt < no_ask[1]), False
        if any(a <= tt < b for a, b in noisy):
            r = rng.random()
            if r < 0.1:
                hb = False
            elif r < 0.2:
                ha = False
            elif r < 0.25:
                bad = True
            elif r < 0.35:
                kind = int(rng.integers(0, 3))
                rows.append([(tt, None, bid + spread, False), (tt, bid, bid + spread, True),
                             (tt, bid + 2, bid, False)][kind])
        rows.append((tt, bid if hb else None, bid + spread if ha else None, bad))
    rows.append((no_ask[0], level(no_ask[0]), None, False))
    rows.append((no_ask[1], level(no_ask[1]), level(no_ask[1]) + 1, False))
    lk = level(at(11, 45))  # locked inside the latency second: TB anchor M_ZL(t + L) undefined
    rows.append((at(11, 45, 0.4), lk, lk, False))
    rows.append((at(11, 45, 1.5), lk, lk + 1, False))
    j1, j2 = level(at(11, 40)), level(at(12, 10))  # updates exactly at query instants:
    rows.append((at(11, 40, 1.0), j1 + 3, j1 + 4, False))  # t + L (t 11:40), t + h + L
    rows.append((at(12, 10), j2 - 3, j2 - 2, False))  # a minute mark: the book at t
    tb = level(at(12, 58))  # one-sided in (t + L + h, t + 2L + h] for TB15 12:43, TB30 12:28
    rows.append((at(12, 58, 1.5), None, tb + 1, False))
    rows.append((at(12, 58, 1.7), tb, tb + 1, False))
    for g in rng.choice(np.arange(50, 171), 6, replace=False).tolist():  # 09:25-11:25
        m = at(8, 35) + int(g) * MN
        b = level(m)
        rows.append((m + int(0.3 * S), None, b + 1, False) if rng.random() < 0.5
                    else (m + int(0.3 * S), b, None, False))
        rows.append((m + int(2.5 * S), b, b + 1, False))
    rows.sort(key=lambda x: x[0])  # stable: shared-ts records keep their order
    t = np.array([r[0] for r in rows], dtype=np.int64)
    b = np.array([0 if r[1] is None else r[1] for r in rows], dtype=np.int64)
    a = np.array([0 if r[2] is None else r[2] for r in rows], dtype=np.int64)
    return lb.Updates(t, b, a, np.array([r[1] is not None for r in rows]),
                      np.array([r[2] is not None for r in rows]),
                      np.array([bool(r[3]) for r in rows]))


def context(seed: int, u: lb.Updates) -> lb.DayContext:
    rng = np.random.default_rng(1000 + seed)
    mids = (u.bid + u.ask)[u.has_bid & u.has_ask & ~u.bad] / 2
    med = float(np.median(mids))
    ll = int(med) - 400
    hl = int(round((med + ll / 100) / 0.99))  # HL - 0.02 c sits at the median mid
    limits = None if seed % 3 == 0 else (hl, ll)
    rel = (at(11, 0),) if seed % 2 == 0 else (at(9, 30), at(11, 0))
    sigma = exact_sigma(10.0, 15) if seed == 6 else float(rng.uniform(0.8, 3.0))
    return lb.DayContext(day=DAY, releases_ns=rel, limits=limits,
                         limit_skip="" if limits else "no_definition_record",
                         sigma_ticks=sigma)


def exact_sigma(two_b: float, h: int) -> float:
    """[quote removed: 17 words]"""
    s = two_b / (2.0 * math.sqrt(h))
    for _ in range(64):
        v = 2.0 * (1.0 * s * math.sqrt(h))
        if v == two_b:
            return s
        s = math.nextafter(s, math.inf if v < two_b else -math.inf)
    raise AssertionError("no float sigma gives an exact barrier")


def compare(code: dict, naive: dict, label: str) -> None:
    for name in lb.COLUMNS:
        a = np.asarray(code[name])
        b = np.asarray(naive[name], dtype=a.dtype)
        if name == "w":
            assert bool(np.all(np.isnan(a) == np.isnan(b))), (label, name)
            fin = ~np.isnan(a)
            assert np.allclose(a[fin], b[fin], rtol=1e-13, atol=0), (label, name)
            continue
        same = (a == b) | (np.isnan(a) & np.isnan(b)) if a.dtype.kind == "f" else a == b
        assert bool(np.all(same)), (label, name, np.flatnonzero(~same)[:5].tolist())


SEEDS = (1, 2, 3, 4, 5, 6)


@lru_cache(maxsize=None)
def tables(seed: int) -> dict[str, tuple[dict, dict, dict]]:
    u = random_book(seed)
    c = context(seed, u)
    return {label: (*lb.label_table(u, c, label), naive_table(u, c, label))
            for label in lb.LABELS}


@pytest.mark.parametrize("seed", SEEDS)
def test_vectorised_tables_equal_brute_force(seed: int) -> None:
    for label, (code, ex, naive) in tables(seed).items():
        compare(code, naive, label)
        assert ex["rows"] == sum(naive["row_ok"]), label


def test_exact_barrier_on_seed_6() -> None:
    assert lb.tb_two_b(context(6, random_book(6)).sigma_ticks, 15) == 10.0


def test_random_books_cover_every_path() -> None:
    """Coverage of the comparison: every flag bit, kept rows of all five labels, rule 5's row
    part and limit proximity both remove minutes somewhere across the seeds."""
    seen: dict[str, int] = {}
    for seed in SEEDS:
        for label, (code, ex, _naive) in tables(seed).items():
            seen[f"rows_{label}"] = seen.get(f"rows_{label}", 0) + ex["rows"]
            for s in ("long", "short"):
                for bit in (1, 2, 4, 8, 16, 32):
                    seen[f"bit{bit}"] = seen.get(f"bit{bit}", 0) + int(np.count_nonzero(
                        code[f"{s}_flags"] & bit))
            seen["r5_limit"] = seen.get("r5_limit", 0) + ex["removed_any_rule"]["r5_limit"]
            seen["r5_row"] = seen.get("r5_row", 0) + ex["removed_first_row_rule"]["r5_row"]
            seen["label_undef"] = (seen.get("label_undef", 0)
                                   + ex["removed_first_row_rule"]["label_undef"])
    missing = sorted(k for k, v in seen.items() if v == 0)
    assert not missing, (missing, seen)
