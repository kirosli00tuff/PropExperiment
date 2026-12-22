"""Refusals over HTTP: the result contract's refusal object (docs/result.schema.json $defs/refusal) with the
HTTP status codes. Some codes exist in this module only."""

from __future__ import annotations

from typing import Any

from pfb.contract import refusal

HTTP_UNAUTHORIZED, HTTP_FORBIDDEN, HTTP_NOT_FOUND, HTTP_CONFLICT = 401, 403, 404, 409
HTTP_TOO_LARGE, HTTP_BAD_REQUEST, HTTP_LOCKED, HTTP_ERROR = 413, 422, 423, 500

# pfb.app.Refused codes that are a missing thing rather than a program refusal (section 3: 404).
NOT_FOUND_CODES = frozenset(
    {"RunNotFound", "NoRunDirectory", "UnknownPreview", "UnknownJob", "UnknownUpload"}
)


class ApiError(Exception):
    """A refusal with its HTTP status; the body is refusal(code, reason)."""

    def __init__(self, status: int, code: str, reason: str, *, kind: str = "refused") -> None:
        super().__init__(f"{code}: {reason}")
        self.status = status
        self.code = code
        self.reason = reason
        self.kind = kind

    def body(self) -> dict[str, Any]:
        return refusal(self.code, self.reason, status=self.kind)


def bad_request(reason: str) -> ApiError:
    return ApiError(HTTP_BAD_REQUEST, "BadRequest", reason)


def busy(reason: str) -> ApiError:
    return ApiError(HTTP_LOCKED, "Busy", reason)


def not_found(code: str, reason: str) -> ApiError:
    return ApiError(HTTP_NOT_FOUND, code, reason)


def conflict(code: str, reason: str) -> ApiError:
    return ApiError(HTTP_CONFLICT, code, reason)


def forbidden(code: str, reason: str) -> ApiError:
    return ApiError(HTTP_FORBIDDEN, code, reason)


def from_refused(code: str, reason: str) -> ApiError:
    """A pfb.app.Refused as an ApiError: 404 for a missing run, 409 for every other program refusal."""
    return ApiError(HTTP_NOT_FOUND if code in NOT_FOUND_CODES else HTTP_CONFLICT, code, reason)
