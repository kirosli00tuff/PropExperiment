"""The sealed holdout stays closed for ES and MES: no grant lifts a closed window for them
 (pfb.data.lift.UNLIFTABLE_ROOTS), at registration and at a read. Fakes only, no bar is read."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import Any

import pytest

from pfb.data.errors import ClosedWindowRefused
from pfb.data.lift import (
    UNLIFTABLE_ROOTS,
    NotLifted,
    day_lift,
    grant_lift,
    lift_or_refuse,
    registration_lifted,
)

W = (date(2027, 3, 9), date(2027, 4, 8))
EVERYWHERE = SimpleNamespace(contains=lambda root, first, last: True)


def _holdout_refusal() -> ClosedWindowRefused:
    return ClosedWindowRefused("demo_holdout_tail", "sealed holdout")


def _unused(*args: Any, **kwargs: Any) -> Any:
    raise AssertionError("the lift must stop before any window table, view or clock is consulted")


UNUSED = SimpleNamespace(request_hits=_unused, contains=_unused)


def test_the_unliftable_roots_are_exactly_es_and_mes() -> None:
    assert frozenset({"ES", "MES"}) == UNLIFTABLE_ROOTS


@pytest.mark.parametrize("root", ["ES", "MES"])
def test_registration_lifts_demo_holdout_tail_for_no_es_or_mes_root(root: str) -> None:
    assert registration_lifted(_holdout_refusal(), EVERYWHERE, "MNQ", *W)  # type: ignore[arg-type]
    assert not registration_lifted(_holdout_refusal(), EVERYWHERE, root, *W)  # type: ignore[arg-type]


@pytest.mark.parametrize("root", ["ES", "MES"])
def test_a_grant_lifts_nothing_for_es_or_mes_before_any_check_runs(root: str) -> None:
    grant = object()  # any grant: the root is refused first
    with pytest.raises(NotLifted, match=root):
        grant_lift(UNUSED, UNUSED, root, *W, grant, _unused, _unused, require_run=True)  # type: ignore[arg-type]
    refusal = _holdout_refusal()
    with pytest.raises(ClosedWindowRefused) as caught:
        lift_or_refuse(refusal, UNUSED, UNUSED, root, *W, grant, _unused, _unused,  # type: ignore[arg-type]
                       require_run=False)  # fmt: skip
    assert caught.value is refusal and isinstance(caught.value.__cause__, NotLifted)
    assert day_lift(UNUSED, UNUSED, root, *W, grant, _unused, _unused) is None  # type: ignore[arg-type]
