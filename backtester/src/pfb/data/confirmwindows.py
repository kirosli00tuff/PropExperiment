"""The designated never-read window table (config/confirmation_windows.toml).

A window holds a row of root R (products ["*"] or listing R) when EITHER its stored trade_date label lies in
[first_trade_date, last_trade_date] OR utc_start <= ts_event < utc_end, exactly as a closed window
(pfb.data.windows.ClosedWindow, whose row_expr is reused). A request is refused when its trade-date range
touches a label range of the root. The table's bytes must hash to CONFIRMATION_WINDOWS_SHA256; any other byte,
schema or shape fails closed (ConfirmationTableMismatch). The refusal itself lives in pfb.data.grant.
"""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import polars as pl

from pfb.data.errors import ConfirmationTableMismatch
from pfb.data.paths import REPO_ROOT
from pfb.data.windows import ClosedWindow, datetime_to_ns

CONFIRMATION_WINDOWS_SHA256 = "8e5d9fffdf673e9a2bb910073b0a7b688098211a5c2866c1cf0be8a1c02545d6"
DEFAULT_CONFIRMATION_TOML = REPO_ROOT / "config" / "confirmation_windows.toml"
CONFIRMATION_SCHEMA = "pfb.confirmation_windows/1"
CONFIRMATION_KIND = "designated never-read"
EMPTY_TABLE_SHA256 = (
    "empty"  # the sha256 field of ConfirmationWindowTable.empty() (a test table, never pinned)
)
_REQUIRED_TEXT = ("id", "first_trade_date", "last_trade_date", "utc_start", "utc_end", "kind")


def _text(raw: dict[str, object], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value:
        raise ConfirmationTableMismatch(f"window {raw.get('id')!r}: field {key!r} missing or not a string")
    return value


def _day(raw: dict[str, object], key: str) -> date:
    text = _text(raw, key)
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ConfirmationTableMismatch(
            f"window {raw.get('id')!r}: {key} {text!r} is not an ISO date"
        ) from exc


def _instant_ns(raw: dict[str, object], key: str) -> int:
    text = _text(raw, key)
    if not text.endswith("Z"):
        raise ConfirmationTableMismatch(
            f"window {raw.get('id')!r}: {key} {text!r} must be UTC with a Z suffix"
        )
    try:
        return datetime_to_ns(datetime.fromisoformat(text))
    except ValueError as exc:
        raise ConfirmationTableMismatch(
            f"window {raw.get('id')!r}: {key} {text!r} is not an instant"
        ) from exc


def _parse(raw: object) -> ClosedWindow:
    if not isinstance(raw, dict):
        raise ConfirmationTableMismatch("a [[window]] entry is not a table")
    for key in _REQUIRED_TEXT:
        _text(raw, key)
    products = raw.get("products")
    if not isinstance(products, list) or not products or not all(isinstance(p, str) and p for p in products):
        raise ConfirmationTableMismatch(
            f"window {raw.get('id')!r}: products must be a non-empty list of names"
        )
    window = ClosedWindow(
        id=_text(raw, "id"),
        products=tuple(str(p) for p in products),
        first_trade_date=_day(raw, "first_trade_date"),
        last_trade_date=_day(raw, "last_trade_date"),
        utc_start_ns=_instant_ns(raw, "utc_start"),
        utc_end_ns=_instant_ns(raw, "utc_end"),
        kind=_text(raw, "kind"),
    )
    if window.kind != CONFIRMATION_KIND:
        raise ConfirmationTableMismatch(
            f"window {window.id!r}: kind {window.kind!r} != {CONFIRMATION_KIND!r}"
        )
    if window.first_trade_date > window.last_trade_date or window.utc_start_ns >= window.utc_end_ns:
        raise ConfirmationTableMismatch(f"window {window.id!r}: an empty or reversed range")
    return window


def window_mask(window: ClosedWindow, label_col: str, ts_cols: tuple[str, ...]) -> pl.Expr:
    """True for a row the window holds: by its label (a Date column) or by any ts column (Int64 UTC ns); a
    null value holds nothing."""
    mask = pl.col(label_col).is_between(pl.lit(window.first_trade_date), pl.lit(window.last_trade_date))
    mask = mask.fill_null(False)
    for ts_col in ts_cols:
        mask = mask | window.row_expr(label_col, ts_col).fill_null(False)
    return mask


@dataclass(frozen=True)
class ConfirmationWindowTable:
    """The loaded, hash-checked designated-window table (or an explicit empty test table)."""

    windows: tuple[ClosedWindow, ...]
    sha256: str

    @classmethod
    def empty(cls) -> ConfirmationWindowTable:
        """A table with no window: only for DataGateway.for_synthetic_stores in tests that read synthetic
        rows dated in the designated window on purpose (never reachable from the public constructor)."""
        return cls(windows=(), sha256=EMPTY_TABLE_SHA256)

    def for_root(self, root: str) -> tuple[ClosedWindow, ...]:
        return tuple(w for w in self.windows if w.applies_to(root))

    def request_hits(self, root: str, first: date, last: date) -> tuple[str, ...]:
        """Ids of the windows whose label range [first, last] touches, in table order."""
        return tuple(w.id for w in self.for_root(root) if w.touches_labels(first, last))

    def contains(self, root: str, first: date, last: date) -> bool:
        """True iff [first, last] lies inside ONE window of the root, by label."""
        return any(w.first_trade_date <= first and last <= w.last_trade_date for w in self.for_root(root))

    def row_mask(self, root: str, label_col: str, ts_cols: tuple[str, ...]) -> pl.Expr:
        """True for a row any window of the root holds, by label or by any of ts_cols (a null instant holds
        nothing by time)."""
        mask = pl.lit(False)
        for window in self.for_root(root):
            mask = mask | window_mask(window, label_col, ts_cols)
        return mask

    def first_holding(
        self, root: str, frame: pl.DataFrame, label_col: str, ts_cols: tuple[str, ...]
    ) -> tuple[str, int] | None:
        """(window id, rows) of the first window holding a row of frame (label or any ts_col), else None."""
        for window in self.for_root(root):
            hits = frame.select(window_mask(window, label_col, ts_cols).sum()).item()
            if hits:
                return window.id, int(hits)
        return None

    def first_row_hit(
        self, root: str, frame: pl.DataFrame, label_col: str, ts_col: str
    ) -> tuple[str, int] | None:
        """(window id, rows) of the first window holding any row of frame (label OR time), else None."""
        return self.first_holding(root, frame, label_col, (ts_col,))


def load_confirmation_windows(
    path: Path = DEFAULT_CONFIRMATION_TOML, expected_sha256: str = CONFIRMATION_WINDOWS_SHA256
) -> ConfirmationWindowTable:
    """Load the table; ConfirmationTableMismatch when its bytes hash differently or it is malformed."""
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ConfirmationTableMismatch(f"{path}: cannot be read: {exc}") from exc
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha256:
        raise ConfirmationTableMismatch(f"{path}: sha256 {actual} != pinned {expected_sha256}")
    try:
        table = tomllib.loads(data.decode("utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ConfirmationTableMismatch(f"{path}: not valid TOML: {exc}") from exc
    if table.get("schema") != CONFIRMATION_SCHEMA:
        raise ConfirmationTableMismatch(f"{path}: schema {table.get('schema')!r} != {CONFIRMATION_SCHEMA!r}")
    raws = table.get("window")
    if not isinstance(raws, list) or not raws:
        raise ConfirmationTableMismatch(f"{path}: no [[window]] entries")
    windows = tuple(_parse(raw) for raw in raws)
    ids = [w.id for w in windows]
    if len(set(ids)) != len(ids):
        raise ConfirmationTableMismatch(f"{path}: duplicate window ids")
    return ConfirmationWindowTable(windows=windows, sha256=actual)


__all__ = [
    "CONFIRMATION_KIND", "CONFIRMATION_SCHEMA", "CONFIRMATION_WINDOWS_SHA256", "DEFAULT_CONFIRMATION_TOML",
    "ConfirmationWindowTable", "load_confirmation_windows",
]  # fmt: skip
