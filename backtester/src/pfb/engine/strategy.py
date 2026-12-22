"""Strategy interface v0 (ADR-001 section 7, A4, A9): SPEC, generate, the bars view and the signals.

Day inputs: a strategy may declare the module constant DAY_INPUTS (table, sha256,
groups); parse_day_inputs checks its shape at load. The engine (pfb.engine.dayinputs, never the strategy)
reads the table and hands generate one read-only int64 array bars["in_<column>"] per value column;
slice_bars and owned_bars carry those arrays with the eight bar arrays.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import re
import types
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import numpy as np
import polars as pl

from pfb.engine.lint import lint_source

SPEC_KEYS = ("hypothesis_id", "root", "bar_minutes", "session", "contracts", "params")
SESSIONS = ("globex", "rth")
SUPPORTED_BAR_MINUTES = 1
BAR_DTYPES: dict[str, type[np.integer]] = {
    "ts_event": np.int64,
    "open": np.int64,
    "high": np.int64,
    "low": np.int64,
    "close": np.int64,
    "volume": np.int64,
    "trade_day": np.int32,
    "ct_minute": np.int16,
}
SIGNAL_FLAGS = ("entry_long", "entry_short", "exit")
SIGNAL_DISTANCES = ("stop_ticks", "target_ticks")
SIGNAL_KEYS = SIGNAL_FLAGS + SIGNAL_DISTANCES

ParamValue = int | float | str | bool
Bars = Mapping[str, np.ndarray]
GenerateFn = Callable[[Bars, Mapping[str, ParamValue]], object]


class StrategyError(ValueError):
    """A strategy file, its SPEC, its parameters or its signals are refused."""


class LintFailed(StrategyError):
    """The strategy file fails the static lint; it is never executed."""


class SignalError(StrategyError):
    """generate returned something other than the five signal arrays of the bars' length."""


class DayInputsError(StrategyError):
    """A strategy's day inputs are refused: the DAY_INPUTS constant or its table (pfb.engine.dayinputs)."""


class DayInputsInvalid(DayInputsError):
    """DAY_INPUTS does not have the declared shape (refused at load, before anything is begun)."""


# ------------------------------------------------------------------ bars ----
IN_PREFIX = "in_"  # bars["in_<column>"]: a day-input value column (int64, 0 where no input is available)


def _frozen(array: np.ndarray, dtype: type[np.integer]) -> np.ndarray:
    out = np.array(array, dtype=dtype, copy=True)
    out.setflags(write=False)
    return out


def _carried(bars: Bars) -> list[str]:
    """The eight bar keys, then the day-input arrays in_<column> the bars carry; any other key is dropped."""
    return [*BAR_DTYPES, *(k for k in bars if k.startswith(IN_PREFIX))]


def bars_from_arrays(arrays: Mapping[str, np.ndarray]) -> Bars:
    """A read-only view over copies of the eight bar arrays (equal length, integer dtypes)."""
    missing = [k for k in BAR_DTYPES if k not in arrays]
    if missing:
        raise StrategyError(f"bars lack {missing}")
    lengths = {len(arrays[k]) for k in BAR_DTYPES}
    if len(lengths) != 1:
        raise StrategyError(f"bar arrays differ in length: {sorted(lengths)}")
    for key in BAR_DTYPES:
        if np.asarray(arrays[key]).dtype.kind not in "iu":
            raise StrategyError(f"bar array {key} is not integer")
    return types.MappingProxyType({k: _frozen(arrays[k], t) for k, t in BAR_DTYPES.items()})


def make_bars(frame: pl.DataFrame) -> Bars:
    """The strategy's view of a gateway-shaped frame: trade_date becomes trade_day (int32 days, A9)."""
    arrays = {k: frame[k].to_numpy() for k in BAR_DTYPES if k != "trade_day"}
    arrays["trade_day"] = frame["trade_date"].cast(pl.Int32).to_numpy()
    return bars_from_arrays(arrays)


def bar_count(bars: Bars) -> int:
    return len(bars["ts_event"])


def slice_bars(bars: Bars, stop: int) -> Bars:
    """The first `stop` bars (the eight arrays and any in_<column> array), as read-only views."""
    return types.MappingProxyType({k: bars[k][:stop] for k in _carried(bars)})


def owned_bars(bars: Bars) -> Bars:
    """Read-only copies of the eight bar arrays (and of any in_<column> array, int64) that own their memory:
    never a view of the caller's buffer, so nothing a call holds on to is shared with another call (E1 c)."""
    return types.MappingProxyType({k: _frozen(bars[k], BAR_DTYPES.get(k, np.int64)) for k in _carried(bars)})


def with_day_inputs(bars: Bars, inputs: Mapping[str, np.ndarray]) -> Bars:
    """The eight bar arrays plus each day-input array in_<column> (int64 read-only copies, the bars' length);
    an in_<column> array the bars already carried is replaced."""
    n = bar_count(bars)
    for name, values in inputs.items():
        array = np.asarray(values)
        if not name.startswith(IN_PREFIX) or name in BAR_DTYPES:
            raise StrategyError(f"day-input array {name!r} must be named in_<column>")
        if array.ndim != 1 or len(array) != n or array.dtype.kind not in "iu":
            raise StrategyError(f"day-input array {name} must be a 1-d integer array of length {n}")
    out: dict[str, np.ndarray] = {k: bars[k] for k in BAR_DTYPES}
    out.update({k: _frozen(v, np.int64) for k, v in inputs.items()})
    return types.MappingProxyType(out)


def frozen_params(params: Mapping[str, ParamValue]) -> Mapping[str, ParamValue]:
    """A fresh read-only mapping of immutable scalars (int, float, str, bool) for one generate call."""
    for name, value in params.items():
        if not isinstance(value, bool | int | float | str):
            kind = type(value).__name__
            raise StrategyError(f"parameter {name} must be an int, float, str or bool, got {kind}")
    return types.MappingProxyType(dict(params))


# ------------------------------------------------------------------ spec ----
@dataclass(frozen=True)
class ParamSpec:
    default: ParamValue
    grid: tuple[ParamValue, ...]


@dataclass(frozen=True)
class StrategySpec:
    hypothesis_id: str
    root: str
    bar_minutes: int
    session: str
    contracts: int
    params: Mapping[str, ParamSpec]

    def __getitem__(self, key: str) -> object:
        """SPEC-dict style access (spec["root"]) for callers written against ADR section 7."""
        if key not in SPEC_KEYS:
            raise KeyError(key)
        return getattr(self, key)

    def as_dict(self) -> dict[str, object]:
        out: dict[str, object] = {k: getattr(self, k) for k in SPEC_KEYS if k != "params"}
        out["params"] = {k: {"default": p.default, "grid": list(p.grid)} for k, p in self.params.items()}
        return out


def _is_param_value(value: object) -> bool:
    return isinstance(value, bool | int | str) or (isinstance(value, float) and np.isfinite(value))


def _same_value(a: ParamValue, b: ParamValue) -> bool:
    return type(a) is type(b) and a == b


def _param_spec(name: object, raw: object) -> ParamSpec:
    if not isinstance(name, str) or not name.isidentifier():
        raise StrategyError(f"parameter name {name!r} is not an identifier")
    if not isinstance(raw, Mapping) or set(raw) != {"default", "grid"}:
        raise StrategyError(f"parameter {name}: needs exactly the keys default and grid")
    default, grid = raw["default"], raw["grid"]
    if not isinstance(grid, list | tuple) or not grid:
        raise StrategyError(f"parameter {name}: grid must be a non-empty list")
    values = (default, *grid)
    if not all(_is_param_value(v) for v in values):
        raise StrategyError(f"parameter {name}: values must be int, finite float, str or bool")
    if any(_same_value(a, b) for i, a in enumerate(grid) for b in grid[i + 1 :]):
        raise StrategyError(f"parameter {name}: grid repeats a value")
    if not any(_same_value(default, g) for g in grid):
        raise StrategyError(f"parameter {name}: default {default!r} is not in the grid")
    return ParamSpec(default=default, grid=tuple(grid))


def _require(cond: bool, message: str) -> None:
    if not cond:
        raise StrategyError(message)


def validate_spec(raw: object) -> StrategySpec:
    """Check a SPEC dict against ADR section 7 and return it frozen."""
    _require(isinstance(raw, Mapping), "SPEC must be a dict")
    assert isinstance(raw, Mapping)
    _require(set(raw) == set(SPEC_KEYS), f"SPEC keys must be exactly {list(SPEC_KEYS)}")
    hyp, root, minutes, session = raw["hypothesis_id"], raw["root"], raw["bar_minutes"], raw["session"]
    contracts, params = raw["contracts"], raw["params"]
    _require(isinstance(hyp, str) and bool(hyp.strip()), "SPEC hypothesis_id must be a non-empty string")
    _require(
        isinstance(root, str) and root.isalnum() and root.isupper(), "SPEC root must be an upper-case root"
    )
    _require(
        type(minutes) is int and minutes == SUPPORTED_BAR_MINUTES, "SPEC bar_minutes must be 1"
    )
    _require(session in SESSIONS, f"SPEC session must be one of {SESSIONS}")
    _require(type(contracts) is int and contracts >= 1, "SPEC contracts must be a whole number >= 1")
    _require(isinstance(params, Mapping), "SPEC params must be a dict")
    assert isinstance(params, Mapping)
    frozen = types.MappingProxyType({str(k): _param_spec(k, v) for k, v in params.items()})
    return StrategySpec(str(hyp), str(root), int(minutes), str(session), int(contracts), frozen)


def resolve_params(spec: StrategySpec, params: Mapping[str, ParamValue] | None) -> dict[str, ParamValue]:
    """SPEC defaults overlaid with `params`; an unknown name or an off-grid value is refused."""
    given = dict(params or {})
    unknown = sorted(set(given) - set(spec.params))
    if unknown:
        raise StrategyError(f"unknown parameter(s) {unknown}")
    out: dict[str, ParamValue] = {}
    for name, pspec in spec.params.items():
        value = given.get(name, pspec.default)
        if not any(_same_value(value, g) for g in pspec.grid):
            raise StrategyError(f"parameter {name}={value!r} is outside the declared grid {list(pspec.grid)}")
        out[name] = value
    return out


def params_json(params: Mapping[str, ParamValue]) -> str:
    """Canonical JSON of resolved parameters: sorted keys, separators ',' and ':', ASCII."""
    return json.dumps(dict(params), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


# ------------------------------------------------------------ day inputs ----
DAY_INPUTS_NAME = "DAY_INPUTS"
DAY_INPUTS_KEYS = ("table", "sha256", "groups")
DAY_GROUP_KEYS = ("avail", "columns")
TRADE_DATE_COLUMN = "trade_date"
TABLE_SUFFIX = ".parquet"
RANGE_LIMIT = 2**62  # a synthetic range bound stays well inside int64
_COLUMN_RE = re.compile(r"^[a-z][a-z0-9_]{0,62}$")


@dataclass(frozen=True)
class DayGroup:
    """Value columns that share one availability column (Int64 UTC ns): each value is served at a bar only
    when that availability is not null and at or before the bar's close."""

    avail: str
    columns: Mapping[str, tuple[int, int]]  # value column -> inclusive range [lo, hi] of the synthetic values


@dataclass(frozen=True)
class DayInputsSpec:
    """A strategy's DAY_INPUTS: the table (relative to the ext-store root), its pinned sha256, its groups."""

    table: str
    sha256: str
    groups: tuple[DayGroup, ...]

    @property
    def avail_columns(self) -> tuple[str, ...]:
        return tuple(g.avail for g in self.groups)

    @property
    def value_columns(self) -> tuple[str, ...]:
        return tuple(c for g in self.groups for c in g.columns)

    @property
    def table_columns(self) -> tuple[str, ...]:
        """trade_date, then each group's availability column followed by its value columns."""
        return (TRADE_DATE_COLUMN, *(c for g in self.groups for c in (g.avail, *g.columns)))


def _need(cond: bool, message: str) -> None:
    if not cond:
        raise DayInputsInvalid(f"{DAY_INPUTS_NAME}: {message}")


def _column_name(name: object) -> str:
    _need(isinstance(name, str) and bool(_COLUMN_RE.match(name)), f"column name {name!r} must match "
          f"{_COLUMN_RE.pattern}")  # fmt: skip
    return str(name)


def _table_rel(value: object) -> str:
    _need(isinstance(value, str) and value.endswith(TABLE_SUFFIX), "table must name a .parquet file")
    text = str(value)
    parts = text.split("/")
    relative = not PurePosixPath(text).is_absolute() and "\\" not in text
    _need(relative and all(p not in ("", ".", "..") for p in parts), "table must be relative, without "
          "'.', '..' or an empty part (under the ext-store root)")  # fmt: skip
    return text


def _range(name: str, raw: object) -> tuple[int, int]:
    pair = isinstance(raw, list | tuple) and len(raw) == 2 and all(type(v) is int for v in raw)
    _need(pair, f"column {name}: the synthetic range must be [lo, hi], two integers")
    lo, hi = int(raw[0]), int(raw[1])  # type: ignore[index]
    _need(-RANGE_LIMIT <= lo <= hi <= RANGE_LIMIT, f"column {name}: need lo <= hi inside +-2**62")
    return lo, hi


def _group(raw: object) -> DayGroup:
    _need(isinstance(raw, Mapping) and set(raw) == set(DAY_GROUP_KEYS),
          f"each group needs exactly the keys {list(DAY_GROUP_KEYS)}")  # fmt: skip
    assert isinstance(raw, Mapping)
    columns = raw["columns"]
    _need(isinstance(columns, Mapping) and len(columns) > 0, "a group's columns must be a non-empty dict")
    assert isinstance(columns, Mapping)
    ranges = {_column_name(name): _range(str(name), value) for name, value in columns.items()}
    return DayGroup(avail=_column_name(raw["avail"]), columns=types.MappingProxyType(ranges))


def parse_day_inputs(raw: object) -> DayInputsSpec:
    """Check a DAY_INPUTS constant and return it frozen (DayInputsInvalid otherwise). The sha256 is any
    string here: a value that is not 64 hex (a "PENDING" pin) loads, and is refused by the table check."""
    _need(isinstance(raw, Mapping) and set(raw) == set(DAY_INPUTS_KEYS),
          f"must be a dict with exactly the keys {list(DAY_INPUTS_KEYS)}")  # fmt: skip
    assert isinstance(raw, Mapping)
    groups_raw, sha = raw["groups"], raw["sha256"]
    _need(isinstance(sha, str), "sha256 must be a string")
    _need(isinstance(groups_raw, list | tuple) and len(groups_raw) > 0, "groups must be a non-empty list")
    groups = tuple(_group(g) for g in groups_raw)
    spec = DayInputsSpec(table=_table_rel(raw["table"]), sha256=str(sha), groups=groups)
    names = spec.table_columns
    _need(len(set(names)) == len(names), "trade_date, the availability columns and the value columns must "
          "be distinct names (each value column in exactly one group)")  # fmt: skip
    clash = [IN_PREFIX + c for c in spec.value_columns if IN_PREFIX + c in BAR_DTYPES]
    _need(not clash, f"day-input name(s) {clash} equal a bar key")
    return spec


# -------------------------------------------------------------- strategy ----
@dataclass(frozen=True)
class Strategy:
    spec: StrategySpec
    generate: GenerateFn
    sha256: str
    path: Path
    day_inputs: DayInputsSpec | None = None  # the parsed DAY_INPUTS constant; None: the strategy has none


def _execute(code: types.CodeType, module_name: str) -> dict[str, object]:
    """A freshly executed module of the linted source: nothing of an earlier execution is reachable."""
    module = types.ModuleType(module_name)
    exec(code, module.__dict__)  # noqa: S102 - compiled from the bytes that passed the lint
    return module.__dict__


def _generate_of(namespace: Mapping[str, object], name: str) -> Callable[..., object]:
    generate = namespace.get("generate")
    if not callable(generate) or len(inspect.signature(generate).parameters) != 2:
        raise StrategyError(f"{name}: generate(bars, params) is missing")
    return generate


@dataclass(frozen=True)
class IsolatedGenerate:
    """A loaded strategy's generate (c). Every call executes the linted source again in a new module,
    so no module, class, closure or default-argument state survives a call, and hands that module's generate
    read-only copies of the bars (never views of a shared buffer) and a fresh read-only params mapping."""

    code: types.CodeType
    module_name: str
    file_name: str

    def __call__(self, bars: Bars, params: Mapping[str, ParamValue]) -> object:
        generate = _generate_of(_execute(self.code, self.module_name), self.file_name)
        return generate(owned_bars(bars), frozen_params(params))


def load_strategy(path: Path | str) -> Strategy:
    """Lint, then execute the file once (from the same bytes that were hashed) and validate SPEC; generate
    runs in a fresh module of those bytes at every call (IsolatedGenerate)."""
    file_path = Path(path).resolve()
    raw = file_path.read_bytes()
    source = raw.decode("utf-8")
    violations = lint_source(source, filename=str(file_path))
    if violations:
        listed = "; ".join(f"{v.rule} {v.name} (line {v.line})" for v in violations[:5])
        raise LintFailed(f"{file_path.name}: {len(violations)} lint violation(s): {listed}")
    digest = hashlib.sha256(raw).hexdigest()
    code = compile(source, str(file_path), "exec")
    module_name = f"pfb_strategy_{digest[:12]}"
    namespace = _execute(code, module_name)
    spec = validate_spec(namespace.get("SPEC"))
    day_inputs = parse_day_inputs(namespace[DAY_INPUTS_NAME]) if DAY_INPUTS_NAME in namespace else None
    _generate_of(namespace, file_path.name)
    generate = IsolatedGenerate(code=code, module_name=module_name, file_name=file_path.name)
    return Strategy(spec=spec, generate=generate, sha256=digest, path=file_path, day_inputs=day_inputs)


# --------------------------------------------------------------- signals ----
@dataclass(frozen=True)
class Signals:
    entry_long: np.ndarray
    entry_short: np.ndarray
    exit: np.ndarray
    stop_ticks: np.ndarray
    target_ticks: np.ndarray

    def get(self, key: str) -> np.ndarray:
        if key not in SIGNAL_KEYS:
            raise KeyError(key)
        return getattr(self, key)


def _signal_array(raw: Mapping[str, object], key: str, n: int) -> np.ndarray:
    value = raw[key]
    if not isinstance(value, np.ndarray) or value.ndim != 1 or len(value) != n:
        raise SignalError(f"generate output {key} must be a 1-d numpy array of length {n}")
    if key in SIGNAL_FLAGS:
        if value.dtype != np.bool_:
            raise SignalError(f"generate output {key} must be bool, got {value.dtype}")
        return _frozen(value, np.bool_)  # type: ignore[arg-type]
    if value.dtype.kind not in "iu":
        raise SignalError(f"generate output {key} must be integer ticks, got {value.dtype}")
    if n and int(value.min()) < 0:
        raise SignalError(f"generate output {key} has a negative distance (ADR A4): run refused")
    return _frozen(value, np.int64)


def normalize_signals(raw: object, n: int) -> Signals:
    """Validate generate's dict (exactly the five keys, length n) and return frozen typed arrays."""
    if not isinstance(raw, Mapping) or set(raw) != set(SIGNAL_KEYS):
        raise SignalError(f"generate must return a dict with exactly the keys {list(SIGNAL_KEYS)}")
    arrays = {k: _signal_array(raw, k, n) for k in SIGNAL_KEYS}
    return Signals(**arrays)


__all__ = [
    "BAR_DTYPES",
    "Bars",
    "DayGroup",
    "DayInputsError",
    "DayInputsInvalid",
    "DayInputsSpec",
    "IN_PREFIX",
    "IsolatedGenerate",
    "LintFailed",
    "ParamSpec",
    "SIGNAL_KEYS",
    "SignalError",
    "Signals",
    "Strategy",
    "StrategyError",
    "StrategySpec",
    "bar_count",
    "bars_from_arrays",
    "frozen_params",
    "load_strategy",
    "make_bars",
    "normalize_signals",
    "owned_bars",
    "params_json",
    "parse_day_inputs",
    "resolve_params",
    "slice_bars",
    "validate_spec",
    "with_day_inputs",
]
