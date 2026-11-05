"""Hand cases for sigma_ZL, sigma_ZS, sigma_ZM (P0.3) of implementation B (featB36)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dayB36 as day  # noqa: E402
import featB36 as feat  # noqa: E402

TICK = day.ZL_TICK


def _zl_raw(ticks_at: dict[int, float]) -> dict:
    """A day raw whose ZL mid (in ticks) is defined only at the given marks."""
    m2 = np.zeros(day.N_MARKS, np.int64)
    ok = np.zeros(day.N_MARKS, bool)
    for m, v in ticks_at.items():
        m2[m] = int(round(2 * v * TICK))  # mid2 = 2 x mid in 1e-9 units
        ok[m] = True
    return {"m_mid2": m2, "m_ok": ok}


def test_sigma_zl_pools_valid_changes_of_20_dates_by_hand() -> None:
    # dates 0-9: mids 10, 11, 9.5 at marks 0-2 and 12 at mark 5 (marks 3, 4 invalid) -> changes +1, -1.5
    # dates 10-19: mids 10, 12, 12 at marks 0-2 -> changes +2, 0
    hist = [_zl_raw({0: 10.0, 1: 11.0, 2: 9.5, 5: 12.0}) for _ in range(10)]
    hist += [_zl_raw({0: 10.0, 1: 12.0, 2: 12.0}) for _ in range(10)]
    # pooled {+1 x10, -1.5 x10, +2 x10, 0 x10}: mean 15/40, mean square 72.5/40
    expected = math.sqrt(72.5 / 40 - (15 / 40) ** 2)
    assert abs(feat.sigma_zl(hist) - expected) < 1e-12


def test_sigma_zl_needs_all_20_previous_dates() -> None:
    hist = [_zl_raw({0: 10.0, 1: 11.0}) for _ in range(19)]
    assert feat.sigma_zl(hist) is None


def test_sigma_zl_half_tick_mid_changes() -> None:
    # bid/ask one-sided moves give half-tick mid changes: 10 -> 10.5 -> 10 on every date
    hist = [_zl_raw({0: 10.0, 1: 10.5, 2: 10.0}) for _ in range(20)]
    assert abs(feat.sigma_zl(hist) - 0.5) < 1e-12  # changes +0.5, -0.5: SD 0.5


def _bar_raw(key: str, closes: dict[int, tuple[int, int]]) -> dict:
    """[quote removed: 18 words]"""
    c = np.zeros(day.N_MARKS, np.int64)
    ok = np.zeros(day.N_MARKS, bool)
    iid = np.full(day.N_MARKS, -1, np.int64)
    for m, (close, i) in closes.items():
        c[m], ok[m], iid[m] = close, True, i
    return {f"sg_{key}": c, f"sg_{key}_ok": ok, f"sg_{key}_iid": iid}


def test_sigma_bars_skip_missing_bars_and_id_changes() -> None:
    t = day.ZS_TICK
    # marks 0,1,2 present, 3 missing, 4,5 present with a new id at 5: valid changes 0->1 (+2 ticks),
    # 1->2 (-1 tick); 2->3 and 3->4 skip the missing bar (not filled); 4->5 crosses ids (skipped)
    one = _bar_raw("zs", {0: (100 * t, 7), 1: (102 * t, 7), 2: (101 * t, 7), 4: (150 * t, 7),
                          5: (190 * t, 8)})
    hist = [one] * 20
    expected = math.sqrt(((2 - 0.5) ** 2 + (-1 - 0.5) ** 2) / 2)  # changes {+2, -1}: SD 1.5
    assert abs(feat.sigma_bar(hist, "zs") - expected) < 1e-12
    tm = day.ZM_TICK
    hist_m = [_bar_raw("zm", {10: (300 * tm, 3), 11: (303 * tm, 3)})] * 20  # one change of +3 ticks
    assert feat.sigma_bar(hist_m, "zm") == 0.0  # one value: population SD 0
    assert feat.sigma_bar(hist_m[:19], "zm") is None
