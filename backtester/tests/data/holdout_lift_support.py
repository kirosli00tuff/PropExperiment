"""Synthetic closed-window tables for the demo_holdout_tail lift. Every row is generated here.

HOLDOUT_TOML holds one window with the real demo_holdout_tail's id, products, label range and UTC span
(open-ended from trade date 2026-05-18), so it covers the designated never-read window as the pinned table
does. The other tables add a second, non-liftable window inside the read's W: by label (2027-03-10) or by UTC
span only (the 08:30 CT bar of 2027-03-09, labels far in the past).
"""

from __future__ import annotations

from datetime import date, time
from pathlib import Path

from gateway_synth import Row, ct_ns, research_name, session_rows, write_store  # pyright: ignore[reportMissingImports]
from window_guard_support import FACTORS, TICKS, W_FIRST, W_LAST, LateStores  # pyright: ignore[reportMissingImports]

HOLDOUT_ID = "demo_holdout_tail"
STAMPED_EARLY_ROOT = "ZM"  # a store whose first row is labelled W's first date but stamped before the window

HOLDOUT_TOML = """schema = "pfb.closed_windows/1"

[[window]]
id = "demo_holdout_tail"
products = ["*"]
first_trade_date = "2026-05-18"
last_trade_date = "9999-12-31"
utc_start = "2026-05-15T21:01:00Z"
utc_end = "9999-12-31T00:00:00Z"
kind = "sealed holdout"
"""

HOLDOUT_AND_LABEL_TOML = (
    HOLDOUT_TOML
    + """
[[window]]
id = "syn_late_closed"
products = ["*"]
first_trade_date = "2027-03-10"
last_trade_date = "2027-03-10"
utc_start = "2027-03-09T22:01:00Z"
utc_end = "2027-03-10T23:00:00Z"
kind = "closed by decision"
"""
)

HOLDOUT_AND_SPAN_TOML = (
    HOLDOUT_TOML
    + """
[[window]]
id = "syn_span_only"
products = ["*"]
first_trade_date = "2021-02-15"
last_trade_date = "2021-02-19"
utc_start = "2027-03-09T14:00:00Z"
utc_end = "2027-03-09T15:00:00Z"
kind = "embargo"
"""
)

HOLDOUT_FOR_ZL_TOML = (
    HOLDOUT_TOML
    + """
[[window]]
id = "syn_group_closed"
products = ["ZL", "ZM", "ZS"]
first_trade_date = "2024-08-05"
last_trade_date = "9999-12-31"
utc_start = "2024-08-02T21:01:00Z"
utc_end = "9999-12-31T00:00:00Z"
kind = "closed by decision"
"""
)


def stamped_early_rows() -> list[Row]:
    """Weekday rows of 2027-02-22..03-03, then one row LABELLED W's first date but stamped 2027-03-03 16:00 CT
    (22:00Z: inside demo_holdout_tail by time, one minute before the designated window's UTC start 22:01Z),
    then W's weekday rows."""
    before = session_rows(date(2027, 2, 22), date(2027, 3, 3))
    early = Row(ct_ns(date(2027, 3, 3), time(16, 0)), W_FIRST.isoformat(), 39_000)
    return [*before, early, *session_rows(W_FIRST, W_LAST)]


def holdout_stores(base: Path, closed_toml: str = HOLDOUT_TOML) -> LateStores:
    """LateStores under the given closed table, plus the stamped-early store of STAMPED_EARLY_ROOT."""
    stores = LateStores(base, closed_toml=closed_toml)
    path = stores.paths.research / STAMPED_EARLY_ROOT / research_name(STAMPED_EARLY_ROOT)
    write_store(path, stamped_early_rows(), TICKS[STAMPED_EARLY_ROOT],
                TICKS[STAMPED_EARLY_ROOT] // FACTORS[STAMPED_EARLY_ROOT])  # fmt: skip
    return stores
