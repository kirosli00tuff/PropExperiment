"""`pfb check` on both draft strategies. The lint, the load and the look-ahead check on
synthetic day inputs run first and their result is printed; then the table is verified: with a matching
fixture table (under a temporary ext-store root) the check passes, without it the refusal is named. The
strategies are copied with the fixture's sha256 (or a PENDING pin) in place of the real table's pin.
Nothing is logged; no bar is read."""

from __future__ import annotations

import hashlib
import io
import json
from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Any

import polars as pl
import pytest
from typer.testing import CliRunner

from pfb import app as service
from pfb.cli.main import app
from pfb.engine.strategy import load_strategy
from pfb.runner.deps import default_deps

REPO = Path(__file__).resolve().parents[2]
DRAFTS = [
    REPO / "tests" / "day_input_strategies" / "two_groups.py",
    REPO / "tests" / "day_input_strategies" / "one_group.py",
]
EXIT_REFUSED = 2
PIN_PREFIX = '"sha256": "'


def _fixture_table(draft: Path, ext_root: Path) -> str:
    """A two-row table of the draft's declared columns under ext_root; returns the sha256 of its bytes."""
    spec = load_strategy(draft).day_inputs
    assert spec is not None
    data: dict[str, Any] = {"trade_date": pl.Series([date(2025, 4, 7), date(2025, 4, 8)], dtype=pl.Date)}
    data |= {c: pl.Series([1, None], dtype=pl.Int64) for c in spec.table_columns[1:]}
    buffer = io.BytesIO()
    pl.DataFrame(data).write_parquet(buffer)
    target = ext_root / spec.table
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(buffer.getvalue())
    return hashlib.sha256(buffer.getvalue()).hexdigest()


def _pinned_copy(draft: Path, sha: str, tmp_path: Path) -> Path:
    lines = draft.read_text().splitlines(keepends=True)
    pinned = [f'    "sha256": "{sha}",\n' if line.strip().startswith(PIN_PREFIX) else line for line in lines]
    assert pinned != lines
    path = tmp_path / draft.name
    path.write_text("".join(pinned))
    return path


def _check(path: Path, ext_root: Path, *flags: str) -> Any:
    deps = replace(default_deps(), day_inputs_root=lambda: ext_root)
    with service.using(deps=deps):
        return CliRunner().invoke(app, ["check", str(path), *flags])


@pytest.mark.parametrize("draft", DRAFTS, ids=lambda p: p.stem)
def test_check_passes_on_a_draft_with_a_matching_fixture_table(draft: Path, tmp_path: Path) -> None:
    # Arrange
    ext_root = tmp_path / "ext"
    path = _pinned_copy(draft, _fixture_table(draft, ext_root), tmp_path)
    # Act
    done = _check(path, ext_root, "--json")
    plain = _check(path, ext_root)
    # Assert
    assert done.exit_code == 0, done.output
    out = json.loads(done.stdout.strip())
    assert out["ok"] is True and out["lookahead_signal"] == "seen" and out["warnings"] == []
    assert out["day_inputs"]["verified"] is True
    assert plain.exit_code == 0 and plain.stdout.startswith(f"ok: {path.name} passes the lint")
    assert "sha256 verified" in plain.stdout


@pytest.mark.parametrize("draft", DRAFTS, ids=lambda p: p.stem)
@pytest.mark.parametrize("case", ["pending", "missing", "mismatch"])
def test_check_names_the_table_refusal_after_printing_the_lookahead_result(
    draft: Path, tmp_path: Path, case: str
) -> None:
    # Arrange
    ext_root = tmp_path / "ext"
    ext_root.mkdir()
    path, code = _pinned_copy(draft, "PENDING: not built", tmp_path), "DayInputsShaNotPinned"
    if case == "missing":
        path, code = _pinned_copy(draft, "d" * 64, tmp_path), "DayInputsTableMissing"
    if case == "mismatch":
        _fixture_table(draft, ext_root)
        path, code = _pinned_copy(draft, "e" * 64, tmp_path), "DayInputsShaMismatch"
    # Act
    done = _check(path, ext_root, "--json")
    plain = _check(path, ext_root)
    # Assert: the look-ahead result first, the named refusal last, exit 2
    assert done.exit_code == EXIT_REFUSED
    first, last = (json.loads(line) for line in done.stdout.strip().splitlines())
    assert first["lookahead_signal"] == "seen" and first["day_inputs"]["verified"] is False
    assert last["status"] == "refused" and last["error"]["code"] == code
    assert plain.exit_code == EXIT_REFUSED and plain.stdout.startswith(f"ok: {path.name} passes the lint")
    assert f"refused: {code}: " in plain.stderr
