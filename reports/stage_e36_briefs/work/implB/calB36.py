"""Implementation B (Stage E.36 B2, FeatureCoder2): calendar pieces written from protocol v1.1.

Protocol: reports/stage_e34_zl_protocol_v1.1.md ("P<n>"); inherited E.32 text through P0.4's mirror rule.
Nothing here imports E.36 pipeline code other than guard36 (lazily, for file reads) nor any E.33 file.

- Trade dates (P1.4): the 816 regular grains trade dates 2020-12-01..2024-02-29 from the program calendar
  (measure31.grains / month_trade_dates); the first 20 burn-in, 796 OOF. Previous-date look-ups come only
  from this list (P1.5 rule 9): 2020-12-01 has no previous date.
- Clock (P0.3, INTERFACE36 2): CT = America/Chicago; trade date D = ts_recv in [D-1 16:00, D 16:00) CT.
- Open-time axis (E.32 P0.3 "window of k minutes ending at t"): the actual open intervals of each date
  (data.group_session.session_intervals; READING E33:R-B3-FD1/FD2), the 07:45-08:30 pause and the
  13:20-19:00 close skipped; the point shared by two intervals is the end of the earlier (READING E33:F01).
- ZL front (P0.3): measure31.instrument_on over the Z3 symbology of the discovery manifest.
- Releases (P3.6 rule 3 = E.32 rule 3 word for word), exclusions (P1.4), C.7, C.10, C.15 helpers.
- Segments (P4 G2): ZL front plus the instrument_ids carried by the ZS.v.0 and ZM.v.0 bars of each date.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PIPELINE = HERE.parent / "pipeline"
PILOT = REPO / "reports" / "stage_e31_briefs" / "work" / "pilot"
for _p in (str(REPO), str(PILOT), str(PIPELINE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import measure31 as m31  # noqa: E402  (E.31 library; its DBN reader is never called)
from data.group_session import session_intervals  # noqa: E402
from data.session import ct_ns as _ct_ns  # noqa: E402

NS = 1_000_000_000
MIN_NS = 60 * NS
CT = ZoneInfo("America/Chicago")
FIRST, LAST = date(2020, 12, 1), date(2024, 2, 29)  # P1.4
N_DATES, N_BURN = 816, 20  # P1.4

VENDOR = REPO / "data" / "vendor" / "databento" / "GLBX.MDP3"
Z3_MANIFEST = VENDOR / "mbp-1" / "Z3_ZL_v_0" / "manifest.json"
MANIFEST_SHA256 = "09396842c4fd5d742c166e5b6ca1327c5eeebfed9b112952b84d15f254c23261"  # P1.1
ZL_SYMBOL = "ZL.v.0"

# P3.6 rule 3 (E.32 rule 3 word for word): files, sha256, kept reports and asserted counts.
RESEARCH31 = REPO / "reports" / "stage_e31_briefs" / "research"
RELEASE_FILES = (
    (RESEARCH31 / "usda_releases_ext.csv",
     "55df3b14f4565f607294e313c0b8fc26f3652df1d4de02a732861b47ba9feb88"),
    (RESEARCH31 / "usda_releases.csv",
     "0743c0e27ac963d2d47a691a8b644f10208cb64b8f629a09ac788d829ad45119"),
)
NOPA = "NOPA Monthly Crush (not USDA)"
RELEASE_COUNTS = {"USDA WASDE": 39, "NASS Crop Production": 39, "NASS Crop Production Annual": 4,
                  "NASS Grain Stocks": 13, "NASS Prospective Plantings": 3, "NASS Acreage": 3,
                  NOPA: 37}
N_NOPA_RULE_DATES = 2
RELEASE_BEFORE_NS = 2 * MIN_NS  # [R - 2 min, R + 30 min]
RELEASE_AFTER_NS = 30 * MIN_NS


# ------------------------------------------------------------------ clock ----
def ct_ns(d: date, hhmmss: str) -> int:
    """UTC ns of a CT wall-clock time on calendar day d (DST-aware; zoneinfo fold 0)."""
    hh, mm, ss = (int(x) for x in hhmmss.split(":"))
    return _ct_ns(d, time(hh, mm, ss))


def day_bounds(d: date) -> tuple[int, int]:
    """Trade date D = ts_recv in [D-1 16:00 CT, D 16:00 CT)."""
    return ct_ns(d - timedelta(days=1), "16:00:00"), ct_ns(d, "16:00:00")


def trade_date_of_ns(ns: int) -> date:
    """[quote removed: 16 words]"""
    local = datetime.fromtimestamp(ns / NS, CT)
    return local.date() + timedelta(days=1) if local.time() >= time(16, 0) else local.date()


def trade_dates_of_ns(ns: np.ndarray) -> np.ndarray:
    """Vectorised trade_date_of_ns as proleptic ordinals (int64); -1 where ns < 0."""
    ns = np.asarray(ns, np.int64)
    out = np.full(ns.shape, -1, np.int64)
    ok = ns >= 0
    if not ok.any():
        return out
    uniq, inv = np.unique(ns[ok] // (15 * MIN_NS), return_inverse=True)  # 15-min buckets share a date
    days = np.array([trade_date_of_ns(int(b) * 15 * MIN_NS).toordinal() for b in uniq], np.int64)
    out[ok] = days[inv]
    return out


def grid_ns(d: date, n: int) -> np.ndarray:
    """[quote removed: 21 words]"""
    return ct_ns(d, "08:35:00") + MIN_NS * np.arange(n, dtype=np.int64)


# ------------------------------------------------------------------ trade dates (P1.4) ----
@lru_cache(maxsize=1)
def grains():  # noqa: ANN201 - data.group_session.GroupCalendar
    return m31.grains()


@lru_cache(maxsize=1)
def trade_dates() -> tuple[date, ...]:
    """P1.4: the 816 regular grains trade dates 2020-12-01..2024-02-29."""
    months, d = [], FIRST.replace(day=1)
    while d <= LAST:
        months.append(f"{d:%Y-%m}")
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    days = tuple(x for x in m31.month_trade_dates(grains(), months) if FIRST <= x <= LAST)
    if len(days) != N_DATES:
        raise RuntimeError(f"P1.4 expects {N_DATES} trade dates, found {len(days)}")
    return days


def burn_in() -> tuple[date, ...]:
    return trade_dates()[:N_BURN]


def oof_dates() -> tuple[date, ...]:
    return trade_dates()[N_BURN:]


@lru_cache(maxsize=1)
def date_index() -> dict[date, int]:
    return {d: k for k, d in enumerate(trade_dates())}


def previous_trade_dates(d: date, n: int) -> list[date]:
    """The n trade dates of the 816 list before d, oldest first (fewer near the start; P1.5 rule 9:
    2020-12-01 has none)."""
    k = date_index()[d]
    return list(trade_dates()[max(0, k - n):k])


def previous_trade_date(d: date) -> date | None:
    prev = previous_trade_dates(d, 1)
    return prev[0] if prev else None


def calendar_trade_dates_between(d: date, end: date, cap: int | None = None) -> int:
    """C.7 count (READING E33:D12 = CAL-1 (a)): grains trade dates x with d < x <= end; 0 if end <= d.
    With ``cap`` the count stops at cap (C.7 takes min(count, 60), so later dates never matter)."""
    cal, n, x = grains(), 0, d + timedelta(days=1)
    while x <= end and (cap is None or n < cap):
        if not cal.covers(x):
            raise RuntimeError(f"C.7: grains calendar does not cover {x}")
        if cal.is_trade_date(x):
            n += 1
        x += timedelta(days=1)
    return n


def monday_or_after_closure(d: date) -> bool:
    """C.10 (READING E33:D17 = CAL-6): D is a Monday, or a full closure lies strictly between the
    previous grains trade date (calendar) and D."""
    if d.weekday() == 0:
        return True
    cal = grains()
    x = d - timedelta(days=1)
    for _ in range(10):
        if cal.is_trade_date(x):
            return False
        if cal.is_full_closure(x):
            return True
        x -= timedelta(days=1)
    return False


def jja(d: date) -> bool:
    """C.15: D in June, July or August."""
    return d.month in (6, 7, 8)


# ------------------------------------------------------------------ open-time axis ----
@dataclass(frozen=True)
class Axis:
    """Open intervals [lo_k, hi_k) (wall UTC ns, sorted, disjoint); pos(u) = open ns elapsed before u.

    A closed instant gets the position of the end of the preceding interval. wall(p) maps a position back;
    the point shared by the end of interval k and the start of interval k+1 maps to hi_k, the end of the
    earlier interval (READING E33:F01 = B-OPEN-1: the skipped pause never enters a sample)."""

    lo: np.ndarray
    hi: np.ndarray
    cum: np.ndarray  # open ns before interval k
    day: tuple[date, ...]  # trade date of interval k

    @classmethod
    def of(cls, intervals: list[tuple[int, int, date]]) -> Axis:
        rows = sorted(intervals)
        lo = np.array([r[0] for r in rows], np.int64)
        hi = np.array([r[1] for r in rows], np.int64)
        if len(lo) and (np.any(hi <= lo) or np.any(lo[1:] < hi[:-1])):
            raise RuntimeError("open intervals empty or overlapping")
        cum = np.concatenate([[0], np.cumsum(hi - lo)[:-1]]).astype(np.int64) if len(lo) else lo
        return cls(lo, hi, cum, tuple(r[2] for r in rows))

    @classmethod
    def for_dates(cls, days: list[date]) -> Axis:
        rows = [(lo, hi, d) for d in days for lo, hi in session_intervals(grains(), d)]
        return cls.of(rows)

    @property
    def total(self) -> int:
        return int(self.cum[-1] + self.hi[-1] - self.lo[-1]) if len(self.lo) else 0

    def interval_of(self, u: np.ndarray) -> np.ndarray:
        """Index of the open interval holding u (lo <= u < hi), else -1."""
        u = np.asarray(u, np.int64)
        k = np.searchsorted(self.lo, u, side="right") - 1
        kk = np.clip(k, 0, None)
        inside = (k >= 0) & (u < self.hi[kk])
        return np.where(inside, k, -1)

    def is_open(self, u: np.ndarray) -> np.ndarray:
        return self.interval_of(u) >= 0

    def pos(self, u: np.ndarray) -> np.ndarray:
        """Open ns in [lo_0, u); -1 before the first interval."""
        u = np.asarray(u, np.int64)
        k = np.searchsorted(self.lo, u, side="right") - 1
        kk = np.clip(k, 0, None)
        inside = np.minimum(u - self.lo[kk], self.hi[kk] - self.lo[kk])
        return np.where(k >= 0, self.cum[kk] + inside, -1).astype(np.int64)

    def wall(self, p: np.ndarray) -> np.ndarray:
        """Wall ns of a position (READING E33:F01); -1 outside [0, total]."""
        p = np.asarray(p, np.int64)
        end = self.cum + (self.hi - self.lo)
        k = np.searchsorted(end, p, side="left")
        kk = np.clip(k, 0, len(self.lo) - 1)
        ok = (p >= 0) & (k < len(self.lo))
        return np.where(ok, self.lo[kk] + (p - self.cum[kk]), -1).astype(np.int64)

    def day_of_pos(self, p: np.ndarray) -> np.ndarray:
        """Trade-date ordinal of the interval a position belongs to (the junction point belongs to the
        earlier interval, as wall()); -1 outside [0, total]."""
        p = np.asarray(p, np.int64)
        end = self.cum + (self.hi - self.lo)
        k = np.searchsorted(end, p, side="left")
        kk = np.clip(k, 0, len(self.lo) - 1)
        ok = (p >= 0) & (k < len(self.lo))
        days = np.array([x.toordinal() for x in self.day], np.int64)
        return np.where(ok, days[kk], -1).astype(np.int64)


# ------------------------------------------------------------------ guarded reads ----
def _guard():  # noqa: ANN202 - module
    import guard36  # noqa: PLC0415  (blocks any later `import databento`)
    return guard36


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


@lru_cache(maxsize=1)
def zl_mappings() -> m31.Mappings:
    """P0.3: ZL.v.0 mappings merged from the Z3 file headers of the discovery manifest (sha256-checked)."""
    _guard().check_path(Z3_MANIFEST)
    if _sha256(Z3_MANIFEST) != MANIFEST_SHA256:
        raise RuntimeError(f"{Z3_MANIFEST} is not the discovery manifest {MANIFEST_SHA256}")
    man = json.loads(Z3_MANIFEST.read_text(encoding="utf-8"))
    heads = [f["header"] for f in man["files"] if f["series"] == "Z3"]
    if len(heads) != 39:
        raise RuntimeError(f"expected 39 Z3 headers, found {len(heads)}")
    maps = m31.merge_mappings(heads)
    if ZL_SYMBOL not in maps:
        raise RuntimeError("no ZL.v.0 mapping in the Z3 headers")
    return maps


def zl_front(d: date) -> int | None:
    """P0.3: the instrument_id mapped to ZL.v.0 for D (measure31.instrument_on, UTC date D)."""
    return m31.instrument_on(zl_mappings(), ZL_SYMBOL, d)


@lru_cache(maxsize=1)
def exclusions() -> dict[date, tuple[str, ...]]:
    """P1.4: (i) ZL roll date and the trade date after it (measure31.roll_reasons on ZL.v.0), (ii)
    early-close and scheduled late-open dates (measure31.calendar_reason). Every reason excludes
    (READING E33:D13 = CAL-2)."""
    days = list(trade_dates())
    out: dict[date, list[str]] = {}
    for d, why in m31.roll_reasons(zl_mappings(), ZL_SYMBOL, days, grains()).items():
        if FIRST <= d <= LAST:
            out.setdefault(d, []).append(why)
    for d in days:
        why = m31.calendar_reason(grains(), d)
        if why:
            out.setdefault(d, []).append(why)
    return {d: tuple(v) for d, v in out.items()}


def excluded(d: date) -> tuple[bool, tuple[str, ...]]:
    why = exclusions().get(d, ())
    return bool(why), why


def _valid_day(text: str) -> date | None:
    if len(text) != 10:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def parse_release_rows(lines_by_file: list[list[str]]) -> tuple[dict[date, tuple[int, ...]],
                                                                 dict[str, int], list[date]]:
    """P3.6 rule 3 parse rule: skip '#' lines; columns date, time_et, report, source_url, evidence; skip
    rows whose date is not YYYY-MM-DD; keep time_et '12:00' and the seven reports; R = 11:00:00 CT. A
    calendar month of 2020-12..2024-02 with no valid NOPA row gets the 15th (or the next trade date) at
    11:00 CT. Returns instants by calendar date, counts by report, and the NOPA rule dates."""
    counts = dict.fromkeys(RELEASE_COUNTS, 0)
    out: dict[date, set[int]] = {}
    nopa_months: set[tuple[int, int]] = set()
    for lines in lines_by_file:
        for row in csv.DictReader([ln for ln in lines if not ln.startswith("#")]):
            day = _valid_day((row.get("date") or "").strip())
            report = (row.get("report") or "").strip()
            if day is None or (row.get("time_et") or "").strip() != "12:00" or report not in counts:
                continue
            counts[report] += 1
            if report == NOPA:
                nopa_months.add((day.year, day.month))
            out.setdefault(day, set()).add(ct_ns(day, "11:00:00"))
    rule_dates = []
    d = FIRST.replace(day=1)
    while d <= LAST:
        if (d.year, d.month) not in nopa_months:
            x = d.replace(day=15)
            while not grains().is_trade_date(x):
                x += timedelta(days=1)
            rule_dates.append(x)
            out.setdefault(x, set()).add(ct_ns(x, "11:00:00"))
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return {k: tuple(sorted(v)) for k, v in out.items()}, counts, rule_dates


@lru_cache(maxsize=1)
def releases_table() -> tuple[dict[date, tuple[int, ...]], dict[str, int], tuple[date, ...]]:
    lines_by_file = []
    for path, sha in RELEASE_FILES:
        _guard().check_reference(path)
        if _sha256(path) != sha:
            raise RuntimeError(f"{path}: sha256 differs from P3.6 rule 3's {sha}")
        lines_by_file.append(path.read_text(encoding="utf-8").splitlines(keepends=True))
    table, counts, rule_dates = parse_release_rows(lines_by_file)
    if counts != RELEASE_COUNTS or len(rule_dates) != N_NOPA_RULE_DATES:
        raise RuntimeError(f"P3.6 rule 3 counts differ: {counts}, NOPA rule dates {rule_dates}")
    return table, counts, tuple(rule_dates)


def releases(d: date) -> tuple[int, ...]:
    """P3.6 rule 3: the release instants R (UTC ns, 11:00:00 CT) on calendar date D."""
    return releases_table()[0].get(d, ())


def release_clear(marks_ns: np.ndarray, rel: tuple[int, ...]) -> np.ndarray:
    """L1.3 'release marks [R - 2, R + 30] min excluded' (closed interval; READING E33:F18)."""
    marks_ns = np.asarray(marks_ns, np.int64)
    clear = np.ones(marks_ns.shape, bool)
    for r in rel:
        clear &= ~((marks_ns >= r - RELEASE_BEFORE_NS) & (marks_ns <= r + RELEASE_AFTER_NS))
    return clear


# ------------------------------------------------------------------ segments (P4 G2) ----
def segment_keys(fronts: dict[date, int | None], ids: dict[date, dict[str, tuple[int, ...]]],
                 days: list[date]) -> dict[date, int]:
    """P4 G2: a segment is a maximal run of trade dates on which the ZL front and the instrument_ids
    carried by the ZS.v.0 and ZM.v.0 bars are all unchanged. A date on which a root's bars carry two
    instrument_ids is a front change of that root: it starts a segment and the next date starts another
    (READING FeatureCoder2-6). A date with an unknown ZL front or no ZS or ZM bars starts its own segment
    (READING E33:D18 = B-SEG-1). Numbered from 0 at the first date given."""
    out: dict[date, int] = {}
    seg, last_key, last_break = -1, None, True
    for d in days:
        zs, zm = ids[d].get("ZS", ()), ids[d].get("ZM", ())
        key = (fronts[d], tuple(zs), tuple(zm))
        broken = fronts[d] is None or len(zs) != 1 or len(zm) != 1
        if broken or last_break or key != last_key:
            seg += 1
        out[d], last_key, last_break = seg, key, broken
    return out


def dump_json(path: Path, obj: object) -> None:
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def utc_iso(ns: int) -> str:
    return datetime.fromtimestamp(ns / NS, UTC).isoformat()
