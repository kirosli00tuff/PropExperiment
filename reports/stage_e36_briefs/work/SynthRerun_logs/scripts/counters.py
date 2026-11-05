import json, sys, collections
from pathlib import Path
F = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/b4/synth/3602")
A = F/"features_A_r3/b6c0249d60c7"; B = F/"features_B_r3/features/eee7b1119e28"
days = [l.strip() for l in (F/"targets.txt").read_text().splitlines() if l.strip()]
ta, tb = collections.Counter(), collections.Counter()
for d in days:
    j = json.loads((A/"_p1"/f"{d}.DONE").read_text())
    for k, v in j["stream"].items():
        if isinstance(v, (int, float)): ta[k] += v
    jb = json.loads((B/"_day"/f"{d}.json").read_text())
    for k, v in jb["f10_counts"].items():
        if isinstance(v, (int, float)): tb[k] += v
print("A", dict(ta)); print("B", dict(tb))
pairs = [("sets_tested","sw_sets_tested"),("sets_multi_batch","sw_sets_multi_batch"),("sets_known_late_mark","sw_sets_late_mark"),("sets_unclosed","sw_sets_no_closing"),("sw_bad","sw_sets_not_computable"),("sweeps_buy","sw_buy"),("sweeps_sell","sw_sell"),("refills","rf_refills_bid+ask"),("rf_bad","rf_refills_bad_batch"),("rf_unclosed","rf_refills_never_counted"),("rf_count_late_mark","rf_refills_late_mark")]
for a,b in pairs:
    vb = tb["rf_refills_bid"]+tb["rf_refills_ask"] if "+" in b else tb[b]
    print(f"{a:24s} A {ta[a]:>8}   {b:28s} B {vb:>8}")
