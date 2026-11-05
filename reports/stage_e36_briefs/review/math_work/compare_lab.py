"""Compare hand label rows with A's and B's tables: the chosen rows cell by cell (exact for
ints/bools/classes, 1e-9 for the net ticks, 1e-12 for w) and, for every other row of the same
label-date, only agreement counts and mismatch locations (RULES36 rule 4)."""
import json
import math

import numpy as np
import pyarrow.parquet as pq

from common import *  # noqa

CHOSEN = {("2021-08-04", "F15"): [0, 100, 128], ("2021-08-04", "F60"): [50], ("2021-08-04", "T15"): ["hit"],
          ("2021-08-04", "T30"): ["nohit"], ("2021-08-12", "F15"): [127, 128, 175, 176],
          ("2022-10-21", "F15"): [50], ("2022-10-21", "T30"): [100]}
COLS = ["entry_ok", "row_ok", "y", "n_long", "n_short", "w", "span_end_ns", "long_made", "long_net", "long_entry_ns",
        "long_exit_ns", "long_flags", "short_made", "short_net", "short_entry_ns", "short_exit_ns", "short_flags", "mid_move"]


def eq(col: str, h, x) -> bool:
    if col in ("n_long", "n_short", "long_net", "short_net", "mid_move", "w"):
        hf, xf = float(h), float(x)
        if math.isnan(hf) or math.isnan(xf):
            return math.isnan(hf) and math.isnan(xf)
        tol = 1e-12 if col == "w" else 1e-9
        return abs(hf - xf) <= tol
    return int(h) == int(x)


lines = ["[quote removed: 24 words]", "|---|---|---|---|---|---|---|---|---|---|"]
summary = []
tot = {"rows": 0, "A": 0, "B": 0}
for (ds, label), rows in CHOSEN.items():
    hand = {r["i"]: r for r in json.loads((WORK / f"hand_lab_{ds}_{label}.json").read_text())}
    ta = pq.read_table(A_LAB / label / f"{ds}.parquet").to_pandas().set_index("i")
    tb = pq.read_table(B_LAB / label / f"{ds}.parquet").to_pandas().set_index("i")
    assert list(ta.columns) == list(tb.columns), (ta.columns, tb.columns)
    sel = []
    for r in rows:
        if r == "hit":
            sel.append(next(i for i in sorted(hand) if hand[i]["row_ok"] and hand[i]["y"] != 0 and i >= 100))
        elif r == "nohit":
            sel.append(next(i for i in sorted(hand) if hand[i]["row_ok"] and hand[i]["y"] == 0 and i >= 100))
        else:
            sel.append(r)
    # whole-date agreement counts (cells), hand vs A and hand vs B
    na = nb = ncell = 0
    mism = []
    for i, h in hand.items():
        if i not in ta.index:
            mism.append((i, "missing in A"))
            continue
        for c in COLS:
            ncell += 1
            a_ok, b_ok = eq(c, h[c], ta.loc[i, c]), eq(c, h[c], tb.loc[i, c])
            na += a_ok
            nb += b_ok
            if not (a_ok and b_ok) and len(mism) < 20:
                mism.append((i, c, "A" if not a_ok else "", "B" if not b_ok else ""))
    summary.append(f"[quote removed: 23 words]")
    for i in sel:
        h = hand[i]
        t = fmt(h["t_ns"])[11:19]
        row_a = row_b = True
        for c in COLS:
            av, bv = ta.loc[i, c], tb.loc[i, c]
            oa, ob = eq(c, h[c], av), eq(c, h[c], bv)
            row_a &= oa
            row_b &= ob
            def f(v):
                return f"{float(v):.10g}" if isinstance(v, (float, np.floating)) else str(v)
            lines.append(f"[quote removed: 21 words]")
        tot["rows"] += 1
        tot["A"] += row_a
        tot["B"] += row_b
        lines.append(f"[quote removed: 19 words]")
lines.append(f"\nchosen label rows: {tot['rows']}; all columns agree with A: {tot['A']}; with B: {tot['B']}")
lines.append("\nWhole-date counts (every grid row of each label-date; agreement counts only):")
lines.extend(summary)
(WORK / "compare_lab.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[-12:]))
print(tot)
