import sys, hashlib, re
from pathlib import Path
sys.path.insert(0, "reports/stage_e34_briefs/work/DataFacts-SonnetHigh")
import guard34
out = []; per = {}
for root in ("ZL", "ZS", "ZM"):
    files = sorted(p for p in guard34.OHLCV[root].glob("range=*.dbn.zst")
                   if guard34.OHLCV_FIRST <= p.name[:27] <= guard34.OHLCV_LAST_START)
    starts = [p.name[6:16] for p in files]
    ym = [s[:7] for s in starts]
    # consecutive months
    idx = [int(y[:4]) * 12 + int(y[5:7]) for y in ym]
    consec = all(b - a == 1 for a, b in zip(idx, idx[1:]))
    tot = 0
    for p in files:
        r = guard34.check(p)
        h = hashlib.sha256(r.read_bytes()).hexdigest()
        out.append(f"{h}  {r}")
        tot += r.stat().st_size
    per[root] = (len(files), tot, consec, ym[0], ym[-1])
    print(root, "files", len(files), "bytes", tot, "consecutive", consec, ym[0], ym[-1])
Path("reports/stage_e36_briefs/bar_files_e36.sha256").write_text("\n".join(out) + "\n")
print("lines", len(out))
