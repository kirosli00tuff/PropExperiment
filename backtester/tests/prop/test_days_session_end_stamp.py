"""The engine stamps a SESSION_END exit at its bar's close (ts_event + 1 minute,
pfb.engine.run._trade_frame); day_paths_from_run accepts exactly that, and still refuses any other offset."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_days import NS, _base  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.prop.days import DayPathsError, day_paths_from_run  # noqa: E402

ON_BAR = {"exit_ts": [2 * NS, 5 * NS]}  # ts_event of each exit_bar (bars 2 and 5)
AT_CLOSE = {"exit_ts": [2 * NS, 6 * NS]}  # the second exit stamped at its bar's close


def test_a_session_end_exit_stamped_at_its_bar_close_is_accepted(tmp_path: Path) -> None:
    # Arrange
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    plain = day_paths_from_run(_base(tmp_path / "a", trades=ON_BAR))
    stamped = _base(tmp_path / "b", trades={**AT_CLOSE, "exit_reason": ["SIGNAL", "SESSION_END"]})
    # Act
    days = day_paths_from_run(stamped)
    # Assert: the same day paths as with the exit on the bar itself (the fill is at exit_bar either way)
    assert days.close.tolist() == plain.close.tolist() and days.sides.tolist() == plain.sides.tolist()


@pytest.mark.parametrize(
    ("trades", "case"),
    [
        ({**ON_BAR, "exit_reason": ["SIGNAL", "SESSION_END"]}, "session end on the bar"),
        ({**AT_CLOSE, "exit_reason": ["SIGNAL", "STOP"]}, "another reason at the close"),
        (AT_CLOSE, "no exit_reason column"),
        ({"exit_ts": [2 * NS, 7 * NS], "exit_reason": ["SIGNAL", "SESSION_END"]}, "two minutes late"),
    ],
)
def test_any_other_exit_stamp_is_refused(tmp_path: Path, trades: dict, case: str) -> None:
    (tmp_path / "x").mkdir()
    with pytest.raises(DayPathsError, match="exit_ts differs"):
        day_paths_from_run(_base(tmp_path / "x", trades=trades))


def test_a_null_exit_reason_is_refused(tmp_path: Path) -> None:
    (tmp_path / "x").mkdir()
    with pytest.raises(DayPathsError, match="exit_reason"):
        day_paths_from_run(_base(tmp_path / "x", trades={**ON_BAR, "exit_reason": ["SIGNAL", None]}))
