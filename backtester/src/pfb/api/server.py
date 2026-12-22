"""The FastAPI app factory.

create_app(config, token, port=...) builds one app: the guard middleware (Host, Origin, bearer token on
/api/), every endpoint under /api/v1, refusals as the result contract's refusal object, and, when the built
web app exists, its static files at / from the same origin (no token: they are code, never data).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from pfb import app as pfb_app
from pfb.api import bars, routes_read, routes_run
from pfb.api.context import ApiState, RunNFn
from pfb.api.errors import HTTP_BAD_REQUEST, HTTP_ERROR, ApiError, from_refused
from pfb.api.jobs import JobSlot
from pfb.api.security import API_PREFIX, NO_STORE, SECURITY_HEADERS, guard
from pfb.contract import refusal
from pfb.dash.data import DashConfig
from pfb.dash.windows import Sources

API_V1 = "/api/v1"
REPO_ROOT = Path(__file__).resolve().parents[3]
DIST_DIR = REPO_ROOT / "app" / "web" / "dist"
INDEX_HTML = "index.html"
BUILD_COMMAND = "cd app/web && npm ci && npm run build"
VALIDATION_SHOWN = 3


def dist_ready(dist_dir: Path = DIST_DIR) -> bool:
    return (dist_dir / INDEX_HTML).is_file()


def _validation_text(exc: RequestValidationError) -> str:
    parts = []
    for error in exc.errors()[:VALIDATION_SHOWN]:
        where = ".".join(str(p) for p in error.get("loc", ()))
        parts.append(f"{where}: {error.get('msg')}")
    return "; ".join(parts) or "the request does not match the contract"


def _handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(exc.body(), status_code=exc.status)

    @app.exception_handler(pfb_app.Refused)
    async def refused(_request: Request, exc: pfb_app.Refused) -> JSONResponse:
        error = from_refused(exc.code, exc.reason)
        return JSONResponse(error.body(), status_code=error.status)

    @app.exception_handler(RequestValidationError)
    async def invalid(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(refusal("BadRequest", _validation_text(exc)), status_code=HTTP_BAD_REQUEST)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = "NotFound" if exc.status_code == 404 else f"HTTP{exc.status_code}"
        reason = (
            f"no endpoint {request.method} {request.url.path}" if exc.status_code == 404 else str(exc.detail)
        )
        return JSONResponse(refusal(code, reason), status_code=exc.status_code)

    @app.exception_handler(Exception)
    async def crashed(_request: Request, exc: Exception) -> JSONResponse:
        # Runs outside the guard middleware (Starlette's outer error layer), so it sets the headers itself
        #.
        headers = {**SECURITY_HEADERS, "Cache-Control": NO_STORE}
        return JSONResponse(pfb_app.error_json(exc), status_code=HTTP_ERROR, headers=headers)


def create_app(
    config: DashConfig,
    token: str,
    *,
    port: int,
    sources: Sources | None = None,
    lock_path: Path | None = None,
    dist_dir: Path | None = None,
    origins: Iterable[str] = (),
    on_shutdown: Callable[[], None] | None = None,
    gateway_fn: bars.GatewayFn | None = None,
    term_grace_s: float | None = None,
    run_n_fn: RunNFn | None = None,
) -> FastAPI:
    """The API app for one launch. config: where it reads and writes (DashConfig; the PFB_DASH_* overrides
    keep working). token: the per-launch bearer token (hex). port: the bound port (the Host check needs it).
    The other arguments are for tests and the launchers: window sources, machine lock,
    static directory (None: no static files), extra allowed origins, the stop hook, the bar reader, and
    run_n_fn: N of the ledger registration and trials append to (default: this repository's ledger, whatever
    config says), read by the preview, the confirm and the trial job's guard."""
    if len(token) < 32:
        raise ValueError("the token must be at least 32 hex characters")
    slot = JobSlot(lock_path) if term_grace_s is None else JobSlot(lock_path, grace_s=term_grace_s)
    state = ApiState(
        config=config,
        token=token,
        port=port,
        is_default_config=config == DashConfig.from_env({}),
        sources=sources or Sources(),
        lock_path=lock_path,
        dist_dir=dist_dir,
        allowed_origins=frozenset(origins),
        on_shutdown=on_shutdown,
        run_n_fn=run_n_fn,
        slot=slot,
    )
    app = FastAPI(title="pfb local API", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.api = state
    app.state.gateway_fn = gateway_fn or bars.gateway_bars
    app.middleware("http")(guard(port, token, state.allowed_origins))
    _handlers(app)
    for router in (routes_read.router, bars.router, routes_run.router):
        app.include_router(router, prefix=API_V1)
    if dist_dir is not None and dist_ready(dist_dir):
        app.mount("/", StaticFiles(directory=dist_dir, html=True), name="static")
    return app


__all__ = ["API_PREFIX", "API_V1", "BUILD_COMMAND", "DIST_DIR", "create_app", "dist_ready"]
