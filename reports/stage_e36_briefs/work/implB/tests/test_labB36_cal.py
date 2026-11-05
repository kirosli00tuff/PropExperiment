"""Implementation B's label calendar: real reference facts (no market record and no outcome is
read: the program calendar, the manifest's symbology, the pinned release calendars, the ZL
definitions) and a synthetic as-of lookup for rule 5's limits with hand-set answers."""

from __future__ import annotations

import sys
from collections import Counter
from datetime import date, time, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import labB36 as lb  # noqa: E402
import labB36_cal as cal  # noqa: E402


def test_universe_burn_in_and_oof() -> None:
    td = cal.trade_dates()
    assert len(td) == 816 and td[0] == date(2020, 12, 1) and td[-1] == date(2024, 2, 29)
    assert len(cal.burn_in_dates()) == 20 and len(cal.oof_dates()) == 796
    assert cal.oof_dates()[0] == date(2020, 12, 30)


def test_b3_dates_follow_their_rule_on_our_oof_list() -> None:
    days = cal.b3_dates()  # raises if the file differs from the rule on B's OOF list
    assert len(days) == 20 and all(d in set(cal.oof_dates()) for d in days)


def test_fronts_and_p14_rolls() -> None:
    td = cal.trade_dates()
    fronts = [cal.zl_front(d) for d in td]
    assert all(f is not None for f in fronts)
    changes = [td[k] for k in range(1, len(td)) if fronts[k] != fronts[k - 1]]
    assert len(changes) == 25  # DF34 section 5: 25 ZL front changes on the discovery dates
    ex = cal.exclusions()
    for d in changes:  # LT11: each front change is a P1.4 roll date
        assert "roll_day" in ex[d]
    reasons = Counter(r for v in ex.values() for r in v)
    assert reasons["roll_day"] == 25
    assert set(reasons) <= {"roll_day", "after_roll_day", "scheduled_late_open",
                            "cme_holiday_or_early_close"}


def test_release_counts_asserted() -> None:
    rel, found = cal.releases()
    for k, v in cal.EXPECTED_RELEASE_COUNTS.items():
        assert found[k] == v
    assert found["nopa_rule_dates"] == ["2022-11-15", "2022-12-15"]
    for d, inst in rel.items():
        assert all(r == lb.ct_ns(d, time(11, 0)) for r in inst)


def test_zl_tick_read_from_definitions() -> None:
    tick, how = cal.zl_tick()
    assert tick == 10_000_000 and "unit_of_measure_qty" in how


DEFS = np.dtype([("ts_recv", "<i8"), ("instrument_id", "<u4"), ("high_limit_price", "<i8"),
                 ("low_limit_price", "<i8")])
T = cal.ZL_TICK


def defs(rows: list[tuple[int, int, int, int]]) -> np.ndarray:
    out = np.zeros(len(rows), dtype=DEFS)
    for k, r in enumerate(sorted(rows)):
        out[k] = r
    return out


def test_limits_last_record_at_or_before_0830_of_the_front() -> None:
    d = date(2023, 6, 7)
    a830 = lb.ct_ns(d, time(8, 30))
    arr = defs([(a830 - 3 * 86_400 * lb.NS, 7, 900 * T, 700 * T),
                (a830 - 3_600 * lb.NS, 7, 950 * T, 750 * T),
                (a830, 7, 960 * T, 760 * T),  # exactly 08:30:00: included
                (a830 + 1, 7, 990 * T, 790 * T),  # after 08:30: excluded
                (a830 - 60, 8, 111 * T, 11 * T)])  # another instrument
    assert cal.limits(d, 7, arr) == ((960, 760), "")
    nxt = d + timedelta(days=1)  # no record on D+1 before 08:30: the state carries over
    assert cal.limits(nxt, 7, arr) == ((990, 790), "")
    assert cal.limits(d, 9, arr) == (None, "no_definition_record")


def test_limits_skip_and_malformed_cases() -> None:
    d = date(2023, 6, 7)
    a830 = lb.ct_ns(d, time(8, 30))
    undef = cal.UNDEF_PRICE
    assert cal.limits(d, 7, defs([(a830, 7, undef, 700 * T)])) == (None, "undefined_limit_field")
    assert cal.limits(d, 7, defs([(a830, 7, 900 * T, 0)])) == (None, "undefined_limit_field")
    with pytest.raises(AssertionError, match="malformed"):
        cal.limits(d, 7, defs([(a830, 7, 700 * T, 700 * T)]))
    with pytest.raises(AssertionError, match="tick"):
        cal.limits(d, 7, defs([(a830, 7, 900 * T + 1, 700 * T)]))


def test_pipeline_imports_restricted_to_guard_and_data() -> None:
    with pytest.raises(ImportError):
        cal.pipeline_module("cal36")
    with pytest.raises(ImportError):
        cal.pipeline_module("lab36")
