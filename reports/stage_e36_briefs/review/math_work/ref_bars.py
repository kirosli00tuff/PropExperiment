"""sigma_ZS(D), sigma_ZM(D) by hand (v1.1 0.3): population SD of 1-minute bar-close changes, in
ticks of X, over the 1-minute intervals inside 08:35-13:13 of the 20 trade dates before D whose two
end marks both have a usable bar under rule B (the bar stamped mark - 1 min; a missing bar skips
the interval). Usage: ref_bars.py D."""
import json
import sys

import numpy as np

from common import *  # noqa

TICKS = {"ZS": 250_000_000, "ZM": 100_000_000}  # 0.25 cents/bu, 0.10 USD/short ton in 1e-9 units


def main(ds: str) -> None:
    d = D(ds)
    prev20 = cal36.previous_trade_dates(d, 20)
    out = {"date": ds, "prev20": [str(x) for x in prev20]}
    for root in ("ZS", "ZM"):
        ch = []
        per = {}
        for pd_ in prev20:
            b = bars(root, pd_)
            ev = b["ts_event"].astype(np.int64)
            close = b["close"].astype(np.int64)
            marks = ct_ns(pd_, 8, 35) + MIN * np.arange(279, dtype=np.int64)
            end = ct_ns(pd_, 12, 5) + 1 if early_close(pd_) else ct_ns(pd_, 13, 20)
            marks = marks[marks < end]
            need = marks - MIN  # rule-B bar stamp at each mark
            idx = np.searchsorted(ev, need)
            have = (idx < len(ev)) & (ev[np.minimum(idx, len(ev) - 1)] == need)
            cl = np.where(have, close[np.minimum(idx, len(ev) - 1)], 0)
            both = have[1:] & have[:-1]
            dc = (cl[1:] - cl[:-1])[both] / TICKS[root]
            ch.append(dc)
            per[str(pd_)] = {"intervals": int(both.sum()), "missing_marks": int((~have).sum())}
        allc = np.concatenate(ch)
        out[f"sigma_{root.lower()}"] = float(np.sqrt(np.mean((allc - allc.mean()) ** 2)))
        out[f"n_{root.lower()}"] = int(len(allc))
        out[f"per_{root.lower()}"] = per
    (WORK / f"refbars_{ds}.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if not k.startswith("per")})


if __name__ == "__main__":
    main(sys.argv[1])
