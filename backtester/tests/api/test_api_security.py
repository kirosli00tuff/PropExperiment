"""Who may call the API. A bearer token on every /api/ call (401 BadToken without it or with
a wrong one), the Host must be 127.0.0.1:<port>, an Origin other than the server's is refused, no CORS header
is sent, oversized bodies are refused, and static files need no token (they are code)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from api_env import BASE_URL, PORT, TOKEN, WRONG_TOKEN, ApiEnv, make_client  # pyright: ignore[reportMissingImports]

from pfb.api.security import MAX_BODY_BYTES, token_ok


def _refusal_code(response: Any) -> str:
    body = response.json()
    assert body["schema"] == "pfb.result/1"
    assert body["status"] == "refused"
    return body["error"]["code"]


def test_no_token_is_401_bad_token(client: Any) -> None:
    # Act
    response = client.get("/api/v1/health", headers={"Authorization": ""})
    # Assert
    assert response.status_code == 401
    assert _refusal_code(response) == "BadToken"


def test_a_wrong_token_is_401_and_the_right_one_passes(client: Any) -> None:
    # Act
    wrong = client.get("/api/v1/health", headers={"Authorization": f"Bearer {WRONG_TOKEN}"})
    right = client.get("/api/v1/health")
    # Assert
    assert wrong.status_code == 401
    assert _refusal_code(wrong) == "BadToken"
    assert right.status_code == 200
    assert right.json()["status"] == "ok"
    assert TOKEN not in right.text


def test_an_unknown_api_path_still_needs_the_token(client: Any) -> None:
    # Act
    response = client.get("/api/v1/nothing-here", headers={"Authorization": ""})
    # Assert
    assert response.status_code == 401


def test_a_bad_host_is_refused_even_with_the_token(client: Any) -> None:
    # Act
    response = client.get("/api/v1/health", headers={"Host": f"rebind.example:{PORT}"})
    other_port = client.get("/api/v1/health", headers={"Host": f"127.0.0.1:{PORT + 1}"})
    # Assert
    assert response.status_code == 403
    assert _refusal_code(response) == "BadHost"
    assert other_port.status_code == 403


def test_a_foreign_origin_is_refused_and_no_cors_header_is_sent(client: Any) -> None:
    # Act
    foreign = client.get("/api/v1/health", headers={"Origin": "https://evil.example"})
    own = client.get("/api/v1/health", headers={"Origin": BASE_URL})
    # Assert
    assert foreign.status_code == 403
    assert _refusal_code(foreign) == "BadOrigin"
    assert own.status_code == 200
    assert not any(name.lower().startswith("access-control-") for name in own.headers)
    assert own.headers["cache-control"] == "no-store"


def test_an_extra_origin_is_allowed_only_when_named(api_env: ApiEnv) -> None:
    # Arrange
    shell = "tauri://localhost"
    # Act
    with make_client(api_env, origins=[shell]) as named, make_client(api_env) as plain:
        allowed = named.get("/api/v1/health", headers={"Origin": shell})
        refused = plain.get("/api/v1/health", headers={"Origin": shell})
    # Assert
    assert allowed.status_code == 200
    assert refused.status_code == 403


def test_an_oversized_body_is_refused_before_it_is_read(client: Any) -> None:
    # Act
    response = client.post(
        "/api/v1/strategies",
        content=b"x" * (MAX_BODY_BYTES + 1),
        headers={"Content-Type": "application/json"},
    )
    # Assert
    assert response.status_code == 413
    assert _refusal_code(response) == "UploadTooLarge"


def test_static_files_need_no_token_but_the_api_does(api_env: ApiEnv, tmp_path: Path) -> None:
    # Arrange
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>pfb</title>")
    (dist / "assets" / "app.js").write_text("console.log(1)")
    # Act
    with make_client(api_env, dist_dir=dist) as test_client:
        page = test_client.get("/", headers={"Authorization": ""})
        script = test_client.get("/assets/app.js", headers={"Authorization": ""})
        api = test_client.get("/api/v1/health", headers={"Authorization": ""})
        bad_host = test_client.get("/", headers={"Authorization": "", "Host": "rebind.example"})
    # Assert
    assert page.status_code == 200 and "<title>pfb</title>" in page.text
    assert "default-src 'self'" in page.headers["content-security-policy"]
    assert script.status_code == 200
    assert api.status_code == 401
    assert bad_host.status_code == 403


def test_without_a_dist_nothing_is_served_at_the_root(client: Any) -> None:
    # Act
    response = client.get("/")
    # Assert
    assert response.status_code == 404


def test_token_ok_compares_the_whole_bearer_value() -> None:
    # Act / Assert
    assert token_ok(f"Bearer {TOKEN}", TOKEN)
    assert token_ok(f"bearer {TOKEN}", TOKEN)
    assert not token_ok(TOKEN, TOKEN)
    assert not token_ok(f"Bearer {TOKEN}x", TOKEN)
    assert not token_ok(f"Basic {TOKEN}", TOKEN)
    assert not token_ok(None, TOKEN)
