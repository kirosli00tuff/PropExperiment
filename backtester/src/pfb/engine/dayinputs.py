"""Day inputs: per-trade-date values a strategy reads as bars["in_<column>"].

The table is a parquet file at <day-store root>/<DAY_INPUTS table>, one row per trade date: trade_date
(Date, unique, ascending), each group's availability column (Int64 UTC ns, null allowed) and its value
columns (Int64, null allowed); any other column or dtype is refused. The checks, in this order, each a named
refusal (a pfb.engine.strategy.DayInputsError, so a StrategyError): the pinned sha256 is 64 lower-case hex
(DayInputsShaNotPinned), the file exists under the root (DayInputsTableMissing), the sha256 of its bytes
equals the pin (DayInputsShaMismatch), the schema (DayInputsSchemaInvalid). The shape of DAY_INPUTS itself
is checked at load (DayInputsInvalid).

A real-data run reads the table once, after those checks on the very bytes it parses, keeps only the rows
with first <= trade_date <= last of the run's own window and drops every row a closed window of the run's
root closes (config/closed_windows.toml through WindowTable: by its trade_date label, or by an availability
instant inside the window's UTC range); only the kept rows go on. The designated never-read window
(config/confirmation_windows.toml) is refused, never filtered: a run window touching it is refused
before the table is opened, and a row of the run's window it holds (by label or by an availability instant)
raises, unless the run's ConfirmationGrant verifies against the ledger (pfb.data.grant; closed windows are
applied on top, as before). Under such a grant the closed windows of pfb.data.lift.LIFTABLE_CLOSED_WINDOWS
(demo_holdout_tail) do not drop a row inside the read's W (label in W, every non-null availability instant
inside a designated window by time) when the run's window lies inside W within a designated window, exactly
the rule bars follow (pfb.data.lift); every other closed window drops its rows as before. join_day_inputs then
gives bar i, of trade
day d and close instant ts_event[i] + the bar's length, the row's value iff a row for d exists, the value is
not null, the group's availability is not null and is at or before the close; else 0. No value is carried
to another day. The look-ahead check and runs of kind synthetic never read a table: they draw seeded
synthetic rows (synthetic_rows) for the synthetic bars' trade days and join them with the same function.
"""

from __future__ import annotations

import hashlib
import io
import re
import tomllib
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import polars as pl

from pfb.data.confirmwindows import ConfirmationWindowTable, load_confirmation_windows
from pfb.data.daystore import DayStoreError, resolve_in_store, store_root
from pfb.data.grant import (
    ConfirmationGrant,
    TodaySource,
    ViewSource,
    check_request,
    check_rows,
    repo_view,
    today_ct,
)
from pfb.data.lift import Lift, day_lift
from pfb.data.paths import load_paths
from pfb.data.windows import WindowTable, load_windows
from pfb.engine.strategy import (
    IN_PREFIX,
    TRADE_DATE_COLUMN,
    Bars,
    DayInputsError,
    DayInputsSpec,
    make_bars,
    with_day_inputs,
)

NS_PER_MINUTE = 60_000_000_000
SYNTHETIC_SOURCE = "synthetic"  # pfb.engine.run.SOURCES: every other source reads the real table
SYNTHETIC_STREAM = (
    0xDA1  # the synthetic rows' own random stream next to the seed (not the bars' or the cuts')
)
SYNTHETIC_NULL_ONE_IN = 10  # a synthetic availability is null with probability 1/10
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class DayInputsShaNotPinned(DayInputsError):
    """The DAY_INPUTS sha256 is not 64 lower-case hex (for example a "PENDING" placeholder)."""


class DayInputsTableMissing(DayInputsError):
    """No table file at the DAY_INPUTS path under the day-store root (or the root itself is unavailable)."""


class DayInputsShaMismatch(DayInputsError):
    """The sha256 of the table's bytes differs from the DAY_INPUTS pin."""


class DayInputsSchemaInvalid(DayInputsError):
    """The table is not a parquet file of exactly the declared columns and dtypes, or its trade_date is not
    unique and ascending."""


class DayInputsWiring(RuntimeError):
    """An engine call handed day rows to a strategy without DAY_INPUTS, or none to one with it (a bug)."""


# ------------------------------------------------------------------------------- the table ----
def require_pinned(spec: DayInputsSpec) -> None:
    if not _SHA_RE.match(spec.sha256):
        raise DayInputsShaNotPinned(
            f"DAY_INPUTS sha256 {spec.sha256[:24]!r} is not 64 lower-case hex: the table is not pinned"
        )


def ext_root_of(root_of: Callable[[], Path]) -> Path:
    """The day-store root (config/paths.toml [day_store]); an unavailable root is DayInputsTableMissing."""
    try:
        return root_of()
    except (DayStoreError, tomllib.TOMLDecodeError, OSError) as exc:
        raise DayInputsTableMissing(f"the day-store root is not available: {exc}") from exc


def _table_bytes(spec: DayInputsSpec, ext_root: Path) -> bytes:
    try:
        path = resolve_in_store(spec.table, root=ext_root)
    except DayStoreError as exc:
        raise DayInputsTableMissing(f"{spec.table}: refused by the ext store: {exc}") from exc
    if not path.is_file():
        raise DayInputsTableMissing(f"{spec.table}: no file under the day-store root")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise DayInputsTableMissing(f"{spec.table}: cannot be read: {exc}") from exc


def _dtype_ok(frame: pl.DataFrame, column: str) -> bool:
    wanted = pl.Date if column == TRADE_DATE_COLUMN else pl.Int64
    return frame.schema[column] == wanted


def _checked_schema(raw: bytes, spec: DayInputsSpec) -> pl.DataFrame:
    try:
        frame = pl.read_parquet(io.BytesIO(raw))
    except Exception as exc:  # polars raises several error classes for a file that is not parquet
        raise DayInputsSchemaInvalid(
            f"{spec.table}: not a readable parquet file ({type(exc).__name__})"
        ) from exc
    expected = spec.table_columns
    missing = [c for c in expected if c not in frame.columns]
    other = [c for c in frame.columns if c not in expected]
    if missing or other:
        raise DayInputsSchemaInvalid(f"{spec.table}: columns missing {missing}, not declared {other}")
    wrong = [c for c in expected if not _dtype_ok(frame, c)]
    if wrong:
        raise DayInputsSchemaInvalid(f"{spec.table}: wrong dtype in {wrong} (trade_date Date, others Int64)")
    days = frame[TRADE_DATE_COLUMN]
    ints = days.cast(pl.Int32).to_numpy()
    if days.null_count() or (len(ints) > 1 and not bool(np.all(np.diff(ints) > 0))):
        raise DayInputsSchemaInvalid(f"{spec.table}: trade_date must be non-null, unique and ascending")
    return frame.select(expected)


def read_table(spec: DayInputsSpec, ext_root: Path) -> pl.DataFrame:
    """Every row of the table after the four checks, parsed from the bytes whose sha256 was checked."""
    require_pinned(spec)
    raw = _table_bytes(spec, ext_root)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != spec.sha256:
        raise DayInputsShaMismatch(f"{spec.table}: sha256 {digest[:16]}... differs from the pinned value")
    return _checked_schema(raw, spec)


def check_strategy_table(strategy: Any, root_of: Callable[[], Path]) -> str | None:
    """The table checks of a loaded strategy before any begin and at registration (None: no DAY_INPUTS;
    else the checked sha256). The pin is checked before the root is asked for."""
    spec = getattr(strategy, "day_inputs", None)
    if spec is None:
        return None
    require_pinned(spec)
    read_table(spec, ext_root_of(root_of))
    return spec.sha256


def window_rows(
    frame: pl.DataFrame, spec: DayInputsSpec, *, root: str, first: date, last: date, windows: WindowTable,
    lift: Lift | None = None,
) -> pl.DataFrame:  # fmt: skip
    """The rows of the run's own window (first <= trade_date <= last) that no closed window of the root closes
    (WindowTable.row_expr on the trade_date label or on any availability instant; a null instant closes
    nothing), as a new frame. A window lift names does not close a row inside lift's W (Lift.exempt)."""
    avails = tuple(spec.avail_columns)
    exempt = None if lift is None else lift.exempt(TRADE_DATE_COLUMN, avails)
    closed = pl.lit(False)
    for window in windows.closed_windows_for(root):
        by_window = pl.lit(False)
        for avail in avails:
            by_window = by_window | window.row_expr(TRADE_DATE_COLUMN, avail).fill_null(False)
        if exempt is not None and lift is not None and window.id in lift.window_ids:
            by_window = by_window & ~exempt
        closed = closed | by_window
    inside = pl.col(TRADE_DATE_COLUMN).is_between(pl.lit(first), pl.lit(last), closed="both")
    return frame.filter(inside & ~closed).rechunk()


def _repo_view() -> ViewSource:
    return lambda: repo_view(load_paths().upstream_root)()


def load_day_rows(
    spec: DayInputsSpec, *, ext_root: Path, root: str, first: date, last: date, windows: WindowTable,
    confirmation_windows: ConfirmationWindowTable | None = None, grant: ConfirmationGrant | None = None,
    view: ViewSource | None = None, today: TodaySource | None = None,
) -> pl.DataFrame:  # fmt: skip
    """The checked table (read_table), cut to the run's window and closed windows right after the checks.
    The designated window (confirmation_windows, None: the pinned table) is refused first on the request,
    before the table is opened, then on the rows of the run's window; view (None: this repository's ledger)
    and today (None: today_ct) are only consulted when a grant is given."""
    table = load_confirmation_windows() if confirmation_windows is None else confirmation_windows
    use_view = _repo_view() if view is None else view
    use_today = today_ct if today is None else today
    # require_run: the grant bars need (j, an OPEN member run's id and begin sha256), not j alone
    check_request(table, root, first, last, grant, use_view, use_today, require_run=True)
    frame = read_table(spec, ext_root)
    inside = frame.filter(pl.col(TRADE_DATE_COLUMN).is_between(pl.lit(first), pl.lit(last), closed="both"))
    check_rows(table, root, inside, grant, use_view, use_today, label_col=TRADE_DATE_COLUMN,
               ts_cols=tuple(spec.avail_columns))  # fmt: skip
    lift = None if grant is None else day_lift(windows, table, root, first, last, grant, use_view, use_today)
    return window_rows(frame, spec, root=root, first=first, last=last, windows=windows, lift=lift)


# -------------------------------------------------------------------------------- the join ----
def _int_column(rows: pl.DataFrame, column: str) -> tuple[np.ndarray, np.ndarray]:
    """(null mask, values with null as 0) of an Int64 column, both numpy, no float on the way."""
    series = rows[column]
    return series.is_null().to_numpy(), series.fill_null(0).to_numpy().astype(np.int64)


def join_day_inputs(
    rows: pl.DataFrame, spec: DayInputsSpec, trade_day: np.ndarray, ts_event: np.ndarray, bar_ns: int
) -> dict[str, np.ndarray]:
    """in_<column> for every value column: at bar i the row's value iff a row for trade_day[i] exists, the
    value is not null, the group's availability is not null and <= ts_event[i] + bar_ns (the bar's close);
    else 0. Pure: rows are not changed, and a day without a row gets 0 (never another day's value)."""
    bar_day = np.asarray(trade_day, dtype=np.int64)
    close = np.asarray(ts_event, dtype=np.int64) + np.int64(bar_ns)
    if rows[TRADE_DATE_COLUMN].null_count():
        raise DayInputsSchemaInvalid("day rows: a null trade_date")
    days = rows[TRADE_DATE_COLUMN].cast(pl.Int32).to_numpy().astype(np.int64)
    if len(days) > 1 and not bool(np.all(np.diff(days) > 0)):
        raise DayInputsSchemaInvalid("day rows: trade_date must be unique and ascending")
    if len(days) == 0:
        return {IN_PREFIX + c: np.zeros(len(bar_day), dtype=np.int64) for c in spec.value_columns}
    pos = np.searchsorted(days, bar_day)
    at = np.minimum(pos, len(days) - 1)
    found = (pos < len(days)) & (days[at] == bar_day)
    out: dict[str, np.ndarray] = {}
    for group in spec.groups:
        avail_null, avail = _int_column(rows, group.avail)
        seen = found & ~avail_null[at] & (avail[at] <= close)
        for column in group.columns:
            null, values = _int_column(rows, column)
            out[IN_PREFIX + column] = np.where(seen & ~null[at], values[at], 0).astype(np.int64)
    return out


def bar_ns_of(strategy: Any) -> int:
    return int(strategy.spec.bar_minutes) * NS_PER_MINUTE


def attach(bars: Bars, strategy: Any, rows: pl.DataFrame) -> Bars:
    """The bars with the strategy's in_<column> arrays joined from rows (join_day_inputs)."""
    spec = strategy.day_inputs
    joined = join_day_inputs(rows, spec, bars["trade_day"], bars["ts_event"], bar_ns_of(strategy))
    return with_day_inputs(bars, joined)


def strategy_bars(frame: pl.DataFrame, strategy: Any, rows: pl.DataFrame | None) -> Bars:
    """The strategy's view of a gateway-shaped frame: make_bars, plus the in_<column> arrays joined from the
    day rows when the strategy declares DAY_INPUTS (rows must then be given, and only then)."""
    bars = make_bars(frame)
    if getattr(strategy, "day_inputs", None) is None:
        if rows is not None:
            raise DayInputsWiring("day rows were handed to a strategy without DAY_INPUTS")
        return bars
    if rows is None:
        raise DayInputsWiring("a strategy with DAY_INPUTS needs its day rows")
    return attach(bars, strategy, rows)


# --------------------------------------------------------------------------- synthetic rows ----
def _day_bounds(trade_day: np.ndarray, ts_event: np.ndarray, bar_ns: int) -> pl.DataFrame:
    """Each trade day of the bars with its first bar's open and its last bar's close (UTC ns), ascending."""
    bars = pl.DataFrame(
        {"d": np.asarray(trade_day, dtype=np.int32), "ts": np.asarray(ts_event, dtype=np.int64)}
    )
    bounds = bars.group_by("d").agg(pl.col("ts").min().alias("lo"), pl.col("ts").max().alias("hi"))
    return bounds.sort("d").with_columns(pl.col("hi") + bar_ns)


def synthetic_rows(
    spec: DayInputsSpec, trade_day: np.ndarray, ts_event: np.ndarray, bar_ns: int, seed: int
) -> pl.DataFrame:
    """A seeded table of the declared columns, one row per trade day of the bars: per group and day the
    availability is uniform between the day's first bar open and last bar close (inclusive) and null with
    probability 1/10; each value is uniform in its declared [lo, hi]. Drawn group by group, in declared
    order."""
    bounds = _day_bounds(trade_day, ts_event, bar_ns)
    n = bounds.height
    lo, hi = bounds["lo"].to_numpy(), bounds["hi"].to_numpy()
    rng = np.random.default_rng([seed, SYNTHETIC_STREAM])
    data: dict[str, pl.Series] = {TRADE_DATE_COLUMN: bounds["d"].cast(pl.Date).alias(TRADE_DATE_COLUMN)}
    for group in spec.groups:
        avail = rng.integers(lo, hi, endpoint=True, dtype=np.int64) if n else np.zeros(0, dtype=np.int64)
        null = rng.integers(0, SYNTHETIC_NULL_ONE_IN, n) == 0
        values = [None if gone else int(v) for v, gone in zip(avail.tolist(), null.tolist(), strict=True)]
        data[group.avail] = pl.Series(group.avail, values, dtype=pl.Int64)
        for column, (vlo, vhi) in group.columns.items():
            drawn = rng.integers(vlo, vhi, size=n, endpoint=True, dtype=np.int64)
            data[column] = pl.Series(column, drawn, dtype=pl.Int64)
    return pl.DataFrame([data[c] for c in spec.table_columns])


def with_synthetic_inputs(bars: Bars, strategy: Any, seed: int) -> Bars:
    """Step 1's synthetic bars with the in_<column> arrays of seeded synthetic rows (bars unchanged for a
    strategy without DAY_INPUTS)."""
    spec = getattr(strategy, "day_inputs", None)
    if spec is None:
        return bars
    rows = synthetic_rows(spec, bars["trade_day"], bars["ts_event"], bar_ns_of(strategy), seed)
    return attach(bars, strategy, rows)


# ------------------------------------------------------------------------------ the run ----
def run_day_rows(
    strategy: Any,
    *,
    source: str,
    root: str,
    first: date,
    last: date,
    frame: pl.DataFrame,
    seed: int,
    grant: ConfirmationGrant | None = None,
) -> pl.DataFrame | None:
    """The day rows run_strategy hands simulate: None without DAY_INPUTS; for a synthetic source the seeded
    synthetic rows of the loaded frame's trade days (no table is read); else the checked table of
    config/paths.toml's day-store root, cut to root, first..last and config/closed_windows.toml."""
    spec = getattr(strategy, "day_inputs", None)
    if spec is None:
        return None
    if source == SYNTHETIC_SOURCE:
        days, ts = frame["trade_date"].cast(pl.Int32).to_numpy(), frame["ts_event"].to_numpy()
        return synthetic_rows(spec, days, ts, bar_ns_of(strategy), seed)
    require_pinned(spec)
    ext_root = ext_root_of(store_root)
    return load_day_rows(spec, ext_root=ext_root, root=root, first=first, last=last, windows=load_windows(),
                         grant=grant)  # fmt: skip


__all__ = [
    "DayInputsSchemaInvalid", "DayInputsShaMismatch", "DayInputsShaNotPinned", "DayInputsTableMissing",
    "DayInputsWiring", "check_strategy_table", "ext_root_of", "join_day_inputs", "load_day_rows",
    "read_table", "require_pinned", "run_day_rows", "strategy_bars", "synthetic_rows", "window_rows",
    "with_synthetic_inputs",
]  # fmt: skip
