"""Synthetic stores dated around the designated never-read window. Every row is generated here.

The closed-window table of these stores holds ONE window far in the past, so the designated window
(config/confirmation_windows.toml, from trade date 2027-03-04) is the only refusal a late request can meet.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, time
from pathlib import Path
from typing import Any

from gateway_synth import (  # pyright: ignore[reportMissingImports]
    PRICE_FACTORS,
    TICKS_FIXED,
    Row,
    ct_ns,
    research_name,
    session_rows,
    write_store,
)

from pfb.data.catalog import Catalog, build_catalog
from pfb.data.confirmwindows import ConfirmationWindowTable
from pfb.data.gateway import DataGateway
from pfb.data.paths import StorePaths
from pfb.data.windows import WindowTable, load_windows
from pfb.registry.confirmview import ConfirmationReadView, ConfirmationView

ROOT, OTHER_ROOT, MISLABELLED_ROOT = "NQ", "ZN", "ZC"
RUNNER_ROOT = "MNQ"  # the root of the runner and app fakes (registry_env, trial_support)
TICKS = {**TICKS_FIXED, RUNNER_ROOT: TICKS_FIXED[ROOT]}
FACTORS = {**PRICE_FACTORS, RUNNER_ROOT: 1}
STORE_FIRST, STORE_LAST = date(2027, 2, 22), date(2027, 3, 19)
DESIGNATED_FIRST = date(2027, 3, 4)
W_FIRST, W_LAST = date(2027, 3, 8), date(2027, 3, 12)  # a read's W inside the designated window
AFTER_W = date(2027, 3, 15)  # a CT "today" after W's last trade date
BEGIN_SHA = "b" * 64
RUN_ID = "run-example-0001"

FAR_WINDOWS_TOML = """schema = "pfb.closed_windows/1"

[[window]]
id = "syn_far_embargo"
products = ["*"]
first_trade_date = "2021-02-15"
last_trade_date = "2021-02-19"
utc_start = "2021-02-12T22:01:00Z"
utc_end = "2021-02-19T23:00:00Z"
kind = "embargo"
"""

LATE_CLOSED_TOML = (
    FAR_WINDOWS_TOML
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


def mislabelled_rows() -> list[Row]:
    """NQ-like rows of 2027-03-01..03 plus one row LABELLED 2027-03-03 but stamped 16:30 CT (22:30Z), after
    the 16:00 CT close: inside the designated window by time only."""
    rows = session_rows(date(2027, 3, 1), date(2027, 3, 3))
    late = Row(ct_ns(date(2027, 3, 3), time(16, 30)), "2027-03-03", rows[-1].price_ticks + 1)
    return [*rows, late]


@dataclass
class LateStores:
    """Store roots under base; NQ and ZN hold weekdays 2027-02-22..2027-03-19, ZC the mislabelled rows."""

    base: Path
    closed_toml: str = FAR_WINDOWS_TOML
    paths: StorePaths = field(init=False)
    windows: WindowTable = field(init=False)

    def __post_init__(self) -> None:
        self.paths = StorePaths(
            research=self.base / "research",
            step2=self.base / "step2",
            hist=self.base / "hist",
            upstream_root=self.base / "pe",
        )
        for root in self.paths.store_roots().values():
            root.mkdir(parents=True, exist_ok=True)
        table = self.base / "closed_windows.toml"
        table.write_text(self.closed_toml, encoding="utf-8")
        self.windows = load_windows(table, hashlib.sha256(table.read_bytes()).hexdigest())
        for root in (ROOT, OTHER_ROOT, RUNNER_ROOT):
            self._write(root, session_rows(STORE_FIRST, STORE_LAST))
        self._write(MISLABELLED_ROOT, mislabelled_rows())

    def _write(self, root: str, rows: list[Row]) -> Path:
        path = self.paths.research / root / research_name(root)
        return write_store(path, rows, TICKS[root], TICKS[root] // FACTORS[root])

    def catalog(self, windows_sha256: str | None = None) -> Catalog:
        sha = self.windows.sha256 if windows_sha256 is None else windows_sha256
        return build_catalog(self.paths, sha, "2027-02-26T00:00:00Z", pins={})

    def gateway(self, **confirmation: Any) -> DataGateway:
        """DataGateway.for_synthetic_stores; keywords go to its confirmation keywords."""
        return DataGateway.for_synthetic_stores(
            self.paths, self.windows, self.catalog(), TICKS.__getitem__, FACTORS.__getitem__, **confirmation
        )


def read_view(
    *,
    j: int = 1,
    form: str = "t",
    first: date = W_FIRST,
    last: date = W_LAST,
    roots: frozenset[str] = frozenset({ROOT}),
    begun: bool = True,
    closed: bool = False,
    open_runs: Mapping[str, tuple[str, str, date, date]] | None = None,
) -> ConfirmationView:
    """A view holding one read (the registry's real dataclasses), by default begun, open, with one open
    run."""
    runs = {RUN_ID: (BEGIN_SHA, ROOT, first, last)} if open_runs is None else open_runs
    read = ConfirmationReadView(j=j, hypothesis_id="H-example", form=form, first=first, last=last,
                                roots=roots, begun=begun, closed=closed, open_runs=runs)  # fmt: skip
    return ConfirmationView(reads={j: read})


@dataclass
class CountingLoader:
    """A view_loader recording each registry it was called with."""

    view: ConfirmationView
    calls: list[Any] = field(default_factory=list)

    def __call__(self, registry: Any) -> ConfirmationView:
        self.calls.append(registry)
        return self.view


def forbid_store_opens(monkeypatch: Any) -> None:
    """A spy: any attempt of the gateway to hash, check or scan a store file fails the test."""

    def opened(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a store file was opened before the refusal")

    monkeypatch.setattr(DataGateway, "_check_file", opened)
    monkeypatch.setattr(DataGateway, "_scan", opened)
    monkeypatch.setattr("pfb.data.gateway.cached_sha256", opened)


def empty_confirmation() -> ConfirmationWindowTable:
    return ConfirmationWindowTable.empty()
