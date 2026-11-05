import json, subprocess
from pathlib import Path
W = Path(__file__).resolve().parent.parent
o = json.loads((Path(__file__).resolve().parent / "dc3_counts.json").read_text())
now = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
L = ["## DC3 sweeps and refills per 15-minute bucket, first 5 B3 dates", "",
     f"Generated {now}. Detection by feat36.py (code_sha12 2dd55ec363f4 per the lead) called unchanged: build_features36.day_axis, "
     "[quote removed: 17 words]"
     "[quote removed: 20 words]", ""]
for ds, r in o["per_date"].items():
    L += [f"### {ds}", "[quote removed: 24 words]", "|---|---|---|---|---|---|---|---|---|"]
    for i, b in enumerate(o["buckets"]):
        L.append(f"[quote removed: 19 words]")
    s = {k: sum(r[k]) for k in ("swb", "sws", "rfb", "rfa", "sw_bad", "rf_bad")}
    t = r["stream_totals_whole_day"]
    L += [f"[quote removed: 16 words]"
          f"Whole-day stream stats (all open time): sweeps_buy {t['sweeps_buy']}, sweeps_sell {t['sweeps_sell']}, refills {t['refills']}, refill_windows {t['refill_windows']}; "
          f"day-session within whole-day: {s['swb']<=t['sweeps_buy'] and s['sws']<=t['sweeps_sell'] and s['rfb']+s['rfa']<=t['refills']}. "
          f"Previous-day records used for the axis: {r['prev_day_records_used']}.", ""]
tot = lambda k: [sum(o["per_date"][d][k][i] for d in o["per_date"]) for i in range(len(o["buckets"]))]
L += ["### Pooled over the 5 dates", "| bucket CT | sweeps | refills |", "|---|---|---|"]
sw, rf = [a+b for a, b in zip(tot("swb"), tot("sws"))], [a+b for a, b in zip(tot("rfb"), tot("rfa"))]
L += [f"| {b} | {sw[i]} | {rf[i]} |" for i, b in enumerate(o["buckets"])] + [f"| total | {sum(sw)} | {sum(rf)} |", ""]
p = W / "DC_counts.md"
txt = p.read_text()
head = txt.split("## DC3")[0]
p.write_text(head + "\n".join(L) + "\n")
print("sweeps", sum(sw), "refills", sum(rf))
for d, r in o["per_date"].items(): print(d, r["prev_day_records_used"], r["stream_totals_whole_day"])
