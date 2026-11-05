"""E.36 implementation B: the label calendar (P1.4 dates and exclusions, the ZL front, the P3.6
rule 3 release instants, the rule 5 limit prices) and the ZL tick, written independently of
pipeline A's cal36 (never opened).

Sources, each read through the stage guard (guard36; guard33 only until guard36 exists, RULES36
rule 2): the program grains calendar (measure31.grains), the ZL.v.0 symbology in the headers of
the sha256-pinned discovery manifest (0.3: "the instrument_id mapped to ZL.v.0 for D in the
manifest's symbology (measure31.instrument_on)"), data36.zl_definitions() (the ZL_FUT records of
the Z4 files, ts_recv order), and the two sha256-pinned release calendars of P3.6 rule 3.
From E.36's pipeline/ only guard36 and data36's raw loaders are imported (INTERFACE36 1).
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import importlib.util
import io
import json
import re
import sys
from collections import Counter
from datetime import date, time, timedelta
from functools import lru_cache
from pathlib import Path
from types import ModuleType

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PIPELINE36 = HERE.parent / "pipeline"
GUARD33_FILE = REPO / "reports" / "stage_e33_briefs" / "work" / "pipeline" / "guard33.py"
PILOT = REPO / "reports" / "stage_e31_briefs" / "work" / "pilot"
for _p in (str(HERE), str(PILOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import measure31 as m31  # noqa: E402  (E.31 library; its DBN reader is never called)
from labB36 import ct_ns  # noqa: E402

from data.group_session import trade_dates_between  # noqa: E402

ALLOWED_PIPELINE = ("guard36", "data36")  # INTERFACE36 1 lineage rule
UNIVERSE = (date(2020, 12, 1), date(2024, 2, 29))
N_UNIVERSE, N_BURN_IN, N_OOF = 816, 20, 796
FRONT_SYMBOL = "ZL.v.0"
Z3_MANIFEST = REPO / "data" / "vendor" / "databento" / "GLBX.MDP3" / "mbp-1" / "Z3_ZL_v_0" / \
    "manifest.json"
DISCOVERY_MANIFEST_SHA256 = "09396842c4fd5d742c166e5b6ca1327c5eeebfed9b112952b84d15f254c23261"
B3_FILE = REPO / "reports" / "stage_e36_briefs" / "b3_dates.json"
B3_SEED, B3_N = 20261029, 20
LIMIT_ASOF = time(8, 30)  # rule 5: last definition with ts_recv <= 08:30:00 CT on D
RELEASE_CT = time(11, 0)  # rule 3: R = 11:00:00 CT (12:00 ET); NOPA too in discovery
ZL_TICK = 10_000_000  # 0.01 cents/lb in 1e-9 units (0.3; INTERFACE36 2): asserted, read from defs
ZL_TICK_USD = 6.00
UNDEF_PRICE = int(np.iinfo(np.int64).max)
RESEARCH = REPO / "reports" / "stage_e31_briefs" / "research"
RELEASE_FILES = {  # E.32 P3.6 rule 3, sha256 as printed in the protocol
    "usda_releases_ext.csv": "55df3b14f4565f607294e313c0b8fc26f3652df1d4de02a732861b47ba9feb88",
    "usda_releases.csv": "0743c0e27ac963d2d47a691a8b644f10208cb64b8f629a09ac788d829ad45119",
}
NOPA = "NOPA Monthly Crush (not USDA)"
RELEASE_REPORTS = ("USDA WASDE", "NASS Crop Production", "NASS Crop Production Annual",
                   "NASS Grain Stocks", "NASS Prospective Plantings", "NASS Acreage", NOPA)
EXPECTED_RELEASE_COUNTS = {"USDA WASDE": 39, "NASS Crop Production": 39,
                           "NASS Crop Production Annual": 4, "NASS Grain Stocks": 13,
                           "NASS Prospective Plantings": 3, "NASS Acreage": 3, NOPA: 37,
                           "NOPA rule dates": 2}
EXPECTED_NOPA_GAPS = ("2022-11", "2022-12")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ------------------------------------------------------------------ guard and loaders ----
def pipeline_module(name: str) -> ModuleType:
    """Import guard36 or data36 from E.36's pipeline/ (nothing else, INTERFACE36 1)."""
    if name not in ALLOWED_PIPELINE:
        raise ImportError(f"implementation B may not import {name} from pipeline/")
    if str(PIPELINE36) not in sys.path:
        sys.path.append(str(PIPELINE36))  # appended: never shadows implB modules
    return importlib.import_module(name)


@lru_cache(maxsize=1)
def guard() -> ModuleType:
    """guard36 once it exists (RULES36 rule 2); until then guard33, loaded by path only."""
    if (PIPELINE36 / "guard36.py").is_file():
        return pipeline_module("guard36")
    spec = importlib.util.spec_from_file_location("guard33", GUARD33_FILE)
    if spec is None or spec.loader is None:
        raise ImportError("no stage guard available")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guard33"] = mod
    spec.loader.exec_module(mod)
    return mod


def guard_name() -> str:
    return guard().__name__


@lru_cache(maxsize=1)
def data36() -> ModuleType:
    if guard_name() != "guard36":
        raise ImportError("data36 needs guard36 (imported first, DataCoder36's note)")
    mod = pipeline_module("data36")
    for fn in ("load_zl_raw", "zl_definitions"):
        if not callable(getattr(mod, fn, None)):
            raise ImportError(f"data36.{fn} is not available yet")
    return mod


# ------------------------------------------------------------------ dates ----
@lru_cache(maxsize=1)
def calendar():  # noqa: ANN201 - data.group_session.GroupCalendar
    return m31.grains()


@lru_cache(maxsize=1)
def trade_dates() -> tuple[date, ...]:
    """P1.4 universe: the 816 regular grains trade dates 2020-12-01..2024-02-29."""
    days = tuple(sorted(trade_dates_between(calendar(), *UNIVERSE)))
    if len(days) != N_UNIVERSE:
        raise AssertionError(f"expected {N_UNIVERSE} trade dates, found {len(days)}")
    return days


def burn_in_dates() -> tuple[date, ...]:
    return trade_dates()[:N_BURN_IN]


def oof_dates() -> tuple[date, ...]:
    out = trade_dates()[N_BURN_IN:]
    if len(out) != N_OOF:
        raise AssertionError("OOF list length")
    return out


def b3_dates() -> list[date]:
    """The 20 B3 dates of reports/stage_e36_briefs/b3_dates.json, checked against its rule
    recomputed on this module's OOF list (an independent check of the calendar)."""
    data = json.loads(B3_FILE.read_text(encoding="utf-8"))
    oof = oof_dates()
    idx = sorted(np.random.default_rng(B3_SEED).choice(N_OOF, size=B3_N, replace=False).tolist())
    mine = [oof[k].isoformat() for k in idx]
    if idx != list(data["idx"]) or mine != list(data["dates"]):
        raise AssertionError("b3_dates.json differs from its rule on implementation B's OOF list")
    return [date.fromisoformat(s) for s in data["dates"]]


# ------------------------------------------------------------------ fronts ----
@lru_cache(maxsize=1)
def zl_mappings() -> dict[str, list[tuple[date, date, int]]]:
    """ZL.v.0 symbology from the 39 Z3 file headers of the discovery manifest (sha256-pinned)."""
    path = guard().check_path(Z3_MANIFEST)
    raw = Path(path).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != DISCOVERY_MANIFEST_SHA256:
        raise AssertionError(f"discovery manifest sha256 {sha} differs")
    files = [f for f in json.loads(raw)["files"] if f["series"] == "Z3"]
    if len(files) != 39:
        raise AssertionError(f"expected 39 Z3 files in the manifest, found {len(files)}")
    return m31.merge_mappings([f["header"] for f in files])


def zl_front(day: date) -> int | None:
    return m31.instrument_on(zl_mappings(), FRONT_SYMBOL, day)


@lru_cache(maxsize=1)
def exclusions() -> dict[date, tuple[str, ...]]:
    """P1.4 over the 816 dates: (i) a ZL roll date and the trade date after it
    (measure31.roll_reasons on ZL.v.0; every reason it returns excludes, READING E33:LB-14);
    (ii) early-close and scheduled late-open dates (measure31.calendar_reason)."""
    cal = calendar()
    days = list(trade_dates())
    rolls = m31.roll_reasons(zl_mappings(), FRONT_SYMBOL, days, cal)
    out: dict[date, tuple[str, ...]] = {}
    for d in days:
        reasons = [rolls[d]] if d in rolls else []
        cr = m31.calendar_reason(cal, d)
        if cr:
            reasons.append(cr)
        if reasons:
            out[d] = tuple(reasons)
    return out


# ------------------------------------------------------------------ releases ----
def _release_text(name: str) -> str:
    path = guard().check_reference(RESEARCH / name)
    raw = Path(path).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != RELEASE_FILES[name]:
        raise AssertionError(f"{name}: sha256 {sha} differs from the protocol's")
    return raw.decode("utf-8")


@lru_cache(maxsize=1)
def releases() -> tuple[dict[date, tuple[int, ...]], dict[str, object]]:
    """E.32 P3.6 rule 3 parse rule: skip '#' lines; columns date, time_et, report, ...; skip
    rows whose date is not a valid YYYY-MM-DD; keep time_et "12:00" with one of the seven
    reports, whatever the evidence; R = 11:00 CT. A month with no valid NOPA row gets the 15th
    (or the next trade date) at 11:00 CT. Counts asserted. Returns {D: R instants (UTC ns)}."""
    counts: Counter[str] = Counter()
    days_by_report: dict[str, set[date]] = {}
    for name in RELEASE_FILES:
        body = "\n".join(line for line in _release_text(name).splitlines()
                         if not line.startswith("#"))
        for row in csv.reader(io.StringIO(body)):
            if len(row) < 3:
                continue
            day_s, time_et, report = row[0].strip(), row[1].strip(), row[2].strip()
            if not _ISO.match(day_s):
                continue
            try:
                day = date.fromisoformat(day_s)
            except ValueError:
                continue
            if time_et != "12:00" or report not in RELEASE_REPORTS:
                continue
            counts[report] += 1
            days_by_report.setdefault(report, set()).add(day)
    nopa_months = {f"{d:%Y-%m}" for d in days_by_report.get(NOPA, set())}
    months = sorted({f"{d:%Y-%m}" for d in trade_dates()})
    gaps = tuple(m for m in months if m not in nopa_months)
    if gaps != EXPECTED_NOPA_GAPS:
        raise AssertionError(f"NOPA months without a valid row: {gaps}")
    cal = calendar()
    rule_days = []
    for m in gaps:
        d = date.fromisoformat(f"{m}-15")
        while not cal.is_trade_date(d):
            d += timedelta(days=1)
        rule_days.append(d)
    counts["NOPA rule dates"] = len(rule_days)
    found = {k: int(counts.get(k, 0)) for k in EXPECTED_RELEASE_COUNTS}
    if found != EXPECTED_RELEASE_COUNTS or set(counts) - set(EXPECTED_RELEASE_COUNTS):
        raise AssertionError(f"release counts {dict(counts)} differ from P3.6 rule 3")
    out: dict[date, set[int]] = {}
    for days in days_by_report.values():
        for d in days:
            out.setdefault(d, set()).add(ct_ns(d, RELEASE_CT))
    for d in rule_days:
        out.setdefault(d, set()).add(ct_ns(d, RELEASE_CT))
    report: dict[str, object] = dict(found)
    report["nopa_rule_dates"] = [d.isoformat() for d in rule_days]
    return {d: tuple(sorted(v)) for d, v in out.items()}, report


# ------------------------------------------------------------------ definitions ----
def _text(v: object) -> str:
    if isinstance(v, bytes | np.bytes_):
        return v.decode("ascii", "replace").rstrip("\x00").strip()
    if isinstance(v, int | np.integer):
        return chr(int(v)) if 0 < int(v) < 128 else str(int(v))
    return str(v).strip()


@lru_cache(maxsize=1)
def definitions() -> np.ndarray:
    """data36.zl_definitions(): the ZL definition records of the Z4 files, ts_recv order."""
    arr = data36().zl_definitions()
    ts = arr["ts_recv"].astype(np.int64)
    if len(ts) > 1 and bool(np.any(np.diff(ts) < 0)):
        raise AssertionError("definitions not in ts_recv order")
    return arr


def _outright_rows(arr: np.ndarray) -> np.ndarray:
    names = arr.dtype.names or ()
    cls = np.array([_text(v) for v in arr["instrument_class"]]) if "instrument_class" in names \
        else np.array(["F"] * len(arr))
    sym = np.array([_text(v) for v in arr["raw_symbol"]])
    return np.flatnonzero((cls == "F") & np.char.startswith(sym.astype(str), "ZL"))


@lru_cache(maxsize=1)
def zl_tick() -> tuple[int, str]:
    """The ZL tick (1e-9 price units) from the definitions: one min_price_increment over the ZL
    outrights, equal to 0.01 cents/lb; USD check tick x contract size = USD 6.00 (E.31's
    USD-or-cents fix) where the definitions carry the size, else min_price_increment_amount.
    Returns (tick, how the USD value was checked). READING LabelCoder2-5."""
    arr = definitions()
    rows = arr[_outright_rows(arr)]
    if not len(rows):
        raise AssertionError("no ZL outright definition")
    ticks = sorted({int(v) for v in rows["min_price_increment"]})
    if ticks != [ZL_TICK]:
        raise AssertionError(f"ZL outright ticks {ticks} differ from 0.01 cents/lb")
    names = rows.dtype.names or ()
    if "unit_of_measure_qty" in names:
        vals = {ZL_TICK * int(q) / 1e18 for q in rows["unit_of_measure_qty"]}
        how = "unit_of_measure_qty"
    elif "min_price_increment_amount" in names:
        vals = {int(a) / 1e9 for a in rows["min_price_increment_amount"]
                if int(a) not in (UNDEF_PRICE, 0)}
        how = "min_price_increment_amount"
    else:
        return ZL_TICK, "tick only (no size field in the definitions)"
    for v in vals:
        if all(abs(v * f - ZL_TICK_USD) > 1e-6 for f in (1.0, 0.01)):
            raise AssertionError(f"ZL tick value {v} (by {how}) is not USD 6.00")
    return ZL_TICK, f"{how}: {sorted(vals)}"


def limits(day: date, iid: int, defs: np.ndarray | None = None
           ) -> tuple[tuple[int, int] | None, str]:
    """Rule 5: (HL, LL) in ZL ticks of the front's last definition record with
    ts_recv <= 08:30:00 CT on D (one as-of lookup over all ZL definition records in ts_recv
    order: state carried across files and dates). None with the reason in the skip case (no
    record; a limit field UNDEF_PRICE or 0). A malformed pair (HL <= LL) or a limit off the tick
    grid stops the build (READING E33:L18). Literal, weekly bands included (E33:L21)."""
    arr = definitions() if defs is None else defs
    ts = arr["ts_recv"].astype(np.int64)
    upto = int(np.searchsorted(ts, ct_ns(day, LIMIT_ASOF), side="right"))
    mine = np.flatnonzero(arr["instrument_id"][:upto].astype(np.int64) == int(iid))
    if not len(mine):
        return None, "no_definition_record"
    rec = arr[int(mine[-1])]
    hl, ll = int(rec["high_limit_price"]), int(rec["low_limit_price"])
    if hl in (UNDEF_PRICE, 0) or ll in (UNDEF_PRICE, 0):
        return None, "undefined_limit_field"
    if hl <= ll:
        raise AssertionError(f"{day}: malformed limit pair HL <= LL")
    if hl % ZL_TICK or ll % ZL_TICK:
        raise AssertionError(f"{day}: limit prices are not ZL tick multiples")
    return (hl // ZL_TICK, ll // ZL_TICK), ""
