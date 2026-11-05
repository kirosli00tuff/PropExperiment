"""sbar_15(D) by hand: trailing 20-date mean of sw_buy_15 + sw_sell_15 over the minute marks
08:35-13:13 of the 20 trade dates before D (0.3; F10.10), with R-S5-A3's count times and the
closed minutes of an early-close date excluded (R-S5-A4: no trailing reference). Usage: sw_ref.py D."""
import json
import sys

import numpy as np

from common import *  # noqa
import feat_hand as F


def main(ds: str) -> None:
    d = D(ds)
    prev20 = cal36.previous_trade_dates(d, 20)
    vals = []
    per = {}
    for pd_ in prev20:
        day, ax = make_axis(pd_)
        sets = F.trade_sets(day, ax)
        marks = ct_ns(pd_, 8, 35) + MIN * np.arange(279, dtype=np.int64)
        v = []
        n_nc = 0
        for u in marks:
            if not ax.is_open(int(u)):
                continue
            nb, ns, nnc = F.sweep_counts_at(sets, ax, int(u), 15)
            if nnc:
                n_nc += 1
                continue
            v.append(nb + ns)
        vals.extend(v)
        per[str(pd_)] = {"marks": len(v), "sum": int(sum(v)), "sets": len(sets), "no_closing": sum(1 for s in sets if s["c_S"] is None),
                         "not_computable_marks": n_nc, "fd2": ax.fd2, "buy_total": sum(int(s.get("buy", 0)) for s in sets), "sell_total": sum(int(s.get("sell", 0)) for s in sets)}
        print(str(pd_), per[str(pd_)], flush=True)
    out = {"date": ds, "sbar_15": float(np.mean(vals)), "n_marks": len(vals), "per_date": per}
    (WORK / f"swref_{ds}.json").write_text(json.dumps(out, indent=1))
    print("sbar_15", out["sbar_15"], out["n_marks"])


if __name__ == "__main__":
    main(sys.argv[1])
