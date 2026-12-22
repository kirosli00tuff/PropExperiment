"""Day inputs follow the bars' rule for demo_holdout_tail.

Under the member run's verified grant, a day-input row inside the read's W (label in W, every non-null
availability instant inside the designated window by time) is no longer dropped by demo_holdout_tail; a row
stamped before the designated window, a row of another closed window (by label or by UTC span) and every row
of a request that also touches a non-liftable window are dropped exactly as before; no grant or a weaker grant
is refused as before. Synthetic tables under tmp_path, the pinned designated table, an injected ledger view.
"""

from __future__ import annotations

import hashlib
import sys
from datetime import date, time, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
if str(TESTS / "engine") not in sys.path:
    sys.path.insert(0, str(TESTS / "engine"))

from day_inputs_cases import rows_frame, spec_of, write_table  # noqa: E402  # pyright: ignore[reportMissingImports]
from gateway_synth import ct_ns, weekdays  # noqa: E402  # pyright: ignore[reportMissingImports]
from holdout_lift_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    HOLDOUT_AND_LABEL_TOML,
    HOLDOUT_AND_SPAN_TOML,
    HOLDOUT_TOML,
)
from window_guard_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    AFTER_W,
    BEGIN_SHA,
    ROOT,
    RUN_ID,
    W_FIRST,
    W_LAST,
    read_view,
)

from pfb.data.errors import ConfirmationWindowRefused, GrantRefused  # noqa: E402
from pfb.data.grant import ConfirmationGrant  # noqa: E402
from pfb.data.windows import WindowTable, load_windows  # noqa: E402
from pfb.engine import dayinputs  # noqa: E402
from pfb.engine.dayinputs import load_day_rows, run_day_rows  # noqa: E402

FULL = ConfirmationGrant(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
W_DAYS = weekdays(W_FIRST, W_LAST)  # 2027-03-08..03-12
EARLY_DAY = date(2027, 3, 10)  # its availability is stamped before the designated window
SPAN_DAY = date(2027, 3, 9)  # its availability is the 08:30 CT instant syn_span_only closes


def _table(base: Path, text: str) -> WindowTable:
    path = base / "closed.toml"
    path.write_text(text, encoding="utf-8")
    return load_windows(path, hashlib.sha256(path.read_bytes()).hexdigest())


def _avail(day: date) -> int:
    if day == EARLY_DAY:
        return ct_ns(date(2027, 3, 3), time(10, 0))
    return ct_ns(day, time(8, 30)) if day == SPAN_DAY else ct_ns(day - timedelta(days=1), time(18, 0))


def _ext(base: Path) -> tuple[Path, Any]:
    rows = [{"trade_date": d, "a_ns": _avail(d), "keep": 1, "r": 1, "b_ns": None, "s": 1} for d in W_DAYS]
    ext_root = base / "ext"
    return ext_root, spec_of(sha=write_table(ext_root, rows_frame(rows, spec_of())))


def _load(base: Path, closed: str, grant: ConfirmationGrant | None = FULL, **view: Any) -> list[date]:
    ext_root, spec = _ext(base)
    rows = load_day_rows(spec, ext_root=ext_root, root=ROOT, first=W_FIRST, last=W_LAST,
                         windows=_table(base, closed), grant=grant, view=read_view(**view),
                         today=AFTER_W)  # fmt: skip
    return rows["trade_date"].to_list()


def test_rows_inside_w_are_kept_under_a_verified_grant_except_one_stamped_before_the_window(
    tmp_path: Path,
) -> None:
    assert _load(tmp_path, HOLDOUT_TOML) == [d for d in W_DAYS if d != EARLY_DAY]


def test_a_read_whose_w_is_not_inside_the_designated_window_keeps_no_row(tmp_path: Path) -> None:
    # The ledger view's W starts before the designated window: the run's window verifies, W does not lift
    runs = {RUN_ID: (BEGIN_SHA, ROOT, W_FIRST, W_LAST)}
    assert _load(tmp_path, HOLDOUT_TOML, first=date(2027, 3, 1), open_runs=runs) == []


def test_another_closed_window_by_label_inside_w_voids_the_lift(tmp_path: Path) -> None:
    assert _load(tmp_path, HOLDOUT_AND_LABEL_TOML) == []  # as before: every row of the run's window dropped


def test_another_closed_window_by_utc_span_drops_its_row_under_the_lift(tmp_path: Path) -> None:
    assert _load(tmp_path, HOLDOUT_AND_SPAN_TOML) == [d for d in W_DAYS if d not in (EARLY_DAY, SPAN_DAY)]


def test_without_a_grant_the_designated_window_still_refuses(tmp_path: Path) -> None:
    with pytest.raises(ConfirmationWindowRefused) as caught:
        _load(tmp_path, HOLDOUT_TOML, grant=None)
    assert not isinstance(caught.value, GrantRefused)


def test_a_grant_naming_only_j_is_still_refused(tmp_path: Path) -> None:
    with pytest.raises(GrantRefused) as caught:
        _load(tmp_path, HOLDOUT_TOML, grant=ConfirmationGrant(j=1))
    assert caught.value.code == "run_not_open"


def test_run_day_rows_lifts_demo_holdout_tail_on_the_engine_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: run_day_rows' own seams: the ext root, the closed table, the ledger view and today
    ext_root, spec = _ext(tmp_path)
    view = read_view()
    monkeypatch.setattr(dayinputs, "store_root", lambda: ext_root)
    monkeypatch.setattr(dayinputs, "load_windows", lambda: _table(tmp_path, HOLDOUT_TOML))
    monkeypatch.setattr(dayinputs, "_repo_view", lambda: lambda: view)
    monkeypatch.setattr(dayinputs, "today_ct", lambda: AFTER_W)
    # Act
    rows = run_day_rows(SimpleNamespace(day_inputs=spec), source="real", root=ROOT, first=W_FIRST,
                        last=W_LAST, frame=None, seed=0, grant=FULL)  # type: ignore[arg-type]  # fmt: skip
    # Assert
    assert rows is not None and rows["trade_date"].to_list() == [d for d in W_DAYS if d != EARLY_DAY]
