"""Request side: the browser is opened on a 0600 launch page, never on the
token URL; the preview's n and the confirm's guard read the ledger registration appends to, not a
DashConfig override; commit and confirm refuse files whose bytes are not the previewed ones; a new
preview of the same upload replaces the old one and its untracked file; a chunked body is 411; a
gateway refusal on /bars is a 403 that names no path; a 500 carries the security headers; uvicorn
trusts no proxy header; /prop's matrix.meta is the matrix file's top-level settings. Dry runs and
trials are recorders; commits go to a temporary repository only."""

from __future__ import annotations

import stat
import time
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from api_env import (  # pyright: ignore[reportMissingImports]
    OPEN_INSIDE,
    ROOT,
    TOKEN,
    ApiEnv,
    build_env,
    make_client,
)

from pfb.api import bars, routes_read, routes_run
from pfb.api.common import KnownRun
from pfb.api.context import Preview
from pfb.api.routes_read import matrix_meta
from pfb.api.serve import uvicorn_config
from pfb.cli.app_cmd import app_url, launch_page, open_in_browser
from pfb.dash import actions
from pfb.dash.actions import DryRun, Refusal
from pfb.data.errors import ClosedWindowRefused, PathRefused
from pfb.registry.api import read_state
from pfb.registry.gitstate import head_blob

STORE_PATH = "/mnt/example-disk/example/secret.parquet"  # a fictional path that must not cross the API
LIFETIME_S = 0.2
NEW_ID_WAIT_S = 1.1  # hypothesis ids carry a one-second stamp


def _body(api: ApiEnv) -> dict[str, Any]:
    first, last = OPEN_INSIDE
    return {
        "sha256": api.sha256,
        "windows": [{"first": first.isoformat(), "last": last.isoformat()}],
        "plans": [],
        "full_grid": False,
        "statement": "a synthetic statement",
        "target_edge_cents": 5000,
        "event_costs": "off",
        "event_stance": "synthetic test stance",
    }


def _fake_dry_run(_path: Path, **_kw: Any) -> DryRun:
    return DryRun(False, (Refusal("InputNotCommitted", "not committed at HEAD"),), "1 refusal(s)")


def _n(api: ApiEnv) -> int:
    return read_state(api.env.config).n


# ------------------------------------------------------------------------------ S3 launch ----
def test_the_launch_page_is_private_and_moves_to_the_token_url(tmp_path: Path) -> None:
    # Arrange
    url = app_url(8000, TOKEN)
    # Act
    page = launch_page(url, tmp_path / "app")
    # Assert
    assert stat.S_IMODE(page.stat().st_mode) == 0o600
    assert stat.S_IMODE(page.parent.stat().st_mode) == 0o700
    assert f'location.replace("{url}")' in page.read_text()


def test_the_browser_gets_the_page_path_not_the_token_and_the_page_goes(tmp_path: Path) -> None:
    # Arrange
    opened: list[str] = []
    # Act
    page = open_in_browser(
        app_url(8000, TOKEN), directory=tmp_path / "app", opener=opened.append, lifetime_s=LIFETIME_S
    )
    deadline = time.monotonic() + 10
    while page.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    # Assert
    assert opened == [page.as_uri()]
    assert TOKEN not in opened[0]
    assert not page.exists()


# -------------------------------------------------------------------- S4, S5, run path ----
@pytest.fixture
def run_env(tmp_path: Path) -> ApiEnv:
    """Its own repository per test: these tests change git state and leave files."""
    base = tmp_path / "w8"
    base.mkdir()
    return build_env(base)


def test_preview_and_confirm_read_the_ledger_registration_appends_to(api_env: ApiEnv) -> None:
    # Arrange: the config's ledger says n; the ledger registration appends to says n + 5
    n = _n(api_env)
    run_n = n + 5
    crafted = Preview(
        "ef" * 8,
        api_env.sha256,
        api_env.upload_rel,
        "h_crafted",
        "hypotheses/uploads/h_crafted.toml",
        ROOT,
        (OPEN_INSIDE,),
        run_n,
        f"This run counts as trial N {run_n} -> {run_n + 1}",
        None,
    )
    exact = {"preview_id": crafted.preview_id, "confirm_text": crafted.confirm_text}
    with make_client(api_env, run_n_fn=lambda: run_n) as client:
        client.app.state.api.add_preview(crafted)
        # Act
        config_n = client.post("/api/v1/runs/confirm", json={**exact, "n_expected": n})
        live_n = client.post("/api/v1/runs/confirm", json={**exact, "n_expected": run_n})
    # Assert: the config's N is stale; the live N passes the guard and stops at the pin (no such file)
    assert config_n.status_code == 409 and config_n.json()["error"]["code"] == "NChanged"
    assert live_n.status_code == 409 and live_n.json()["error"]["code"] == "HypothesisChanged"
    assert _n(api_env) == n


def test_without_a_test_hook_n_is_read_with_no_ledger_override(monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    def no_override(_state: Any) -> Any:
        raise AssertionError("the run path must not point pfb.app at the config's ledger")

    monkeypatch.setattr(routes_run, "service", no_override)
    monkeypatch.setattr(routes_run.pfb_app, "trial_count", lambda: {"n": 7})
    state: Any = type("S", (), {"run_n_fn": None})()
    # Act / Assert
    assert routes_run._run_n(state) == 7  # pyright: ignore[reportPrivateUsage]


def test_commit_and_confirm_refuse_bytes_other_than_the_previewed_ones(
    run_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    monkeypatch.setattr(actions, "dry_run", _fake_dry_run)
    repo = run_env.config.repo_root
    n = _n(run_env)
    with make_client(run_env) as client:
        made = client.post("/api/v1/runs/preview", json=_body(run_env)).json()
        hyp, upload = repo / made["rel_path"], repo / run_env.upload_rel
        shown_hyp, shown_upload = hyp.read_bytes(), upload.read_bytes()
        exact = {"preview_id": made["preview_id"], "n_expected": n, "confirm_text": made["confirm_text"]}
        commit = {"preview_id": made["preview_id"], "confirm": True}
        # Act: the hypothesis, then the upload, changed by another writer; then both restored
        hyp.write_bytes(shown_hyp + b"\n# changed by another session\n")
        hyp_commit = client.post("/api/v1/runs/commit", json=commit)
        hyp_confirm = client.post("/api/v1/runs/confirm", json=exact)
        hyp.write_bytes(shown_hyp)
        upload.write_bytes(shown_upload + b"\n# changed\n")
        upload_commit = client.post("/api/v1/runs/commit", json=commit)
        upload.write_bytes(shown_upload)
        restored = client.post("/api/v1/runs/commit", json=commit)
    # Assert
    for refused in (hyp_commit, hyp_confirm, upload_commit):
        assert refused.status_code == 409 and refused.json()["error"]["code"] == "HypothesisChanged"
    assert restored.status_code == 200, restored.text
    assert head_blob(repo, made["rel_path"]) == shown_hyp
    assert _n(run_env) == n


def test_a_new_preview_of_the_same_upload_replaces_the_old_one(
    run_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    monkeypatch.setattr(actions, "dry_run", _fake_dry_run)
    repo = run_env.config.repo_root
    run_n = _n(run_env) + 5
    with make_client(run_env, run_n_fn=lambda: run_n) as client:
        first = client.post("/api/v1/runs/preview", json=_body(run_env)).json()
        time.sleep(NEW_ID_WAIT_S)
        # Act
        second = client.post("/api/v1/runs/preview", json=_body(run_env)).json()
        old_confirm = client.post(
            "/api/v1/runs/confirm",
            json={"preview_id": first["preview_id"], "n_expected": run_n, "confirm_text": "x"},
        )
        committed = client.post(
            "/api/v1/runs/commit", json={"preview_id": second["preview_id"], "confirm": True}
        )
    # Assert
    assert first["rel_path"] != second["rel_path"]
    assert not (repo / first["rel_path"]).exists()
    assert (repo / second["rel_path"]).is_file()
    assert old_confirm.status_code == 404 and old_confirm.json()["error"]["code"] == "UnknownPreview"
    assert committed.status_code == 200 and committed.json()["commit_state"]["ready"] is True
    assert second["n"] == run_n  # the preview's n is the run ledger's


# ------------------------------------------------------------------------- request limits ----
def test_a_chunked_body_is_411_before_it_is_read(client: Any) -> None:
    # Act
    response = client.post(
        "/api/v1/strategies",
        content=iter([b'{"text": "', b"x" * 1024, b'"}']),
        headers={"Content-Type": "application/json"},
    )
    # Assert
    assert response.status_code == 411
    assert response.json()["error"]["code"] == "LengthRequired"


def _real_run(api_env: ApiEnv) -> Any:
    def fake(_state: Any, run_id: str) -> KnownRun:
        first, last = OPEN_INSIDE
        begin = {"kind": "trial", "root": ROOT, "first": first.isoformat(), "last": last.isoformat()}
        return KnownRun(run_id, begin, api_env.config.runs_dir / run_id, None)  # type: ignore[arg-type]

    return fake


@pytest.mark.parametrize(
    ("refusal", "code"),
    [
        (PathRefused(f"{STORE_PATH} is not a store file"), "GatewayRefused"),
        (ClosedWindowRefused("fiction_closed", f"{STORE_PATH} touches a closed window"), "WindowClosed"),
    ],
)
def test_a_gateway_refusal_on_bars_is_403_and_names_no_path(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch, refusal: Exception, code: str
) -> None:
    # Arrange
    def reader(_root: str, _first: date, _last: date) -> Any:
        raise refusal

    monkeypatch.setattr(bars, "known_run", _real_run(api_env))
    # Act
    with make_client(api_env, gateway_fn=reader) as test_client:
        response = test_client.get("/api/v1/runs/trial-crafted/bars")
    # Assert
    assert response.status_code == 403
    assert response.json()["error"]["code"] == code
    assert "/mnt/" not in response.text


def test_a_500_carries_the_security_headers_and_no_store(
    api_env: ApiEnv, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Arrange
    from fastapi.testclient import TestClient

    from pfb.api import create_app
    from pfb.api.security import SECURITY_HEADERS

    def crash(_request: Any) -> Any:
        raise RuntimeError("synthetic crash")

    monkeypatch.setattr(routes_read, "state_of", crash)
    app = create_app(api_env.config, TOKEN, port=48123, sources=api_env.sources, lock_path=api_env.lock)
    with TestClient(
        app,
        base_url="http://127.0.0.1:48123",
        headers={"Authorization": f"Bearer {TOKEN}"},
        raise_server_exceptions=False,
    ) as test_client:
        # Act
        response = test_client.get("/api/v1/health")
    # Assert
    assert response.status_code == 500
    assert response.headers["cache-control"] == "no-store"
    assert all(response.headers.get(k) == v for k, v in SECURITY_HEADERS.items())


def test_uvicorn_trusts_no_proxy_header() -> None:
    # Act
    settings = uvicorn_config(object())
    # Assert
    assert settings.proxy_headers is False
    assert settings.forwarded_allow_ips == []


# --------------------------------------------------------------------------- matrix.meta ----
def test_matrix_meta_is_the_top_level_settings_without_the_rows() -> None:
    # Arrange
    doc = {
        "run_id": "synthetic-x",
        "n_paths": 10000,
        "seed": 1,
        "generator": "block_bootstrap",
        "mean_block": 5,
        "stress_ticks": 0,
        "se_scope": "per cell",
        "n_plans": 2,
        "rows": [{"firm": "f"}],
    }
    # Act
    meta = matrix_meta(doc)
    nested = matrix_meta({**doc, "meta": {"seed": 2}})
    # Assert
    assert "rows" not in meta
    assert meta["n_paths"] == 10000 and meta["generator"] == "block_bootstrap"
    assert meta["se_scope"] == "per cell"
    assert nested["seed"] == 2 and "meta" not in nested
