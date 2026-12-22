"""`pfb book` through every entry point: pfb.app.book_report (the one service function), the CLI command, the
MCP tool and GET /books/{hypothesis_id}; and pfb.app.trial_count's "confirmation" counts (apart from N).
Temporary ledger and synthetic run folders; the app is pointed at them with pfb.app.using(deps=...)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from book_env import daily_trades, register, run_member, window_days  # pyright: ignore[reportMissingImports]
from book_support import BOOK_ID  # pyright: ignore[reportMissingImports]
from registry_env import Env  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner

import pfb.app as app
from pfb.book.report import book_report
from pfb.cli.main import app as cli
from pfb.registry.api import read_state
from pfb.registry.confirmview import confirmation_counts

DAYS = window_days()


class Deps:
    """The part of RunnerDeps pfb.app reads for a book report and the trial count."""

    def __init__(self, config: Any) -> None:
        self._config = config

    def registry_config(self) -> Any:
        return self._config


@pytest.fixture
def book(genesis_env: Env, runs_dir: Path) -> Env:
    register(genesis_env)
    run_member(genesis_env, runs_dir, a=1, trades=daily_trades(len(DAYS), [500, -100, 300]))
    run_member(genesis_env, runs_dir, a=2, trades=daily_trades(len(DAYS), [200, 100, -50]))
    return genesis_env


def test_app_book_report_is_the_book_report_of_the_apps_ledger_and_runs(book: Env, runs_dir: Path) -> None:
    with app.using(deps=Deps(book.config), runs_dir=runs_dir):
        out = app.book_report(BOOK_ID)
    assert out == book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)


def test_app_book_report_refuses_by_name(book: Env, runs_dir: Path) -> None:
    with app.using(deps=Deps(book.config), runs_dir=runs_dir), pytest.raises(app.Refused) as info:
        app.book_report("NOPE")
    assert info.value.code == "HypothesisNotRegistered"
    with app.using(deps=Deps(book.config), runs_dir=runs_dir), pytest.raises(app.Refused) as info:
        app.book_report(BOOK_ID, prop_mc=10)
    assert info.value.code == "BookPropArguments"


def test_app_trial_count_carries_the_confirmation_counts_apart_from_n(book: Env) -> None:
    with app.using(deps=Deps(book.config)):
        out = app.trial_count()
    assert out["confirmation"] == confirmation_counts(read_state(book.config))
    assert out["confirmation"]["reads"] == 0 and out["n"] == read_state(book.config).n


def test_cli_pfb_book_prints_one_json_object(book: Env, runs_dir: Path) -> None:
    # Act
    with app.using(deps=Deps(book.config)):
        res = CliRunner().invoke(cli, ["book", BOOK_ID, "--runs-dir", str(runs_dir)])
    # Assert
    assert res.exit_code == 0, res.output
    lines = res.stdout.strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == book_report(book.config, BOOK_ID, runs_dir, prop_mc=None, prop_seed=None)


def test_cli_pfb_book_with_the_prop_monte_carlo(book: Env, runs_dir: Path) -> None:
    with app.using(deps=Deps(book.config)):
        res = CliRunner().invoke(
            cli, ["book", BOOK_ID, "--runs-dir", str(runs_dir), "--prop-mc", "100", "--prop-seed", "3"]
        )
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout)["prop"][0]["n_paths"] == 100


def test_cli_pfb_book_refusal_exits_2_with_the_refusal_object(book: Env, runs_dir: Path) -> None:
    with app.using(deps=Deps(book.config)):
        res = CliRunner().invoke(cli, ["book", "NOPE", "--runs-dir", str(runs_dir)])
    assert res.exit_code == 2
    doc = json.loads(res.stdout.strip().splitlines()[0])
    assert doc["status"] == "refused" and doc["error"]["code"] == "HypothesisNotRegistered"


def _api_client() -> Any:
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse
    from fastapi.testclient import TestClient

    from pfb.api.errors import ApiError
    from pfb.api.routes_read import router

    api = FastAPI()
    api.include_router(router, prefix="/api/v1")
    api.state.api = SimpleNamespace(is_default_config=True)

    @api.exception_handler(ApiError)
    def _handle(_request: Any, exc: ApiError) -> JSONResponse:
        return JSONResponse(exc.body(), status_code=exc.status)

    return TestClient(api)


def test_api_get_book_returns_the_app_report(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    calls: list[tuple[str, dict[str, Any]]] = []

    def fake(hypothesis_id: str, **kwargs: Any) -> dict[str, Any]:
        calls.append((hypothesis_id, kwargs))
        return {"schema": "pfb.book/1", "hypothesis_id": hypothesis_id}

    monkeypatch.setattr(app, "book_report", fake)
    # Act
    response = _api_client().get("/api/v1/books/B1")
    # Assert
    assert response.status_code == 200
    assert response.json() == {"schema": "pfb.book/1", "hypothesis_id": "B1"}
    assert calls == [("B1", {})]


def test_api_get_book_refusal_is_a_conflict(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(hypothesis_id: str, **_kwargs: Any) -> dict[str, Any]:
        raise app.Refused("BookIncomplete", f"{hypothesis_id}: members missing")

    monkeypatch.setattr(app, "book_report", refuse)
    response = _api_client().get("/api/v1/books/B1")
    assert response.status_code == 409 and response.json()["error"]["code"] == "BookIncomplete"


def test_mcp_book_report_forwards_to_the_app(monkeypatch: pytest.MonkeyPatch) -> None:
    from pfb.mcp import server

    monkeypatch.setattr(app, "book_report", lambda hypothesis_id, **kw: {"id": hypothesis_id, **kw})
    assert server.book_report("B1", prop_mc=5, prop_seed=2) == {"id": "B1", "prop_mc": 5, "prop_seed": 2}
    assert "book_report" in server.TOOL_NAMES


def test_app_register_hypothesis_passes_the_apps_firms_and_runs_directories(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import pfb.runner.register as register_module

    seen: dict[str, Any] = {}

    def spy(path: Path, deps: Any = None, firms_dir: Path | None = None, **kwargs: Any) -> Any:
        seen.update({"path": path, "firms_dir": firms_dir, **kwargs})
        return SimpleNamespace(record={"hypothesis_id": "h_x", "n_after": 0}, sha256="0" * 64)

    monkeypatch.setattr(register_module, "register", spy)
    firms, runs = tmp_path / "firms", tmp_path / "runs"
    with app.using(deps=object(), firms_dir=firms, runs_dir=runs):
        out = app.register_hypothesis(str(tmp_path / "h_x.toml"))
    assert seen["firms_dir"] == firms and seen["runs_dir"] == runs
    assert out["hypothesis_id"] == "h_x"
