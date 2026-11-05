"""cal36: one test (or more) per function, plus LT10 (loader rule, X rule 9), LT11 (fronts: every
DF34 ZL front change is a P1.4 roll date) and LT13 (the decision grid per date in America/Chicago,
278 - h minutes on every ordinary trade date of both windows, across the CST/CDT changes, from the
calendars alone). Calendar, symbology, definition and bar-id metadata only; no outcome."""

from __future__ import annotations

import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

PIPELINE = Path(__file__).resolve().parents[1]
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import cal36 as c  # noqa: E402
import data36 as d36  # noqa: E402
import guard36 as g  # noqa: E402

NS = g.NS
# DF34 section 5: the 25 ZL.v.0 instrument changes on the discovery dates (trade date, from, to).
DF34_CHANGES = [
    ("2020-12-22", 544759, 129522),
    ("2021-02-22", 129522, 352379),
    ("2021-04-05", 352379, 571589),
    ("2021-04-07", 571589, 352379),
    ("2021-04-08", 352379, 571589),
    ("2021-04-09", 571589, 352379),
    ("2021-04-12", 352379, 571589),
    ("2021-06-21", 571589, 379214),
    ("2021-06-29", 379214, 737124),
    ("2021-06-30", 737124, 379214),
    ("2021-11-22", 379214, 96420),
    ("2021-12-16", 96420, 704007),
    ("2022-02-18", 704007, 542130),
    ("2022-04-18", 542130, 565889),
    ("2022-06-24", 565889, 150640),
    ("2022-06-30", 150640, 288745),
    ("2022-07-01", 288745, 150640),
    ("2022-11-21", 150640, 276652),
    ("2022-12-19", 276652, 652024),
    ("2023-02-16", 652024, 548775),
    ("2023-04-14", 548775, 673494),
    ("2023-06-22", 673494, 319302),
    ("2023-11-20", 319302, 391369),
    ("2023-12-18", 391369, 330370),
    ("2024-02-22", 330370, 567056),
]


def _utc(y: int, mo: int, dd: int, h: int, mi: int = 0) -> int:
    return int(datetime(y, mo, dd, h, mi, tzinfo=UTC).timestamp()) * NS


# ------------------------------------------------------------------ dates, LT10 ----
def test_trade_dates_burn_in_oof() -> None:
    days, burn, oof = c.trade_dates(), c.burn_in(), c.oof_dates()
    assert (len(days), len(burn), len(oof)) == (816, 20, 796)
    assert days[0] == date(2020, 12, 1) and days[-1] == date(2024, 2, 29)
    assert burn + oof == days and oof[0] == date(2020, 12, 30)
    assert all(a < b for a, b in zip(days, days[1:], strict=False))
    assert date(2021, 12, 24) not in days and date(2022, 6, 20) not in days  # full closures
    assert c.is_trade_date("2021-06-28") and not c.is_trade_date("2021-06-27")


def test_lt10_previous_trade_date_of_the_first_date_does_not_exist() -> None:
    """X rule 9: previous-date loads come only from the 816-date list; 2020-12-01 has none, and the
    calendar's previous trade date 2020-11-30 is refused by the guard and its loaders."""
    assert c.previous_trade_dates("2020-12-01", 1) == []
    assert c.previous_trade_dates("2020-12-01", 20) == []
    assert c.previous_trade_dates("2020-12-02", 5) == [date(2020, 12, 1)]
    with pytest.raises(ValueError):
        c.previous_trade_dates("2020-11-30", 1)
    with pytest.raises(g.GuardRefused, match="soy test window"):
        g.check_date("2020-11-30")
    with pytest.raises(g.GuardRefused, match="soy test window"):
        d36.load_zl_raw("2020-11-30")


def test_previous_trade_dates() -> None:
    prev = c.previous_trade_dates("2021-01-04", 3)
    assert prev == [date(2020, 12, 29), date(2020, 12, 30), date(2020, 12, 31)]
    assert len(c.previous_trade_dates(c.oof_dates()[0], 20)) == 20
    with pytest.raises(ValueError):
        c.previous_trade_dates("2021-01-02", 1)


def test_day_bounds_and_ct_ns_are_dst_aware() -> None:
    assert c.day_bounds("2022-03-14") == (_utc(2022, 3, 13, 21), _utc(2022, 3, 14, 21))
    assert c.day_bounds("2022-03-14") == d36.window(date(2022, 3, 14))
    assert c.ct_ns("2022-03-14", "08:30:00") == _utc(2022, 3, 14, 13, 30)
    assert c.ct_ns("2022-01-14", "08:30:00") == _utc(2022, 1, 14, 14, 30)
    assert c.ct_ns(date(2022, 1, 14), "08:30") == c.ct_ns("2022-01-14", "08:30:00")
    assert c.ct_ns("2023-11-06", "13:13:00") == _utc(2023, 11, 6, 19, 13)


# ------------------------------------------------------------------ LT13 ----
def _calendar_for(day: date):  # noqa: ANN202
    from data.hist_calendar import load_hist_group_calendar

    grains = c._calendar()
    if grains.covers(day):
        return grains
    hist = load_hist_group_calendar("grains")
    assert hist.covers(day), day
    return hist


def _ordinary_trade_dates(first: date, last: date) -> list[date]:
    out, day = [], first
    while day <= last:
        cal = _calendar_for(day)
        if (
            cal.is_trade_date(day)
            and cal.holiday(day) is None
            and day not in getattr(cal, "scheduled_late_opens", {})
            and day not in getattr(cal, "late_opens", {})
        ):
            out.append(day)
        day += timedelta(days=1)
    return out


def _dst_changes(first: date, last: date) -> list[date]:
    out, day = [], first
    while day < last:
        a = datetime(day.year, day.month, day.day, 12, tzinfo=c.CT).utcoffset()
        nxt = day + timedelta(days=1)
        b = datetime(nxt.year, nxt.month, nxt.day, 12, tzinfo=c.CT).utcoffset()
        if a != b:
            out.append(nxt)
        day = nxt
    return out


def _check_grid(day: date, h: int) -> None:
    grid = c.grid_ns(day, h)
    assert grid.dtype == np.int64 and len(grid) == 278 - h
    walls = [datetime.fromtimestamp(int(t) / NS, c.CT) for t in grid]
    assert all(w.date() == day for w in walls)
    start = datetime(day.year, day.month, day.day, 8, 35)
    want = [(start + timedelta(minutes=i)).time() for i in range(278 - h)]
    assert [w.time() for w in walls] == want
    assert walls[-1].time() == (datetime(2000, 1, 1, 13, 12) - timedelta(minutes=h)).time()


@pytest.mark.parametrize(
    ("first", "last", "n_min"),
    [(date(2020, 12, 1), date(2024, 2, 29), 800), (date(2017, 5, 22), date(2020, 11, 30), 850)],
)
def test_lt13_grid_is_278_minus_h_on_every_ordinary_date_across_dst(
    first: date, last: date, n_min: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _no_guard(*_a: object, **_k: object) -> None:
        raise AssertionError("grid_ns consulted the guard")

    for name in ("check_date", "check_path", "check_request", "check_records"):
        monkeypatch.setattr(g, name, _no_guard)  # grid_ns reads no data, so no guard call
    days = _ordinary_trade_dates(first, last)
    assert len(days) >= n_min
    for day in days:
        for h in (15, 30, 60):
            _check_grid(day, h)
    changes = _dst_changes(first, last)
    assert len(changes) >= 6
    for ch in changes:  # the trade dates on both sides of each CST/CDT change
        before = max(x for x in days if x < ch)
        after = min(x for x in days if x >= ch)
        off_b = c.grid_ns(before, 15)[0] - c.ct_ns(before, "00:00:00")
        off_a = c.grid_ns(after, 15)[0] - c.ct_ns(after, "00:00:00")
        assert off_b == off_a == (8 * 60 + 35) * 60 * NS
        assert c.grid_ns(before, 15)[0] % (86_400 * NS) != c.grid_ns(after, 15)[0] % (86_400 * NS)


def test_grid_rejects_bad_horizons() -> None:
    with pytest.raises(ValueError):
        c.grid_ns("2022-03-14", 0)
    with pytest.raises(ValueError):
        c.grid_ns("2022-03-14", 278)
    assert len(c.grid_ns("2022-03-14", 5)) == 273


# ------------------------------------------------------------------ fronts, bars, segments, LT11
# ----
def test_zl_front_follows_the_z3_symbology() -> None:
    assert c.zl_front("2020-12-01") == 544759  # ZLF1
    assert c.zl_front("2020-12-21") == 544759 and c.zl_front("2020-12-22") == 129522
    assert c.zl_front("2021-04-07") == 352379 and c.zl_front("2021-04-08") == 571589
    assert c.zl_front("2024-02-29") == 567056  # ZLK4
    with pytest.raises(ValueError):
        c.zl_front("2021-06-27")


def test_lt11_every_df34_front_change_is_a_roll_date() -> None:
    days = c.trade_dates()
    want = [date.fromisoformat(x) for x, _, _ in DF34_CHANGES]
    assert c.front_change_dates() == want
    for day_s, before, after in DF34_CHANGES:
        day = date.fromisoformat(day_s)
        prev = days[days.index(day) - 1]
        assert (c.zl_front(prev), c.zl_front(day)) == (before, after)
        assert "roll_day" in c.excluded(day)[1]
        nxt = days[days.index(day) + 1]
        assert "after_roll_day" in c.excluded(nxt)[1]
        assert c.segment_id(day) == c.segment_id(prev) + 1


def test_roll_day_means_front_differs_from_previous_trade_date() -> None:
    days = c.trade_dates()
    for prev, day in zip(days, days[1:], strict=False):
        rolled = c.zl_front(prev) != c.zl_front(day)
        assert ("roll_day" in c.excluded(day)[1]) == rolled
    assert "roll_day" not in c.excluded("2020-12-01")[1]


def test_excluded_counts_by_the_rule() -> None:
    assert c.excluded("2021-04-06") == (True, ("after_roll_day",))
    assert c.excluded("2021-04-08") == (True, ("after_roll_day", "roll_day"))
    assert c.excluded("2020-12-24") == (True, ("cme_holiday_or_early_close",))
    assert c.excluded("2021-07-06") == (True, ("scheduled_late_open",))
    assert c.excluded("2021-03-03") == (False, ())
    assert c.exclusion_counts() == {
        "after_roll_day": 25,
        "cme_holiday_or_early_close": 4,
        "excluded_dates": 53,
        "roll_day": 25,
        "scheduled_late_open": 5,
    }
    with pytest.raises(ValueError):
        c.excluded("2021-06-27")


def test_bar_ids_are_single_ids_and_zl_bars_carry_the_front() -> None:
    for root in c.BAR_ROOTS:
        assert c.multi_id_dates(root) == []
    for day in c.trade_dates():
        assert c.bar_ids("ZL", day) == (c.zl_front(day),)
        assert len(c.bar_ids("ZS", day)) == len(c.bar_ids("ZM", day)) == 1
    with pytest.raises(ValueError):
        c.bar_ids("CL", "2022-03-14")


def test_segments_break_at_any_front_or_bar_id_change() -> None:
    days = c.trade_dates()
    ids = [c.segment_id(d) for d in days]
    assert ids[0] == 0 and all(b - a in (0, 1) for a, b in zip(ids, ids[1:], strict=False))
    for a, b in zip(days, days[1:], strict=False):
        changed = (c.zl_front(a), c.bar_ids("ZS", a), c.bar_ids("ZM", a)) != (
            c.zl_front(b),
            c.bar_ids("ZS", b),
            c.bar_ids("ZM", b),
        )
        assert (c.segment_id(b) == c.segment_id(a) + 1) == changed
    assert c.segment_count() == ids[-1] + 1 == 54


def test_a_two_id_date_breaks_the_segment_on_both_sides(monkeypatch: pytest.MonkeyPatch) -> None:
    days = c.trade_dates()[:6]
    table = {r: {d: (1,) for d in c.trade_dates()} for r in c.BAR_ROOTS}
    table["ZS"][days[2]] = (1, 2)
    monkeypatch.setattr(c, "_bar_ids_table", lambda: table)
    monkeypatch.setattr(c, "zl_front", lambda _d: 9)
    c._segments.cache_clear()
    try:
        assert [c.segment_id(d) for d in days] == [0, 0, 1, 2, 2, 2]
    finally:
        monkeypatch.undo()
        c._segments.cache_clear()
    assert c.segment_count() == 54


# ------------------------------------------------------------------ releases ----
_HEADER = "date,time_et,report,source_url,evidence\n"


def test_release_parse_rule_on_synthetic_lines() -> None:
    lines = [
        "# comment line\n",
        _HEADER,
        "2021-01-12,12:00,USDA WASDE,u,CONFIRMED\n",
        "2021-01-12,12:00,NASS Crop Production Annual,u,UNCERTAIN\n",
        "2021-01-13,15:00,NASS Fats & Oils,u,x\n",
        "2021-01-14,07:30,FAS Weekly Export Sales,u,x\n",
        "2021-01-15-NORELEASE,12:00,USDA WASDE,u,x\n",
        "2022-11-MISSING,12:00,NOPA Monthly Crush (not USDA),u,x\n",
        "2021-01-15,11:00,NOPA Monthly Crush (not USDA),u,x\n",
        "2021-01-15,12:00,NOPA Monthly Crush,u,x\n",
        "2021-02-16,12:00,NOPA Monthly Crush (not USDA),u,RULE-DERIVED\n",
    ]
    rows = c.parse_release_lines(lines)
    assert [(d.isoformat(), r) for d, r, _ in rows] == [
        ("2021-01-12", "USDA WASDE"),
        ("2021-01-12", "NASS Crop Production Annual"),
        ("2021-02-16", "NOPA Monthly Crush (not USDA)"),
    ]
    assert rows[0][2] == _utc(2021, 1, 12, 17)  # 11:00 CST
    with pytest.raises(RuntimeError, match="columns"):
        c.parse_release_lines(["a,b\n", "1,2\n"])


def test_release_table_counts_and_nopa_rule_dates() -> None:
    table = c.release_table()
    counts: dict[str, int] = {}
    for _, r, _ in table:
        counts[r] = counts.get(r, 0) + 1
    assert counts == {**c.RELEASE_EXPECTED, "NOPA rule date": 2}
    rule = [d for d, r, _ in table if r == "NOPA rule date"]
    assert rule == [date(2022, 11, 15), date(2022, 12, 15)]
    for day, _, r in table:
        assert r == c.ct_ns(day, "11:00:00") and r in c.releases(day)


def test_releases_sorted_unique_and_empty_on_quiet_dates() -> None:
    for day in c.trade_dates():
        rel = c.releases(day)
        assert rel == sorted(set(rel))
    assert c.releases("2021-03-03") == []


# ------------------------------------------------------------------ definitions ----
def test_limits_none_rule_on_synthetic_records() -> None:
    rec = np.zeros(1, dtype=[("high_limit_price", "<i8"), ("low_limit_price", "<i8")])[0]
    rec["high_limit_price"], rec["low_limit_price"] = 6000 * 10**7, 5000 * 10**7
    assert c.limits_of(rec) == (6000 * 10**7, 5000 * 10**7)
    for hl, ll in ((c.UNDEF_PRICE, 5 * NS), (6 * NS, c.UNDEF_PRICE), (0, 5 * NS), (6 * NS, 0)):
        rec["high_limit_price"], rec["low_limit_price"] = hl, ll
        assert c.limits_of(rec) is None
    assert c.limits_of(None) is None


def test_limits_are_the_zl_front_as_of_0830() -> None:
    defs = d36.zl_definitions()
    for day in c.trade_dates()[::37]:
        rec = c.front_definition(day)
        cut = c.ct_ns(day, "08:30:00")
        mine = defs[(defs["instrument_id"] == c.zl_front(day)) & (defs["ts_recv"] <= cut)]
        assert rec is not None and rec.tobytes() == mine[-1].tobytes()
        lim = c.limits(day)
        assert lim is not None and lim[0] > lim[1] > 0
    assert c.limits_none_dates() == []


def test_expiry_trade_dates_counts_trade_dates_after_d_through_expiry() -> None:
    cal = c._calendar()
    closures = [k for k in cal.holidays if cal.is_full_closure(k)]
    for day in c.trade_dates()[::41]:
        rec = c.front_definition(day)
        exp = datetime.fromtimestamp(int(rec["expiration"]) / NS, c.CT).date()
        want = int(
            np.busday_count(day + timedelta(days=1), exp + timedelta(days=1), holidays=closures)
        )
        assert c.expiry_trade_dates(day) == want
    # ZLF1 (front on 2020-12-01) expires 2021-01-14: Dec 2-31 has 21 trade dates (25 closed),
    # Jan 4-14 has 9 (Jan 1 closed)
    assert c.expiry_trade_dates("2020-12-01") == 30


# ------------------------------------------------------------------ flags, tick ----
@pytest.mark.parametrize(
    ("day", "want"),
    [
        ("2021-04-05", True),
        ("2021-04-06", False),
        ("2022-06-21", True),
        ("2021-11-26", True),
        ("2022-12-27", True),
        ("2021-01-19", True),
        ("2021-03-03", False),
        ("2021-12-27", True),
    ],
)
def test_monday_or_after_closure(day: str, want: bool) -> None:
    assert c.monday_or_after_closure(day) is want


@pytest.mark.parametrize(
    ("day", "want"),
    [("2021-06-01", True), ("2021-08-31", True), ("2021-09-01", False), ("2022-05-31", False)],
)
def test_jja(day: str, want: bool) -> None:
    assert c.jja(day) is want


def test_tick_per_root() -> None:
    assert c.tick("ZL") == 10_000_000  # 0.01 c/lb = USD 6.00 (checked_tick)
    assert c.tick("ZS") == 250_000_000  # 0.25 c/bu
    assert c.tick("ZM") == 100_000_000  # 0.10 USD/short ton
    assert c._bar_price_off_tick() == {"ZL": 0, "ZS": 0, "ZM": 0}
    with pytest.raises(ValueError):
        c.tick("ZC")
