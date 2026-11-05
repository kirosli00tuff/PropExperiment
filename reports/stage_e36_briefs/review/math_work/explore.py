"""Exploration of the chosen dates: record conventions and candidate instants (no feature or
label value is computed here)."""
import sys
import numpy as np
from common import *  # noqa

out = open(WORK / "explore.log", "w")
P = lambda *a: print(*a, file=out, flush=True)  # noqa

for ds in ["2021-08-04", "2022-11-25", "2021-07-06", "2023-12-22", "2023-11-24"]:
    day, ax = make_axis(ds)
    P(f"== {ds} front {day.front} raw {day.raw_n} drops {day.drop_counts} updates {day.n_upd}")
    P("   overnight records", ax.n_overnight_records, "fd2", ax.fd2, "intervals",
      [(fmt(s), fmt(e)) for s, e in ax.ivs])
    P("   first rec", fmt(day.ts[0]), "last rec", fmt(day.ts[-1]))
    P("   undef bid", int((day.bp == UNDEF).sum()), "undef ask", int((day.ap == UNDEF).sum()),
      "bad recs", int(day.is_bad_rec.sum()), "bad updates", int(day.upd_bad.sum()),
      "T recs", int(day.is_T.sum()), "sides", {chr(s): int((day.side[day.is_T] == s).sum()) for s in np.unique(day.side[day.is_T])},
      "actions", {chr(a): int((day.act == a).sum()) for a in np.unique(day.act)})
    P("   records after last F_LAST", int(len(day.rec) - 1 - day.last_idx[-1]),
      "first flags", int(day.fl[0]), "F_LAST shares ts with previous update:",
      int((np.diff(day.upd_ts) == 0).sum()))
    # records in the pause and after the close
    pause = (day.ts >= ct_ns(ds, 7, 45)) & (day.ts < ct_ns(ds, 8, 30))
    P("   records in pause 07:45-08:30", int(pause.sum()), "F_LAST among them", int((pause & day.is_last).sum()),
      "records >= 13:20", int((day.ts >= ct_ns(ds, 13, 20)).sum()),
      "records in [16:00 D-1, 19:00 D-1)", int(((day.ts >= ct_ns(day.d - dt.timedelta(days=1), 16, 0)) & (day.ts < ct_ns(day.d - dt.timedelta(days=1), 19, 0))).sum()))
    for root in ("ZL", "ZS", "ZM"):
        b = bars(root, ds)
        ev = b["ts_event"].astype(np.int64)
        ids = np.unique(b["instrument_id"])
        P(f"   bars {root}: n {len(b)} ids {ids.tolist()} first {fmt(ev[0])} last {fmt(ev[-1])} zero-vol {int((b['volume']==0).sum())}")
        # gaps inside the day session 08:30-13:20 (minute marks with no bar)
        s0, e0 = ct_ns(ds, 8, 30), ct_ns(ds, 13, 20)
        marks = np.arange(s0, e0, MIN)
        have = np.isin(marks, ev)
        miss = marks[~have]
        P(f"      day-session minute marks without a bar: {len(miss)} -> {[fmt(m)[11:16] for m in miss[:40]]}")
    if ds == "2021-08-04":
        g = grid(ds, 15)
        # (1) F10.7 candidates: grid minutes with a bid_1 or ask_1 change among updates in (t-1s, t]
        cands = []
        for i, t in enumerate(g):
            k1 = day.asof(t)
            k0 = day.asof(t - NS)
            if k1 > k0:
                ks = np.arange(k0 + 1, k1 + 1)
                bchg = np.any(day.upd_bp[ks] != day.upd_bp[ks - 1])
                achg = np.any(day.upd_ap[ks] != day.upd_ap[ks - 1])
                if bchg or achg:
                    cands.append((i, fmt(t)[11:19], int(k1 - k0), bool(bchg), bool(achg)))
        P("   F10.7 candidates (i, t, n updates in last 1 s, bid change, ask change):", cands[:30], "count", len(cands))
        # (2) DC2: batches with a T at the touch where the size reduction appears only in a later batch
        later = []
        n_touch_T = 0
        for k in range(day.n_upd):
            s, e = day.batch_start[k], day.last_idx[k]
            recs = range(s, e + 1)
            tr = [j for j in recs if day.is_T[j]]
            if not tr:
                continue
            prev = s - 1
            if prev < 0:
                continue
            for j in tr:
                side = chr(day.side[j])
                p = day.px[j]
                # sell aggressor hits the bid at price p
                if side in ("A", "N") and day.bp[prev] == p:
                    n_touch_T += 1
                    # decrease of bid size at p inside the batch
                    dec = 0
                    for q in range(s, e + 1):
                        if day.bp[q - 1] == p and day.bp[q] == p and day.bs[q] < day.bs[q - 1]:
                            dec += day.bs[q - 1] - day.bs[q]
                        elif day.bp[q - 1] == p and day.bp[q] != p and day.bp[q] < p:
                            dec += day.bs[q - 1]
                    if dec == 0 and ax.is_open(int(day.ts[e])):
                        later.append((k, fmt(day.ts[e]), "bid", int(p), int(day.sz[j]), int(day.bs[prev]), int(day.bs[e]), int(day.bp[e] == p)))
                if side in ("B", "N") and day.ap[prev] == p:
                    n_touch_T += 1
                    dec = 0
                    for q in range(s, e + 1):
                        if day.ap[q - 1] == p and day.ap[q] == p and day.as_[q] < day.as_[q - 1]:
                            dec += day.as_[q - 1] - day.as_[q]
                        elif day.ap[q - 1] == p and day.ap[q] != p and day.ap[q] > p:
                            dec += day.as_[q - 1]
                    if dec == 0 and ax.is_open(int(day.ts[e])):
                        later.append((k, fmt(day.ts[e]), "ask", int(p), int(day.sz[j]), int(day.as_[prev]), int(day.as_[e]), int(day.ap[e] == p)))
        P("   at-touch T records", n_touch_T, "with no in-batch decrease (DC2 later-batch candidates)", len(later))
        P("   first 25:", later[:25])
        # (3) limit band minutes: M_ZL(t) >= HL - 0.02c or <= LL + 0.02c
        lim, rec = limits_of_front(ds, day.front)
        hl, ll = lim
        c = (hl + ll) / 2
        band_hi, band_lo = hl - 0.02 * c, ll + 0.02 * c
        P(f"[quote removed: 16 words]")
        hits = []
        for i, t in enumerate(g):
            m = day.mid_ticks(t) * TICK
            if not np.isnan(m) and (m >= band_hi or m <= band_lo):
                hits.append((i, fmt(t)[11:16], m / 1e9))
        P("   limit-band grid minutes (F15 grid):", hits)
        # (4) sweeps: trade sets (T records sharing ts_event) with > 1 record
        tidx = np.flatnonzero(day.is_T)
        evs = day.ev[tidx]
        u, cnt = np.unique(evs, return_counts=True)
        P("   T records", len(tidx), "sets", len(u), "multi-record sets", int((cnt > 1).sum()), "max set size", int(cnt.max()))
        # sets spanning two batches
        span2 = 0
        for e_, n_ in zip(u, cnt):
            if n_ > 1:
                js = tidx[evs == e_]
                if len(np.unique(day.batch_of[js])) > 1:
                    span2 += 1
        P("   multi-record sets spanning >1 batch", span2)
out.close()
print("done")
