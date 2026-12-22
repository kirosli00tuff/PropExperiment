"""ConfirmationGrant: the DataGateway refuses the designated window without a grant, verifies a
grant only against the view it loads itself, names each failed check, and keeps closed windows binding."""

from __future__ import annotations

import dataclasses
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from gateway_synth import PRICE_FACTORS, TICKS_FIXED  # pyright: ignore[reportMissingImports]
from window_guard_support import (  # pyright: ignore[reportMissingImports]
    AFTER_W,
    BEGIN_SHA,
    LATE_CLOSED_TOML,
    MISLABELLED_ROOT,
    OTHER_ROOT,
    ROOT,
    RUN_ID,
    W_FIRST,
    W_LAST,
    CountingLoader,
    LateStores,
    forbid_store_opens,
    read_view,
)

from pfb.data.confirmwindows import CONFIRMATION_WINDOWS_SHA256, ConfirmationWindowTable
from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused, GrantRefused
from pfb.data.gateway import DataGateway
from pfb.data.grant import ConfirmationGrant, check_request, grant_of_permit, today_ct
from pfb.data.windows import CLOSED_WINDOWS_SHA256, load_windows
from pfb.engine.permit import PermitRequired, RunPermit

GOOD = ConfirmationGrant(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
SENTINEL_REGISTRY: Any = SimpleNamespace(name="registry-example")


@pytest.fixture
def late(tmp_path: Path) -> LateStores:
    return LateStores(tmp_path)


def _gateway(late: LateStores, *, today: date = AFTER_W, **view: Any) -> tuple[DataGateway, CountingLoader]:
    loader = CountingLoader(read_view(**view))
    gateway = late.gateway(registry=SENTINEL_REGISTRY, view_loader=loader, today=today)
    return gateway, loader


# ------------------------------------------------------------------------- no grant ----
def test_files_for_without_a_grant_is_refused_before_any_file_opens(
    late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    gateway, loader = _gateway(late)
    forbid_store_opens(monkeypatch)
    with pytest.raises(ConfirmationWindowRefused) as caught:
        gateway.files_for(ROOT, date(2027, 3, 4), date(2027, 3, 5))
    assert not isinstance(caught.value, GrantRefused) and caught.value.window_id == "demo_confirmation_window"
    assert loader.calls == []  # no grant: no ledger read


def test_bars_without_a_grant_is_refused_before_any_file_opens(
    late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    gateway, loader = _gateway(late)
    forbid_store_opens(monkeypatch)
    with pytest.raises(ConfirmationWindowRefused):
        gateway.bars(ROOT, date(2027, 2, 26), date(2027, 3, 4))
    assert loader.calls == []


def test_a_request_ending_before_the_window_reads_and_never_loads_the_view(late: LateStores) -> None:
    gateway, loader = _gateway(late)
    frame = gateway.bars(ROOT, date(2027, 2, 22), date(2027, 3, 2), grant=GOOD)
    assert frame.height > 0 and frame["trade_date"].max() == date(2027, 3, 2)
    assert loader.calls == []


def test_a_row_held_by_time_but_labelled_before_the_window_is_refused(late: LateStores) -> None:
    gateway, _ = _gateway(late)
    with pytest.raises(ConfirmationWindowRefused, match="1 row"):
        gateway.bars(MISLABELLED_ROOT, date(2027, 3, 1), date(2027, 3, 3))


def test_the_pinned_table_is_the_default_of_the_test_factory(late: LateStores) -> None:
    assert late.gateway().confirmation_windows.sha256 == CONFIRMATION_WINDOWS_SHA256


def test_a_synthetic_gateway_without_a_registry_refuses_every_grant_as_read_unknown(late: LateStores) -> None:
    with pytest.raises(GrantRefused) as caught:
        late.gateway(today=AFTER_W).files_for(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert caught.value.code == "read_unknown"


def test_only_an_explicit_empty_table_reads_synthetic_rows_in_the_window(late: LateStores) -> None:
    gateway = late.gateway(confirmation_windows=ConfirmationWindowTable.empty())
    assert gateway.bars(ROOT, W_FIRST, W_LAST).height > 0


def test_the_public_constructor_binds_the_pinned_table_and_checks_closed_windows_first(
    late: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange: the real closed-window table (demo_holdout_tail covers the designated window today); the ledger
    # view is injected at the gateway's seam (a grant inside the designated window is now verified)
    monkeypatch.setattr("pfb.data.gateway.repo_view", lambda pe_root: lambda: read_view())
    gateway = DataGateway(late.paths, load_windows(), late.catalog(CLOSED_WINDOWS_SHA256),
                          TICKS_FIXED.__getitem__, PRICE_FACTORS.__getitem__)  # fmt: skip
    forbid_store_opens(monkeypatch)
    # Act / Assert
    assert gateway.confirmation_windows.sha256 == CONFIRMATION_WINDOWS_SHA256
    with pytest.raises(ClosedWindowRefused) as caught:
        gateway.files_for(ROOT, date(2027, 3, 4), date(2027, 3, 5), grant=GOOD)
    assert type(caught.value) is ClosedWindowRefused and caught.value.window_id == "demo_holdout_tail"
    assert isinstance(caught.value.__cause__, GrantRefused)  # 2027-03-04..05 lies outside the read's W


# ------------------------------------------------------------------------- valid grants ----
@pytest.mark.parametrize("form", ["t", "e"])
def test_a_verified_grant_reads_its_member_window(late: LateStores, form: str) -> None:
    gateway, loader = _gateway(late, form=form)
    names = gateway.files_for(ROOT, W_FIRST, W_LAST, grant=ConfirmationGrant(j=1))
    frame = gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert len(names) == 1 and frame["trade_date"].min() == W_FIRST and frame["trade_date"].max() == W_LAST
    assert loader.calls == [
        SENTINEL_REGISTRY,
        SENTINEL_REGISTRY,
    ]  # once per call, from the gateway's registry


def test_a_closed_window_stays_binding_under_a_valid_grant(tmp_path: Path) -> None:
    late = LateStores(tmp_path, closed_toml=LATE_CLOSED_TOML)
    gateway, _ = _gateway(late)
    with pytest.raises(ClosedWindowRefused) as caught:
        gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert type(caught.value) is ClosedWindowRefused and caught.value.window_id == "syn_late_closed"


# ------------------------------------------------------------------------- each bad grant ----
BAD_GRANTS = [
    ("read_unknown", {"j": 2}, {}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
    ("read_not_begun", {}, {"begun": False}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
    ("read_closed", {}, {"closed": True}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
    ("root_not_member", {}, {"roots": frozenset({OTHER_ROOT})}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
    ("outside_window", {}, {}, (W_FIRST, date(2027, 3, 15)), AFTER_W, "files_for"),
    ("outside_window", {}, {}, (date(2027, 3, 5), W_LAST), AFTER_W, "bars"),
    ("window_not_elapsed", {}, {"form": "t"}, (W_FIRST, W_LAST), W_LAST, "files_for"),
    ("row_not_before_today", {}, {"form": "e"}, (W_FIRST, W_LAST), W_LAST, "bars"),
    ("run_not_open", {"run_id": "run-example-other"}, {}, (W_FIRST, W_LAST), AFTER_W, "bars"),
    ("run_not_open", {"begin_sha256": "c" * 64}, {}, (W_FIRST, W_LAST), AFTER_W, "bars"),
    ("run_not_open", {"run_id": None}, {}, (W_FIRST, W_LAST), AFTER_W, "bars"),
    ("run_not_open", {}, {}, (W_FIRST, date(2027, 3, 11)), AFTER_W, "bars"),
    ("grant_malformed", {"j": 0}, {}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
    ("grant_malformed", {"j": True}, {}, (W_FIRST, W_LAST), AFTER_W, "bars"),
    ("grant_malformed", {"begin_sha256": "B" * 64}, {}, (W_FIRST, W_LAST), AFTER_W, "bars"),
    ("grant_malformed", {}, {"form": "x"}, (W_FIRST, W_LAST), AFTER_W, "files_for"),
]


@pytest.mark.parametrize(("code", "grant_change", "view_change", "span", "today", "call"), BAD_GRANTS)
def test_each_failed_grant_check_is_named_and_opens_no_file(
    late: LateStores, monkeypatch: pytest.MonkeyPatch, code: str, grant_change: dict[str, Any],
    view_change: dict[str, Any], span: tuple[date, date], today: date, call: str,
) -> None:  # fmt: skip
    # Arrange
    gateway, _ = _gateway(late, today=today, **view_change)
    grant = dataclasses.replace(GOOD, **grant_change)
    forbid_store_opens(monkeypatch)
    # Act
    with pytest.raises(GrantRefused) as caught:
        getattr(gateway, call)(ROOT, span[0], span[1], grant=grant)
    # Assert
    assert caught.value.code == code


def test_files_for_needs_the_read_only_not_an_open_run(late: LateStores) -> None:
    gateway, _ = _gateway(late, open_runs={})
    assert gateway.files_for(ROOT, W_FIRST, W_LAST, grant=ConfirmationGrant(j=1))
    with pytest.raises(GrantRefused) as caught:
        gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert caught.value.code == "run_not_open"


def test_a_grant_object_of_another_type_is_malformed(late: LateStores) -> None:
    gateway, _ = _gateway(late)
    forged: Any = SimpleNamespace(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
    with pytest.raises(GrantRefused) as caught:
        gateway.files_for(ROOT, W_FIRST, W_LAST, grant=forged)
    assert caught.value.code == "grant_malformed"


def test_a_time_held_row_labelled_outside_w_is_refused_under_a_valid_grant(late: LateStores) -> None:
    # Arrange: the read's W starts 2027-03-04; the ZC row labelled 2027-03-03 lies in the window by time
    gateway, _ = _gateway(late, first=date(2027, 3, 4), roots=frozenset({MISLABELLED_ROOT}),
                          open_runs={RUN_ID: (BEGIN_SHA, MISLABELLED_ROOT, date(2027, 3, 1),
                                              date(2027, 3, 3))})  # fmt: skip
    # Act / Assert
    with pytest.raises(GrantRefused) as caught:
        gateway.bars(MISLABELLED_ROOT, date(2027, 3, 1), date(2027, 3, 3), grant=GOOD)
    assert caught.value.code == "outside_window"


def test_check_request_resolves_view_and_today_lazily() -> None:
    table = ConfirmationWindowTable.empty()

    def boom() -> Any:
        raise AssertionError("resolved without need")

    check_request(table, ROOT, W_FIRST, W_LAST, GOOD, boom, boom)


# ------------------------------------------------------------------------- permit ----
def _permit(**change: Any) -> RunPermit:
    base: dict[str, Any] = {
        "run_id": RUN_ID, "kind": "trial", "record_sha256": BEGIN_SHA, "strategy_sha256": "a" * 64,
        "root": ROOT, "first": W_FIRST, "last": W_LAST, "params_json": "{}", "fees": "topstep",
        "cost_model": "book",
    }  # fmt: skip
    return RunPermit(**(base | change))


@pytest.mark.parametrize("bad", [0, -1, True, "1", 1.0])
def test_a_permit_confirmation_j_must_be_none_or_a_positive_int(bad: Any) -> None:
    with pytest.raises(PermitRequired, match="confirmation_j"):
        _permit(confirmation_j=bad)


def test_grant_of_permit_carries_j_run_and_begin_sha() -> None:
    assert grant_of_permit(_permit()) is None
    assert grant_of_permit(None) is None
    assert grant_of_permit(_permit(confirmation_j=3)) == ConfirmationGrant(3, RUN_ID, BEGIN_SHA)


def test_today_ct_is_a_date() -> None:
    assert type(today_ct()) is date
