"""E.36 calendar API, pipeline A (brief_DataCoder36 deliverable 3; INTERFACE36 section 4). Names are
fixed: functions may be added, never renamed. Dates may be passed as datetime.date or "YYYY-MM-DD";
dates come back as datetime.date. Times are int64 UTC ns. Prices stay Databento fixed-point int64
(1e-9 units).

- trade_dates(), burn_in(), oof_dates(): the 816 regular grains trade dates 2020-12-01..2024-02-29,
  the first 20, the other 796 (P1.4).
- previous_trade_dates(D, n): the up to n trade dates of the 816 before D (X rule 9: 2020-12-01 has
  none).
- day_bounds(D): [D-1 16:00 CT, D 16:00 CT) in UTC ns; ct_ns(D, "HH:MM:SS"): CT wall time to UTC ns.
- grid_ns(D, h): the decision times of G_h(D), 08:35:00 CT + i min for i = 0..277 - h (278 - h
  minutes); a pure function of the date (no guard, no data; LT13).
- zl_front(D): the ZL.v.0 instrument_id of D in the Z3 symbology (measure31.instrument_on; P0.3).
- bar_ids(root, D): the sorted instrument_ids carried by D's ohlcv-1m bars of root (ZL, ZS, ZM).
- segment_id(D): P4 G2 segments (maximal runs with the ZL front and the ZS, ZM (and ZL) bar ids
  unchanged; a date whose bars carry two ids for a root breaks the segment; READING DataCoder36-4).
- excluded(D) -> (bool, reasons): P1.4 (ZL roll date, the trade date after it, early close or
  holiday, scheduled late open).
- releases(D): P3.6 rule 3 release instants (11:00:00 CT), E.32 rule 3 word for word (cal33's code).
- limits(D) -> (HL, LL) or None: the ZL front's last definition record with ts_recv <= 08:30:00 CT
  on D.
- expiry_trade_dates(D) (C.7, READING E33:CAL-1), monday_or_after_closure(D) (C.10, E33:CAL-6),
  jja(D) (C.15), tick(root) (P0.3).

CLI: cal36.py summary | releases.
"""

# ruff: noqa: I001 - guard36 blocks databento and sets sys.path before the E.31 and repo imports
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import guard36 as g  # noqa: E402  (first: blocks `import databento`)
import data36 as d36  # noqa: E402
import measure31 as m31  # noqa: E402
import mbo_book31 as mb  # noqa: E402
from data.session import ct_ns as _ct_ns  # noqa: E402

CT = ZoneInfo("America/Chicago")
NS = g.NS
N_TRADE_DATES, N_BURN_IN, N_OOF = 816, 20, 796
ZL_SYMBOL = "ZL.v.0"
BAR_ROOTS = g.BAR_ROOTS
UNDEF_PRICE = mb.UNDEF_PRICE
UNDEF_TIMESTAMP = 2**64 - 1
LIMIT_ASOF = "08:30:00"
RELEASE_CT = "11:00:00"
GRID_FIRST = time(8, 35)
GRID_LAST_OFFSET = 277  # 13:12:00 = 08:35:00 + 277 min; G_h ends at 13:12 - h
TICK_ZL = (
    10_000_000  # 0.01 cents/lb in 1e-9 units = USD 6.00 (P0.3), checked against the definitions
)
TICK_FIXED = {"ZS": 250_000_000, "ZM": 100_000_000}  # P0.3 (READING DataCoder36-3)
REASON_ROLL, REASON_AFTER_ROLL = m31.REASON_ROLL, m31.REASON_AFTER_ROLL
REASON_HOLIDAY, REASON_LATE_OPEN = m31.REASON_HOLIDAY, m31.REASON_LATE_OPEN
REASON_NO_MAPPING = m31.REASON_NO_MAPPING

RELEASE_FILES = (g.RESEARCH31 / "usda_releases_ext.csv", g.RESEARCH31 / "usda_releases.csv")
RELEASE_COLUMNS = ["date", "time_et", "report", "source_url", "evidence"]
RELEASE_EXPECTED = {
    "USDA WASDE": 39,
    "NASS Crop Production": 39,
    "NASS Crop Production Annual": 4,
    "NASS Grain Stocks": 13,
    "NASS Prospective Plantings": 3,
    "NASS Acreage": 3,
    "NOPA Monthly Crush (not USDA)": 37,
}
NOPA = "NOPA Monthly Crush (not USDA)"
NOPA_RULE = "NOPA rule date"
NOPA_RULE_MONTHS = ("2022-11", "2022-12")
_ISO = re.compile(r"\d{4}-\d{2}-\d{2}")


def _d(day: date | str) -> date:
    return g._as_date(day)


# ------------------------------------------------------------------ dates ----
@lru_cache(maxsize=1)
def _calendar() -> m31.GroupCalendar:
    return m31.grains()


@lru_cache(maxsize=1)
def _months() -> tuple[str, ...]:
    return tuple(sorted({f["month"] for f in g.source_entries("Z3")}))


@lru_cache(maxsize=1)
def _trade_dates() -> tuple[date, ...]:
    days = tuple(m31.month_trade_dates(_calendar(), list(_months())))
    if len(days) != N_TRADE_DATES or days[0] != g.DISC_FIRST or days[-1] != g.DISC_LAST:
        raise RuntimeError(
            f"expected {N_TRADE_DATES} trade dates 2020-12-01..2024-02-29, "
            f"found {len(days)} ({days[0]}..{days[-1]})"
        )
    return days


@lru_cache(maxsize=1)
def _index() -> dict[date, int]:
    return {d: i for i, d in enumerate(_trade_dates())}


def trade_dates() -> list[date]:
    """The 816 regular grains trade dates 2020-12-01..2024-02-29 (P1.4)."""
    return list(_trade_dates())


def burn_in() -> list[date]:
    """The first 20 trade dates (features only; no rows, trades or daily values)."""
    return list(_trade_dates()[:N_BURN_IN])


def oof_dates() -> list[date]:
    """The 796 OOF dates (trade dates after the burn-in)."""
    out = list(_trade_dates()[N_BURN_IN:])
    if len(out) != N_OOF:
        raise RuntimeError(f"expected {N_OOF} OOF dates, found {len(out)}")
    return out


def is_trade_date(day: date | str) -> bool:
    return _d(day) in _index()


def _pos(day: date | str) -> int:
    d = _d(day)
    if d not in _index():
        raise ValueError(f"{d} is not one of the 816 trade dates")
    return _index()[d]


def previous_trade_dates(day: date | str, n: int) -> list[date]:
    """The up to n trade dates of the 816 before D, oldest first (fewer near the start; none for
    2020-12-01, X rule 9). A date outside the 816 raises ValueError."""
    i = _pos(day)
    return list(_trade_dates()[max(0, i - int(n)) : i])


def day_bounds(day: date | str) -> tuple[int, int]:
    """Trade date D's ts_recv window [D-1 16:00 CT, D 16:00 CT) in UTC ns."""
    return d36.window(_d(day))


def ct_ns(day: date | str, hhmmss: str) -> int:
    """CT wall time "HH:MM:SS" (or "HH:MM") on calendar date D as UTC ns (DST-aware, fold 0; READING
    E33:CAL-8)."""
    parts = [int(x) for x in hhmmss.split(":")]
    if len(parts) == 2:
        parts.append(0)
    return _ct_ns(_d(day), time(*parts))


def grid_ns(day: date | str, h: int) -> np.ndarray:
    """G_h(D): UTC ns of t = 08:35:00 CT + i min on D, i = 0..277 - h (278 - h minutes; LT13). A
    pure function of the calendar date: no guard, no data. Every element is a CT wall-clock minute
    of D."""
    h = int(h)
    if not 1 <= h <= GRID_LAST_OFFSET:
        raise ValueError(f"horizon h must be in 1..{GRID_LAST_OFFSET} minutes, not {h}")
    d = _d(day)
    n = GRID_LAST_OFFSET - h + 1
    start = _ct_ns(d, GRID_FIRST)
    last_wall = (datetime.combine(d, GRID_FIRST) + timedelta(minutes=n - 1)).time()
    out = start + np.arange(n, dtype=np.int64) * np.int64(60 * NS)
    if int(out[-1]) != _ct_ns(d, last_wall):
        raise RuntimeError(f"grid of {d} crosses a UTC-offset change")
    return out


# ------------------------------------------------------------------ fronts ----
@lru_cache(maxsize=1)
def _zl_maps() -> m31.Mappings:
    headers = [f["header"] for f in g.source_entries("Z3")]
    return {ZL_SYMBOL: m31.merge_mappings(headers).get(ZL_SYMBOL, [])}


def _front_on(day: date) -> int | None:
    """ZL.v.0 id on UTC date D from the Z3 header mappings (metadata of allowed files)."""
    return m31.instrument_on(_zl_maps(), ZL_SYMBOL, day)


@lru_cache(maxsize=1)
def _fronts_table() -> dict[date, int]:
    out = {}
    for day in _trade_dates():
        iid = _front_on(day)
        if iid is None:
            raise RuntimeError(f"no ZL.v.0 mapping on {day}")
        out[day] = iid
    return out


def zl_front(day: date | str) -> int:
    """The ZL front on D: the instrument_id mapped to ZL.v.0 for UTC date D in the Z3 symbology
    (P0.3)."""
    return _fronts_table()[_d(day)] if _d(day) in _index() else _raise_not_trade(day)


def _raise_not_trade(day: date | str) -> int:
    raise ValueError(f"{_d(day)} is not one of the 816 trade dates")


@lru_cache(maxsize=1)
def _bar_ids_table() -> dict[str, dict[date, tuple[int, ...]]]:
    out: dict[str, dict[date, tuple[int, ...]]] = {r: {} for r in BAR_ROOTS}
    for day in _trade_dates():
        for root in BAR_ROOTS:
            bars = d36.load_bars_raw(root, day)
            out[root][day] = tuple(sorted(int(x) for x in np.unique(bars["instrument_id"])))
    return out


def bar_ids(root: str, day: date | str) -> tuple[int, ...]:
    """The set of instrument_ids on D's ohlcv-1m bars of root, as a sorted tuple (empty if no bar).
    """
    if root not in BAR_ROOTS:
        raise ValueError(f"root must be one of {BAR_ROOTS}, not {root!r}")
    d = _d(day)
    if d not in _index():
        raise ValueError(f"{d} is not one of the 816 trade dates")
    return _bar_ids_table()[root][d]


def multi_id_dates(root: str) -> list[date]:
    """Trade dates on which root's bars carry two or more instrument_ids (P4 G2 count)."""
    return [d for d in _trade_dates() if len(bar_ids(root, d)) > 1]


# ------------------------------------------------------------------ segments ----
def _segment_key(day: date) -> tuple:
    return (zl_front(day), bar_ids("ZS", day), bar_ids("ZM", day), bar_ids("ZL", day))


@lru_cache(maxsize=1)
def _segments() -> dict[date, int]:
    """READING DataCoder36-4: a new segment starts at D when the ZL front, or the bar ids of ZS, ZM
    or ZL, differ from the previous trade date's, or when any root's bars carry two ids on D (P4 G2:
    such a date is a front change of that root). Numbered from 0 at 2020-12-01 (READING E33:CAL-7).
    """
    out, seg, prev = {}, 0, None
    for day in _trade_dates():
        key = _segment_key(day)
        multi = any(len(bar_ids(r, day)) > 1 for r in BAR_ROOTS)
        if prev is not None and (key != prev or multi):
            seg += 1
        out[day] = seg
        prev = key
    return out


def segment_id(day: date | str) -> int:
    """P4 G2 segment number (0-based) of D."""
    d = _d(day)
    return _segments()[d] if d in _index() else _raise_not_trade(day)


def segment_count() -> int:
    return segment_id(_trade_dates()[-1]) + 1


# ------------------------------------------------------------------ exclusions ----
def _prev_cal_trade_date(day: date) -> date:
    cal, prev = _calendar(), day - timedelta(days=1)
    while not (cal.covers(prev) and cal.is_trade_date(prev)):
        prev -= timedelta(days=1)
    return prev


@lru_cache(maxsize=1)
def _exclusions() -> dict[date, tuple[str, ...]]:
    """Every reason of P1.4 per trade date. Roll: the ZL.v.0 instrument on D differs from the one on
    the previous grains trade date (measure31.roll_reasons applied to ZL; for 2020-12-01 the
    previous date's mapping is read from the first Z3 file's symbology header, READING E33:CAL-3);
    after roll: the trade date after a roll date; calendar: measure31.calendar_reason. Every reason
    excludes (READING E33:CAL-2)."""
    cal, days = _calendar(), _trade_dates()
    reasons: dict[date, set[str]] = {d: set() for d in days}
    for i, day in enumerate(days):
        iid = _front_on(day)
        before = _front_on(_prev_cal_trade_date(day))
        if iid is None or before is None:
            reasons[day].add(REASON_NO_MAPPING)
        elif iid != before:
            reasons[day].add(REASON_ROLL)
            if i + 1 < len(days):
                reasons[days[i + 1]].add(REASON_AFTER_ROLL)
        why = m31.calendar_reason(cal, day)
        if why:
            reasons[day].add(why)
    theirs = m31.roll_reasons(_zl_maps(), ZL_SYMBOL, list(days), cal)
    ours = {
        d for d, r in reasons.items() if r & {REASON_ROLL, REASON_AFTER_ROLL, REASON_NO_MAPPING}
    }
    theirs_in = {d for d in theirs if d in reasons}
    if ours != theirs_in:
        raise RuntimeError(
            f"roll exclusions differ from measure31.roll_reasons: {sorted(ours ^ theirs_in)}"
        )
    return {d: tuple(sorted(r)) for d, r in reasons.items()}


def excluded(day: date | str) -> tuple[bool, tuple[str, ...]]:
    """(True, reasons) if D is excluded from trading by P1.4, else (False, ())."""
    d = _d(day)
    if d not in _index():
        raise ValueError(f"{d} is not one of the 816 trade dates")
    r = _exclusions()[d]
    return bool(r), r


def exclusion_counts(dates: list[date] | None = None) -> dict[str, int]:
    """Counts by reason (a date counts under each of its reasons) and the distinct dates."""
    days = list(_trade_dates()) if dates is None else [_d(x) for x in dates]
    c: Counter[str] = Counter()
    for d in days:
        for r in _exclusions()[d]:
            c[r] += 1
    c["excluded_dates"] = sum(1 for d in days if _exclusions()[d])
    return dict(sorted(c.items()))


def front_change_dates() -> list[date]:
    """[quote removed: 17 words]"""
    days = _trade_dates()
    return [b for a, b in zip(days, days[1:], strict=False) if zl_front(a) != zl_front(b)]


# ------------------------------------------------------------------ releases (cal33's code) ----
def parse_release_lines(lines: list[str], where: str = "") -> list[tuple[date, str, int]]:
    """P3.6 rule 3 parse rule: skip lines starting with "#"; columns date, time_et, report,
    source_url, evidence; skip rows whose date is not a valid YYYY-MM-DD; keep rows with time_et
    "12:00" and report exactly one of the seven names (any evidence grade); R = 11:00:00 CT."""
    reader = csv.DictReader([ln for ln in lines if not ln.startswith("#")])
    if reader.fieldnames != RELEASE_COLUMNS:
        raise RuntimeError(f"{where}: columns {reader.fieldnames} != {RELEASE_COLUMNS}")
    rows = []
    for row in reader:
        raw = row["date"] or ""
        if not _ISO.fullmatch(raw):
            continue
        try:
            day = date.fromisoformat(raw)
        except ValueError:
            continue
        if row["time_et"] != "12:00" or row["report"] not in RELEASE_EXPECTED:
            continue
        rows.append((day, row["report"], ct_ns(day, RELEASE_CT)))
    return rows


@lru_cache(maxsize=1)
def release_table() -> tuple[tuple[date, str, int], ...]:
    """(date, report, R_ns) of every P3.6 rule-3 release row plus the NOPA rule dates, sorted.
    Asserts the protocol's counts; raises on any other count. The discovery calendar keeps R = 11:00
    CT for NOPA (P3.6 rule 3)."""
    rows: list[tuple[date, str, int]] = []
    for path in RELEASE_FILES:
        g.check_reference(path)
        with path.open(encoding="utf-8", newline="") as fh:
            rows.extend(parse_release_lines(list(fh), str(path)))
    counts = Counter(r for _, r, _ in rows)
    if dict(counts) != RELEASE_EXPECTED:
        raise RuntimeError(f"P3.6 release counts {dict(counts)} != expected {RELEASE_EXPECTED}")
    months = list(_months())
    with_nopa = {f"{d:%Y-%m}" for d, r, _ in rows if r == NOPA}
    missing = tuple(m for m in months if m not in with_nopa)
    if missing != NOPA_RULE_MONTHS:
        raise RuntimeError(f"months without a NOPA row {missing} != {NOPA_RULE_MONTHS}")
    cal = _calendar()
    for m in missing:
        day = date.fromisoformat(f"{m}-15")
        while not (cal.covers(day) and cal.is_trade_date(day)):
            day += timedelta(days=1)
        rows.append((day, NOPA_RULE, ct_ns(day, RELEASE_CT)))
    if sum(1 for _, r, _ in rows if r == NOPA_RULE) != 2:
        raise RuntimeError("expected 2 NOPA rule dates")
    return tuple(sorted(rows))


@lru_cache(maxsize=1)
def _releases_by_date() -> dict[date, tuple[int, ...]]:
    out: dict[date, set[int]] = {}
    for day, _, r in release_table():
        out.setdefault(day, set()).add(r)
    return {d: tuple(sorted(v)) for d, v in out.items()}


def releases(day: date | str) -> list[int]:
    """Sorted unique release instants R (UTC ns, 11:00:00 CT) of P3.6 rule 3 on D."""
    return list(_releases_by_date().get(_d(day), ()))


# ------------------------------------------------------------------ definitions ----
@lru_cache(maxsize=1)
def _defs_by_instrument() -> dict[int, np.ndarray]:
    arr = d36.zl_definitions()
    order = np.argsort(arr["instrument_id"], kind="stable")  # keeps ts_recv order per id
    s = arr[order]
    ids, starts = np.unique(s["instrument_id"], return_index=True)
    bounds = list(starts) + [len(s)]
    return {int(i): s[bounds[k] : bounds[k + 1]] for k, i in enumerate(ids)}


def front_definition(day: date | str, asof: str = LIMIT_ASOF) -> np.void | None:
    """The ZL front's last definition record with ts_recv <= asof CT on D (as-of over the ZL records
    of all Z4 files in ts_recv order, state carried across files and dates; READING E33:CAL-5), or
    None."""
    d = _d(day)
    recs = _defs_by_instrument().get(zl_front(d))
    if recs is None or len(recs) == 0:
        return None
    k = int(np.searchsorted(recs["ts_recv"], np.int64(ct_ns(d, asof)), side="right")) - 1
    return recs[k] if k >= 0 else None


def limits_of(rec: np.void | None) -> tuple[int, int] | None:
    """(HL, LL) of one definition record, None if absent or either is UNDEF_PRICE or 0."""
    if rec is None:
        return None
    hl, ll = int(rec["high_limit_price"]), int(rec["low_limit_price"])
    if hl in (UNDEF_PRICE, 0) or ll in (UNDEF_PRICE, 0):
        return None
    return hl, ll


def limits(day: date | str) -> tuple[int, int] | None:
    """(HL, LL) of the ZL front's last definition with ts_recv <= 08:30:00 CT on D (P3.6 rule 5),
    int64 1e-9 units (US cents/lb); None if there is no such record or either field is UNDEF_PRICE
    (2^63 - 1) or 0 (the limit-proximity part is then skipped for D and the date is counted)."""
    return limits_of(front_definition(day))


def limits_none_dates(dates: list[date] | None = None) -> list[date]:
    days = list(_trade_dates()) if dates is None else [_d(x) for x in dates]
    return [d for d in days if limits(d) is None]


def expiry_trade_dates(day: date | str) -> int | None:
    """READING E33:CAL-1: the number of grains trade dates T with D < T <= E, E = the CT calendar
    date of the expiration of the ZL front of D per its last definition with ts_recv <= 08:30:00 CT
    on D (0 on the expiration date itself). None if no definition or the expiration is undefined.
    C.7 = min(this, 60) / 60."""
    d = _d(day)
    rec = front_definition(d)
    if rec is None or int(rec["expiration"]) in (UNDEF_TIMESTAMP, 0):
        return None
    exp = datetime.fromtimestamp(int(rec["expiration"]) / NS, CT).date()
    cal, n, cur = _calendar(), 0, d + timedelta(days=1)
    while cur <= exp:
        if not cal.covers(cur):
            raise RuntimeError(f"grains calendar does not cover {cur}")
        n += int(cal.is_trade_date(cur))
        cur += timedelta(days=1)
    return n


# ------------------------------------------------------------------ calendar flags ----
def monday_or_after_closure(day: date | str) -> bool:
    """C.10: D is a Monday, or a calendar day strictly between the previous grains trade date and D
    is a full closure (READING E33:CAL-6)."""
    d = _d(day)
    if d.weekday() == 0:
        return True
    cal, prev = _calendar(), _prev_cal_trade_date(d)
    cur = prev + timedelta(days=1)
    while cur < d:
        if cal.is_full_closure(cur):
            return True
        cur += timedelta(days=1)
    return False


def jja(day: date | str) -> bool:
    """C.15: D falls in June, July or August."""
    return _d(day).month in (6, 7, 8)


@lru_cache(maxsize=1)
def _bar_price_off_tick() -> dict[str, int]:
    """Count of bar prices (open, high, low, close) of each root that are not multiples of its tick.
    """
    out = {}
    for root in BAR_ROOTS:
        t = TICK_ZL if root == "ZL" else TICK_FIXED[root]
        n = 0
        for month, _, _ in g.bar_files(root):
            arr = d36._bar_month(root, month)
            for f in ("open", "high", "low", "close"):
                n += int(np.count_nonzero(arr[f] % t))
        out[root] = n
    return out


@lru_cache(maxsize=3)
def tick(root: str) -> int:
    """P0.3 tick of root in 1e-9 price units. ZL: from the Z4 min_price_increment of the ZL
    outrights after measure31.checked_tick (E.31's ZS/ZL fix: ZL quotes are US cents; tick x
    contract size = USD 6.00); must be 10_000_000 (0.01 c/lb). ZS 250_000_000 (0.25 c/bu) and ZM
    100_000_000 (0.10 USD/short ton): from P0.3, since only the ZL definition records are allowed
    (READING DataCoder36-3); every bar price of the root must be a multiple of its tick."""
    if root not in BAR_ROOTS:
        raise ValueError(f"root must be ZL, ZS or ZM, not {root!r}")
    if root == "ZL":
        defs = m31.definition_rows(d36.zl_definitions())
        if {v["root"] for v in defs.values()} != {"ZL"}:
            raise RuntimeError("ZL definition rows hold another root")
        t = int(m31.checked_tick(defs, "ZL"))
        if t != TICK_ZL:
            raise RuntimeError(f"ZL tick {t} != {TICK_ZL} (0.01 c/lb)")
    else:
        t = TICK_FIXED[root]
    off = _bar_price_off_tick()[root]
    if off:
        raise RuntimeError(f"{off} {root} bar prices are not multiples of the tick {t}")
    return t


# ------------------------------------------------------------------ CLI ----
def summary() -> dict:
    days, oof = trade_dates(), oof_dates()
    table = release_table()
    none_all = limits_none_dates()
    exp = [expiry_trade_dates(d) for d in days]
    zl_bar_vs_front = [d.isoformat() for d in days if bar_ids("ZL", d) != (zl_front(d),)]
    seg_without_zl_bars = 1 + sum(
        1
        for a, b in zip(days, days[1:], strict=False)
        if (zl_front(a), bar_ids("ZS", a), bar_ids("ZM", a))
        != (zl_front(b), bar_ids("ZS", b), bar_ids("ZM", b))
        or any(len(bar_ids(r, b)) > 1 for r in ("ZS", "ZM"))
    )
    bar_changes = {
        r: [
            b.isoformat()
            for a, b in zip(days, days[1:], strict=False)
            if bar_ids(r, a) != bar_ids(r, b)
        ]
        for r in BAR_ROOTS
    }
    return {
        "trade_dates": len(days),
        "burn_in": len(burn_in()),
        "oof": len(oof),
        "first_oof": oof[0].isoformat(),
        "exclusions_816": exclusion_counts(),
        "exclusions_oof": exclusion_counts(oof),
        "excluded_dates_816": [d.isoformat() for d in days if excluded(d)[0]],
        "zl_front_change_dates": [d.isoformat() for d in front_change_dates()],
        "segments": segment_count(),
        "segments_without_zl_bar_ids": seg_without_zl_bars,
        "multi_id_bar_dates": {r: [d.isoformat() for d in multi_id_dates(r)] for r in BAR_ROOTS},
        "bar_id_change_dates": bar_changes,
        "zl_bar_ids_differ_from_front": zl_bar_vs_front,
        "release_counts": dict(sorted(Counter(r for _, r, _ in table).items())),
        "nopa_rule_dates": [d.isoformat() for d, r, _ in table if r == NOPA_RULE],
        "release_dates": len(_releases_by_date()),
        "release_dates_not_trade_dates": sorted(
            d.isoformat() for d in _releases_by_date() if d not in _index()
        ),
        "release_trade_dates_816": sum(1 for d in days if releases(d)),
        "release_trade_dates_oof": sum(1 for d in oof if releases(d)),
        "limits_none_816": len(none_all),
        "limits_none_oof": sum(1 for d in none_all if d in set(oof)),
        "limits_none_dates": [d.isoformat() for d in none_all],
        "expiry_none": sum(1 for e in exp if e is None),
        "expiry_min_max": [
            min(e for e in exp if e is not None),
            max(e for e in exp if e is not None),
        ],
        "monday_or_after_closure_816": sum(monday_or_after_closure(d) for d in days),
        "jja_816": sum(jja(d) for d in days),
        "ticks": {r: tick(r) for r in BAR_ROOTS},
        "bar_prices_off_tick": _bar_price_off_tick(),
    }


def main(argv: list[str] | None = None) -> int:
    import json

    args = sys.argv[1:] if argv is None else argv
    if args == ["summary"]:
        print(json.dumps(summary(), indent=1))
        return 0
    if args == ["releases"]:
        table = release_table()
        for report, n in sorted(Counter(r for _, r, _ in table).items()):
            print(f"{report}: {n}")
        for day, report, r in table:
            print(f"{day.isoformat()}\t{report}\t{r}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
