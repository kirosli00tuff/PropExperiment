"""More hand cases: C.8/C.9 on a P3.6 release date, C.10 on a Monday and after a closure, and the F10
normalisations F10.4-F10.6, F10.10, F10.11, F10.12 (sign kept by abs(median))."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import calB36 as cal  # noqa: E402
import featB36 as feat  # noqa: E402

N = feat.N_ROWS


def test_release_flags_and_monday_closure_flags() -> None:
    assert cal.releases(date(2021, 8, 12))  # USDA WASDE 2021-08-12 at 11:00 CT
    assert not cal.releases(date(2021, 8, 4))
    raw = {"m_ok": np.zeros(279, bool), "m_spread": np.zeros(279, np.int64), "m_depth": np.zeros(279, np.int64),
           "v15": np.zeros(279, np.int64), "v15_ok": np.zeros(279, bool), "expiration": -1,
           "m_open": np.ones(279, bool)}  # READING R-S5-A4 (day-raw key since FixCoderB2)
    t = feat.Table(N)
    feat.family_c(t, date(2021, 8, 12), raw, {}, None)
    assert t.val["C_8"].tolist() == [1.0] * N
    assert t.val["C_9"][174] == 0.0 and t.val["C_9"][175] == 1.0  # 11:30 = 08:35 + 175 min
    assert not t.ok["C_7"].any() and not t.ok["C_6"].any()  # no definition, no sigma: invalid
    t2 = feat.Table(N)
    feat.family_c(t2, date(2021, 8, 9), raw, {}, None)  # a Monday
    assert t2.val["C_10"][0] == 1.0
    t3 = feat.Table(N)
    feat.family_c(t3, date(2021, 11, 26), raw, {}, None)  # Friday after Thanksgiving (full closure)
    assert t3.val["C_10"][0] == 1.0
    t4 = feat.Table(N)
    feat.family_c(t4, date(2021, 11, 24), raw, {}, None)  # an ordinary Wednesday
    assert t4.val["C_10"][0] == 0.0


def _f10_raw() -> dict:
    z = np.zeros(279, np.int64)
    ok = np.ones(279, bool)
    raw = {f"ofi{k}": z.copy() for k in (5, 15, 30)}
    raw.update({f"ofi_ok{k}": ok for k in (5, 15, 30)})
    for k in (5, 15, 30):
        raw[f"tib{k}"], raw[f"tis{k}"], raw[f"ti_ok{k}"] = z.copy(), z.copy(), ok
    raw.update(qi1s=np.zeros(279), qi1s_ok=ok, qibar5=np.zeros(279), qibar_ok=ok, cb5=z.copy(), ca5=z.copy(),
               cr_ok=ok, swb15=z.copy(), sws15=z.copy(), sw_ok=ok, rfb15=z.copy(), rfa15=z.copy(), rf_ok=ok,
               lam_slope=np.zeros(279), lam_ok=ok)
    return raw


def test_f10_normalisations_by_hand() -> None:
    raw = _f10_raw()
    raw["tib15"][3], raw["tis15"][3] = 6, 2                   # TI15 = (6 - 2)/8 = 0.5
    raw["swb15"][3], raw["sws15"][3] = 4, 1                   # SW15 = 3/sbar = 3/2 = 1.5
    raw["rfb15"][3], raw["rfa15"][3] = 1, 13                  # RF15 = -12/rbar = -12/2 = -6 -> -5
    raw["lam_slope"][3] = -0.3                                # lam60 = -0.3/abs(-0.2) = -1.5 (sign kept)
    raw["ofi30"][3] = 7                                       # OFI30/Obar = 7/3.5 = 2
    ref = {"obar5": 1.0, "obar15": 1.0, "obar30": 3.5, "sbar15": 2.0, "rbar15": 2.0, "lam_med": -0.2}
    t = feat.Table(N)
    feat.family_f10(t, raw, ref)
    assert t.val["F10_5"][3] == 0.5 and t.ok["F10_5"][3] and not t.ok["F10_5"][4]  # B + S = 0 at row 4
    assert t.val["F10_10"][3] == 1.5 and t.val["F10_11"][3] == -5.0
    assert abs(t.val["F10_12"][3] + 1.5) < 1e-15 and t.val["F10_3"][3] == 2.0
    t0 = feat.Table(N)
    feat.family_f10(t0, raw, {"obar5": 0.0, "sbar15": 0.0, "rbar15": None, "lam_med": 0.0})
    for k in ("F10_1", "F10_10", "F10_11", "F10_12"):  # zero or undefined references: invalid
        assert not t0.ok[k].any(), k
