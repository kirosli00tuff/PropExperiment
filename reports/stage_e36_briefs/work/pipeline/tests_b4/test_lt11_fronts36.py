"""LT11 checker (lt11_fronts36.py) on a synthetic 8-date store with planted front, segment and fit-sample faults."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lt11_fronts36 as lt  # noqa: E402

MIN = lt.MIN
DATES = [f"2023-05-{d:02d}" for d in (1, 2, 3, 4, 5, 8, 9, 10)]
T0 = {d: 1_682_948_100_000_000_000 + k * 86_400_000_000_000 for k, d in enumerate(DATES)}  # 08:35 CT stand-ins
BAR_DT = np.dtype([("ts_event", "<i8"), ("instrument_id", "<u4"), ("volume", "<i8")])
F09 = list(lt.SPECS)


def bars_for(d: str, root: str, switch_at: int | None = None, gap: tuple[int, int] | None = None) -> np.ndarray:
    """One bar a minute from 06:00 to 13:20 CT stand-in times; ids 100 (ZL), 200 (ZS), 300 (ZM); on a switch the
    id becomes +1 from minute offset switch_at (relative to 08:35); gap = (from, to) offsets without bars."""
    base = {"ZL": 100, "ZS": 200, "ZM": 300}[root]
    offs = np.arange(-155, 285)
    if gap is not None:
        offs = offs[(offs < gap[0]) | (offs >= gap[1])]
    arr = np.zeros(len(offs), dtype=BAR_DT)
    arr["ts_event"] = T0[d] + offs * MIN
    arr["instrument_id"] = base + (0 if switch_at is None else (offs >= switch_at).astype(int))
    arr["volume"] = 5
    return arr


def frame(d: str, value: float = 0.5, flag: float = 1.0) -> pd.DataFrame:
    i = np.arange(263)
    df = pd.DataFrame({"date": d, "i": i, "t_ns": T0[d] + i * MIN})
    for c in F09:
        df[c] = value
    df["C_11"] = flag
    df["C_12"] = flag
    return df


def env(days: dict, feats: dict, bars: dict, excluded: set[str]) -> lt.Env:
    return lt.Env(trade_dates=DATES, oof=DATES[2:], day=lambda d: days.get(d), features=lambda d: feats.get(d),
                  bars=lambda r, d: bars[(r, d)], excluded=lambda d: d in excluded)


def clean_setup() -> tuple[dict, dict, dict, set[str]]:
    days, feats, bars = {}, {}, {}
    for k, d in enumerate(DATES):
        seg = 0 if k < 5 else 1  # ZL front changes on DATES[5]
        zl = 7 if k < 5 else 8
        n_prior = k if k < 5 else k - 5
        l13 = {"a": 1.0, "b_S": 0.1, "b_M": 0.2, "sd_e": 3.0, "n_dates": min(10, n_prior)} if n_prior >= 3 else None
        days[d] = {"segment": seg, "fronts": {"ZL": zl, "ZS": [200], "ZM": [300]}, "l13": l13, "sigma_zl": 5.0}
        flagged = l13 is not None
        feats[d] = frame(d, value=0.5 if flagged else 0.0, flag=1.0 if flagged else 0.0)
        for r in ("ZL", "ZS", "ZM"):
            bars[(r, d)] = bars_for(d, r)
    return days, feats, bars, {DATES[5], DATES[6]}


def test_clean_store_has_no_violation_and_reports_shares() -> None:
    days, feats, bars, excl = clean_setup()
    res = lt.run_lt11(env(days, feats, bars, excl))
    assert res["violations"] == 0, {k: res[k] for k in ("viol_window", "viol_l13", "viol_segment", "viol_roll")}
    assert res["zl_front_changes"] == [DATES[5]]
    # OOF = DATES[2:]: l13 null on DATES[2] (2 prior dates), DATES[5], DATES[6], DATES[7] (0, 1, 2 prior)
    assert res["flag0_dates"]["F09c"] == 4 and res["flag0_rows"]["F09c"]["l13_null"] == 4 * 263
    assert res["shares"]["F09p"]["dates_flag0_all_rows"] == 4 / 6


def test_multi_id_window_must_be_invalid() -> None:
    days, feats, bars, excl = clean_setup()
    d = DATES[3]
    bars[("ZS", d)] = bars_for(d, "ZS", switch_at=100)  # ZS id changes at 08:35 + 100 min
    days[d]["fronts"]["ZS"] = [200, 201]
    days[d]["segment"] = 9  # its own segment (a front change starts one)
    days[d]["l13"] = None
    feats[d] = frame(d, value=0.0, flag=0.0)
    nxt = DATES[4]  # the next date trades the new ZS id: another segment, too few fit dates
    bars[("ZS", nxt)] = bars_for(nxt, "ZS", switch_at=-1000)
    days[nxt].update({"segment": 10, "l13": None, "fronts": {"ZL": 7, "ZS": [201], "ZM": [300]}})
    feats[nxt] = frame(nxt, value=0.0, flag=0.0)
    res = lt.run_lt11(env(days, feats, bars, excl))
    assert res["violations"] == 0, {k: res[k] for k in ("viol_window", "viol_l13", "viol_segment", "viol_roll")}
    f = frame(d, value=0.5, flag=1.0)  # now leave L2_1 (ZS, k = 5) valid across the switch
    days[d]["l13"] = {"a": 1.0, "b_S": 0.1, "b_M": 0.2, "sd_e": 3.0, "n_dates": 0}
    feats[d] = f
    res = lt.run_lt11(env(days, feats, bars, excl))
    # n_dates 0 is a fit-sample violation; L2_1 at i = 101..105 uses bars of both ids: S(t) the 201 bar stamped
    # t - 1 >= 100, S(t - 5) the 200 bar stamped <= t - 6 <= 99
    assert any("l13 n_dates 0" in v for v in res["viol_l13"])
    bad_l21 = sorted(int(v.split("i=")[1].split()[0]) for v in res["viol_window"] if v.endswith("L2_1"))
    assert bad_l21 == list(range(101, 106))
    assert any(v.endswith("L1_2") for v in res["viol_window"]) and any(v.endswith("C_12") for v in res["viol_window"])
    assert not any(v.endswith("L2_4") for v in res["viol_window"])  # ZM-only feature: one id


def test_l13_null_needs_zero_dependents_and_flags() -> None:
    days, feats, bars, excl = clean_setup()
    d = DATES[4]
    days[d]["l13"] = None
    res = lt.run_lt11(env(days, feats, bars, excl))
    assert {v.split(": ")[1] for v in res["viol_l13"] if v.startswith(d)} == {
        "l13 null but L1_3 nonzero", "l13 null but L2_7 nonzero", "l13 null but L2_8 nonzero",
        "l13 null but L2_9 nonzero", "l13 null but C_11 nonzero", "l13 null but C_12 nonzero"}


def test_fit_sample_longer_than_the_segment() -> None:
    days, feats, bars, excl = clean_setup()
    days[DATES[3]]["l13"]["n_dates"] = 5  # only 3 prior dates in segment 0
    res = lt.run_lt11(env(days, feats, bars, excl))
    assert res["viol_l13"] == [f"{DATES[3]}: l13 n_dates 5 with 3 prior dates in the segment"]


def test_segment_must_break_and_roll_must_be_excluded() -> None:
    days, feats, bars, excl = clean_setup()
    days[DATES[5]]["segment"] = 0  # the ZL front change stays inside segment 0
    res = lt.run_lt11(env(days, feats, bars, set()))  # and neither the change date nor the next is excluded
    assert len(res["viol_segment"]) == 1 and DATES[5] in res["viol_segment"][0]
    assert sorted(v.split(":")[0] for v in res["viol_roll"]) == [DATES[5], DATES[6]]


def test_stale_cause_is_attributed() -> None:
    days, feats, bars, excl = clean_setup()
    d = DATES[4]
    bars[("ZM", d)] = bars_for(d, "ZM", gap=(50, 60))  # no ZM bar stamped 08:35+50 .. +59
    f = frame(d)
    stale_rows = [i for i in range(263) if all(not (i - 2 <= m <= i - 1) for m in range(-155, 285)
                                               if not 50 <= m < 60)]
    f.loc[f["i"].isin(stale_rows), "C_11"] = 0.0
    feats[d] = f
    res = lt.run_lt11(env(days, feats, bars, excl))
    assert res["violations"] == 0
    assert res["flag0_rows"]["F09c"]["stale"] == len(stale_rows) == 9  # t - 1, t - 2 both in the gap: i = 52..60


def test_ids_used_and_stale_at_helpers() -> None:
    ts = np.array([0, MIN, 2 * MIN, 5 * MIN], dtype=np.int64)
    iid = np.array([1, 1, 2, 2])
    t = 6 * MIN
    assert lt.ids_used(ts, iid, t, 0) == {2}  # latest bar stamped <= t - 1 min
    assert lt.ids_used(ts, iid, t, 3) == {2}  # latest stamped <= t - 4 min is the 2-min bar
    assert lt.ids_used(ts, iid, t, 4) == {1, 2}  # latest stamped <= t - 5 min is the 1-min bar
    assert lt.ids_used(ts, iid, t, "v15") == {1, 2}
    vol = np.array([1, 1, 1, 0])
    assert lt.stale_at(ts, vol, t)  # last bar with volume is at 2 min < t - 2 min
    assert not lt.stale_at(ts, np.array([1, 1, 1, 1]), t)
