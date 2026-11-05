"""data36 loaders: P1.2 record drops on synthetic records (LT9 unit part), ordering (LT4), cutoff
truncation (LT1 input, rule B for bars), guard use (LT6), and the DBN decoding without the databento
package checked against databento_dbn's own decoder (counts and equality only; no outcome)."""

from __future__ import annotations

import struct
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pytest

PIPELINE = Path(__file__).resolve().parents[1]
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import data36 as d  # noqa: E402
import databento_dbn as dbn  # noqa: E402
import guard36 as g  # noqa: E402
import zstandard  # noqa: E402

NS = g.NS
DAY = date(2022, 3, 14)  # Monday after the DST start
FRONT = 777
T0 = g.SEAL_END_NS + 10 * 86_400 * NS


def _utc(y: int, mo: int, dd: int, h: int, mi: int = 0) -> int:
    return int(datetime(y, mo, dd, h, mi, tzinfo=UTC).timestamp()) * NS


def _records(n: int) -> np.ndarray:
    arr = np.zeros(n, dtype=d.MBP1_SPLIT)
    arr["ts_recv"] = T0 + np.arange(n, dtype=np.int64) * NS
    arr["ts_event"] = arr["ts_recv"] - 1000
    arr["instrument_id"] = FRONT
    arr["flags"] = d.F_LAST
    arr["sequence"] = np.arange(n)
    return arr


# ------------------------------------------------------------------ LT9: drop rules (synthetic)
# ----
def test_rule1_drops_snapshot_and_bad_ts_recv_records() -> None:
    arr = _records(5)
    arr["flags"][1] = d.F_SNAPSHOT
    arr["flags"][2] = d.F_BAD_TS_RECV | d.F_LAST
    arr["flags"][3] = d.F_SNAPSHOT | d.F_BAD_TS_RECV
    arr["flags"][4] = d.F_MAYBE_BAD_BOOK | d.F_LAST  # not a drop flag
    kept, c = d.drop_records(arr, DAY, front=FRONT)
    assert kept["sequence"].tolist() == [0, 4]
    assert (c["rule1"], c["rule1_snapshot"], c["rule1_bad_ts_recv"]) == (3, 2, 2)
    assert (c["rule2"], c["rule3"], c["total"], c["kept"], c["records"]) == (0, 0, 3, 2, 5)


def test_rule2_drops_early_ts_event_and_deltas_above_one_day() -> None:
    arr = _records(6)
    arr["ts_event"][0] = g.SEAL_END_NS - 1  # before 2020-11-30T22:00Z: dropped
    arr["ts_event"][1] = g.SEAL_END_NS  # at the bound (with a 1 h delta): kept
    arr["ts_recv"][1] = g.SEAL_END_NS + 3600 * NS
    arr["ts_event"][2] = arr["ts_recv"][2] - 86_400 * NS  # exactly 86,400 s: kept ("above")
    arr["ts_event"][3] = arr["ts_recv"][3] - 86_400 * NS - 1  # above: dropped
    arr["ts_event"][4] = -1  # an undefined uint64 ts_event read as int64: dropped
    arr["ts_event"][5] = arr["ts_recv"][5] + 5 * NS  # ts_event after ts_recv: kept
    kept, c = d.drop_records(arr, DAY, front=FRONT)
    assert kept["sequence"].tolist() == [1, 2, 5]
    assert c["rule2"] == 3 and c["rule2_ts_event_before_seal_end"] == 2
    assert c["rule2_delta_over_86400s"] == 3  # records 3, 4 and 0 (0 and -1 lie > 1 day back)
    assert (c["rule1"], c["rule3"], c["total"]) == (0, 0, 3)


def test_rule3_drops_records_of_another_instrument() -> None:
    arr = _records(4)
    arr["instrument_id"][[1, 3]] = FRONT + 1
    kept, c = d.drop_records(arr, DAY, front=FRONT)
    assert kept["sequence"].tolist() == [0, 2]
    assert (c["rule3"], c["total"], c["kept"]) == (2, 2, 2)


def test_overlaps_count_under_each_rule_and_once_in_the_total() -> None:
    arr = _records(8)
    arr["flags"][0] = d.F_SNAPSHOT | d.F_BAD_TS_RECV  # 1
    arr["flags"][1] = d.F_SNAPSHOT  # 1 and 2
    arr["ts_event"][1] = g.SEAL_END_NS - 5
    arr["flags"][2] = d.F_BAD_TS_RECV  # 1 and 3
    arr["instrument_id"][2] = 1
    arr["ts_event"][3] = 0  # 2 and 3
    arr["instrument_id"][3] = 2
    arr["flags"][4] = d.F_SNAPSHOT  # 1, 2 and 3
    arr["ts_event"][4] = g.SEAL_END_NS - 5
    arr["instrument_id"][4] = 3
    kept, c = d.drop_records(arr, DAY, front=FRONT)
    assert kept["sequence"].tolist() == [5, 6, 7]
    assert (c["rule1"], c["rule2"], c["rule3"]) == (4, 3, 3)
    assert (c["rule1_and_rule2"], c["rule1_and_rule3"], c["rule2_and_rule3"]) == (2, 2, 2)
    assert c["rule1_and_rule2_and_rule3"] == 1
    assert c["total"] == 5 and c["kept"] == 3
    assert tuple(c) == d.DROP_KEYS


def test_drops_keep_order_and_fields_and_do_not_mutate_the_input() -> None:
    arr = _records(6)
    arr["instrument_id"][2] = 5
    before = arr.copy()
    kept, _ = d.drop_records(arr, DAY, front=FRONT)
    assert np.array_equal(arr, before)
    assert np.array_equal(kept, np.delete(before, 2))


def test_drop_records_without_front_uses_cal36_zl_front() -> None:
    import cal36

    arr = _records(3)
    arr["instrument_id"] = [cal36.zl_front(DAY), 1, cal36.zl_front(DAY)]
    kept, c = d.drop_records(arr, DAY)
    assert c["rule3"] == 1 and len(kept) == 2


# ------------------------------------------------------------------ helpers (synthetic) ----
def test_window_is_dst_aware() -> None:
    assert d.window("2022-03-14") == (_utc(2022, 3, 13, 21), _utc(2022, 3, 14, 21))
    assert d.window("2022-01-14") == (_utc(2022, 1, 13, 22), _utc(2022, 1, 14, 22))
    assert d.window("2022-11-07") == (_utc(2022, 11, 6, 22), _utc(2022, 11, 7, 22))


def test_truncate_keeps_keys_at_or_before_cutoff() -> None:
    arr = np.zeros(5, dtype=d.BAR_DTYPE)
    arr["ts_event"] = [10, 20, 20, 30, 40]
    assert len(d.truncate(arr, None, key="ts_event")) == 5
    assert d.truncate(arr, 20, key="ts_event")["ts_event"].tolist() == [10, 20, 20]
    assert len(d.truncate(arr, 9, key="ts_event")) == 0


def test_order_uses_ts_recv_and_is_stable() -> None:
    arr = _records(4)
    arr["ts_recv"] = [10, 30, 20, 30]
    arr["ts_event"] = [5, 1, 99, 2]
    d.ORDER_LOG.clear()
    out = d._in_order(arr, "ts_recv", "TEST", DAY)
    assert out["sequence"].tolist() == [0, 2, 1, 3]
    assert {f"TEST {DAY}": 1} == d.ORDER_LOG
    d.ORDER_LOG.clear()
    assert d._in_order(out, "ts_recv", "TEST", DAY) is out and d.ORDER_LOG == {}


# ------------------------------------------------------------------ guard ----
def test_loaders_refuse_sealed_and_post_cutoff_dates() -> None:
    with pytest.raises(g.GuardRefused, match="soy test window"):
        d.load_zl_raw("2020-11-30")
    with pytest.raises(g.GuardRefused, match="soy test window"):
        d.load_bars_raw("ZS", "2019-03-05")
    with pytest.raises(g.GuardRefused, match="on or after 2024-03-01"):
        d.load_zl("2024-03-01")
    with pytest.raises(g.GuardRefused, match="on or after 2024-03-01"):
        d.load_bars_raw("ZM", "2024-03-01")
    with pytest.raises(ValueError, match="root"):
        d.load_bars_raw("CL", DAY)


# ------------------------------------------------------------------ real data (counts only) ----
def test_load_zl_raw_order_window_count_and_cutoff() -> None:
    arr = d.load_zl_raw(DAY)
    lo, hi = d.window(DAY)
    assert arr.dtype == d.MBP1_SPLIT and len(arr) > 0
    assert d.ts_recv_decreases(arr["ts_recv"]) == 0
    assert int(arr["ts_recv"][0]) >= lo and int(arr["ts_recv"][-1]) < hi
    cut = lo + 17 * 3600 * NS
    part = d.load_zl_raw(DAY, cutoff_ns=cut)
    assert len(part) == int(np.count_nonzero(arr["ts_recv"] <= cut))
    assert np.array_equal(part, arr[: len(part)])
    kept, c = d.load_zl(DAY)
    assert c["records"] == len(arr) and c["kept"] == len(kept)


def test_first_date_and_a_non_front_date() -> None:
    first = d.load_zl_raw("2020-12-01")
    assert int(first["ts_recv"].min()) >= g.SEAL_END_NS
    _, c = d.load_zl("2021-04-07")  # DF34 section 5: non-front records on this date
    assert c["rule3"] > 0


def test_load_bars_raw_window_order_and_rule_b_cutoff() -> None:
    for root in d.BAR_ROOTS:
        bars = d.load_bars_raw(root, DAY)
        lo, hi = d.window(DAY)
        assert bars.dtype == d.BAR_DTYPE and len(bars) > 0
        assert int(bars["ts_event"][0]) >= lo and int(bars["ts_event"][-1]) < hi
        assert d.ts_recv_decreases(bars["ts_event"]) == 0
        t = d._ct_ns(DAY, datetime.strptime("10:00:30", "%H:%M:%S").time())
        part = d.load_bars_raw(root, DAY, cutoff_ns=t)
        assert len(part) == int(np.count_nonzero(bars["ts_event"] <= t - 60 * NS))
        assert int(part["ts_event"][-1]) <= t - 60 * NS
    first = d.load_bars_raw("ZL", "2020-12-01")
    assert int(first["ts_event"][0]) >= _utc(2020, 12, 1, 0)


def test_bar_month_spanning_dates_take_the_previous_file() -> None:
    """2021-03-01's window starts 2021-02-28 22:00Z: both monthly files are consulted."""
    bars = d.load_bars_raw("ZS", "2021-03-01")
    lo, hi = d.window("2021-03-01")
    assert len(bars) > 0 and int(bars["ts_event"][0]) >= lo and int(bars["ts_event"][-1]) < hi


def _raw_dbn(path: Path) -> tuple[bytes, int]:
    with path.open("rb") as fh:
        raw = zstandard.ZstdDecompressor().stream_reader(fh).read()
    return raw, 8 + struct.unpack("<I", raw[4:8])[0]


def test_bar_decoding_equals_databento_dbn_decoder() -> None:
    month, path, _ = g.bar_files("ZM")[14]
    raw, start = _raw_dbn(g.check_path(path))
    dec = dbn.DBNDecoder()
    dec.write(raw)
    recs = dec.decode()[1:]
    mine = d._bar_month("ZM", month)
    assert len(recs) == len(mine) > 0
    for r, m in zip(recs[::97], mine[::97], strict=True):
        assert (r.ts_event, r.instrument_id, r.open, r.high, r.low, r.close, r.volume) == tuple(
            int(m[f]) for f in d.BAR_DTYPE.names
        )


def test_definition_decoding_equals_databento_dbn_decoder() -> None:
    f = g.source_entries("Z4")[7]
    raw, start = _raw_dbn(g.verify_source_sha(f["path"]))
    dec = dbn.DBNDecoder()
    dec.write(raw)
    recs = [r for r in dec.decode()[1:] if r.asset == "ZL"]
    lo, hi = int(recs[0].ts_recv), int(recs[-1].ts_recv)
    mine = d.zl_definitions()
    mine = mine[(mine["ts_recv"] >= lo) & (mine["ts_recv"] <= hi)]
    assert len(mine) == len(recs) > 0
    key = sorted(
        (
            int(r.ts_recv),
            int(r.instrument_id),
            int(r.high_limit_price),
            int(r.low_limit_price),
            int(r.expiration),
            int(r.min_price_increment),
            r.raw_symbol,
        )
        for r in recs
    )
    ours = sorted(
        (
            int(m["ts_recv"]),
            int(m["instrument_id"]),
            int(m["high_limit_price"]),
            int(m["low_limit_price"]),
            int(m["expiration"]),
            int(m["min_price_increment"]),
            m["raw_symbol"].decode(),
        )
        for m in mine
    )
    assert key == ours


def test_zl_definitions_sorted_zl_only_truncated_and_read_only() -> None:
    arr = d.zl_definitions()
    assert len(arr) == 641_345
    assert set(np.unique(arr["asset"]).tolist()) == {b"ZL"}
    assert d.ts_recv_decreases(arr["ts_recv"]) == 0
    assert tuple(arr.dtype.names) == d.DEF_FIELDS
    out = arr[arr["instrument_class"] == b"F"]
    assert len(np.unique(out["instrument_id"])) == 52
    cut = int(arr["ts_recv"][len(arr) // 2])
    assert len(d.zl_definitions(cutoff_ns=cut)) == int(np.count_nonzero(arr["ts_recv"] <= cut))
    with pytest.raises(ValueError):
        arr["high_limit_price"][0] = 0
