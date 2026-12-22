"""Fixtures of the `pfb book` tests: a temporary git repository and ledger (tests/registry), the
book file builders (tests/trials) and synthetic run folders (book_env.py). Nothing real is read or written."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parents[1]
for sub in ("registry", "trials", "book"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

from registry_env import Env  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.registry.api import create_genesis  # noqa: E402


@pytest.fixture
def env(tmp_path: Path) -> Env:
    return Env(tmp_path)


@pytest.fixture
def genesis_env(env: Env) -> Env:
    create_genesis(env.config)
    env.checkpoint()
    return env


@pytest.fixture
def runs_dir(tmp_path: Path) -> Path:
    path = tmp_path / "runs"
    path.mkdir()
    return path
