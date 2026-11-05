"""Driver: hand feature values at my chosen instants, per date. Usage: run_feat.py D."""
import json
import sys

import numpy as np

from common import *  # noqa
import feat_hand as F

TASKS = {
    # (i, feature id, kwargs) ; reasons for each instant are in MathReview.md
    "2021-08-04": [(0, "C_5"), (0, "L1_7"), (0, "F10_5"), (0, "F10_7"), (0, "F10_8"), (100, "L1_3"), (100, "L2_7"),
                   (100, "F10_9"), (100, "F10_1"), (100, "C_3"), (100, "C_4"), (10, "F10_7"), (7, "L1_1")],
    "2021-07-06": [(165, "L1_7")],
    "2022-11-25": [(5, "L1_1"), (210, "C_3"), (210, "C_4"), (211, "C_3"), (211, "C_4"), (210, "F10_7"), (211, "F10_7")],
    "2021-03-31": [(206, "L2_4"), (206, "L2_1"), (206, "L2_2"), (207, "L2_5"), (207, "L1_1"), (236, "L1_1"), (237, "L1_1"), (100, "L1_1")],
    "2023-12-22": [(0, "F10_10"), (14, "F10_10"), (15, "F10_10")],
}


def main(ds: str) -> None:
    day, ax = make_axis(ds)
    bar = {r: bars(r, ds) for r in ("ZL", "ZS", "ZM")}
    prev_day = None
    if ax.fd2:
        prev_day = Day(ax.prev)
        for r in ("ZL", "ZS", "ZM"):
            bar[r] = np.concatenate([bars(r, ax.prev), bar[r]])
    ref = json.loads((WORK / f"ref_{ds}.json").read_text()) if (WORK / f"ref_{ds}.json").exists() else {}
    refb = json.loads((WORK / f"refbars_{ds}.json").read_text()) if (WORK / f"refbars_{ds}.json").exists() else {}
    sigma = {"zl": ref.get("sigma_zl"), "zs": refb.get("sigma_zs"), "zm": refb.get("sigma_zm")}
    fit = ref.get("l13")
    sets = None
    out = []
    g = grid(ds, 15)
    F.P(f"[quote removed: 18 words]")
    for i, fid in TASKS[ds]:
        t = int(g[i])
        if fid == "C_5":
            v, ok, det = F.c5(day, ax, t, ref["vbar_0835"])
        elif fid in ("C_3", "C_4"):
            v3, v4, ok, det = F.c3_c4(day, ax, t)
            v = v3 if fid == "C_3" else v4
        elif fid == "L1_7":
            v, ok, det = F.l17(ax, t, bar)
        elif fid == "F10_5":
            v, ok, det = F.ti_k(day, ax, t, 15)
        elif fid == "F10_7":
            v, ok, det = F.qi1s(day, ax, t)
        elif fid == "F10_8":
            v, ok, det = F.qibar5(day, ax, t)
        elif fid == "L1_3":
            v, ok, det = F.l13(day, t, bar, fit)
        elif fid == "L1_1":
            v, ok, det = F.l11(day, ax, t, bar, prev_day)
        elif fid.startswith("L2_"):
            n = int(fid[3:])
            which, k = {1: ("S", 5), 2: ("S", 15), 3: ("S", 30), 4: ("M", 5), 5: ("M", 15), 6: ("M", 30), 7: ("G", 5), 8: ("G", 15), 9: ("G", 30)}[n]
            v, ok, det = F.l2(day, ax, t, bar, which, k, sigma, fit)
        elif fid == "F10_9":
            v, ok, det = F.cr5(day, ax, t)
        elif fid == "F10_1":
            v, ok, det = F.ofi_k(day, ax, t, 5, ref["obar_5"])
        elif fid == "F10_10":
            if sets is None:
                sets = F.trade_sets(day, ax)
            sw = json.loads((WORK / f"swref_{ds}.json").read_text())
            v, ok, det = F.sw15(day, ax, t, sw["sbar_15"], sets)
        else:
            raise ValueError(fid)
        rec = {"date": ds, "i": i, "t": fmt(t), "id": fid, "value": v, "valid": ok}
        out.append(rec)
        F.P(json.dumps({**rec, "details": det}, default=str)[:6000])
        print(ds, i, fid, v, ok, flush=True)
    (WORK / f"hand_feat_{ds}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
