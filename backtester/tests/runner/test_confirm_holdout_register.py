"""Registering a [confirmation] file under demo_holdout_tail.

pfb.runner.confirm.check_root lifts a closed-window refusal only when every window it names is liftable
(demo_holdout_tail) and W lies wholly inside a designated window; any other closed window, a W straddling the
designated start, a refusal of another type: ClosedWindowTouched as before. A schema-2 or schema-3 file
WITHOUT [confirmation] still meets demo_holdout_tail through files_for (no grant): ClosedWindowTouched as
before. The pinned closed and designated tables are read as config files; synthetic stores only, nothing
appended.
"""

from __future__ import annotations

import hashlib
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

TESTS = Path(__file__).resolve().parents[1]
for _sub in ("data", "trials", "registry"):
    if str(TESTS / _sub) not in sys.path:
        sys.path.insert(0, str(TESTS / _sub))

from book_support import book_text, member_toml  # noqa: E402  # pyright: ignore[reportMissingImports]
from holdout_lift_support import (  # noqa: E402  # pyright: ignore[reportMissingImports]
    HOLDOUT_FOR_ZL_TOML,
    HOLDOUT_TOML,
    holdout_stores,
)
from window_guard_support import ROOT, W_FIRST, W_LAST  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.data.confirmwindows import load_confirmation_windows  # noqa: E402
from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused  # noqa: E402
from pfb.data.windows import WindowTable, load_windows  # noqa: E402
from pfb.registry.bookfile import BookHypothesis  # noqa: E402
from pfb.registry.errors import ClosedWindowTouched, WindowNotDesignated  # noqa: E402
from pfb.registry.hypfile import load_hypothesis  # noqa: E402
from pfb.runner import register as runner_register  # noqa: E402
from pfb.runner.confirm import check_root  # noqa: E402

W1 = (date(2027, 3, 8), date(2027, 5, 7))  # a W inside the designated window


def _table(base: Path, text: str) -> WindowTable:
    path = base / "closed.toml"
    path.write_text(text, encoding="utf-8")
    return load_windows(path, hashlib.sha256(path.read_bytes()).hexdigest())


def _deps(windows: WindowTable | None = None, refusal: Exception | None = None) -> Any:
    """check_root's deps: the closed refusal of `windows` (or a fixed refusal), the pinned designated table,
    every root catalogued."""

    def closed(root: str, first: date, last: date) -> Exception | None:
        return refusal if windows is None else windows.request_refusal(root, first, last)

    return SimpleNamespace(closed_window_refusal=closed, confirmation_windows=load_confirmation_windows,
                           catalogued_roots=lambda: frozenset({"MNQ", "NQ", "ZL"}))  # fmt: skip


# ------------------------------------------------------------------------ [confirmation] files ----
def test_a_w_inside_the_designated_window_registers_past_the_pinned_demo_holdout_tail() -> None:
    check_root("MNQ", *W1, _deps(load_windows()))  # the real closed table: demo_holdout_tail only touches W1


def test_a_w_inside_the_designated_window_registers_past_a_synthetic_holdout_tail(tmp_path: Path) -> None:
    check_root("NQ", *W1, _deps(_table(tmp_path, HOLDOUT_TOML)))


def test_a_second_closed_window_on_the_root_still_refuses(tmp_path: Path) -> None:
    deps = _deps(_table(tmp_path, HOLDOUT_FOR_ZL_TOML))
    with pytest.raises(ClosedWindowTouched, match="syn_group_closed"):
        check_root("ZL", *W1, deps)
    check_root("NQ", *W1, deps)  # the second window lists ZL, ZM, ZS only


def test_a_w_straddling_the_designated_start_is_refused_by_demo_holdout_tail_as_before() -> None:
    with pytest.raises(ClosedWindowTouched, match="demo_holdout_tail"):
        check_root("MNQ", date(2027, 3, 1), W1[1], _deps(load_windows()))


def test_a_w_before_the_designated_window_is_refused_by_demo_holdout_tail_as_before() -> None:
    with pytest.raises(ClosedWindowTouched, match="demo_holdout_tail"):
        check_root("MNQ", date(2026, 7, 6), date(2026, 9, 4), _deps(load_windows()))


@pytest.mark.parametrize(
    "refusal",
    [
        RuntimeError("demo_holdout_tail"),
        ConfirmationWindowRefused("demo_holdout_tail", "a designated refusal named like the holdout"),
        ClosedWindowRefused("demo_holdout_2022", "another closed window"),
        ClosedWindowRefused("demo_holdout_tail", "two windows", ("demo_holdout_tail", "demo_embargo_tail")),
    ],
    ids=["not-a-closed-refusal", "designated-refusal", "other-window", "two-windows"],
)
def test_only_a_closed_refusal_naming_liftable_windows_alone_is_lifted(refusal: Exception) -> None:
    with pytest.raises(ClosedWindowTouched):
        check_root("MNQ", *W1, _deps(refusal=refusal))


def test_a_lifted_closed_window_still_needs_w_inside_the_designated_window() -> None:
    deps = _deps(refusal=ClosedWindowRefused("demo_holdout_tail", "the holdout"))
    deps.confirmation_windows = lambda: SimpleNamespace(contains=lambda root, first, last: False)
    with pytest.raises(ClosedWindowTouched):
        check_root("MNQ", *W1, deps)


def test_no_closed_window_and_w_outside_the_designated_window_is_not_designated() -> None:
    with pytest.raises(WindowNotDesignated):
        check_root("MNQ", date(2027, 3, 1), W1[1], _deps(refusal=None))


# ---------------------------------------------------------- files WITHOUT [confirmation] ----
def _files_deps(tmp_path: Path) -> Any:
    gateway = holdout_stores(tmp_path).gateway(today=date(2027, 6, 7))
    return SimpleNamespace(
        data_files=lambda root, first, last, **kw: gateway.files_for(root, first, last, **kw)
    )


def test_a_schema_2_pair_on_w_is_refused_by_demo_holdout_tail_through_files_for(tmp_path: Path) -> None:
    with pytest.raises(ClosedWindowTouched) as caught:
        runner_register._check_pair(ROOT, W_FIRST.isoformat(), W_LAST.isoformat(), _files_deps(tmp_path))  # pyright: ignore[reportPrivateUsage]
    cause = caught.value.__cause__
    assert type(cause) is ClosedWindowRefused and cause.window_id == "demo_holdout_tail"


def test_a_schema_3_book_on_w_is_refused_by_demo_holdout_tail_through_files_for(tmp_path: Path) -> None:
    # Arrange: a book of two members on W, no [confirmation]
    window = (W_FIRST.isoformat(), W_LAST.isoformat())
    members = [member_toml("a" * 64, a=a, root=ROOT, window=window) for a in (1, 2)]
    path = tmp_path / "book.toml"
    path.write_text(book_text("a" * 64, members=members), encoding="utf-8")
    book = load_hypothesis(path)
    assert isinstance(book, BookHypothesis) and book.confirmation is None
    # Act / Assert
    with pytest.raises(ClosedWindowTouched) as caught:
        runner_register._check_data(book, _files_deps(tmp_path / "stores"))  # pyright: ignore[reportPrivateUsage]
    cause = caught.value.__cause__
    assert type(cause) is ClosedWindowRefused and cause.window_id == "demo_holdout_tail"
