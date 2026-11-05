"""MathReviewer hand-check helpers (E.36 B7). Independent of feat36/lab36/implB: only the raw
loaders of data36 (load_zl_raw, load_bars_raw, zl_definitions; every read passes guard36) and
cal36's calendar facts (trade dates, ZL front id, previous trade dates) are imported. The P1.2
drops, batches, book states, as-of lookups and the open-time axis are implemented here from the
protocol text (v1.1 0.3, P1.2, P4 G1-G2; E.33 FD1/FD2/FD3a; R-S5-A4, R-S7-4)."""
from __future__ import annotations

import datetime as dt
import os
import sys
import zoneinfo
from pathlib import Path

import numpy as np

os.nice(10)
REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
PIPE = REPO / "reports/stage_e36_briefs/work/pipeline"
sys.path.insert(0, str(PIPE))
import guard36  # noqa: E402  (blocks databento import; every read is guarded)
import data36  # noqa: E402  (raw loaders only)
import cal36  # noqa: E402  (calendar facts only: trade dates, front id)

CT = zoneinfo.ZoneInfo("America/Chicago")
NS = 10**9
MIN = 60 * NS
L_NS = NS  # latency L = 1.000 s
FEE = 0.880  # ZL ticks per round trip
TICK = 10_000_000  # 0.01 cents/lb in 1e-9 price units
UNDEF = 2**63 - 1
F_LAST, F_SNAPSHOT, F_BAD_TS_RECV, F_MAYBE_BAD = 128, 32, 8, 4
SEAL_END_NS = 1_606_773_600 * NS  # 2020-11-30T22:00:00Z (P1.2 rule 2)
DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
WORK = REPO / "reports/stage_e36_briefs/review/math_work"
A_FEAT = DERIVED / "features/b6c0249d60c7"
A_LAB = DERIVED / "labels/04a866e75225"
B_FEAT = DERIVED / "implB/features/d9190daf0083"
B_LAB = DERIVED / "implB/labels/2f79e9945403"
JUNCTION_EARLIER = True  # see Axis.wall


def D(s: str) -> dt.date:
    return dt.date.fromisoformat(s) if isinstance(s, str) else s


def ct_ns(d, hh: int, mm: int, ss: int = 0) -> int:
    d = D(d)
    return int(dt.datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=CT).timestamp()) * NS


def fmt(ns: int) -> str:
    """UTC ns -> 'YYYY-MM-DD HH:MM:SS.ffffff CT'."""
    t = dt.datetime.fromtimestamp(ns // NS, tz=CT)
    return t.strftime("%Y-%m-%d %H:%M:%S") + f".{(ns % NS) // 1000:06d} CT"


def grid(d, h: int) -> np.ndarray:
    n = 278 - h
    return ct_ns(d, 8, 35) + MIN * np.arange(n, dtype=np.int64)


# ------------------------------------------------------------------ records ----
def drops(arr: np.ndarray, front: int) -> tuple[np.ndarray, dict]:
    """P1.2's three drop rules, my own implementation."""
    fl = arr["flags"].astype(np.uint8)
    r1 = ((fl & F_SNAPSHOT) != 0) | ((fl & F_BAD_TS_RECV) != 0)
    ev = arr["ts_event"].astype(np.int64)
    rv = arr["ts_recv"].astype(np.int64)
    r2 = (ev < SEAL_END_NS) | ((rv - ev) > 86_400 * NS)
    r3 = arr["instrument_id"].astype(np.int64) != int(front)
    drop = r1 | r2 | r3
    c = {"records": int(len(arr)), "rule1": int(r1.sum()), "rule2": int(r2.sum()),
         "rule3": int(r3.sum()), "total": int(drop.sum()), "kept": int((~drop).sum())}
    return arr[~drop], c


class Day:
    """One trade date's dropped ZL stream with its batches and book updates. With prev_dates
    (FD2 bridging), the previous trade dates' records (dropped on D's front) precede D's."""

    def __init__(self, d, prev_dates=()):
        self.d = D(d)
        self.front = cal36.zl_front(self.d)
        raw = data36.load_zl_raw(self.d)
        self.raw_n = len(raw)
        self.rec, self.drop_counts = drops(raw, self.front)
        if prev_dates:
            parts = [drops(data36.load_zl_raw(D(p)), self.front)[0] for p in prev_dates]
            self.rec = np.concatenate(parts + [self.rec])
            self.drop_counts["prev_dates"] = [str(p) for p in prev_dates]
        r = self.rec
        self.ts = r["ts_recv"].astype(np.int64)
        self.ev = r["ts_event"].astype(np.int64)
        self.fl = r["flags"].astype(np.uint8)
        self.act = r["action"].astype(np.uint8)
        self.side = r["side"].astype(np.uint8)
        self.bp = r["bid_px_00"].astype(np.int64)
        self.ap = r["ask_px_00"].astype(np.int64)
        self.bs = r["bid_sz_00"].astype(np.int64)
        self.as_ = r["ask_sz_00"].astype(np.int64)
        self.px = r["price"].astype(np.int64)
        self.sz = r["size"].astype(np.int64)
        self.is_last = (self.fl & F_LAST) != 0
        self.is_bad_rec = (self.fl & F_MAYBE_BAD) != 0
        self.is_T = self.act == ord("T")
        # batches: update k = records (last_idx[k-1]+1 .. last_idx[k])
        self.last_idx = np.flatnonzero(self.is_last)
        starts = np.concatenate([[0], self.last_idx[:-1] + 1])
        self.batch_start = starts
        # batch id of every record (records after the final F_LAST get -1)
        bid = np.full(len(r), -1, dtype=np.int64)
        for k, (s, e) in enumerate(zip(starts, self.last_idx)):
            bid[s : e + 1] = k
        self.batch_of = bid
        # bad update: any record of its batch carries F_MAYBE_BAD_BOOK
        cum = np.concatenate([[0], np.cumsum(self.is_bad_rec)])
        self.upd_bad = (cum[self.last_idx + 1] - cum[starts]) > 0
        self.upd_ts = self.ts[self.last_idx]
        self.upd_bp = self.bp[self.last_idx]
        self.upd_ap = self.ap[self.last_idx]
        self.upd_bs = self.bs[self.last_idx]
        self.upd_as = self.as_[self.last_idx]
        self.n_upd = len(self.last_idx)

    # as-of: index of the last update with ts_recv <= u (or -1)
    def asof(self, u: int) -> int:
        return int(np.searchsorted(self.upd_ts, u, side="right")) - 1

    def state(self, k: int) -> dict:
        """Book state after update k (fields in price units; None for an empty side)."""
        if k < 0:
            return {"k": -1, "ts": None, "bid": None, "ask": None, "qb": 0, "qa": 0, "bad": True}
        bp, ap = int(self.upd_bp[k]), int(self.upd_ap[k])
        return {
            "k": k,
            "ts": int(self.upd_ts[k]),
            "bid": None if bp == UNDEF else bp,
            "ask": None if ap == UNDEF else ap,
            "qb": int(self.upd_bs[k]),
            "qa": int(self.upd_as[k]),
            "bad": bool(self.upd_bad[k]),
        }

    def mid_ticks(self, u: int) -> float:
        """M_ZL(u) in ticks (0.3): both sides, bid < ask, update not bad; else NaN."""
        s = self.state(self.asof(u))
        if s["k"] < 0 or s["bad"] or s["bid"] is None or s["ask"] is None or s["bid"] >= s["ask"]:
            return float("nan")
        return (s["bid"] + s["ask"]) / 2 / TICK

    def mid_defined_k(self, k: int) -> bool:
        if k < 0:
            return False
        bp, ap = int(self.upd_bp[k]), int(self.upd_ap[k])
        return (not self.upd_bad[k]) and bp != UNDEF and ap != UNDEF and bp < ap


# ------------------------------------------------------------------ axis ----
class Axis:
    """Open-time axis of trade date D (0.3; E.33 FD1/FD2). Intervals [s, e) in wall ns, in
    order; p(u) = open time elapsed before u. Day session [08:30, 13:20) or, on an early-close
    date, [08:30, 12:05:00] (R-S7-4: 12:05:00 counts as open). Overnight [19:00 D-1cal, 07:45 D)
    if the stream holds records there; else (FD2) the previous trade date's day session (and its
    own overnight session) precede D's day session."""

    def __init__(self, d, day_records_ts: np.ndarray, early_close: bool,
                 prev_date=None, prev_early_close: bool = False, prev_records_ts=None):
        d = D(d)
        self.d = d
        prev_cal = d - dt.timedelta(days=1)
        on_s, on_e = ct_ns(prev_cal, 19, 0), ct_ns(d, 7, 45)
        n_on = int(np.count_nonzero((day_records_ts >= on_s) & (day_records_ts < on_e)))
        self.n_overnight_records = n_on
        self.fd2 = n_on == 0
        ivs = []
        if self.fd2:
            assert prev_date is not None, "FD2 date needs its previous trade date"
            pd_ = D(prev_date)
            pc = pd_ - dt.timedelta(days=1)
            if prev_records_ts is not None:
                ps, pe = ct_ns(pc, 19, 0), ct_ns(pd_, 7, 45)
                if np.count_nonzero((prev_records_ts >= ps) & (prev_records_ts < pe)) > 0:
                    ivs.append((ps, pe))
            pend = ct_ns(pd_, 12, 5) + 1 if prev_early_close else ct_ns(pd_, 13, 20)
            ivs.append((ct_ns(pd_, 8, 30), pend))
        else:
            ivs.append((on_s, on_e))
        dend = ct_ns(d, 12, 5) + 1 if early_close else ct_ns(d, 13, 20)
        ivs.append((ct_ns(d, 8, 30), dend))
        self.ivs = ivs
        self.cum = np.concatenate([[0], np.cumsum([e - s for s, e in ivs])])

    def interval_of(self, u: int) -> int:
        for j, (s, e) in enumerate(self.ivs):
            if s <= u < e:
                return j
        return -1

    def p(self, u) -> np.ndarray:
        """Open-time position of wall instant(s) u; -1 where u is in skipped time."""
        u = np.asarray(u, dtype=np.int64)
        out = np.full(u.shape, -1, dtype=np.int64)
        for j, (s, e) in enumerate(self.ivs):
            m = (u >= s) & (u < e)
            out[m] = self.cum[j] + (u[m] - s)
        return out

    def is_open(self, u: int) -> bool:
        return self.interval_of(int(u)) >= 0

    def wall(self, pos: int, earlier: bool | None = None) -> int:
        """Wall instant of open-time position pos. JUNCTION_EARLIER (default): the position shared
        by the end of interval j and the start of interval j+1 maps to the end of the earlier
        interval (07:45:00 / 13:20:00 of D-1), the inherited E.33 reading FA-1 / F01 (B-OPEN-1)
        that both implementations apply (feat36.Axis docstring; calB36.Axis.wall). False: my
        first, literal reading (the first instant of the later interval, 08:30:00 on D)."""
        earlier = JUNCTION_EARLIER if earlier is None else earlier
        for j, (s, e) in enumerate(self.ivs):
            if earlier and j > 0 and pos == self.cum[j]:
                return int(self.ivs[j - 1][1])
            if self.cum[j] <= pos < self.cum[j + 1]:
                return int(s + (pos - self.cum[j]))
        if pos == self.cum[-1]:
            return int(self.ivs[-1][1])
        raise ValueError(f"position {pos} outside the axis")

    def sample_points(self, t: int, k: int, earlier: bool | None = None) -> list[int]:
        """Wall instants of the minute marks t - j min, j = 1..k, on the open-time axis. For bar
        stamps (L1.7: 'the bars covering [t - 15 min, t)', the text's example 07:35-07:44 and
        08:30-08:34 at 08:35) pass earlier=False: a mark at the junction is the later interval's
        first minute."""
        pt = int(self.p(t))
        assert pt >= 0, "t must be open"
        out = []
        for j in range(1, k + 1):
            pos = pt - j * MIN
            if pos < 0:
                out.append(None)
            else:
                out.append(self.wall(pos, earlier))
        return out

    def window_mask(self, ts: np.ndarray, t: int, k: int) -> np.ndarray:
        """Records with open-time position in (p(t) - k min, p(t)]."""
        pt = int(self.p(t))
        pos = self.p(ts)
        return (pos >= 0) & (pos > pt - k * MIN) & (pos <= pt)


# ------------------------------------------------------------------ bars ----
def bars(root: str, d) -> np.ndarray:
    return data36.load_bars_raw(root, D(d))


def usable_bar(b: np.ndarray, u: int):
    """Rule B: the latest bar stamped <= u - 1 min; staleness per 0.3 / R-S3-E02 (stamped
    earlier than u - 2 min -> stale). Returns (row or None, stale: bool)."""
    ev = b["ts_event"].astype(np.int64)
    j = int(np.searchsorted(ev, u - MIN, side="right")) - 1
    if j < 0:
        return None, True
    row = b[j]
    stale = int(row["ts_event"]) < u - 2 * MIN
    return row, stale


def last_bar_with_volume(b: np.ndarray, u: int):
    """0.3's stale-at-t rule: the last usable bar with volume > 0."""
    ev = b["ts_event"].astype(np.int64)
    m = (ev <= u - MIN) & (b["volume"].astype(np.int64) > 0)
    idx = np.flatnonzero(m)
    if len(idx) == 0:
        return None
    return b[idx[-1]]


# ------------------------------------------------------------------ calendar ----
def early_close(d) -> bool:
    ex, reasons = cal36.excluded(D(d))
    return ex and "cme_holiday_or_early_close" in reasons


def calendar_intervals(d) -> list[tuple[int, int]]:
    """The program calendar's open intervals of D (data.group_session.session_intervals, the
    calendar fact both implementations read; P1.1 allows the program calendars). An early-close
    end 12:05:00 is extended by 1 ns so that the instant 12:05:00 counts as open (R-S7-4)."""
    from data.group_session import session_intervals

    ivs = [(int(s), int(e)) for s, e in session_intervals(cal36._calendar(), D(d))]
    out = []
    for s, e in ivs:
        if e == ct_ns(d, 12, 5):
            e += 1
        out.append((s, e))
    return out


def axis_from_calendar(d) -> Axis:
    """Axis of D: its calendar intervals; when D has no overnight session (one interval), the
    previous trade date's last open interval comes first (E.33 FD1/FD2, both implementations)."""
    ivs = calendar_intervals(d)
    ax = Axis.__new__(Axis)
    ax.d = D(d)
    ax.fd2 = len(ivs) == 1
    ax.prev = None
    if ax.fd2:
        prev = cal36.previous_trade_dates(D(d), 1)
        assert prev, f"{d}: no previous trade date"
        ax.prev = prev[0]
        ivs = [calendar_intervals(prev[0])[-1]] + ivs
    ax.ivs = ivs
    ax.cum = np.concatenate([[0], np.cumsum([e - s for s, e in ivs])])
    ax.n_overnight_records = None
    return ax


def make_axis(d) -> tuple[Day, Axis]:
    return Day(d), axis_from_calendar(d)


def releases_from_csv() -> dict[dt.date, list[int]]:
    """P3.6 rule 3's calendar, parsed by the stated rule (my own parser)."""
    base = REPO / "reports/stage_e31_briefs/research"
    files = [("usda_releases_ext.csv", "2020-12", "2022-10"), ("usda_releases.csv", "2022-11", "2024-02")]
    kinds = {"USDA WASDE", "NASS Crop Production", "NASS Crop Production Annual", "NASS Grain Stocks",
             "NASS Prospective Plantings", "NASS Acreage", "NOPA Monthly Crush (not USDA)"}
    out: dict[dt.date, list[int]] = {}
    counts: dict[str, int] = {}
    for name, lo, hi in files:
        for line in (base / name).read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            cols = line.split(",")
            if cols[0] == "date":
                continue
            try:
                day = dt.date.fromisoformat(cols[0])
            except ValueError:
                continue
            ym = cols[0][:7]
            if not (lo <= ym <= hi):
                continue
            if cols[1] != "12:00" or cols[2] not in kinds:
                continue
            counts[cols[2]] = counts.get(cols[2], 0) + 1
            out.setdefault(day, []).append(ct_ns(day, 11, 0))
    # NOPA rule dates for 2022-11 and 2022-12: the 15th or the next trade date
    td = cal36.trade_dates()
    for ym in ("2022-11", "2022-12"):
        day = dt.date.fromisoformat(ym + "-15")
        while day not in td:
            day += dt.timedelta(days=1)
        out.setdefault(day, []).append(ct_ns(day, 11, 0))
        counts["NOPA rule date"] = counts.get("NOPA rule date", 0) + 1
    out["_counts"] = counts  # type: ignore[index]
    return out


def limits_of_front(d, front: int):
    """[quote removed: 16 words]"""
    defs = data36.zl_definitions()
    sel = defs[(defs["instrument_id"].astype(np.int64) == front)
               & (defs["ts_recv"].astype(np.int64) <= ct_ns(d, 8, 30))]
    if len(sel) == 0:
        return None, None
    rec = sel[-1]
    hl, ll = int(rec["high_limit_price"]), int(rec["low_limit_price"])
    if hl in (UNDEF, 0) or ll in (UNDEF, 0):
        return None, rec
    return (hl, ll), rec
