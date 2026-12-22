"""A verified confirmation grant lifts demo_holdout_tail, and only demo_holdout_tail, inside its W.

Each condition of the lift (pfb.data.lift) is its own test, on synthetic stores and an injected ledger view:
a verified grant reads W; no grant, a forged grant, a closed read, a non-member root, a request or a row
outside W, a W outside the designated window: refused by demo_holdout_tail exactly as before
(ClosedWindowRefused, window_id demo_holdout_tail, never a GrantRefused); every other closed window binds
under a grant, by label and by UTC span. The last tests bind the PINNED closed and designated tables through
the public constructor.
"""

from __future__ import annotations

import dataclasses
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from gateway_synth import PRICE_FACTORS, TICKS_FIXED  # pyright: ignore[reportMissingImports]
from holdout_lift_support import (  # pyright: ignore[reportMissingImports]
    HOLDOUT_AND_LABEL_TOML,
    HOLDOUT_AND_SPAN_TOML,
    HOLDOUT_ID,
    STAMPED_EARLY_ROOT,
    holdout_stores,
)
from window_guard_support import (  # pyright: ignore[reportMissingImports]
    AFTER_W,
    BEGIN_SHA,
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

from pfb.data.errors import ClosedWindowRefused, ConfirmationWindowRefused, GrantRefused
from pfb.data.gateway import DataGateway
from pfb.data.grant import ConfirmationGrant
from pfb.data.lift import LIFTABLE_CLOSED_WINDOWS, NotLifted
from pfb.data.windows import CLOSED_WINDOWS_SHA256, load_windows

GOOD = ConfirmationGrant(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
J_ONLY = ConfirmationGrant(j=1)
REGISTRY: Any = SimpleNamespace(name="registry-example")


@pytest.fixture
def stores(tmp_path: Path) -> LateStores:
    return holdout_stores(tmp_path)


def _gateway(stores: LateStores, *, today: date = AFTER_W, **view: Any) -> tuple[DataGateway, CountingLoader]:
    loader = CountingLoader(read_view(**view))
    return stores.gateway(registry=REGISTRY, view_loader=loader, today=today), loader


def _refused_by_holdout(call: Any) -> ClosedWindowRefused:
    """The refusal a call raises, asserted to be demo_holdout_tail's own closed-window refusal (today's
    code)."""
    with pytest.raises(ClosedWindowRefused) as caught:
        call()
    assert type(caught.value) is ClosedWindowRefused and caught.value.window_id == HOLDOUT_ID
    return caught.value


# ------------------------------------------------------------------------------ the constant ----
def test_the_liftable_constant_is_exactly_demo_holdout_tail_and_no_other_real_window() -> None:
    real_ids = {w.id for w in load_windows().windows}
    others = {
        "demo_embargo_tail",
        "demo_holdout_2022",
        "demo_embargo_2022_02",
    }
    assert sorted(LIFTABLE_CLOSED_WINDOWS) == ["demo_holdout_tail"]
    assert real_ids - LIFTABLE_CLOSED_WINDOWS == others


# ------------------------------------------------------------------------------ the lift ----
@pytest.mark.parametrize("form", ["t", "e"])
def test_a_verified_grant_reads_its_w_under_demo_holdout_tail(stores: LateStores, form: str) -> None:
    # Arrange
    gateway, loader = _gateway(stores, form=form)
    # Act
    names = gateway.files_for(ROOT, W_FIRST, W_LAST, grant=J_ONLY)
    frame = gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    # Assert
    assert len(names) == 1 and frame.height > 0
    assert frame["trade_date"].min() == W_FIRST and frame["trade_date"].max() == W_LAST
    assert len(loader.calls) == 2  # one ledger view per call, the gateway's own


def test_without_a_grant_demo_holdout_tail_refuses_before_any_file_or_ledger_read(
    stores: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    gateway, loader = _gateway(stores)
    forbid_store_opens(monkeypatch)
    _refused_by_holdout(lambda: gateway.files_for(ROOT, W_FIRST, W_LAST))
    refusal = _refused_by_holdout(lambda: gateway.bars(ROOT, W_FIRST, W_LAST))
    assert isinstance(refusal.__cause__, NotLifted) and loader.calls == []


FAILED_GRANTS = [
    ("read_unknown", {"j": 2}, {}, AFTER_W, "files_for"),
    ("read_not_begun", {}, {"begun": False}, AFTER_W, "files_for"),
    ("read_closed", {}, {"closed": True}, AFTER_W, "bars"),
    ("root_not_member", {}, {"roots": frozenset({OTHER_ROOT})}, AFTER_W, "files_for"),
    ("window_not_elapsed", {}, {"form": "t"}, W_LAST, "files_for"),
    ("row_not_before_today", {}, {"form": "e"}, W_LAST, "bars"),
    ("run_not_open", {"run_id": "run-example-other"}, {}, AFTER_W, "bars"),
    ("run_not_open", {"run_id": None}, {}, AFTER_W, "bars"),
    ("grant_malformed", {"j": 0}, {}, AFTER_W, "files_for"),
    ("grant_malformed", {"begin_sha256": "B" * 64}, {}, AFTER_W, "bars"),
]


@pytest.mark.parametrize(("code", "grant_change", "view_change", "today", "call"), FAILED_GRANTS)
def test_a_grant_that_fails_verification_is_refused_by_demo_holdout_tail_and_opens_no_file(
    stores: LateStores, monkeypatch: pytest.MonkeyPatch, code: str, grant_change: dict[str, Any],
    view_change: dict[str, Any], today: date, call: str,
) -> None:  # fmt: skip
    # Arrange
    gateway, _ = _gateway(stores, today=today, **view_change)
    grant = dataclasses.replace(GOOD, **grant_change)
    forbid_store_opens(monkeypatch)
    # Act
    refusal = _refused_by_holdout(lambda: getattr(gateway, call)(ROOT, W_FIRST, W_LAST, grant=grant))
    # Assert: demo_holdout_tail's own refusal, the failed grant check kept as its cause
    assert isinstance(refusal.__cause__, GrantRefused) and refusal.__cause__.code == code


def test_a_forged_grant_object_is_refused_by_demo_holdout_tail(stores: LateStores) -> None:
    gateway, _ = _gateway(stores)
    forged: Any = SimpleNamespace(j=1, run_id=RUN_ID, begin_sha256=BEGIN_SHA)
    refusal = _refused_by_holdout(lambda: gateway.bars(ROOT, W_FIRST, W_LAST, grant=forged))
    assert isinstance(refusal.__cause__, GrantRefused) and refusal.__cause__.code == "grant_malformed"


def test_a_non_member_root_is_refused_by_demo_holdout_tail_under_a_valid_grant(stores: LateStores) -> None:
    gateway, _ = _gateway(stores)
    refusal = _refused_by_holdout(lambda: gateway.files_for(OTHER_ROOT, W_FIRST, W_LAST, grant=J_ONLY))
    assert isinstance(refusal.__cause__, GrantRefused) and refusal.__cause__.code == "root_not_member"


@pytest.mark.parametrize(
    "span",
    [(date(2027, 3, 4), W_LAST), (W_FIRST, date(2027, 3, 15)), (date(2027, 2, 26), W_LAST)],
    ids=["designated-before-w", "past-w-last", "before-designated"],
)
def test_a_request_outside_w_is_refused_by_the_tail(stores: LateStores, span: tuple[date, date]) -> None:
    gateway, _ = _gateway(stores)
    _refused_by_holdout(lambda: gateway.files_for(ROOT, span[0], span[1], grant=J_ONLY))


@pytest.mark.parametrize(
    "w",
    [(date(2027, 3, 1), W_LAST), (date(2027, 2, 22), date(2027, 2, 26))],
    ids=["w-straddles-designated-start", "w-before-designated"],
)
def test_a_read_whose_w_is_not_inside_the_designated_window_lifts_nothing(
    stores: LateStores, w: tuple[date, date]
) -> None:
    # Arrange: a ledger view whose read W is not inside the designated window (registration refuses it)
    runs = {RUN_ID: (BEGIN_SHA, ROOT, W_FIRST, W_LAST)}
    gateway, _ = _gateway(stores, first=w[0], last=w[1], open_runs=runs)
    # Act / Assert: the request inside the designated window and the request inside W both stay refused
    _refused_by_holdout(lambda: gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD))
    _refused_by_holdout(lambda: gateway.files_for(ROOT, w[0], w[1], grant=J_ONLY))


def test_a_row_labelled_in_w_but_stamped_before_the_designated_window_is_refused_by_demo_holdout_tail(
    stores: LateStores,
) -> None:
    # Arrange: the read's member root holds a row labelled W's first date, stamped 2027-03-03 10:00 CT
    runs = {RUN_ID: (BEGIN_SHA, STAMPED_EARLY_ROOT, W_FIRST, W_LAST)}
    gateway, _ = _gateway(stores, roots=frozenset({STAMPED_EARLY_ROOT}), open_runs=runs)
    # Act: the request is lifted (files_for names the file), the row is not
    assert gateway.files_for(STAMPED_EARLY_ROOT, W_FIRST, W_LAST, grant=J_ONLY)
    refusal = _refused_by_holdout(lambda: gateway.bars(STAMPED_EARLY_ROOT, W_FIRST, W_LAST, grant=GOOD))
    # Assert
    assert "1 returned row(s) inside closed window demo_holdout_tail" in str(refusal)


def test_a_row_held_by_demo_holdout_tail_time_but_labelled_outside_w_is_refused(stores: LateStores) -> None:
    # Arrange: ZC's row labelled 2027-03-03 is stamped 16:30 CT, inside both windows by time; W from
    # 2027-03-04
    runs = {RUN_ID: (BEGIN_SHA, MISLABELLED_ROOT, date(2027, 3, 1), date(2027, 3, 3))}
    gateway, _ = _gateway(stores, first=date(2027, 3, 4), roots=frozenset({MISLABELLED_ROOT}),
                          open_runs=runs)  # fmt: skip
    # Act / Assert
    _refused_by_holdout(
        lambda: gateway.bars(MISLABELLED_ROOT, date(2027, 3, 1), date(2027, 3, 3), grant=GOOD)
    )


# ---------------------------------------------------------------- other closed windows bind ----
def test_another_closed_window_inside_w_binds_by_label_under_a_valid_grant(tmp_path: Path) -> None:
    gateway, _ = _gateway(holdout_stores(tmp_path, HOLDOUT_AND_LABEL_TOML))
    with pytest.raises(ClosedWindowRefused) as caught:
        gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert type(caught.value) is ClosedWindowRefused
    assert caught.value.window_ids == (HOLDOUT_ID, "syn_late_closed")
    assert isinstance(caught.value.__cause__, NotLifted)


def test_another_closed_window_inside_w_binds_by_utc_span_under_a_valid_grant(tmp_path: Path) -> None:
    gateway, _ = _gateway(holdout_stores(tmp_path, HOLDOUT_AND_SPAN_TOML))
    assert gateway.files_for(ROOT, W_FIRST, W_LAST, grant=J_ONLY)  # its labels lie far from W
    with pytest.raises(ClosedWindowRefused) as caught:
        gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert type(caught.value) is ClosedWindowRefused and caught.value.window_id == "syn_span_only"


def test_a_designated_refusal_is_never_turned_into_a_lift(stores: LateStores) -> None:
    # The designated check still runs after the lift: the same request with a grant for another j
    gateway, _ = _gateway(stores)
    refusal = _refused_by_holdout(
        lambda: gateway.files_for(ROOT, W_FIRST, W_LAST, grant=ConfirmationGrant(9))
    )
    assert not isinstance(refusal, ConfirmationWindowRefused)


# ------------------------------------------------------------------------ the pinned tables ----
def _public_gateway(stores: LateStores, monkeypatch: pytest.MonkeyPatch, **view: Any) -> DataGateway:
    """The public constructor (pinned closed and designated tables) over synthetic stores; the ledger view
    and today are injected at the gateway's own seams (no real ledger is read)."""
    held = read_view(**view)
    monkeypatch.setattr("pfb.data.gateway.repo_view", lambda pe_root: lambda: held)
    monkeypatch.setattr("pfb.data.gateway.today_ct", lambda: AFTER_W)
    return DataGateway(stores.paths, load_windows(), stores.catalog(CLOSED_WINDOWS_SHA256),
                       TICKS_FIXED.__getitem__, PRICE_FACTORS.__getitem__)  # fmt: skip


def test_the_pinned_tables_lift_demo_holdout_tail_for_a_verified_grant_inside_w(
    stores: LateStores, monkeypatch: pytest.MonkeyPatch
) -> None:
    gateway = _public_gateway(stores, monkeypatch)
    assert gateway.files_for(ROOT, W_FIRST, W_LAST, grant=J_ONLY)
    frame = gateway.bars(ROOT, W_FIRST, W_LAST, grant=GOOD)
    assert frame["trade_date"].min() == W_FIRST and frame["trade_date"].max() == W_LAST


@pytest.mark.parametrize(
    ("root", "span", "grant"),
    [
        (ROOT, (W_FIRST, W_LAST), None),
        (ROOT, (date(2027, 3, 4), date(2027, 3, 5)), GOOD),
        (OTHER_ROOT, (W_FIRST, W_LAST), J_ONLY),
        (ROOT, (date(2027, 2, 22), date(2027, 2, 26)), J_ONLY),
    ],
    ids=["no-grant", "outside-w", "non-member", "before-designated"],
)
def test_the_pinned_tables_still_refuse_by_demo_holdout_tail_outside_a_verified_grant(
    stores: LateStores, monkeypatch: pytest.MonkeyPatch, root: str, span: tuple[date, date],
    grant: ConfirmationGrant | None,
) -> None:  # fmt: skip
    gateway = _public_gateway(stores, monkeypatch)
    forbid_store_opens(monkeypatch)
    _refused_by_holdout(lambda: gateway.files_for(root, span[0], span[1], grant=grant))
