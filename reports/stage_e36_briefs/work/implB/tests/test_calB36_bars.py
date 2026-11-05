"""Hand cases for implementation B's calendar, drops and bars: P1.2 drop rules (LT9 unit test), the open-time
axis junction (E33:F01), the CT grid across DST (LT13), the 2020-12-01 loader rule (LT10), segments (G2),
rule B on the wall clock and on the axis, the strict sigma bar, L1.7 volumes and id uniformity (LT11)."""

from __future__ import annotations

import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import barsB36 as bb  # noqa: E402
import calB36 as cal  # noqa: E402
import dropsB36 as dr  # noqa: E402
from synthB36 import bars, ct, rec  # noqa: E402

NS, MIN = 1_000_000_000, 60_000_000_000
D = date(2021, 8, 4)


def test_p12_drop_rules_count_each_rule_and_the_overlap() -> None:
    floor = int(datetime(2020, 11, 30, 22, 0, tzinfo=UTC).timestamp()) * NS
    t = floor + 10 * 86_400 * NS
    r = rec([dict(ts=t, te=t),                                         # kept
             dict(ts=t, te=t, extra_flags=dr.F_SNAPSHOT),              # rule 1
             dict(ts=t, te=t, extra_flags=dr.F_BAD_TS_RECV),           # rule 1
             dict(ts=t, te=floor - 1),                                 # rule 2 (ts_event before the floor)
             dict(ts=t, te=t - 86_400 * NS - 1),                       # rule 2 (lag above 86,400 s)
             dict(ts=t, te=t - 86_400 * NS),                           # lag exactly 86,400 s: kept
             dict(ts=t, te=floor - 1, extra_flags=dr.F_SNAPSHOT),      # rules 1 and 2
             dict(ts=t, te=t, iid=2)])                                 # rule 3 (not D's front)
    kept, c = dr.drop_records(r, front=1)
    assert len(kept) == 2 and c["kept"] == 2 and c["records"] == 8
    assert (c["rule1"], c["rule2"], c["rule3"], c["rule1_and_2"], c["total_dropped"]) == (3, 3, 1, 1, 6)
    _, c_none = dr.drop_records(r, front=None)
    assert c_none["rule3"] == 8


def test_axis_junction_maps_to_07_45_and_positions_skip_the_pause() -> None:
    ax = cal.Axis.for_dates([date(2021, 8, 3), D])
    p830, p745, p835 = ax.pos(np.array([ct(D, "08:30:00"), ct(D, "07:45:00"), ct(D, "08:35:00")]))
    assert p830 == p745 and p835 - p830 == 5 * MIN
    assert ax.wall(np.array([p830]))[0] == ct(D, "07:45:00")  # E33:F01: the earlier interval's end
    assert ax.wall(np.array([p830 + MIN]))[0] == ct(D, "08:31:00")
    assert ax.is_open(np.array([ct(D, "08:00:00")]))[0] == False  # noqa: E712  (the pause is closed)
    assert ax.day_of_pos(np.array([p830]))[0] == D.toordinal()


def test_grid_is_built_in_ct_across_dst() -> None:
    for d, utc_hour in ((date(2021, 1, 15), 14), (date(2021, 8, 4), 13)):  # CST 08:35 = 14:35Z, CDT 13:35Z
        g = cal.grid_ns(d, 263)
        first = datetime.fromtimestamp(g[0] / NS, UTC)
        assert (first.hour, first.minute) == (utc_hour, 35) and g[-1] - g[0] == 262 * MIN


def test_no_previous_trade_date_for_the_first_date_and_816_dates() -> None:
    assert cal.previous_trade_date(date(2020, 12, 1)) is None  # LT10 / P1.5 rule 9
    assert len(cal.trade_dates()) == 816 and len(cal.oof_dates()) == 796


def test_segments_break_on_any_front_change_and_two_id_dates() -> None:
    days = [date(2021, 8, k) for k in (2, 3, 4, 5, 6)]
    fronts = dict.fromkeys(days, 1)
    ids = {d: {"ZS": (10,), "ZM": (20,)} for d in days}
    ids[days[2]] = {"ZS": (10, 11), "ZM": (20,)}  # two ZS ids on 08-04: its own segment, 08-05 new one
    fronts[days[4]] = 2  # ZL front change on 08-06
    seg = cal.segment_keys(fronts, ids, days)
    assert [seg[d] for d in days] == [0, 0, 1, 2, 3]


def test_rule_b_wall_and_axis_and_strict_sigma_bar() -> None:
    ax = cal.Axis.for_dates([date(2021, 8, 3), D])
    b = bb.Bars.of(bars([(ct(D, "07:43:00"), 5, 100, 1), (ct(D, "07:44:00"), 5, 101, 1),
                         (ct(D, "08:30:00"), 5, 102, 1), (ct(D, "08:33:00"), 5, 103, 1),
                         (ct(D, "08:35:00"), 5, 104, 1)]), ax)
    close, fresh, _ = b.at_wall(np.array([ct(D, "08:35:00"), ct(D, "08:36:00"), ct(D, "08:31:00")]))
    assert close.tolist() == [103, 104, 102]  # never the bar stamped t itself
    assert fresh.tolist() == [True, True, True]
    close, fresh, _ = b.at_wall(np.array([ct(D, "08:33:00")]))  # last bar 08:30 < 08:33 - 2 min -> stale
    assert close[0] == 102 and not fresh[0]
    p = ax.pos(np.array([ct(D, "08:31:00"), ct(D, "07:45:00"), ct(D, "08:32:00")]))
    close, fresh, _ = b.at_pos(p, ax.wall(p))  # READING R-S3-E02: staleness at the sample's wall instant
    assert close.tolist() == [102, 101, 102] and fresh.tolist() == [True, True, True]
    close, hit, _ = b.strict_wall(np.array([ct(D, "08:34:00"), ct(D, "08:35:00")]))
    assert hit.tolist() == [True, False]  # 08:34 has the 08:33 bar; 08:35 needs 08:34: missing, no fill


def test_l17_volumes_and_id_uniformity() -> None:
    ax = cal.Axis.for_dates([date(2021, 8, 3), D])
    rows = [(ct(D, f"07:{m:02d}:00"), 5, 1, m) for m in range(30, 45)]  # 07:30..07:44, volume = minute
    rows += [(ct(D, f"08:{m:02d}:00"), 5 if m < 33 else 6, 1, 100) for m in range(30, 36)]
    b = bb.Bars.of(bars(rows), ax)
    p835 = ax.pos(np.array([ct(D, "08:35:00")]))
    # bars stamped 07:35..07:44 (volumes 35..44) and 08:30..08:34 (5 x 100); 08:35 excluded
    assert b.volume_before(p835, 15)[0] == sum(range(35, 45)) + 500
    assert not b.ids_uniform(p835, 15)[0]  # id 6 from 08:33
    p833 = ax.pos(np.array([ct(D, "08:33:00")]))
    assert b.ids_uniform(p833, 15)[0]  # 08:33's window ends with the 08:32 bar (id 5)
