"""Compare hand feature values with A's and B's tables (G7: 1e-9 relative, 1e-12 absolute near
0). Also reports the family flags C_11/C_12/C_13 of each row. Writes compare_feat.md."""
import glob
import json

import pyarrow.parquet as pq

from common import *  # noqa

FLAG = {"L1": "C_11", "L2": "C_12", "F1": "C_13"}


def agree(h: float, x: float) -> bool:
    if abs(h) < 1e-9 or abs(x) < 1e-9:
        return abs(h - x) <= 1e-12 or abs(h - x) <= 1e-9 * max(abs(h), abs(x))
    return abs(h - x) <= 1e-9 * max(abs(h), abs(x))


lines = ["[quote removed: 33 words]", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
tab = {}
na = nb = n = 0
for f in sorted(glob.glob(str(WORK / "hand_feat_*.json"))):
    for r in json.loads(open(f).read()):
        ds, i, fid = r["date"], r["i"], r["id"]
        if ds not in tab:
            tab[ds] = {s: pq.read_table(p / f"{ds}.parquet").to_pandas().set_index("i") for s, p in (("A", A_FEAT), ("B", B_FEAT))}
        a, b = tab[ds]["A"].loc[i], tab[ds]["B"].loc[i]
        av, bv = float(a[fid]), float(b[fid])
        fl = FLAG.get(fid[:2])
        af = "" if fl is None else f"{fl}={int(a[fl])}"
        bf = "" if fl is None else f"{fl}={int(b[fl])}"
        ok_a, ok_b = agree(r["value"], av), agree(r["value"], bv)
        if fl is not None and r.get("valid") is False:
            # an invalid hand value must show 0 and a family flag 0
            ok_a = ok_a and int(a[fl]) == 0
            ok_b = ok_b and int(b[fl]) == 0
        n += 1
        na += ok_a
        nb += ok_b
        lines.append(f"[quote removed: 25 words]")
lines.append(f"\nfeature cells: {n}; agree with A: {na}; agree with B: {nb}")
(WORK / "compare_feat.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
