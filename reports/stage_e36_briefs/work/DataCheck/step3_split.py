import sys, json
from pathlib import Path
sys.path.insert(0, "reports/stage_e33_briefs/work/pipeline")
import guard33
S = Path("/mnt/large-storage/market_data/PropExperiment/derived/e33/split/ZL")
dates = json.load(open("reports/stage_e34_briefs/work/DataFacts-SonnetHigh/trade_dates_e33rule.json"))
npy = {p.stem for p in S.glob("*.npy")}; done = {p.stem for p in S.glob("*.DONE")}
print("npy", len(npy), "DONE", len(done), "dates", len(dates))
print("npy==dates", npy == set(dates), "DONE==dates", done == set(dates))
mp = guard33.check_path(S / "split_manifest.json")
m = json.load(open(mp))
print("manifest type", type(m).__name__)
if isinstance(m, dict):
    print("keys", list(m.keys()))
    for k, v in m.items():
        if isinstance(v, (int, str, float, bool)) or v is None: print(k, "=", v)
        elif isinstance(v, (list, dict)): print(k, type(v).__name__, len(v))
