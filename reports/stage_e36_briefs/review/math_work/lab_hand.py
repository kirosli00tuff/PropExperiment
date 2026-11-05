"""Hand labels from the protocol text (v1.1 P3.2-P3.7 with E.32's inherited text; rulings
R-L10 (d), R-S3-E32, R-S3-E33, E33:R-B3-D2). Usage: lab_hand.py D LABEL [sigma_zl]. Writes
hand_lab_<D>_<LABEL>.json (every grid row) and a log of intermediate quantities for the rows the
driver names. No statistic of the label values is printed (RULES36 rule 4)."""
import json
import sys

import numpy as np

from common import *  # noqa

LOG = open(WORK / "lab_hand.log", "a")


def P(*a):
    print(*a, file=LOG, flush=True)


def fill(day: Day, u: int, side: str, deadline: int):
    """Executable price (ticks) of a market order decided for instant u: the touch of `side`
    ('ask' for a buy, 'bid' for a sell) as of u; P3.2 fallback: if that side is empty or the
    update bad, the first later update at which the side exists and the update is not bad;
    none before `deadline` -> not made. Returns (price_ticks or None, update k, fallback flag)."""
    k = day.asof(u)
    s = day.state(k)
    if k >= 0 and not s["bad"] and s[side] is not None:
        return s[side] / TICK, k, False
    kk = k + 1
    while kk < day.n_upd and day.upd_ts[kk] <= deadline:
        s = day.state(kk)
        if not s["bad"] and s[side] is not None:
            return s[side] / TICK, kk, True
        kk += 1
    return None, -1, True


def label_date(ds: str, label: str, sigma_zl: float | None, log_rows: set):
    day, ax = make_axis(ds)
    kind, h = label[0], int(label[1:])
    g = grid(ds, h)
    d = D(ds)
    excluded, reasons = cal36.excluded(d)
    rel = releases_from_csv()
    rel_d = rel.get(d, [])
    lim, defrec = limits_of_front(ds, day.front)
    day_s, day_e = ax.ivs[-1]
    close_rule_end = ct_ns(ds, 13, 13)
    hl = ll = c = None
    if lim is not None:
        hl, ll = lim
        c = (hl + ll) / 2
    P(f"[quote removed: 18 words]"
      f"[quote removed: 35 words]")
    rows = []
    for i, t in enumerate(g):
        t = int(t)
        r = {"i": i, "t_ns": t, "entry_ok": False, "row_ok": False, "y": 0, "n_long": np.nan, "n_short": np.nan, "w": np.nan,
             "span_end_ns": -1, "mid_move": np.nan}
        for s in ("long", "short"):
            r.update({f"{s}_made": False, f"{s}_net": np.nan, f"{s}_entry_ns": -1, f"{s}_exit_ns": -1, f"{s}_flags": 0})
        why = []
        span_end = t + L_NS + h * MIN  # possible span [t, t + L + h]
        if excluded:
            why.append("r4")
        if t < ct_ns(ds, 8, 35):
            why.append("r1")
        if span_end > close_rule_end:
            why.append("r2")
        for R in rel_d:
            if not (span_end < R - 2 * MIN or t > R + 30 * MIN):
                why.append("r3")
        mid_t = day.mid_ticks(t)
        if np.isnan(mid_t):
            why.append("book_at_t")  # M_ZL(t) undefined (R-S3-E33 / E33:R-B3-D2)
        elif lim is not None:
            m = mid_t * TICK
            if m >= hl - 0.02 * c or m <= ll + 0.02 * c:
                why.append("r5_limit")
        r["why"] = why
        # mid_move is reported for every grid row (P6.2 report only; NaN when a mid is undefined)
        r["mid_move"] = day.mid_ticks(t + L_NS + h * MIN) - day.mid_ticks(t + L_NS)
        if why:
            rows.append(r)
            if i in log_rows:
                P(f"i {i} {fmt(t)} entry_ok False: {why} mid_t {mid_t}")
            continue
        r["entry_ok"] = True
        # fills: entry as of t + L
        e_long, k_el, fb_el = fill(day, t + L_NS, "ask", span_end)
        e_short, k_es, fb_es = fill(day, t + L_NS, "bid", span_end)
        det = {"entry_long_ask": e_long, "entry_short_bid": e_short, "k_entry": (k_el, k_es), "fallback": (fb_el, fb_es)}
        if kind == "F":
            x_long, k_xl, fb_xl = fill(day, t + h * MIN + L_NS, "bid", ct_ns(ds, 13, 20))
            x_short, k_xs, fb_xs = fill(day, t + h * MIN + L_NS, "ask", ct_ns(ds, 13, 20))
            tau = t + h * MIN
            y_tb = None
            row_span_end = span_end
            m0 = None
        else:
            # TB: m0 = M_ZL as of the entry fill update; barrier test over updates in (t + L, t + L + h]
            k_m0 = k_el if not fb_el else k_el
            m0 = (day.upd_bp[k_m0] + day.upd_ap[k_m0]) / 2 / TICK if day.mid_defined_k(k_m0) else None
            b = sigma_zl * math.sqrt(h) if sigma_zl else None
            tau, y_tb, k_tau = t + L_NS + h * MIN, 0, None  # P3.4: tau = min(tau_up, tau_dn, t + L + h min)
            if m0 is not None and b is not None:
                k0 = day.asof(t + L_NS)  # updates strictly after t + L
                k1 = day.asof(t + L_NS + h * MIN)
                for kk in range(k0 + 1, k1 + 1):
                    if not day.mid_defined_k(kk):
                        continue
                    mm = (day.upd_bp[kk] + day.upd_ap[kk]) / 2 / TICK
                    if mm >= m0 + b:
                        tau, y_tb, k_tau = int(day.upd_ts[kk]), 1, kk
                        break
                    if mm <= m0 - b:
                        tau, y_tb, k_tau = int(day.upd_ts[kk]), -1, kk
                        break
            x_long, k_xl, fb_xl = fill(day, tau + L_NS, "bid", ct_ns(ds, 13, 20))
            x_short, k_xs, fb_xs = fill(day, tau + L_NS, "ask", ct_ns(ds, 13, 20))
            row_span_end = t + 2 * L_NS + h * MIN  # R-L10 (d): every span the label can have
            det.update({"m0": m0, "b": b, "tau": fmt(tau), "k_tau": k_tau, "y_tb": y_tb})
        # the s_* columns for every entry_ok row
        for s, ep, xp, fe, fx, ke, kx in (("long", e_long, x_long, fb_el, fb_xl, k_el, k_xl), ("short", e_short, x_short, fb_es, fb_xs, k_es, k_xs)):
            flags = (1 if fe else 0) | (2 if fx else 0)
            if ep is None:
                flags |= 16
            if kind == "T" and m0 is None:
                flags |= 32
            r[f"{s}_flags"] = flags
            if ep is not None and xp is not None and not (flags & 48):
                net = (xp - ep - FEE) if s == "long" else (ep - xp - FEE)
                r[f"{s}_made"] = True
                r[f"{s}_net"] = net
                # INTERFACE36 3.2 "fill times": both implementations store the fill instants
                # u + L (checked on F15: 1028 of 1028 cells), not the fill update's ts_recv
                r[f"{s}_entry_ns"] = t + L_NS
                r[f"{s}_exit_ns"] = tau + L_NS
                r[f"{s}_entry_update_ts"] = int(day.upd_ts[ke])
                r[f"{s}_exit_update_ts"] = int(day.upd_ts[kx])
        # row rules: locked/one-sided/bad update inside the row span (rule 5 row part); TB m0
        k_a, k_b = day.asof(t - 1), day.asof(row_span_end)
        locked = False
        for kk in range(k_a + 1, k_b + 1):
            st = day.state(kk)
            if st["bad"] or st["bid"] is None or st["ask"] is None:
                locked = True
                break
        if locked:
            why.append("r5_locked_span")
        if kind == "T" and m0 is None:
            why.append("tb_m0")
        if e_long is None or e_short is None or x_long is None or x_short is None:
            why.append("no_fill")
        r["why"] = why
        if not why:
            r["row_ok"] = True
            r["n_long"] = x_long - e_long - FEE
            r["n_short"] = e_short - x_short - FEE
            if kind == "F":
                assert not (r["n_long"] > 0 and r["n_short"] > 0)
                r["y"] = 1 if r["n_long"] > 0 else (-1 if r["n_short"] > 0 else 0)
                r["span_end_ns"] = span_end
            else:
                r["y"] = y_tb
                r["span_end_ns"] = tau + L_NS
        mm0, mm1 = day.mid_ticks(t + L_NS), day.mid_ticks(t + L_NS + h * MIN)
        r["mid_move"] = mm1 - mm0
        r["_span"] = (t, r["span_end_ns"] if r["row_ok"] else None)
        rows.append(r)
        if i in log_rows:
            P(f"[quote removed: 17 words]"
              f"[quote removed: 17 words]")
    # P3.7 weights over the kept rows: c_m per 1-minute wall interval; overlap > 1 s
    kept = [r for r in rows if r["row_ok"]]
    m0_ = ct_ns(ds, 8, 30)
    n_int = 5 * 60
    cm = np.zeros(n_int, dtype=np.int64)
    cover = {}
    for r in kept:
        a, b = r["_span"]
        js = []
        for j in range(n_int):
            ms, me = m0_ + j * MIN, m0_ + (j + 1) * MIN
            if min(b, me) - max(a, ms) > NS:
                js.append(j)
        cover[r["i"]] = js
        cm[js] += 1
    for r in kept:
        js = cover[r["i"]]
        r["w"] = float(np.mean([1.0 / cm[j] for j in js])) if js else np.nan
        if r["i"] in log_rows:
            P(f"[quote removed: 17 words]")
    for r in rows:
        r.pop("_span", None)
    (WORK / f"hand_lab_{ds}_{label}.json").write_text(json.dumps(rows, indent=0, default=float))
    print(ds, label, "rows", len(rows), "entry_ok", sum(r["entry_ok"] for r in rows), "row_ok", len(kept),
          "why counts", {k: sum(k in r["why"] for r in rows) for k in ("r1", "r2", "r3", "r4", "r5_limit", "book_at_t", "r5_locked_span", "tb_m0", "no_fill")})


if __name__ == "__main__":
    import math  # noqa
    ds, label = sys.argv[1], sys.argv[2]
    sig = float(sys.argv[3]) if len(sys.argv) > 3 else None
    rows = set(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else set()
    label_date(ds, label, sig, rows)
