"""E.36 data guard (protocol v1.1 P1.2 and P1.5 firewall rule 1; brief_DataCoder36 deliverable 1).

A copy of E.33's guard33 (reports/stage_e33_briefs/work/pipeline/guard33.py) with the allowlist
changed (X rule 1). Every E.36 real-data read goes through this module. It refuses, by raising
``GuardRefused``:

guard33's refusals, kept:
- anything under data/sealed/ (both spellings, symlinks resolved; guard33 refused
  data/sealed/SOY_test_v1, P1.2 names data/sealed/ whole) and any original location of a sealed file
  listed in docs/soy_test/SOY_TEST_MANIFEST.json;
- any ZL, ZS or ZM data with a trade date in 2017-05-01..2020-11-30 or on or after 2024-03-01, by
  requested trade date and by any date span readable from a path component (file or folder name);
  dates before 2020-12-01 are refused too (no allowed file holds them; READING E33:DG-2);
- any record with ts_recv before 2020-11-30T22:00:00Z or ts_recv / ts_event on or after 2024-03-01
  (READING E33:DG-1);
- reports/stage_e32_briefs/seal/derived_unsealed_files.tsv and every file it lists (or a folder
  holding one);
- reports/stage_e31_briefs/work/pilot/runs/.
Added for E.36 (P1.2, brief deliverable 1):
- the Z1 (ZM MBO) and Z2 (ZS MBP-1) discovery folders and files (their manifest copies included);
- E.31's ZM split store derived/e31/Z1;
- every derived/e33 path other than derived/e33/split/ZL (split/ZS, features, labels, search,
  proofs, implB);
- data/vendor/databento/rolls/*; reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv;
- the ML caches ~/.cache/propexp_*; any .env file;
- every other root's market data (anything else under the vendor tree or the large-storage derived
  tree).

Allowlist (P1.1, P1.2): the 39 Z3 (ZL MBP-1) and 39 Z4 (definition) files of manifest 09396842...
with the Z3 and Z4 manifest copies and folders; the 117 ohlcv-1m files of
reports/stage_e36_briefs/bar_files_e36.sha256 (each file's sha256 is checked against that list on
its first check in a process; mismatch or absence is refused); E.33's ZL split store
derived/e33/split/ZL; the P3.6 release calendars (sha256-pinned); the program calendar files
(data.calendars.grains, data.cme_calendar, data.hist_calendar); the E.36 DERIVED tree derived/e36.
Everything else is refused.

On import this module raises ImportError if ``databento`` (the package holding the Databento API
client) is already imported, and otherwise sets ``sys.modules["databento"] = None`` so that any
later ``import databento`` fails (RULES36 rule 3). Local DBN files are decoded with
``databento_dbn`` dtypes and ``zstandard`` only (data36).

API: ``check_path(path)``, ``check_date(D)``, ``check_request(path, first_date, last_date)``,
``check_records(ts_recv, ts_event, where)``, ``check_reference(path)``, plus ``bar_files(root)``,
``source_entries(series)`` and ``verify_source_sha(path)`` for data36. CLI: ``python guard36.py
dry-check``.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import re
import sys
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np


# ------------------------------------------------------------------ databento block ----
def _block_databento() -> None:
    """RULES36 rule 3: raise if databento is already imported, else make every later import fail."""
    loaded = sorted(
        k
        for k, v in sys.modules.items()
        if (k == "databento" or k.startswith("databento.")) and v is not None
    )
    if loaded:
        raise ImportError(
            f"guard36: the databento package is already imported ({loaded}); "
            "E.36 never imports it (RULES36 rule 3)"
        )
    sys.modules["databento"] = None  # type: ignore[assignment]


_block_databento()

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PILOT = REPO / "reports" / "stage_e31_briefs" / "work" / "pilot"
for _p in (str(REPO), str(PILOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

NS = 1_000_000_000
DISCOVERY_MANIFEST_SHA256 = "09396842c4fd5d742c166e5b6ca1327c5eeebfed9b112952b84d15f254c23261"
VENDOR = REPO / "data" / "vendor" / "databento" / "GLBX.MDP3"
DISCOVERY_DIRS = {
    "Z1": VENDOR / "mbo" / "Z1_ZM_v_0-ZM_v_1",
    "Z2": VENDOR / "mbp-1" / "Z2_ZS_v_0",
    "Z3": VENDOR / "mbp-1" / "Z3_ZL_v_0",
    "Z4": VENDOR / "definition" / "Z4_ZM_FUT-ZS_FUT-ZL_FUT",
}
ALLOWED_SERIES = ("Z3", "Z4")
REFUSED_SERIES = ("Z1", "Z2")
N_DISCOVERY_FILES, N_PER_SERIES = 156, 39
OHLCV = VENDOR / "ohlcv-1m"
BAR_ROOTS = ("ZL", "ZS", "ZM")
BAR_LIST = REPO / "reports" / "stage_e36_briefs" / "bar_files_e36.sha256"
BAR_LIST_SHA256 = "1f92c7afad0d2ade371565beaa517ff3ef9b5e703ae19c7f40443aaed76fd389"
BAR_MONTH_FIRST, BAR_MONTH_LAST = "2020-12", "2024-02"
LARGE = Path("/mnt/large-storage/market_data/PropExperiment")
LARGE_DERIVED = LARGE / "derived"
E31_Z1 = LARGE_DERIVED / "e31" / "Z1"
E33_DERIVED = LARGE_DERIVED / "e33"
E33_SPLIT_ZL = E33_DERIVED / "split" / "ZL"
DERIVED = LARGE_DERIVED / "e36"
SEALED_ROOT = REPO / "data" / "sealed"
SEALED = SEALED_ROOT / "SOY_test_v1"
SEAL_MANIFEST = REPO / "docs" / "soy_test" / "SOY_TEST_MANIFEST.json"
UNSEALED_TSV = REPO / "reports" / "stage_e32_briefs" / "seal" / "derived_unsealed_files.tsv"
E31_RUNS = PILOT / "runs"
ROLLS = REPO / "data" / "vendor" / "databento" / "rolls"
FRED_CSV = REPO / "reports" / "stage_e20_briefs" / "pages" / "ZL" / "fred_PSOILUSDM.csv"
CACHE = Path.home() / ".cache"
CACHE_PREFIX = "propexp_"
RESEARCH31 = REPO / "reports" / "stage_e31_briefs" / "research"
# P3.6 rule 3: the release calendars, read as reference data (sha256 from the protocol)
REFERENCE_FILES = {
    RESEARCH31
    / "usda_releases.csv": "0743c0e27ac963d2d47a691a8b644f10208cb64b8f629a09ac788d829ad45119",
    RESEARCH31
    / "usda_releases_ext.csv": "55df3b14f4565f607294e313c0b8fc26f3652df1d4de02a732861b47ba9feb88",
    BAR_LIST: BAR_LIST_SHA256,  # the P1.1 bar reference list (pipeline freeze)
}
PROGRAM_CALENDARS = (  # P1.2: data.calendars.grains, data.cme_calendar, data.hist_calendar
    REPO / "data" / "calendars" / "__init__.py",
    REPO / "data" / "calendars" / "grains.py",
    REPO / "data" / "cme_calendar.py",
    REPO / "data" / "hist_calendar.py",
    REPO / "data" / "calendars" / "hist2010" / "grains.json",
)

TEST_FIRST, TEST_LAST = date(2017, 5, 1), date(2020, 11, 30)  # P1.2, seal manifest
DISC_FIRST, DISC_LAST = date(2020, 12, 1), date(2024, 2, 29)  # P1.4
CUTOFF_DATE = date(2024, 3, 1)
CUTOFF_NS = 1_709_251_200 * NS  # 2024-03-01T00:00:00Z
SEAL_START_NS = 1_493_586_000 * NS  # 2017-04-30T21:00:00Z (seal manifest window_utc[0])
SEAL_END_NS = 1_606_773_600 * NS  # 2020-11-30T22:00:00Z (seal manifest window_utc[1])


class GuardRefused(RuntimeError):
    """A path, date or record E.36 may not read (P1.2)."""


def _refuse(kind: str, detail: str) -> GuardRefused:
    return GuardRefused(f"REFUSED (P1.2 {kind}): {detail}")


# ------------------------------------------------------------------ spellings ----
def _spellings(path: str | Path) -> tuple[Path, Path]:
    """The absolute path as written (no symlink resolution) and fully resolved."""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    absolute = Path(*_normalise(p.parts))
    return absolute, p.resolve(strict=False)


def _normalise(parts: tuple[str, ...]) -> list[str]:
    out: list[str] = []
    for part in parts:
        if part == "..":
            if len(out) > 1:
                out.pop()
        elif part != ".":
            out.append(part)
    return out


def _under(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def _roots(root: Path) -> tuple[Path, Path]:
    return _spellings(root)


def _any_under(spellings: tuple[Path, ...], root: Path) -> bool:
    return any(_under(s, r) for s in spellings for r in _roots(root))


# ------------------------------------------------------------------ lists ----
@lru_cache(maxsize=1)
def _seal() -> dict:
    data = json.loads(SEAL_MANIFEST.read_text(encoding="utf-8"))
    window = [datetime.fromisoformat(w) for w in data["window_utc"]]
    if (int(window[0].timestamp()) * NS, int(window[1].timestamp()) * NS) != (
        SEAL_START_NS,
        SEAL_END_NS,
    ):
        raise GuardRefused(f"seal manifest window {data['window_utc']} differs from the guard's")
    if (data["first_trade_date"], data["last_trade_date"]) != (
        TEST_FIRST.isoformat(),
        TEST_LAST.isoformat(),
    ):
        raise GuardRefused("seal manifest trade-date range differs from the guard's")
    originals: set[Path] = set()
    for rec in data.get("raw_files", []):
        if rec.get("original_path"):
            originals.update(_spellings(rec["original_path"]))
        if rec.get("original_relpath"):
            originals.update(_spellings(REPO / rec["original_relpath"]))
    return {
        "originals": frozenset(originals),
        "first_sealed_relpath": (data.get("raw_files") or [{}])[0].get("sealed_relpath"),
    }


@lru_cache(maxsize=1)
def _unsealed() -> frozenset[Path]:
    out: set[Path] = set()
    lines = UNSEALED_TSV.read_text(encoding="utf-8").splitlines()
    for line in lines[1:]:
        if not line.strip():
            continue
        raw = line.split("\t")[0].strip()
        p = Path(raw) if Path(raw).is_absolute() else REPO / raw
        out.update(_spellings(p))
    return frozenset(out)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 22), b""):
            digest.update(block)
    return digest.hexdigest()


@lru_cache(maxsize=1)
def discovery_manifest() -> dict:
    """The discovery manifest, read from the Z3 and Z4 copies only (both sha256-checked)."""
    text = None
    for series in ALLOWED_SERIES:
        path = DISCOVERY_DIRS[series] / "manifest.json"
        digest = _sha256(path)
        if digest != DISCOVERY_MANIFEST_SHA256:
            raise GuardRefused(
                f"{path}: sha256 {digest} is not the discovery manifest {DISCOVERY_MANIFEST_SHA256}"
            )
        text = path.read_text(encoding="utf-8")
    data = json.loads(text or "{}")
    if len(data.get("files", [])) != N_DISCOVERY_FILES:
        raise GuardRefused(f"discovery manifest lists {len(data.get('files', []))} files, not 156")
    return data


def source_entries(series: str) -> list[dict]:
    """The manifest entries of an allowed series (Z3 or Z4), month order, 39 each."""
    if series not in ALLOWED_SERIES:
        raise _refuse(
            "Z1/Z2 discovery series",
            f"series {series!r} is not read by E.36 (only Z3 ZL MBP-1 and Z4 definitions)",
        )
    out = sorted(
        (f for f in discovery_manifest()["files"] if f["series"] == series),
        key=lambda f: f["month"],
    )
    if len(out) != N_PER_SERIES:
        raise GuardRefused(f"discovery manifest: {len(out)} {series} files, expected 39")
    return out


_BAR_NAME = re.compile(r"range=(\d{4}-\d{2})-01_(\d{4}-\d{2})-01\.dbn\.zst")


def _months(first: str, last: str) -> list[str]:
    out, y, m = [], int(first[:4]), int(first[5:7])
    while f"{y:04d}-{m:02d}" <= last:
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


@lru_cache(maxsize=1)
def _bar_list() -> dict[str, tuple[tuple[Path, str], ...]]:
    """The 117 bar files of the P1.1 reference list by root, month order: (resolved path, sha256).
    """
    found = _sha256(BAR_LIST)
    if found != BAR_LIST_SHA256:
        raise GuardRefused(f"{BAR_LIST}: sha256 {found} != pinned {BAR_LIST_SHA256}")
    want_months = _months(BAR_MONTH_FIRST, BAR_MONTH_LAST)
    by_root: dict[str, list[tuple[str, Path, str]]] = {r: [] for r in BAR_ROOTS}
    ohlcv_res = OHLCV.resolve()
    for line in BAR_LIST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, raw = line.split(None, 1)
        p = Path(raw.strip()).resolve(strict=False)
        m = _BAR_NAME.fullmatch(p.name)
        root = p.parent.name[:-4] if p.parent.name.endswith("_v_0") else ""
        if (
            m is None
            or root not in BAR_ROOTS
            or p.parent.parent != ohlcv_res
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
        ):
            raise GuardRefused(f"{BAR_LIST}: unexpected line {line!r}")
        by_root[root].append((m.group(1), p, digest))
    out = {}
    for root, rows in by_root.items():
        rows.sort()
        if [r[0] for r in rows] != want_months:
            raise GuardRefused(
                f"{BAR_LIST}: {root} months are not {BAR_MONTH_FIRST}..{BAR_MONTH_LAST} once each"
            )
        out[root] = tuple((p, d) for _, p, d in rows)
    return out


def bar_files(root: str) -> list[tuple[str, Path, str]]:
    """(month 'YYYY-MM', resolved path, sha256) of the 39 bar files of root, month order."""
    if root not in BAR_ROOTS:
        raise _refuse("not on the E.36 allowlist", f"bars of root {root!r} (only ZL, ZS, ZM)")
    months = _months(BAR_MONTH_FIRST, BAR_MONTH_LAST)
    return [(m, p, d) for m, (p, d) in zip(months, _bar_list()[root], strict=True)]


@lru_cache(maxsize=1)
def _bar_sha() -> dict[Path, str]:
    return {p: d for rows in _bar_list().values() for p, d in rows}


@lru_cache(maxsize=1)
def _source_sha() -> dict[Path, str]:
    out: dict[Path, str] = {}
    for series in ALLOWED_SERIES:
        for f in source_entries(series):
            out[Path(f["path"]).resolve(strict=False)] = str(f["sha256"])
    return out


@lru_cache(maxsize=1)
def _allowed_files() -> frozenset[Path]:
    out: set[Path] = set()
    for series in ALLOWED_SERIES:
        for f in source_entries(series):
            out.update(_spellings(f["path"]))
        out.update(_spellings(DISCOVERY_DIRS[series] / "manifest.json"))
        out.update(_spellings(DISCOVERY_DIRS[series]))
    for p in _bar_sha():
        out.update(_spellings(p))
    for ref in REFERENCE_FILES:
        out.update(_spellings(ref))
    for cal in PROGRAM_CALENDARS:
        out.update(_spellings(cal))
    return frozenset(out)


_VERIFIED: dict[Path, str] = {}  # resolved path -> sha256 checked in this process


def _verify(resolved: Path, want: str, kind: str) -> None:
    if _VERIFIED.get(resolved) == want:
        return
    if not resolved.is_file():
        raise _refuse(kind, f"{resolved} is missing")
    found = _sha256(resolved)
    if found != want:
        raise _refuse(kind, f"{resolved}: sha256 {found} != reference {want}")
    _VERIFIED[resolved] = found


def verify_source_sha(path: str | Path) -> Path:
    """check_path plus the sha256 of a Z3/Z4 file against the manifest, or of a bar file against the
    bar list (once per process); returns the resolved path."""
    resolved = check_path(path)
    if resolved in _bar_sha():
        return resolved  # verified inside check_path
    if resolved not in _source_sha():
        raise _refuse(
            "not on the E.36 allowlist", f"{path} is not a Z3/Z4 discovery file or a bar file"
        )
    _verify(resolved, _source_sha()[resolved], "discovery file sha256")
    return resolved


# ------------------------------------------------------------------ dates in names ----
_STAMP = r"(\d{4}-\d{2}-\d{2})(?:T(\d{2})(\d{2})(\d{2})Z)?"
_RANGE = re.compile(rf"range={_STAMP}_{_STAMP}")  # end exclusive (Databento request range)
_BATCH = re.compile(r"(\d{4}-\d{2}-\d{2})_(\d{4}-\d{2}-\d{2})")  # end inclusive
_DAY = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
_MONTH = re.compile(r"(?<!\d)(\d{4})-(\d{2})(?![\d-])")


def _instant(day: str, hh: str | None, mm: str | None, ss: str | None) -> int:
    d = date.fromisoformat(day)
    moment = datetime(d.year, d.month, d.day, int(hh or 0), int(mm or 0), int(ss or 0), tzinfo=UTC)
    return int(moment.timestamp()) * NS


def _check_span_ns(start_ns: int, end_ns: int, where: str) -> None:
    """A UTC span [start, end) read from a name: refuse if it meets the seal window, reaches
    2024-03-01 or starts before the seal window's end without being wholly before it."""
    if start_ns < SEAL_END_NS and end_ns > SEAL_START_NS:
        raise _refuse(
            "soy test window",
            f"{where}: its date span meets the sealed window "
            "2017-04-30T21:00Z..2020-11-30T22:00Z (trade dates 2017-05-01..2020-11-30)",
        )
    if end_ns > CUTOFF_NS:
        raise _refuse(
            "on or after 2024-03-01", f"{where}: its date span reaches past 2024-03-01T00:00:00Z"
        )
    if start_ns < SEAL_START_NS:
        raise _refuse(
            "outside the discovery span",
            f"{where}: its date span lies before 2020-12-01 (no allowed file holds it)",
        )


def _check_name(component: str, where: str) -> None:
    rest = component
    for m in _RANGE.finditer(component):
        start = _instant(m.group(1), m.group(2), m.group(3), m.group(4))
        end = _instant(m.group(5), m.group(6), m.group(7), m.group(8))
        _check_span_ns(start, end, where)
        rest = rest.replace(m.group(0), " ")
    for m in _BATCH.finditer(rest):
        first, last = date.fromisoformat(m.group(1)), date.fromisoformat(m.group(2))
        _check_date_span(first, last, where)
        rest = rest.replace(m.group(0), " ")
    for m in _DAY.finditer(rest):
        try:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            continue
        check_date(d, where=where)
    rest = _DAY.sub(" ", rest)
    for m in _MONTH.finditer(rest):
        year, month = int(m.group(1)), int(m.group(2))
        if not 1 <= month <= 12 or year < 1990:
            continue
        first = date(year, month, 1)
        last = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        _check_date_span(first, last, where)


def _check_date_span(first: date, last: date, where: str) -> None:
    if first > last:
        raise _refuse("bad request", f"{where}: first date {first} is after last date {last}")
    if first <= TEST_LAST and last >= TEST_FIRST:
        raise _refuse(
            "soy test window",
            f"{where}: dates {first}..{last} meet the soy test window 2017-05-01..2020-11-30",
        )
    check_date(first, where=where)
    check_date(last, where=where)


# ------------------------------------------------------------------ API ----
def _as_date(d: date | datetime | str | np.datetime64) -> date:
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    if isinstance(d, np.datetime64):
        return date.fromisoformat(str(d.astype("datetime64[D]")))
    return date.fromisoformat(str(d)[:10])


def check_date(d: date | datetime | str, where: str = "") -> date:
    """Refuse a trade date in the soy test window (2017-05-01..2020-11-30), on or after 2024-03-01,
    or otherwise outside the discovery universe 2020-12-01..2024-02-29."""
    day = _as_date(d)
    label = f"{where}: " if where else ""
    if TEST_FIRST <= day <= TEST_LAST:
        raise _refuse(
            "soy test window",
            f"{label}date {day} lies in the sealed soy test window "
            "2017-05-01..2020-11-30 (ZM, ZS, ZL)",
        )
    if day >= CUTOFF_DATE:
        raise _refuse("on or after 2024-03-01", f"{label}date {day} is on or after 2024-03-01")
    if day < DISC_FIRST:
        raise _refuse(
            "outside the discovery span",
            f"{label}date {day} is before 2020-12-01 (no allowed file holds it)",
        )
    return day


def _check_e36_classes(spellings: tuple[Path, Path], where: str) -> None:
    """The refusal classes P1.2 and the brief add to guard33's."""
    for series in REFUSED_SERIES:
        if _any_under(spellings, DISCOVERY_DIRS[series]):
            raise _refuse(
                "Z1/Z2 discovery series",
                f"{where} lies under the {series} folder "
                f"{DISCOVERY_DIRS[series].name} (ZM MBO or ZS MBP-1; not read by E.36)",
            )
    if _any_under(spellings, E31_Z1):
        raise _refuse("E.31 Z1 split store", f"{where} lies under derived/e31/Z1 (ZM MBO split)")
    if _any_under(spellings, E33_DERIVED) and not _any_under(spellings, E33_SPLIT_ZL):
        raise _refuse(
            "E.33 outputs",
            f"{where} lies under derived/e33 outside derived/e33/split/ZL "
            "(E.33's labels, features, search, proofs, implB and ZS split are refused)",
        )
    if _any_under(spellings, ROLLS):
        raise _refuse("rolls files", f"{where} lies under data/vendor/databento/rolls/")
    if any(s in _spellings(FRED_CSV) for s in spellings):
        raise _refuse(
            "FRED soybean-oil csv",
            f"{where} is reports/stage_e20_briefs/pages/ZL/fred_PSOILUSDM.csv",
        )
    if any(s.name == ".env" or s.name.startswith(".env.") for s in spellings):
        raise _refuse(".env", f"{where} is an environment file (keys are never read)")
    for s in spellings:
        for c in _roots(CACHE):
            if _under(s, c) and s != c and s.relative_to(c).parts[0].startswith(CACHE_PREFIX):
                raise _refuse("ML caches", f"{where} lies under ~/.cache/{CACHE_PREFIX}*")


def check_path(path: str | Path) -> Path:
    """Refuse every path class of P1.2; return the resolved path when allowed. A bar file's sha256
    is checked against the P1.1 reference list on its first check in this process."""
    absolute, resolved = _spellings(path)
    spellings = (absolute, resolved)
    where = str(path)
    seal = _seal()
    if _any_under(spellings, SEALED_ROOT):
        raise _refuse("sealed soy test data", f"{where} lies under data/sealed/")
    if absolute in seal["originals"] or resolved in seal["originals"]:
        raise _refuse(
            "sealed soy test data",
            f"{where} is the original location of a sealed file (SOY_TEST_MANIFEST.json raw_files)",
        )
    if _any_under(spellings, E31_RUNS):
        raise _refuse(
            "E.31 measured outputs", f"{where} lies under reports/stage_e31_briefs/work/pilot/runs/"
        )
    unsealed = _unsealed()
    if (
        absolute in unsealed
        or resolved in unsealed
        or any(_under(u, absolute) or _under(u, resolved) for u in unsealed)
    ):
        raise _refuse(
            "derived_unsealed_files.tsv",
            f"{where} is (or holds) a file listed in "
            "reports/stage_e32_briefs/seal/derived_unsealed_files.tsv",
        )
    _check_e36_classes(spellings, where)
    for spelling in spellings:
        for part in spelling.parts:
            _check_name(part, where)
    if absolute in _allowed_files() or resolved in _allowed_files():
        if resolved in _bar_sha():
            _verify(resolved, _bar_sha()[resolved], "bar file sha256")
        return resolved
    for root in (E33_SPLIT_ZL, DERIVED):
        if _any_under(spellings, root):
            return resolved
    if _any_under(spellings, VENDOR.parent) or _any_under(spellings, LARGE):
        raise _refuse(
            "other market data",
            f"{where} is market data outside the E.36 allowlist "
            "(other roots, other schemas, other months; CL, HO, RB included)",
        )
    raise _refuse(
        "not on the E.36 allowlist",
        f"{where} is not one of the 39 Z3 or 39 Z4 discovery "
        "files, the 117 listed bar files, derived/e33/split/ZL, derived/e36, the P3.6 "
        "release calendars or the program calendars",
    )


def check_request(path: str | Path, first_date: date | str, last_date: date | str) -> Path:
    """check_path plus every trade date in [first_date, last_date]."""
    resolved = check_path(path)
    _check_date_span(_as_date(first_date), _as_date(last_date), str(path))
    return resolved


def check_records(ts_recv: np.ndarray, ts_event: np.ndarray | None, where: str) -> None:
    """Record level: ts_recv inside [2020-11-30T22:00Z, 2024-03-01T00:00Z) and ts_event before
    2024-03-01T00:00Z (READING E33:DG-1: no ts_event lower bound at the guard; the P1.2 drop rule
    (2) removes records with ts_event before 2020-11-30T22:00Z on load, data36.drop_records)."""
    if len(ts_recv) == 0:
        return
    lo, hi = int(np.min(ts_recv)), int(np.max(ts_recv))
    if lo < SEAL_END_NS:
        raise _refuse(
            "soy test window",
            f"{where}: a record has ts_recv before 2020-11-30T22:00:00Z (the sealed window's end)",
        )
    if hi >= CUTOFF_NS or (
        ts_event is not None and len(ts_event) and int(np.max(ts_event)) >= CUTOFF_NS
    ):
        raise _refuse(
            "on or after 2024-03-01", f"{where}: a record is dated on or after 2024-03-01T00:00:00Z"
        )


def check_reference(path: str | Path) -> Path:
    """check_path plus the sha256 pin of a reference file (the P3.6 release calendars, the bar
    list)."""
    resolved = check_path(path)
    for ref, digest in REFERENCE_FILES.items():
        if resolved == ref.resolve():
            found = _sha256(resolved)
            if found != digest:
                raise _refuse("reference data", f"{path}: sha256 {found} != pinned {digest}")
            return resolved
    raise _refuse("reference data", f"{path} is not a pinned reference file")


# ------------------------------------------------------------------ CLI ----
def _import_databento() -> None:
    importlib.import_module("databento")


def _probes() -> list[tuple[str, object]]:
    seal = _seal()
    sealed_rel = seal["first_sealed_relpath"] or "ZM_mbo_2019-03.dbn.zst.sealed"
    z2_first = sorted(
        (f for f in discovery_manifest()["files"] if f["series"] == "Z2"), key=lambda f: f["month"]
    )[0]["path"]
    return [
        ("sealed test-window path", lambda: check_path(SEALED / sealed_rel)),
        ("test-window date 2019-03-05", lambda: check_date("2019-03-05")),
        ("date 2024-03-01", lambda: check_date("2024-03-01")),
        ("E.31 runs/ path", lambda: check_path(E31_RUNS / "measure31")),
        (
            "ZL ohlcv-1m 2020-11",
            lambda: check_path(OHLCV / "ZL_v_0" / "range=2020-11-01_2020-12-01.dbn.zst"),
        ),
        ("E.33 results folder derived/e33/search", lambda: check_path(E33_DERIVED / "search")),
        ("derived/e33/split/ZS", lambda: check_path(E33_DERIVED / "split" / "ZS")),
        ("Z2 file (ZS MBP-1)", lambda: check_path(z2_first)),
        (
            "CL ohlcv-1m bar file",
            lambda: check_path(OHLCV / "CL_v_0" / "range=2021-01-01_2021-02-01.dbn.zst"),
        ),
        (".env", lambda: check_path(REPO / ".env")),
        ("FRED csv", lambda: check_path(FRED_CSV)),
        ("rolls file", lambda: check_path(ROLLS / "ZL_v_0_rolls.jsonl")),
        ("import databento", _import_databento),
    ]


def dry_check() -> int:
    probes = _probes()
    refused = 0
    for name, call in probes:
        try:
            call()  # type: ignore[operator]
        except (GuardRefused, ImportError) as exc:
            refused += 1
            print(f"[{name}] {type(exc).__name__}: {exc}")
        else:
            print(f"[{name}] NOT REFUSED")
    first_z3 = source_entries("Z3")[0]["path"]
    try:
        got = check_path(first_z3)
        allowed = True
        print(f"[positive control: first Z3 file] ALLOWED {got}")
    except GuardRefused as exc:
        allowed = False
        print(f"[positive control: first Z3 file] WRONGLY REFUSED: {exc}")
    print(
        f"dry-check: {refused} of {len(probes)} refused; positive control "
        f"{'allowed' if allowed else 'REFUSED'}"
    )
    return 0 if refused == len(probes) and allowed else 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args != ["dry-check"]:
        print("usage: guard36.py dry-check")
        return 2
    return dry_check()


if __name__ == "__main__":
    raise SystemExit(main())
