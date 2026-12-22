"""A [confirmation] file naming ES or MES (a book member's root or a listed root) is refused
at registration and by its dry run (ClosedWindowTouched: the sealed holdout stays closed for both), nothing
appended."""

from __future__ import annotations

import sys
from dataclasses import replace
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

TESTS = Path(__file__).resolve().parents[1]
for sub in ("registry", "trials"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

from book_support import book_text, member_toml, write_book  # noqa: E402  # pyright: ignore[reportMissingImports]
from confirm_env import W_FIRST, W_LAST, confirmation_toml, read_text  # noqa: E402  # pyright: ignore
from registry_env import Env  # noqa: E402  # pyright: ignore[reportMissingImports]
from trial_support import FakeTrialEngine  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.registry.api import create_genesis  # noqa: E402
from pfb.registry.errors import ClosedWindowTouched  # noqa: E402
from pfb.runner.deps import RunnerDeps  # noqa: E402
from pfb.runner.register import dry_run, register  # noqa: E402

READ_REL = "hypotheses/c_es.toml"


@pytest.fixture
def genesis(env: Env) -> Env:
    create_genesis(env.config)
    env.checkpoint()
    return env


def _deps(env: Env) -> RunnerDeps:
    """The fake engine plus the confirmation context's fakes (every designated window contains W)."""
    table = SimpleNamespace(
        contains=lambda root, first, last: True,
        sha256="f" * 64,
        windows=(SimpleNamespace(id="forward_test", first_trade_date=date(2025, 6, 1)),),
    )
    return replace(
        FakeTrialEngine().deps(env),
        closed_window_refusal=lambda root, first, last: None,
        confirmation_windows=lambda: table,
        catalogued_roots=lambda: frozenset({"MNQ", "MES", "ES"}),
        lineage_last_read=lambda: date(2025, 8, 1),
        confirmation_gap=lambda roots, lineage, first: (15, 5),
        today_ct=lambda: date(2025, 8, 15),
    )


def _book_read(env: Env, root: str) -> Path:
    sha = env.strategy_sha
    window = (W_FIRST, W_LAST)
    rows = [member_toml(sha, a=1, window=window), member_toml(sha, a=2, root=root, window=window)]
    return write_book(env, book_text(sha, members=rows, book_id="CB") + confirmation_toml("t"), READ_REL)


def _single_read(env: Env, root: str) -> Path:
    text = read_text(env).replace('roots = ["MNQ"]', f'roots = ["MNQ", "{root}"]')
    return write_book(env, text, READ_REL)


@pytest.mark.parametrize("root", ["ES", "MES"])
@pytest.mark.parametrize("write", [_book_read, _single_read], ids=["book-member", "listed-root"])
def test_a_confirmation_read_on_es_or_mes_is_refused_with_nothing_appended(
    genesis: Env, root: str, write: object
) -> None:
    # Arrange
    path = write(genesis, root)  # type: ignore[operator]
    deps = _deps(genesis)
    before = genesis.config.registry_path.read_bytes()
    # Act / Assert
    with pytest.raises(ClosedWindowTouched, match=f"'{root}'"):
        register(path, deps)
    closed = [e for e in dry_run(path, deps) if isinstance(e, ClosedWindowTouched)]
    found = [e for e in closed if "demo_holdout_tail" in str(e)]
    assert len(found) == 1 and f"'{root}'" in str(found[0])
    assert genesis.config.registry_path.read_bytes() == before


def test_an_ordinary_book_on_mes_is_not_refused_by_the_confirmation_rule(genesis: Env) -> None:
    sha = genesis.strategy_sha
    path = write_book(genesis, book_text(sha, members=[member_toml(sha, a=1, root="MES")]), READ_REL)
    found = dry_run(path, _deps(genesis))
    assert not [e for e in found if "demo_holdout_tail" in str(e)]
