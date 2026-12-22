"""Refusals raised by the bar data layer.

Every refusal subclasses GatewayRefusal (a RuntimeError). A refusal always raises; the data layer never
filters a closed or suspect row out silently.
"""


class GatewayRefusal(RuntimeError):
    """Base class of every refusal raised by pfb.data."""


class BadRequest(GatewayRefusal):
    """The request itself is malformed (unknown root, first after last, wrong argument types)."""


class PathsConfigError(GatewayRefusal):
    """config/paths.toml is missing, malformed or names a store root that does not exist."""


class PathRefused(GatewayRefusal):
    """A file path is outside the store roots, in a forbidden directory, or not a known store name."""


class WindowTableMismatch(GatewayRefusal):
    """The closed-window table's bytes do not hash to the pinned sha256, or the table is malformed."""


class ClosedWindowRefused(GatewayRefusal):
    """A request or a row touches a closed window. window_ids names every window the request touches (the
    first is window_id); a refusal built with one id names that id alone."""

    def __init__(self, window_id: str, message: str, window_ids: tuple[str, ...] | None = None) -> None:
        super().__init__(message)
        self.window_id = window_id
        self.window_ids: tuple[str, ...] = (window_id,) if not window_ids else tuple(window_ids)


class ConfirmationTableMismatch(WindowTableMismatch):
    """config/confirmation_windows.toml does not hash to its pinned sha256, or is malformed (fail closed)."""


class ConfirmationWindowRefused(ClosedWindowRefused):
    """A request or a row touches the designated never-read window without a valid grant."""


GRANT_CODES = frozenset({
    "read_unknown", "read_not_begun", "read_closed", "root_not_member", "outside_window",
    "window_not_elapsed", "row_not_before_today", "run_not_open", "grant_malformed",
})  # fmt: skip


class GrantRefused(ConfirmationWindowRefused):
    """A confirmation grant the gateway could not verify against the ledger; .code names the failed check."""

    def __init__(self, window_id: str, code: str, message: str) -> None:
        if code not in GRANT_CODES:
            raise ValueError(f"unknown grant refusal code {code!r}")
        super().__init__(window_id, f"grant refused ({code}): {message}")
        self.code = code


class NoBarsFound(GatewayRefusal):
    """No catalogued store file of the root overlaps the requested trade dates."""


class HashMismatch(GatewayRefusal):
    """A store file's bytes no longer hash to the sha256 the catalog recorded."""


class BoundBreached(GatewayRefusal):
    """A row about to be returned lies past the request (label outside the range, or after the bound)."""


class StoreRefused(GatewayRefusal):
    """A store's rows break an invariant (schema, order, duplicate trade date, null label, bad label)."""


class OffGridPrice(GatewayRefusal):
    """A stored price is not a whole number of vendor ticks (no snapping is ever done)."""


class TickMismatch(GatewayRefusal):
    """The tick table and the store's own metadata disagree on the vendor tick."""


class PinMismatch(GatewayRefusal):
    """A catalog entry's bytes differ from the sha256 its producer pinned for that file (ADR A5 a)."""


class EraNotSupported(GatewayRefusal):
    """The request selects a store era this version does not read (the MES confirmation era, ADR A5 b)."""


class CatalogError(GatewayRefusal):
    """The store catalog is missing, malformed, or cannot be built."""
