"""M6 (E.32): print section-5 table rows from M6_variants_out.json (formatting only)."""
import json
from statistics import NormalDist
N = NormalDist(); S15 = 3.15 * 15 ** 0.5
d = json.load(open("M6_variants_out.json"))
fun = {(r["firm"], r["case"]): r for r in d["funnel_S15"]}
def ps(a): return "-" if a is None else f"{N.cdf(a / S15):.4f}"
def f3(a): return "n/a" if a is None else f"{a:.3f}"
for firm in ("topstep", "lucid", "lucid_u", "tradeify", "mffu", "bulenox"):
    F = d["firm"][firm]
    m = F["M"]
    print(f"[quote removed: 18 words]")
    for tag, v in F.items():
        if tag == "M" or "|tau=1.0|" not in tag: continue
        s = v["S15"]
        print(f"[quote removed: 18 words]")
        print(f"[quote removed: 18 words]")
print()
for (firm, case), r in fun.items():
    print(f"[quote removed: 23 words]")
