"""Hand-built ZL MBP-1 tapes (data36.MBP1_SPLIT records) for the E.36 B4 unit tests, and adapters that run both
label implementations on a tape (pipeline A: data36.drop_records -> lab36.replay_mbp1 -> lab36.compute_label;
implementation B: labB36_book.drop_records -> book_updates -> labB36.label_table). Synthetic data only.

Every update is one record carrying F_LAST (a batch of one record) unless the caller passes other flags. Prices are
given in ZL ticks; a side is absent when its price is None (UNDEF_PRICE in the record)."""

from __future__ import annotations

import sys
from datetime import date, datetime, timedelta
from datetime import time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
IMPLB = PIPE.parent / "implB"
for _p in (str(PIPE), str(IMPLB)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36  # noqa: E402,F401  (blocks any later `import databento`)
import data36  # noqa: E402

CT = ZoneInfo("America/Chicago")
NS = 1_000_000_000
MIN = 60 * NS
TICK = 10_000_000  # ZL 0.01 cents/lb in 1e-9 units
UNDEF = int(np.iinfo(np.int64).max)
F_LAST, F_TOB, F_SNAPSHOT, F_MBP, F_BAD_TS_RECV, F_MAYBE_BAD = 128, 64, 32, 16, 8, 4
IID = 4242
D0 = date(2023, 3, 15)  # a CDT Wednesday


def at(h: int, m: int, s: float = 0.0, day: date = D0) -> int:
    """UTC ns of h:m:s CT on day (zoneinfo, DST-aware; independent of both implementations' clocks)."""
    whole = int(s)
    frac_ns = int(round((s - whole) * NS))
    dt = datetime.combine(day, dtime(h, m, whole), tzinfo=CT)
    return int(dt.timestamp()) * NS + frac_ns


def prev_1600(day: date) -> int:
    dt = datetime.combine(day - timedelta(days=1), dtime(16, 0), tzinfo=CT)
    return int(dt.timestamp()) * NS


class Tape:
    def __init__(self, day: date = D0, iid: int = IID) -> None:
        self.day, self.iid, self.rows = day, iid, []

    def rec(self, ts_recv: int, bid: int | None, ask: int | None, *, te: int | None = None, action: str = "A",
            side: str = "B", flags: int = F_LAST, price: int | None = None, size: int = 1, bsz: int = 10,
            asz: int = 10, iid: int | None = None) -> Tape:
        self.rows.append({
            "ts_recv": ts_recv, "ts_event": ts_recv - 1000 if te is None else te, "rtype": 1, "publisher_id": 1,
            "instrument_id": self.iid if iid is None else iid, "action": ord(action), "side": ord(side), "depth": 0,
            "price": UNDEF if (price is None and bid is None) else (bid if price is None else price) * TICK,
            "size": size, "flags": flags, "ts_in_delta": 0, "sequence": len(self.rows),
            "bid_px_00": UNDEF if bid is None else bid * TICK, "ask_px_00": UNDEF if ask is None else ask * TICK,
            "bid_sz_00": bsz if bid is not None else 0, "ask_sz_00": asz if ask is not None else 0,
            "bid_ct_00": 1, "ask_ct_00": 1,
        })
        return self

    def build(self, order: str = "ts_recv") -> np.ndarray:
        arr = np.zeros(len(self.rows), dtype=data36.MBP1_SPLIT)
        for k, r in enumerate(self.rows):
            for f, v in r.items():
                arr[k][f] = v
        return arr[np.argsort(arr[order], kind="stable")]


# ---------------------------------------------------------------- run both label implementations --
def run_a(arr: np.ndarray, label: str, day: date = D0, sigma: float | None = None, iid: int = IID,
          releases: tuple[int, ...] = (), limits_fp: tuple[int, int] | None = None, excluded: bool = False
          ) -> pd.DataFrame:
    import lab36  # noqa: PLC0415

    end = at(13, 20, day=day) - 1
    kept, _ = data36.drop_records(arr, day, front=iid)
    hist = lab36.replay_mbp1(kept, iid, TICK, end_ns=end)
    di = lab36.DayInputs(date=day.isoformat(), t0_ns=at(8, 35, day=day), close_ns=at(13, 13, day=day),
                         session_end_ns=at(13, 20, day=day), releases=releases, limits=limits_fp, tick=TICK,
                         excluded=excluded, sigma_zl=sigma)
    cols, _ = lab36.compute_label(hist, di, label)
    return pd.DataFrame(cols)


def run_b(arr: np.ndarray, label: str, day: date = D0, sigma: float | None = None, iid: int = IID,
          releases: tuple[int, ...] = (), limits_ticks: tuple[int, int] | None = None, excluded: bool = False
          ) -> pd.DataFrame:
    import labB36  # noqa: PLC0415
    import labB36_book as bb  # noqa: PLC0415

    end = at(13, 20, day=day) - 1
    arr = arr[arr["ts_recv"] <= end]  # B's builder loads records with ts_recv < 13:20:00 CT
    kept, _ = bb.drop_records(arr, iid)
    upd, _ = bb.book_updates(kept, TICK)
    ctx = labB36.DayContext(day=day, excluded=excluded, releases_ns=releases, limits=limits_ticks,
                            sigma_ticks=sigma)
    cols, _ = labB36.label_table(upd, ctx, label)
    return pd.DataFrame(cols)


RUNNERS = {"A": run_a, "B": run_b}


def row(df: pd.DataFrame, i: int) -> dict:
    r = df[df["i"] == i]
    assert len(r) == 1, f"row i={i}: {len(r)} rows"
    return {k: r.iloc[0][k] for k in df.columns}
