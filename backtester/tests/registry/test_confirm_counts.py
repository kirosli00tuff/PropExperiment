"""The count of confirmation reads apart from N, in status and the CLI;
`pfb registry verify` replays the ledger and rechecks verdicts; the pinned code and script hashes."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from confirm_env import AFTER_W, Clock, read_text, register_read  # pyright: ignore[reportMissingImports]
from registry_env import Env  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner

import pfb.cli.registry_cmd as registry_cmd
from pfb.registry.api import create_genesis, read_state, status
from pfb.registry.confirmreg import (
    CONFIRM_CODE_PATHS,
    append_confirm_begin,
    confirm_code_sha256,
    verdict_script_sha256,
)
from pfb.registry.confirmview import confirmation_counts, ct_date_of_utc, fraction_text, parse_fraction
from pfb.registry.errors import BadRequest


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    return Clock(monkeypatch)


@pytest.fixture
def ready(env: Env, clock: Clock) -> Env:
    create_genesis(env.config)
    return env


def test_a_ledger_without_reads_counts_none_and_spends_nothing(ready: Env) -> None:
    counts = confirmation_counts(read_state(ready.config))
    assert counts == {"reads": 0, "begun": 0, "verdicts": 0, "passes": 0, "next_j": 1, "spent": "0/1"}


def test_reads_are_counted_apart_from_n_and_spend_their_index_at_registration(
    ready: Env, clock: Clock
) -> None:
    n = read_state(ready.config).n
    register_read(ready)
    second = read_text(ready, first="2026-02-02", last="2026-03-31").replace('"C1"', '"C2"')
    register_read(ready, second, rel="hypotheses/c2.toml")
    clock.set(AFTER_W)
    append_confirm_begin(ready.config, 1)
    report = status(ready.config)
    assert report.n == n  # registration and begin add nothing to N
    assert report.confirmation == {"reads": 2, "begun": 1, "verdicts": 0, "passes": 0, "next_j": 3,
                                   "spent": "1/30"}  # 1/40 + 1/120  # fmt: skip


def test_registry_status_cli_prints_the_confirmation_count(
    ready: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    register_read(ready)
    monkeypatch.setattr(registry_cmd, "registry_config", lambda _paths: ready.config)
    result = CliRunner().invoke(registry_cmd.registry_app, ["status"])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out["confirmation"]["reads"] == 1 and out["confirmation"]["spent"] == "1/40"
    assert out["n"] == read_state(ready.config).n


def test_registry_verify_replays_and_rechecks_verdicts(
    ready: Env, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    register_read(ready)
    monkeypatch.setattr(registry_cmd, "registry_config", lambda _paths: ready.config)
    result = CliRunner().invoke(registry_cmd.registry_app, ["verify", "--runs-dir", str(tmp_path / "runs")])
    assert result.exit_code == 0, result.output
    out = json.loads(result.output)
    assert out["chain"] == "ok" and out["confirmation"]["ok"] is True


def test_registry_verify_exits_2_on_a_verdict_mismatch(
    ready: Env, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    import pfb.confirm.recheck as recheck

    monkeypatch.setattr(registry_cmd, "registry_config", lambda _paths: ready.config)
    bad = SimpleNamespace(ok=False, to_json=lambda: {"ok": False, "mismatched": {"1": ["outcome"]}})
    monkeypatch.setattr(recheck, "recheck_verdicts", lambda *a, **k: bad)
    result = CliRunner().invoke(registry_cmd.registry_app, ["verify", "--runs-dir", str(tmp_path / "runs")])
    assert result.exit_code == 2


def test_registry_verify_exits_2_on_a_broken_chain(
    ready: Env, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    register_read(ready)
    path = ready.config.registry_path
    lines = path.read_bytes().splitlines(keepends=True)
    path.write_bytes(lines[0] + lines[1].replace(b'"level":"1/40"', b'"level":"1/41"'))
    monkeypatch.setattr(registry_cmd, "registry_config", lambda _paths: ready.config)
    result = CliRunner().invoke(registry_cmd.registry_app, ["verify", "--runs-dir", str(tmp_path / "runs")])
    assert result.exit_code == 2


def test_the_confirm_code_hash_covers_its_files_and_moves_with_them(tmp_path) -> None:
    root = tmp_path / "pfb"
    (root / "confirm").mkdir(parents=True)
    (root / "confirm" / "a.py").write_text("x = 1\n")
    first = confirm_code_sha256(root)
    (root / "metrics").mkdir()
    (root / "metrics" / "stats.py").write_text("y = 2\n")
    second = confirm_code_sha256(root)
    (root / "other.py").write_text("z = 3\n")  # outside CONFIRM_CODE_PATHS: no change
    assert first != second and confirm_code_sha256(root) == second
    assert CONFIRM_CODE_PATHS == ("confirm", "book", "metrics/stats.py", "analysis/power.py",
                                  "analysis/book_gate.py", "registry/bookfile.py")  # fmt: skip  # S4
    with pytest.raises(BadRequest):
        confirm_code_sha256(tmp_path / "empty" / "pfb")


@pytest.mark.parametrize("rel", ["analysis/book_gate.py", "registry/bookfile.py"])
def test_the_confirm_code_hash_moves_with_the_book_gate_and_the_book_file_parser(tmp_path, rel: str) -> None:
    # a book verdict calls pool_daily and derived_power / member_index from these two
    root = tmp_path / "pfb"
    (root / "confirm").mkdir(parents=True)
    (root / "confirm" / "a.py").write_text("x = 1\n")
    before = confirm_code_sha256(root)
    (root / rel).parent.mkdir(parents=True)
    (root / rel).write_text("v = 1\n")
    assert confirm_code_sha256(root) != before


def test_the_live_confirm_code_hash_is_a_sha256() -> None:
    assert len(confirm_code_sha256()) == 64


def test_the_verdict_script_hash_needs_the_script(tmp_path) -> None:
    with pytest.raises(BadRequest):
        verdict_script_sha256(tmp_path)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "confirm_verdict.py").write_bytes(b"print(1)\n")
    assert len(verdict_script_sha256(tmp_path)) == 64


@pytest.mark.parametrize("text", ["1/2", "-3/7", "0/1", "5/1"])
def test_fraction_text_round_trips(text: str) -> None:
    assert fraction_text(parse_fraction(text)) == text


@pytest.mark.parametrize("text", ["2/4", "1/0", "1", "a/b", "01/2", "1/-2"])
def test_parse_fraction_refuses_non_canonical_text(text: str) -> None:
    with pytest.raises(BadRequest):
        parse_fraction(text)


def test_ct_date_of_utc_is_the_chicago_date() -> None:
    assert ct_date_of_utc("2027-03-04T03:00:00.000000Z").isoformat() == "2027-03-03"
    assert ct_date_of_utc("2027-03-04T12:00:00Z").isoformat() == "2027-03-04"
    with pytest.raises(BadRequest):
        ct_date_of_utc("2027-03-04T12:00:00")
