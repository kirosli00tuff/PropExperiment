"""Implementation B: ohlcv-1m bars of ZS, ZM (and ZL for L1.7 volumes) on the open-time axis.

Protocol v1.1 P0.3: a bar stamped m covers [m, m + 1 min). Rule B (INTERFACE36 2): at time t the last usable
bar of a root is its latest bar stamped <= t - 1 min; a root whose last bar with volume > 0 is stamped earlier
than t - 2 min is stale at t. S(u), M(u) are the closes of the last usable ZS and ZM bars.
- Instants (FA-31: the decision time t itself, sigma's marks, the L1.3 samples): rule B on the wall clock.
- Window sample points (t - j min, j >= 1): the bar is chosen on the open-time axis (positions); its
  staleness is tested on the wall clock at the sample's wall instant (READING R-S3-E02).
- sigma_ZS, sigma_ZM (P0.3): a mark has a usable bar only if the bar stamped one minute before it exists;
  "an interval with a missing bar is skipped, not filled".
- L1.7 volumes: the bars stamped at the open-axis marks t - 15 .. t - 1; a missing bar contributes 0.
Bars stamped in closed time and bars with volume 0 are not used (counted; READING FeatureCoder2-5).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

NS = 1_000_000_000
MIN_NS = 60 * NS


@dataclass
class Bars:
    ts: np.ndarray  # bar start (wall UTC ns), increasing
    iid: np.ndarray
    close: np.ndarray  # int64, 1e-9 price units
    volume: np.ndarray
    pos: np.ndarray  # open-axis position of the bar start
    counts: dict = field(default_factory=dict)

    @classmethod
    def of(cls, arr: np.ndarray, axis) -> Bars:  # noqa: ANN001 - calB36.Axis
        ts = arr["ts_event"].astype(np.int64)
        order = np.argsort(ts, kind="stable")
        arr, ts = arr[order], ts[order]
        vol = arr["volume"].astype(np.int64)
        open_ = axis.is_open(ts) if len(ts) else np.zeros(0, bool)
        keep = open_ & (vol > 0)
        counts = {"bars": int(len(arr)), "bars_closed_time": int((~open_).sum()),
                  "bars_zero_volume": int((vol <= 0).sum()),
                  "bars_dup_stamp": int((np.diff(ts) == 0).sum()) if len(ts) > 1 else 0}
        a = arr[keep]
        t = ts[keep]
        return cls(t, a["instrument_id"].astype(np.int64), a["close"].astype(np.int64),
                   vol[keep], axis.pos(t) if len(t) else np.zeros(0, np.int64), counts)

    # rule B -----------------------------------------------------------------------------------
    def _rule_b(self, keys: np.ndarray, at: np.ndarray, unit: int) -> tuple[np.ndarray, ...]:
        at = np.asarray(at, np.int64)
        k = np.searchsorted(keys, at - unit, side="right") - 1
        kk = np.clip(k, 0, max(len(keys) - 1, 0))
        exists = k >= 0
        if not len(keys):
            z = np.zeros(at.shape, np.int64)
            return z, np.zeros(at.shape, bool), z - 1
        fresh = exists & (keys[kk] >= at - 2 * unit)
        close = np.where(exists, self.close[kk], 0)
        iid = np.where(exists, self.iid[kk], -1)
        return close, fresh, iid

    def at_wall(self, u: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Rule B at wall instants u: (close, usable (exists and not stale), instrument_id)."""
        return self._rule_b(self.ts, u, MIN_NS)

    def at_pos(self, p: np.ndarray, wall: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Rule B at window sample points: open-axis positions p with wall instants ``wall`` (calB36
        Axis.wall(p), READING E33:F01). The bar is the latest at axis position <= p - 1 min (READING
        FeatureCoder2-3 (b)); it is stale when stamped earlier than s - 2 min, s the sample's wall instant
        (READING R-S3-E02: the wall clock replaces the open-axis staleness test). (close, usable, iid)."""
        p = np.asarray(p, np.int64)
        wall = np.asarray(wall, np.int64)
        if p.shape != wall.shape:
            raise ValueError("at_pos: positions and wall instants differ in shape")
        if not len(self.pos):
            z = np.zeros(p.shape, np.int64)
            return z, np.zeros(p.shape, bool), z - 1
        k = np.searchsorted(self.pos, p - MIN_NS, side="right") - 1
        kk = np.clip(k, 0, None)
        exists = k >= 0
        fresh = exists & (self.ts[kk] >= wall - 2 * MIN_NS)  # READING R-S3-E02 (wall-clock staleness)
        return np.where(exists, self.close[kk], 0), fresh, np.where(exists, self.iid[kk], -1)

    def strict_wall(self, m: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """sigma_X marks: the bar stamped exactly m - 1 min (no fill): (close, exists, iid)."""
        m = np.asarray(m, np.int64)
        if not len(self.ts):
            z = np.zeros(m.shape, np.int64)
            return z, np.zeros(m.shape, bool), z - 1
        k = np.searchsorted(self.ts, m - MIN_NS, side="left")
        kk = np.clip(k, 0, len(self.ts) - 1)
        hit = (k < len(self.ts)) & (self.ts[kk] == m - MIN_NS)
        return np.where(hit, self.close[kk], 0), hit, np.where(hit, self.iid[kk], -1)

    def ids_uniform(self, p_end: np.ndarray, n_min: int) -> np.ndarray:
        """True where the bars at positions p_end - n_min min .. p_end - 1 min carry one instrument_id
        (or none): LT11, no window spans two instrument ids of a root."""
        p_end = np.asarray(p_end, np.int64)
        chg = np.concatenate([[0], np.cumsum(np.r_[0, self.iid[1:] != self.iid[:-1]] if len(self.iid)
                                                else np.zeros(0, np.int64))])
        hi = np.searchsorted(self.pos, p_end - MIN_NS, side="right")
        lo = np.searchsorted(self.pos, p_end - n_min * MIN_NS, side="left")
        lo = np.minimum(lo, hi)
        # changes strictly inside the index range [lo, hi): chg counts change markers at k >= 1
        inside = chg[hi] - chg[np.minimum(lo + 1, hi)]
        return inside == 0

    def volume_before(self, p_end: np.ndarray, n_min: int) -> np.ndarray:
        """[quote removed: 18 words]"""
        p_end = np.asarray(p_end, np.int64)
        c = np.concatenate([[0], np.cumsum(self.volume)])
        hi = np.searchsorted(self.pos, p_end - MIN_NS, side="right")
        lo = np.searchsorted(self.pos, p_end - n_min * MIN_NS, side="left")
        return c[hi] - c[np.minimum(lo, hi)]


def sigma_changes(bars: Bars, marks: np.ndarray) -> np.ndarray:
    """P0.3 sigma_ZS / sigma_ZM inputs on one date: the close changes over the 1-minute intervals between
    consecutive wall marks whose two end marks both have a usable bar (the bars stamped one minute before
    each mark exist, same instrument_id: READING FeatureCoder2-4). 1e-9 price units (int64)."""
    close, hit, iid = bars.strict_wall(marks)
    ok = hit[1:] & hit[:-1] & (iid[1:] == iid[:-1])
    return (close[1:] - close[:-1])[ok]
