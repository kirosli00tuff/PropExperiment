"""Who may talk to the server.

Every request: the Host header must be exactly 127.0.0.1:<port> (a DNS-rebinding page has another Host), and
an Origin header, when present, must be one of the allowed origins (the server's own, plus the desktop shell's
when it names one). Every /api/ request: `Authorization: Bearer <token>`, compared with hmac.compare_digest;
missing or wrong is 401 BadToken. Static files (the app's code) need no token. No CORS header is ever sent.
The token is never logged, echoed or written by this module.
"""

from __future__ import annotations

import hmac
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from pfb.api.errors import HTTP_FORBIDDEN, HTTP_TOO_LARGE, HTTP_UNAUTHORIZED, ApiError

API_PREFIX = "/api/"
BEARER = "bearer "
LOOPBACK = "127.0.0.1"
# The largest request body: a strategy upload is at most 256 KiB of UTF-8, sent as a JSON string (escapes
# can double it); anything larger is refused before it is read.
MAX_BODY_BYTES = 1024 * 1024
NO_STORE = "no-store"
HTTP_LENGTH_REQUIRED = 411
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Cross-Origin-Resource-Policy": "same-origin",
}
STATIC_CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
    "font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'none'"
)

Next = Callable[[Request], Awaitable[Response]]


def own_origin(port: int) -> str:
    return f"http://{LOOPBACK}:{port}"


def _refuse(error: ApiError) -> JSONResponse:
    return JSONResponse(error.body(), status_code=error.status, headers=SECURITY_HEADERS)


def token_ok(header: str | None, token: str) -> bool:
    """`Bearer <token>` exactly (scheme case-insensitive), compared in constant time."""
    if not header or header[: len(BEARER)].lower() != BEARER:
        return False
    given = header[len(BEARER) :].strip().encode("utf-8")
    return hmac.compare_digest(given, token.encode("utf-8"))


def _unsized_body(request: Request) -> bool:
    """A body sent without Content-Length (Transfer-Encoding, i.e. chunked). Without either header an
    HTTP/1.1 request has no body, so every body the server reads is sized and checked before it is read."""
    return "transfer-encoding" in request.headers and "content-length" not in request.headers


def _body_too_large(request: Request) -> bool:
    length = request.headers.get("content-length")
    if length is None:
        return False
    try:
        return int(length) > MAX_BODY_BYTES
    except ValueError:
        return True


def guard(port: int, token: str, origins: frozenset[str]) -> Callable[[Request, Next], Awaitable[Response]]:
    """The HTTP middleware: Host, Origin, body size and (for /api/) the bearer token."""
    host_wanted = f"{LOOPBACK}:{port}"
    allowed = frozenset({own_origin(port), *origins})

    async def middleware(request: Request, call_next: Next) -> Response:
        if request.headers.get("host") != host_wanted:
            return _refuse(ApiError(HTTP_FORBIDDEN, "BadHost", f"the Host header must be {host_wanted}"))
        origin = request.headers.get("origin")
        if origin is not None and origin not in allowed:
            return _refuse(ApiError(HTTP_FORBIDDEN, "BadOrigin", "this Origin may not call the server"))
        is_api = request.url.path.startswith(API_PREFIX)
        if is_api and not token_ok(request.headers.get("authorization"), token):
            return _refuse(ApiError(HTTP_UNAUTHORIZED, "BadToken", "missing or wrong bearer token"))
        if _unsized_body(request):
            return _refuse(
                ApiError(HTTP_LENGTH_REQUIRED, "LengthRequired", "a request body needs a Content-Length")
            )
        if _body_too_large(request):
            return _refuse(
                ApiError(HTTP_TOO_LARGE, "UploadTooLarge", f"bodies are at most {MAX_BODY_BYTES} bytes")
            )
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if is_api:
            response.headers["Cache-Control"] = NO_STORE
        else:
            response.headers.setdefault("Content-Security-Policy", STATIC_CSP)
        return response

    return middleware
