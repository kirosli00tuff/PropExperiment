"""E.36 B4 LT2 span check (protocol v1.1 P4.1 LT1-LT7 "as E.32 P4.1"; E.32 P4.1 LT2: "for every row the span lies
in [08:35, 13:13] on D, on one ZM front, clear of P3.6; no feature window reaches past t. Violations must be 0.",
after P0.4: the ZL front and the ZL MBP-1 book).

Each implementation's label rows are checked against the OTHER implementation's book replay and calendar, so no
check reuses the code it checks: A's tables (pipeline/lab36.py) against implB's labB36_book.book_updates and
labB36_cal; B's tables against lab36.replay_mbp1 (on data36.load_zl's kept records) and cal36. The two calendars and
the two books are also compared with each other (counts).

Checks per kept row (row_ok): grid time (t = 08:35 CT + i min, 0 <= i <= 277 - h); open (t >= 08:35); close (the
whole possible span ends by 13:13: FH [t, t + L + h], TB [t, t + 2L + h], READING E33:R-L10); span inside D's
ts_recv window [D-1 16:00, D 16:00) CT; realised span end (FH exactly t + L + h; TB in (t + L, t + 2L + h]); release
windows (closed [R - 2 min, R + 30 min], READING E33:L20); excluded date (P1.4); every book update with ts_recv in
the closed possible span two-sided and not bad (rule 5 row part, READING E33:L03); M_ZL(t) defined (P3.7); limit band
at t (rule 5, exact rational arithmetic); one ZL front (the table's front id in its _excl file equals the checking
calendar's front; both calendars give the same front); TB: M_ZL(t + L) defined (m0, READING E33:L04); a kept row is
an entry minute. Checks per entry minute (entry_ok): the entry rules on the possible span [t, t + L + h] (P3.6 first
paragraph) and M_ZL(t) defined (READING E33:R-B3-D2). Reverse count (power of the check): removed rows and non-entry
minutes that no LT2 rule explains (expected 0 for FH).

RULES36 rule 4: reads only i, t_ns, entry_ok, row_ok and span_end_ns of the label tables; prints and saves counts of
rows and violations only. The feature part (every feature row's t_ns is 08:35 + i min on its date and its date is D)
runs when feature trees exist; LT1 tests what enters before the cut-off.

Usage (repo root):
  nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/lt2_span36.py --out JSON \
      [--a-labels DIR] [--b-labels DIR] [--labels F15,F30,F60] [--features-a DIR] [--features-b DIR] [--dates b3]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
WORK = PIPE.parent
IMPLB = WORK / "implB"
STAGE = WORK.parent
for _p in (str(PIPE), str(IMPLB)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import guard36 as g  # noqa: E402  (blocks any later `import databento`)

NS = 1_000_000_000
MIN = 60 * NS
L = NS
H = {"F15": 15, "F30": 30, "F60": 60, "T15": 15, "T30": 30}
ROW_RULES = ("grid_time", "open_0835", "close_1313", "outside_trade_date", "span_end_exact_fh", "span_end_range_tb",
             "release_window", "excluded_date", "book_side_or_bad_in_span", "mid_undefined_at_t", "limit_band_at_t",
             "front_mismatch", "tb_m0_undefined", "row_not_entry")
ENTRY_RULES = ("e_open", "e_close", "e_release", "e_excluded", "e_mid_undefined_at_t", "e_limit_band_at_t")
READ_GUARD = g.check_path


@dataclass(frozen=True)
class Book:
    """A checking book in one shape: t (ts_recv, non-decreasing), bid / ask in ZL ticks, both (two sides and not
    bad), mid_ok (both and bid < ask)."""

    t: np.ndarray
    bid: np.ndarray
    ask: np.ndarray
    both: np.ndarray
    mid_ok: np.ndarray

    @classmethod
    def of(cls, t: np.ndarray, bid: np.ndarray, ask: np.ndarray, has_bid: np.ndarray, has_ask: np.ndarray,
           bad: np.ndarray) -> Book:
        t = np.asarray(t, dtype=np.int64)
        if len(t) > 1 and bool(np.any(np.diff(t) < 0)):
            raise ValueError("book times must be non-decreasing")
        both = np.asarray(has_bid, bool) & np.asarray(has_ask, bool) & ~np.asarray(bad, bool)
        bid, ask = np.asarray(bid, np.int64), np.asarray(ask, np.int64)
        return cls(t, bid, ask, both, both & (bid < ask))

    def asof(self, u: int) -> int:
        return int(np.searchsorted(self.t, u, side="right")) - 1

    def mid_defined(self, u: int) -> bool:
        k = self.asof(u)
        return k >= 0 and bool(self.mid_ok[k])

    def any_not_both(self, lo: int, hi: int) -> bool:
        """[quote removed: 20 words]"""
        a = int(np.searchsorted(self.t, lo, side="left"))
        b = int(np.searchsorted(self.t, hi, side="right"))
        return bool(np.any(~self.both[a:b]))


@dataclass(frozen=True)
class Cal:
    """[quote removed: 20 words]"""

    t0: int  # 08:35:00 CT
    close: int  # 13:13:00 CT
    lo: int  # D-1 16:00 CT
    hi: int  # D 16:00 CT
    releases: tuple[int, ...]
    limits: tuple[Fraction, Fraction] | None
    excluded: bool
    front: int | None


def near_limit(book: Book, k: int, limits: tuple[Fraction, Fraction]) -> bool:
    """[quote removed: 26 words]"""
    hl, ll = limits
    c = (hl + ll) / 2
    m = Fraction(int(book.bid[k]) + int(book.ask[k]), 2)
    return m >= hl - c / 50 or m <= ll + c / 50


def release_hit(t: int, end: int, releases: tuple[int, ...]) -> bool:
    return any(t <= r + 30 * MIN and end >= r - 2 * MIN for r in releases)


def possible_end(label: str, t: int) -> int:
    """[quote removed: 21 words]"""
    return t + L + H[label] * MIN + (L if label.startswith("T") else 0)


def row_violations(i: int, t: int, end: int, label: str, cal: Cal, book: Book | None, table_front: int | None,
                   entry_ok: bool) -> list[str]:
    """Rules a kept row breaks (empty when clean)."""
    h = H[label]
    hi = max(possible_end(label, t), end)  # a malformed realised end beyond the possible span stays checked
    v = []
    if t != cal.t0 + i * MIN or not 0 <= i <= 277 - h:
        v.append("grid_time")
    if t < cal.t0:
        v.append("open_0835")
    if hi > cal.close:
        v.append("close_1313")
    if not (cal.lo <= t and hi < cal.hi):
        v.append("outside_trade_date")
    if label.startswith("F") and end != t + L + h * MIN:
        v.append("span_end_exact_fh")
    if label.startswith("T") and not (t + L < end <= t + 2 * L + h * MIN):
        v.append("span_end_range_tb")
    if release_hit(t, hi, cal.releases):
        v.append("release_window")
    if cal.excluded:
        v.append("excluded_date")
    if table_front is None or cal.front is None or int(table_front) != int(cal.front):
        v.append("front_mismatch")
    if not entry_ok:
        v.append("row_not_entry")
    if book is None:
        return v
    if book.any_not_both(t, hi):
        v.append("book_side_or_bad_in_span")
    k = book.asof(t)
    mid_ok = k >= 0 and bool(book.mid_ok[k])
    if not mid_ok:
        v.append("mid_undefined_at_t")
    elif cal.limits is not None and near_limit(book, k, cal.limits):
        v.append("limit_band_at_t")
    if label.startswith("T") and not book.mid_defined(t + L):
        v.append("tb_m0_undefined")
    return v


def entry_violations(t: int, label: str, cal: Cal, book: Book | None) -> list[str]:
    """[quote removed: 20 words]"""
    end = t + L + H[label] * MIN
    v = []
    if t < cal.t0:
        v.append("e_open")
    if end > cal.close:
        v.append("e_close")
    if release_hit(t, end, cal.releases):
        v.append("e_release")
    if cal.excluded:
        v.append("e_excluded")
    if book is None:
        return v
    k = book.asof(t)
    if not (k >= 0 and bool(book.mid_ok[k])):
        v.append("e_mid_undefined_at_t")
    elif cal.limits is not None and near_limit(book, k, cal.limits):
        v.append("e_limit_band_at_t")
    return v


def check_table(df: pd.DataFrame, label: str, cal: Cal, book: Book | None, table_front: int | None) -> dict:
    """Violation counts for one (label, date) table; plus the reverse counts (removed rows / non-entry minutes that
    no rule explains)."""
    rv = dict.fromkeys(ROW_RULES, 0)
    ev = dict.fromkeys(ENTRY_RULES, 0)
    unexplained_removed = unexplained_nonentry = 0
    for i, t, eok, rok, end in zip(df["i"].astype(int).tolist(), df["t_ns"].astype(np.int64).tolist(),
                                   df["entry_ok"].tolist(), df["row_ok"].tolist(),
                                   df["span_end_ns"].astype(np.int64).tolist(), strict=True):
        if rok:
            for r in row_violations(i, t, end, label, cal, book, table_front, bool(eok)):
                rv[r] += 1
        else:
            # as if kept with its whole possible span: some row rule must remove it
            probe = possible_end(label, t) - (L if label.startswith("T") else 0)
            if not row_violations(i, t, probe, label, cal, book, table_front, True):
                unexplained_removed += 1
        if eok:
            for r in entry_violations(t, label, cal, book):
                ev[r] += 1
        elif not entry_violations(t, label, cal, book):
            unexplained_nonentry += 1
    return {"rows": int(df["row_ok"].sum()), "entry_minutes": int(df["entry_ok"].sum()), "grid": len(df),
            "row": rv, "entry": ev, "unexplained_removed": unexplained_removed,
            "unexplained_nonentry": unexplained_nonentry}


# ---------------------------------------------------------------- real inputs --
def cal_a(d: str) -> Cal:
    import cal36  # noqa: PLC0415

    lim = cal36.limits(d)
    tick = int(cal36.tick("ZL"))
    lo, hi = cal36.day_bounds(d)
    return Cal(t0=cal36.ct_ns(d, "08:35:00"), close=cal36.ct_ns(d, "13:13:00"), lo=int(lo), hi=int(hi),
               releases=tuple(int(r) for r in cal36.releases(d)),
               limits=None if lim is None else (Fraction(int(lim[0]), tick), Fraction(int(lim[1]), tick)),
               excluded=bool(cal36.excluded(d)[0]), front=int(cal36.zl_front(d)))


def cal_b(d: str) -> Cal:
    from datetime import time as dtime  # noqa: PLC0415

    import labB36  # noqa: PLC0415
    import labB36_cal as bc  # noqa: PLC0415

    day = date.fromisoformat(d)
    front = bc.zl_front(day)
    lim, _ = bc.limits(day, int(front)) if front is not None else (None, "")
    rel, _ = bc.releases()
    return Cal(t0=labB36.ct_ns(day, dtime(8, 35)), close=labB36.ct_ns(day, dtime(13, 13)),
               lo=_prev_day_1600(day), hi=labB36.ct_ns(day, dtime(16, 0)),
               releases=tuple(int(r) for r in rel.get(day, ())),
               limits=None if lim is None else (Fraction(int(lim[0])), Fraction(int(lim[1]))),
               excluded=day in bc.exclusions(), front=None if front is None else int(front))


def _prev_day_1600(day: date) -> int:
    """D-1 16:00 CT in UTC ns by zoneinfo (DST-aware; independent of both calendars)."""
    from datetime import datetime, timedelta  # noqa: PLC0415
    from zoneinfo import ZoneInfo  # noqa: PLC0415

    dt = datetime.combine(day - timedelta(days=1), datetime.min.time().replace(hour=16), tzinfo=ZoneInfo(
        "America/Chicago"))
    return int(dt.timestamp()) * NS


def books(d: str, front_a: int, front_b: int) -> dict[str, Book]:
    """[quote removed: 16 words]"""
    import cal36  # noqa: PLC0415
    import data36  # noqa: PLC0415
    import lab36  # noqa: PLC0415
    import labB36_book as bb  # noqa: PLC0415
    import labB36_cal as bc  # noqa: PLC0415

    cutoff = cal36.ct_ns(d, "13:20:00") - 1
    kept_a, _ = data36.load_zl(d, cutoff_ns=cutoff)
    ha = lab36.replay_mbp1(kept_a, front_a, int(cal36.tick("ZL")), end_ns=cutoff)
    del kept_a
    raw = data36.load_zl_raw(d, cutoff_ns=cutoff)
    kept_b, _ = bb.drop_records(raw, front_b)
    ub, _ = bb.book_updates(kept_b, bc.zl_tick()[0])
    del raw, kept_b
    a = Book.of(ha.t, ha.bid, ha.ask, ha.bid != lab36.NO_PX, ha.ask != lab36.NO_PX, ~ha.good)
    b = Book.of(ub.t, ub.bid, ub.ask, ub.has_bid, ub.has_ask, ub.bad)
    return {"A": a, "B": b}


def book_agreement(a: Book, b: Book) -> dict[str, int]:
    same_n = len(a.t) == len(b.t)
    out = {"updates_A": len(a.t), "updates_B": len(b.t), "same_length": int(same_n)}
    if same_n:
        out["t_diff"] = int(np.count_nonzero(a.t != b.t))
        out["both_diff"] = int(np.count_nonzero(a.both != b.both))
        both = a.both & b.both
        out["px_diff_where_both"] = int(np.count_nonzero(both & ((a.bid != b.bid) | (a.ask != b.ask))))
    return out


def cal_agreement(ca: Cal, cb_: Cal) -> list[str]:
    return [f for f in ("t0", "close", "lo", "hi", "releases", "limits", "excluded", "front")
            if getattr(ca, f) != getattr(cb_, f)]


def _front_of(excl_path: Path) -> int | None:
    if not excl_path.exists():
        return None
    with open(READ_GUARD(excl_path), encoding="utf-8") as fh:
        e = json.load(fh)
    v = e.get("front_iid", e.get("front_instrument_id"))
    return None if v is None else int(v)


def feature_times(root: Path, dates: list[str]) -> dict[str, int]:
    import cal36  # noqa: PLC0415

    res = {"rows": 0, "bad_t_ns": 0, "dates": 0}
    for d in dates:
        p = root / f"{d}.parquet"
        if not p.exists():
            continue
        df = pd.read_parquet(READ_GUARD(p), columns=["date", "i", "t_ns"])
        t0 = cal36.ct_ns(d, "08:35:00")
        res["rows"] += len(df)
        res["dates"] += 1
        bad = (df["t_ns"].astype(np.int64) != t0 + df["i"].astype(np.int64) * MIN) | (df["date"].astype(str) != d)
        res["bad_t_ns"] += int(bad.sum())
    return res


def run(a_root: Path | None, b_root: Path | None, dates: list[str], labels: list[str]) -> dict:
    out: dict = {"dates": dates, "labels": labels, "per": {}, "cal_disagree": {}, "book_agreement": {},
                 "errors": []}
    cols = ["i", "t_ns", "entry_ok", "row_ok", "span_end_ns"]
    for d in dates:
        ca, cbb = cal_a(d), cal_b(d)
        diff = cal_agreement(ca, cbb)
        if diff:
            out["cal_disagree"][d] = diff
        bk: dict[str, Book] | None = None
        try:
            bk = books(d, int(ca.front), int(cbb.front)) if not (ca.excluded and cbb.excluded) else None
        except Exception as exc:  # noqa: BLE001  counted, never hidden
            out["errors"].append(f"{d}: {exc!r}")
        if bk is not None:
            out["book_agreement"][d] = book_agreement(bk["A"], bk["B"])
        # A's rows against B's book and calendar; B's rows against A's
        for side, root, cal, book in (("A", a_root, cbb, None if bk is None else bk["B"]),
                                      ("B", b_root, ca, None if bk is None else bk["A"])):
            if root is None:
                continue
            for lab in labels:
                p = root / lab / f"{d}.parquet"
                if not p.exists():
                    out["errors"].append(f"{side} {lab} {d}: table missing")
                    continue
                df = pd.read_parquet(READ_GUARD(p), columns=cols)
                res = check_table(df, lab, cal, book, _front_of(root / lab / "_excl" / f"{d}.json"))
                agg = out["per"].setdefault(f"{side} {lab}", None)
                if agg is None:
                    out["per"][f"{side} {lab}"] = res
                else:
                    for k in ("rows", "entry_minutes", "grid", "unexplained_removed", "unexplained_nonentry"):
                        agg[k] += res[k]
                    for part in ("row", "entry"):
                        for r, n in res[part].items():
                            agg[part][r] += n
    return out


def total_violations(res: dict) -> int:
    return sum(sum(v["row"].values()) + sum(v["entry"].values()) for v in res["per"].values())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a-labels")
    ap.add_argument("--b-labels")
    ap.add_argument("--features-a")
    ap.add_argument("--features-b")
    ap.add_argument("--labels", default="F15,F30,F60")
    ap.add_argument("--dates", default="b3")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        os.nice(10)
    except OSError:
        pass
    t0 = time.time()
    if args.dates == "b3":
        dates = list(json.loads((STAGE / "b3_dates.json").read_text())["dates"])
    else:
        dates = [x for x in args.dates.split(",") if x]
    labels = [x for x in args.labels.split(",") if x]
    res = run(Path(args.a_labels) if args.a_labels else None, Path(args.b_labels) if args.b_labels else None,
              dates, labels)
    for name, root in (("features_A", args.features_a), ("features_B", args.features_b)):
        if root:
            res[name] = feature_times(Path(root), dates)
    res["seconds"] = round(time.time() - t0, 1)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    unexpl = sum(v["unexplained_removed"] + v["unexplained_nonentry"] for v in res["per"].values())
    print(f"LT2 rows {sum(v['rows'] for v in res['per'].values())} entry_minutes "
          f"{sum(v['entry_minutes'] for v in res['per'].values())} violations {total_violations(res)} unexplained "
          f"{unexpl} cal_disagree_dates {len(res['cal_disagree'])} errors {len(res['errors'])} "
          f"seconds {res['seconds']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
