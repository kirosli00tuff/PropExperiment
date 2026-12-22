"""pfb.data.grant guards its grant type with explicit GrantRefused raises, never an assert
(python -O strips asserts). Fakes only; no ledger and no bar is read."""

from __future__ import annotations

import ast
from datetime import date
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

import pfb.data.grant as grant_module
from pfb.data.errors import GrantRefused

W = (date(2027, 3, 9), date(2027, 4, 8))


def _never(*args: Any, **kwargs: Any) -> Any:
    raise AssertionError("not reached: the grant type is refused first")


def first_guard_refuses(module: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-grant object past the form check (forced) is refused at the read lookup."""
    monkeypatch.setattr(module, "_well_formed", lambda grant: True)
    with pytest.raises(GrantRefused) as caught:
        module.verify_grant("w", object(), "MNQ", *W, _never, _never, require_run=False)
    assert caught.value.code == "grant_malformed"


def second_guard_refuses(module: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-grant object past the read and span checks (forced) is refused before the run check."""
    monkeypatch.setattr(module, "_verified_read", lambda window_id, grant, root, view: SimpleNamespace())
    monkeypatch.setattr(module, "_check_span", lambda *args: None)
    monkeypatch.setattr(module, "_check_run", _never)
    with pytest.raises(GrantRefused) as caught:
        module.verify_grant("w", object(), "MNQ", *W, _never, lambda: W[0], require_run=True)
    assert caught.value.code == "grant_malformed"


def test_grant_py_has_no_assert_statement() -> None:
    tree = ast.parse(Path(grant_module.__file__).read_text(encoding="utf-8"))
    assert not [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]


def test_the_read_lookup_refuses_a_non_grant_explicitly(monkeypatch: pytest.MonkeyPatch) -> None:
    first_guard_refuses(grant_module, monkeypatch)


def test_the_run_check_refuses_a_non_grant_explicitly(monkeypatch: pytest.MonkeyPatch) -> None:
    second_guard_refuses(grant_module, monkeypatch)
