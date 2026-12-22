"""Fixtures of the API tests; the helpers and constants are in api_env.py."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from api_env import ApiEnv, build_env, make_client  # pyright: ignore[reportMissingImports]


@pytest.fixture(scope="session")
def api_env(tmp_path_factory: pytest.TempPathFactory) -> ApiEnv:
    return build_env(tmp_path_factory.mktemp("api"))


@pytest.fixture
def client(api_env: ApiEnv) -> Iterator[Any]:
    with make_client(api_env) as test_client:
        yield test_client
