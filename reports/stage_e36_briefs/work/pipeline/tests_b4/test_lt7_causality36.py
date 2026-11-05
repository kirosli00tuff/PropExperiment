"""LT7 harness (lt7_causality36.py) on a synthetic date: hand-built ZL MBP-1 tape, lab36 label tables, synthetic LOGIT
fold models and feature rows; clean inputs give 0 failures, planted leaks and mismatches are caught."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hb36  # noqa: E402
import lab36  # noqa: E402
import lt7_causality36 as lt7  # noqa: E402
from hb36 import MIN, NS, Tape, at  # noqa: E402

FEATS = ["C_1", "C_2", "C_3"]
D = hb36.D0.isoformat()
CONFIGS = ("E36-LF15L001A", "E36-LT30G2050")


def tape() -> np.ndarray:
    t = Tape().rec(at(8, 0), 1000, 1001)
    rng = np.random.default_rng(11)
    mid = 1000
    for k in range(1, 270):
        u = at(8, 34) + k * MIN + int(rng.integers(5, 55)) * NS
        mid += int(rng.integers(-2, 3))
        t.rec(u, mid, mid + 1)
        if k % 37 == 0:  # an empty ask for 3 s straddling t + L of the next minute: the entry fallback fires
            t.rec(at(8, 35) + k * MIN - NS, mid, None)
            t.rec(at(8, 35) + k * MIN + 2 * NS, mid, mid + 1)
    return t.build()


def day_inputs() -> lab36.DayInputs:
    return lab36.DayInputs(date=D, t0_ns=at(8, 35), close_ns=at(13, 13), session_end_ns=at(13, 20), releases=(),
                           limits=None, tick=hb36.TICK, excluded=False, sigma_zl=4.0)


def label_tables(kept: np.ndarray) -> dict[str, pd.DataFrame]:
    hist = lab36.replay_mbp1(kept, hb36.IID, hb36.TICK, end_ns=at(13, 20) - 1)
    out = {}
    for lab in ("F15", "T30"):
        cols, _ = lab36.compute_label(hist, day_inputs(), lab)
        out[lab] = pd.DataFrame(cols)[["i", "entry_ok", "long_entry_ns", "short_entry_ns"]].set_index("i")
    return out


def features() -> pd.DataFrame:
    rng = np.random.default_rng(3)
    df = pd.DataFrame({"i": np.arange(263), "t_ns": at(8, 35) + np.arange(263) * MIN})
    for c in FEATS:
        df[c] = rng.normal(size=263)
    return df.set_index("i")


def model() -> dict:
    # p(+1) rises and p(-1) falls with C_1: decision = sign(C_1) at entry minutes (mu chosen so EVs cross 0 at 0)
    return {"family": "LOGIT", "classes": [-1, 0, 1], "columns": FEATS, "mean": [0.0] * 3, "sd": [1.0] * 3,
            "coef": [[-4.0, 0.0, 0.0], [0.0, 0.0, 0.0], [4.0, 0.0, 0.0]], "intercept": [0.0, -2.0, 0.0],
            "mu_long": [-1.0, -0.5, 1.0], "mu_short": [1.0, -0.5, -1.0]}


DRAW = [{"draw": k, "date": D, "i": i, "t_ns": at(8, 35) + i * MIN}
        for k, i in enumerate((0, 5, 36, 37, 73, 74, 110, 111, 150, 200, 247, 250, 262))]


def sources(**over) -> lt7.Sources:
    kept = hb36.data36.drop_records(tape(), hb36.D0, front=hb36.IID)[0]
    feats = features()
    tabs = label_tables(kept)
    rows = {x["draw"]: feats.loc[[x["i"]]].copy() for x in DRAW}
    base = dict(day=lambda d: (kept, hb36.IID, hb36.TICK, day_inputs()), prod_features=lambda d: feats,
                lt1_row=lambda k: rows.get(k), label_table=lambda lab, d: tabs[lab], model=lambda cid, k: model(),
                fold=lambda d: 1)
    base.update(over)
    return lt7.Sources(**base)


def test_clean_inputs_pass_and_every_pair_is_counted() -> None:
    res = lt7.run_lt7(DRAW, sources(), CONFIGS)
    assert res["failures"] == 0 and not res["missing_inputs"]
    assert res["draws"] == len(DRAW)
    f15, t30 = res["per_config"]["E36-LF15L001A"], res["per_config"]["E36-LT30G2050"]
    assert sum(f15.values()) == len(DRAW) and f15["usable"] == len(DRAW)
    assert t30["not_in_grid"] == 2 and t30["usable"] == len(DRAW) - 2  # i = 250, 262 > 247
    assert res["checks"] == 2 * len(DRAW) - 2 and res["decided_trades"] > 5
    assert res["both_side_fill_checks"] == 2 * (2 * len(DRAW) - 2)
    assert res["fill_vs_table_checks"] > 0


def test_fallback_fills_are_exercised() -> None:
    kept = hb36.data36.drop_records(tape(), hb36.D0, front=hb36.IID)[0]
    hist = lab36.replay_mbp1(kept, hb36.IID, hb36.TICK, end_ns=at(13, 20) - 1)
    ef = lab36.entry_fill(hist, "FH", 15, at(8, 35) + 37 * MIN, lab36.LONG)
    assert ef.made and ef.flags & lab36.FLAG_ENTRY_FALLBACK and ef.fill_ns == at(8, 35) + 37 * MIN + 2 * NS


def test_planted_feature_leak_flips_a_decision() -> None:
    feats = features()
    rows = {x["draw"]: feats.loc[[x["i"]]].copy() for x in DRAW}
    rows[1].loc[5, "C_1"] = -10.0 * np.sign(float(feats.loc[5, "C_1"]))  # the rebuilt row differs at draw 1
    res = lt7.run_lt7(DRAW, sources(lt1_row=lambda k: rows.get(k)), CONFIGS)
    assert res["decision_mismatch"] == ["E36-LF15L001A 2023-03-15 i=5", "E36-LT30G2050 2023-03-15 i=5"]


def test_planted_table_errors_are_caught() -> None:
    kept = hb36.data36.drop_records(tape(), hb36.D0, front=hb36.IID)[0]
    tabs = label_tables(kept)
    tabs["F15"].loc[0, "entry_ok"] = not bool(tabs["F15"].loc[0, "entry_ok"])
    tabs["F15"].loc[73, "long_entry_ns"] += 1
    res = lt7.run_lt7(DRAW, sources(label_table=lambda lab, d: tabs[lab]), CONFIGS)
    assert res["entry_ok_mismatch"] == ["2023-03-15 i=0 F15"]
    assert "2023-03-15 i=73 F15 long" in res["fill_vs_table_mismatch"]


def test_planted_look_ahead_fill_is_caught(monkeypatch: pytest.MonkeyPatch) -> None:
    real = lab36.entry_fill

    def leaky(hist, kind, h, t, side):  # peeks 29 s past t + L: changes the fill where the book moves in between
        ef = real(hist, kind, h, t, side)
        k = hist.asof(t + 30 * NS)
        if ef.made and k > ef.k:
            return lab36.EntryFill(True, ef.fill_ns, k, int((hist.ask if side == lab36.LONG else hist.bid)[k]),
                                   ef.flags)
        return ef

    src = sources()  # production label tables built with the honest fill first
    monkeypatch.setattr(lab36, "entry_fill", leaky)
    res = lt7.run_lt7(DRAW, src, CONFIGS)
    assert len(res["both_side_fill_mismatch"]) >= 4  # draws whose book moves inside (t + L, t + 30 s]
    assert res["fill_mismatch"] or res["decided_trades"] == 0


def test_missing_inputs_are_counted() -> None:
    res = lt7.run_lt7(DRAW, sources(lt1_row=lambda k: None if k == 3 else features().loc[[DRAW[k]["i"]]]),
                      CONFIGS)
    assert res["per_config"]["E36-LF15L001A"]["no_lt1_rebuild"] == 1 and res["draws"] == len(DRAW) - 1
    res2 = lt7.run_lt7(DRAW, sources(prod_features=lambda d: None), CONFIGS)
    assert res2["per_config"]["E36-LT30G2050"]["no_production_features"] == len(DRAW) and res2["checks"] == 0


def test_label_of() -> None:
    assert lt7.label_of("E36-LF15L001A") == "F15" and lt7.label_of("E36-CT30G3200") == "T30"
    with pytest.raises(ValueError):
        lt7.label_of("E33-S5F15L001A")
    assert len(lt7.CONFIGS) == 20 and lt7.CONFIGS[0] == "E36-LF15L001A" and lt7.CONFIGS[-1] == "E36-LT30G3200"
