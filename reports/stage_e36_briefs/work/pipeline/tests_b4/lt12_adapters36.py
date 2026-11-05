"""LT12 adapters (A: pipeline/feat36.py; B: implB/bookB36.py) and the coders' hand cases as LT12 providers (synthetic
data only). Written after the lead's note that both feature codes are final (A 2dd55ec363f4, B ff998a905347).

Adapter A runs A's own day path end to end: feat36.stream_day on the records (no bars) over feat36.axis(D), then
feat36.features_day with fixed trailing references (A's test helper values); F10_7 and F10_9 are read at the decision
minute of t (None when invalid). Adapter B calls bookB36: qi1s at t on AsOfStates.every_update, B's production state
set (calB36's axis for is_open), and
batch_removals (calB36's open-interval index); the 5-minute window sum of the per-batch removals over the batches whose
F_LAST record has ts_recv in (t - 5 min, t] is TestCoder glue standing in for dayB36's OpenSums (one open interval).

Coders' cases: FeatureCoder's tests (pipeline/tests/test_feat36.py: test_f10_7_rise_then_fall_second_lt12 lines
620-637, rows copied; _cr5_rows lines 667-679, imported) and FeatureCoder2's tests (implB/tests/test_bookB36_f10.py:
_qi_stream lines 41-50 and the removal cases lines 86-118, rows copied, times shifted onto a trading day). CR5 values
of FeatureCoder2's removal cases are derived from the per-batch hand counts in its comments.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(HERE), str(PIPE), str(IMPLB), str(IMPLB / "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import data36  # noqa: E402
import lt12_cases36 as lc12  # noqa: E402
from hb36 import IID, NS, at  # noqa: E402

MIN = 60 * NS
MS = 1_000_000


def _load(path: Path, name: str):  # noqa: ANN202
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _ct_day(t: int) -> date:
    import pandas as pd  # noqa: PLC0415

    return pd.Timestamp(int(t), tz="UTC").tz_convert("America/Chicago").date()


# ---------------------------------------------------------------- adapter A --
def adapter_a(rec: np.ndarray, t: int, day: date | None = None, front: int | None = None) -> dict:
    import feat36 as F  # noqa: PLC0415

    tf = _load(PIPE / "tests" / "test_feat36.py", "lt12_fc_test_feat36")
    day = day or _ct_day(t)
    front = int(rec["instrument_id"][0]) if front is None else front
    ax = F.axis(day)
    p1, _ = F.stream_day(rec, tf.no_bars(), ax)
    info = tf.info(day=day, zl_front=front)
    vals, oks = F.features_day(p1, info, tf.refs())
    t0 = F.wall_ns(day, 8, 35)
    i = (int(t) - t0) // MIN
    if (int(t) - t0) % MIN or not 0 <= i < vals.shape[0]:
        raise ValueError("t is not a decision minute of D")
    out = {}
    for name in ("F10_7", "F10_9"):
        k = F.FI[name]
        out[name] = float(vals[i, k]) if oks[i, k] else None
    return out


# ---------------------------------------------------------------- adapter B --
def adapter_b(rec: np.ndarray, t: int, day: date | None = None, front: int | None = None) -> dict:
    import bookB36 as bk  # noqa: PLC0415
    import calB36 as cal  # noqa: PLC0415

    day = day or _ct_day(t)
    front = int(rec["instrument_id"][0]) if front is None else front
    prev = cal.previous_trade_date(day)
    axis = cal.Axis.for_dates([prev, day] if prev is not None else [day])
    st = bk.build_stream(rec)
    s = bk.AsOfStates.every_update(st)  # B's production path (dayB36.py:293, R-B3-F1, R-S8-3)
    qv, qok = bk.qi1s(s, np.array([int(t)], dtype=np.int64), axis.is_open, front)
    cb, ca, _ = bk.batch_removals(st, axis.interval_of(st.r_ts))
    end = st.r_ts[st.u_idx]
    m = (end > int(t) - 5 * MIN) & (end <= int(t))
    sb, sa = int(cb[m].sum()), int(ca[m].sum())
    return {"F10_7": float(qv[0]) if bool(qok[0]) else None,
            "F10_9": None if sa + sb == 0 else (sa - sb) / (sa + sb)}


def adapt(fn):  # noqa: ANN001, ANN201
    """Bind a case's day and front: the harness calls adapter(records, t, case)."""
    def call(rec: np.ndarray, t: int, case: lc12.Case | None = None) -> dict:
        return fn(rec, t, None if case is None else case.day, None if case is None else case.front)
    return call


# ---------------------------------------------------------------- the coders' cases --
def featurecoder_cases() -> list[lc12.Case]:
    tf = _load(PIPE / "tests" / "test_feat36.py", "lt12_fc_test_feat36")
    W, R, P, T, MS_ = tf.W, tf.R, tf.P, tf.T, tf.MS
    t = W(9, 5)
    rows = [R(W(8, 31), P, 9, P + 3 * T, 6),
            R(t - 3000 * MS_, P, 5, P + 3 * T, 6),
            R(t - 500 * MS_, P + T, 2, P + 3 * T, 2),
            R(t - 300 * MS_, P + T, 2, P + 3 * T, 7),
            R(t - 200 * MS_, P, 4, P + 3 * T, 7),
            R(t - 100 * MS_, P, 3, P + 3 * T, 7),
            R(W(9, 5, 59, 600 * MS_), P + T, 8, P + 3 * T, 7)]
    qi_rec = tf.recs(rows)
    out = [lc12.Case("fc_f10_7_rise_then_fall_0905", "F10_7", qi_rec, t, 0.2, "test_feat36.py:620-635",
                     tf.DAY, tf.FRONT),
           lc12.Case("fc_f10_7_rise_0906", "F10_7", qi_rec, W(9, 6), -1.0, "test_feat36.py:636-637",
                     tf.DAY, tf.FRONT)]
    for placement in (True, False):
        out.append(lc12.Case(f"fc_f10_9_placement_{'on_t' if placement else 'later'}", "F10_9",
                             tf.recs(tf._cr5_rows(placement)), W(9, 5), -7 / 11, "test_feat36.py:682-694",
                             tf.DAY, tf.FRONT))
    return out


def _b_rows_to_mbp1(rows: list[dict], shift: int) -> np.ndarray:
    import synthB36 as sb  # noqa: PLC0415

    r = sb.rec(rows)
    out = np.zeros(len(r), dtype=data36.MBP1_SPLIT)
    for f in r.dtype.names:
        out[f] = r[f]
    out["ts_recv"] = r["ts_recv"].astype(np.int64) + shift
    out["ts_event"] = r["ts_event"].astype(np.int64) + shift
    out["instrument_id"] = IID
    out["rtype"] = 1
    return out


def featurecoder2_cases() -> list[lc12.Case]:
    S = NS
    t_b = 100 * S
    shift = at(10, 0) - t_b  # B's abstract t = 100 s lands on 10:00:00 CT of D0
    qi_rows = [dict(ts=t_b - 2000 * MS, bid=100, ask=102, bq=10, aq=5),
               dict(ts=t_b - 500 * MS, bid=101, ask=102, bq=3, aq=5),
               dict(ts=t_b - 200 * MS, bid=100, ask=102, bq=8, aq=5),
               dict(ts=t_b - 100 * MS, bid=100, ask=102, bq=6, aq=4),
               dict(ts=t_b + 1000 * MS, bid=None, ask=102, aq=4),
               dict(ts=t_b + 1500 * MS, bid=99, ask=102, bq=4, aq=4)]
    out = [lc12.Case("fc2_qi1s_rise_then_fall", "F10_7", _b_rows_to_mbp1(qi_rows, shift), at(10, 0), 0.2,
                     "test_bookB36_f10.py:41-60 (q = t)")]
    shift2 = at(10, 0) - 4 * S  # records at 1-3 s land on 09:59:57-59; t = 10:00:00
    before = dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5)
    cases = {
        "fc2_cr_on_t": ([before,
                         dict(ts=2 * S, act="T", side="A", px=100, sz=4, bid=100, ask=101, bq=6, aq=5, last=False),
                         dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=4, aq=5)], -1.0),
        "fc2_cr_on_c": ([before,
                         dict(ts=2 * S, act="T", side="A", px=100, sz=4, bid=100, ask=101, bq=10, aq=5, last=False),
                         dict(ts=2 * S, act="C", side="B", px=100, sz=4, bid=100, ask=101, bq=6, aq=5, last=False),
                         dict(ts=2 * S, act="C", side="B", px=100, sz=2, bid=100, ask=101, bq=4, aq=5)], -1.0),
        "fc2_cr_fall_filled_by_a": ([dict(ts=1 * S, bid=100, ask=101, bq=3, aq=5),
                                     dict(ts=2 * S, act="T", side="A", px=100, sz=3, bid=99, ask=101, bq=7, aq=5)],
                                    None),
        "fc2_cr_side_n_fill": ([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                                dict(ts=2 * S, act="T", side="N", px=100, sz=2, bid=100, ask=101, bq=8, aq=5)], None),
        "fc2_cr_side_b_at_bid": ([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                                  dict(ts=2 * S, act="T", side="B", px=100, sz=2, bid=100, ask=101, bq=8, aq=5)],
                                 -1.0),
        "fc2_cr_ask_rose": ([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                             dict(ts=2 * S, act="T", side="B", px=101, sz=1, bid=100, ask=102, bq=10, aq=9)], 1.0),
        "fc2_cr_no_carry": ([dict(ts=1 * S, bid=100, ask=101, bq=10, aq=5),
                             dict(ts=2 * S, act="T", side="A", px=100, sz=3, bid=100, ask=101, bq=10, aq=5),
                             dict(ts=3 * S, act="C", side="B", px=100, sz=3, bid=100, ask=101, bq=7, aq=5)], -1.0),
    }
    for name, (rows, exp) in cases.items():
        out.append(lc12.Case(name, "F10_9", _b_rows_to_mbp1(rows, shift2), at(10, 0), exp,
                             "test_bookB36_f10.py:86-118 (CR5 from the per-batch hand counts)"))
    return out


ADAPTERS = {"A": adapt(adapter_a), "B": adapt(adapter_b), "REF": lambda rec, t, case=None: lc12.ref_adapter(rec, t)}
PROVIDERS = {"TestCoder": lc12.all_cases, "FeatureCoder": featurecoder_cases, "FeatureCoder2": featurecoder2_cases}

