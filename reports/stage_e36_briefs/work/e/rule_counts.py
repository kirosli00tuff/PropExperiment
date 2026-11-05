"""Stage E.36, P3.6 last line: rows and minutes each rule removes, all 5 labels, 796 OOF dates, from the
label store's _excl records; plus the data note on rule 5's weekly limit fields (reading E33:L21, V52.2).
Writes W/e/rule_counts.json and W/e/rule_counts.md. Lead script, session 14. Reports only; selects nothing."""
import collections, json, sys
from datetime import date
from pathlib import Path
import numpy as np
W = Path("reports/stage_e36_briefs/work")
sys.path.insert(0, str(W / "pipeline"))
import cal36, data36 as d36
L = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/labels/04a866e75225")
LABELS = ["F15", "F30", "F60", "T15", "T30"]
days = [x.isoformat() for x in cal36.oof_dates()]
assert len(days) == 796
RULES = ["r4_roll_calendar", "r1_open", "r2_close", "r3_release", "r5_book_at_t", "r5_limit", "p37_mid_t", "tb_m0", "r5_locked_span"]
per = {}
whole = {}
for lab in LABELS:
    first = collections.Counter(); anyf = collections.Counter(); grid = ok = kept = 0; ln = 0
    w = []; touched = 0; excl = 0
    for d in days:
        j = json.loads((L / lab / "_excl" / f"{d}.json").read_text())
        grid += j["grid_minutes"]; ok += j["entry_ok_minutes"]; kept += j["rows_kept"]; ln += bool(j["limits_none"])
        excl += bool(j["excluded_date"])
        for k, v in j["rows_removed_first_rule"].items(): first[k] += v
        for k, v in j["rows_removed_by_rule"].items(): anyf[k] += v
        lim = j["rows_removed_first_rule"].get("r5_limit", 0)
        touched += lim > 0
        if not j["excluded_date"] and j["rows_kept"] == 0: w.append(d)
    per[lab] = dict(grid=grid, entry_ok=ok, rows_kept=kept, excluded_dates=excl, limits_none=ln,
                    first_rule={k: first[k] for k in RULES}, any_rule={k: anyf[k] for k in RULES},
                    r5_limit_dates=touched, nonexcluded_dates_no_row=len(w))
    whole[lab] = w
# the limit fields: dates where (HL, LL) differ from the previous OOF date, split by front change
lims = {d: cal36.limits(d) for d in days}
fronts = {d: cal36.zl_front(d) for d in days}
chg = [(a, b) for a, b in zip(days, days[1:]) if lims[a] != lims[b]]
chg_same_front = [b for a, b in chg if fronts[a] == fronts[b]]
wk = collections.Counter(date.fromisoformat(b).weekday() for b in chg_same_front)
# ZL closes in the day session against the 08:30 limits. A close beyond a limit cannot happen under a live limit,
# so it shows the field is stale. Bars carry the continuous front (ZL.v.0).
whole_set = set(whole["F15"])
beyond_dates = []; inband = {True: [], False: []}; move = {True: [], False: []}
for d in days:
    if lims[d] is None or cal36.excluded(d)[0]:
        continue
    b = d36.load_bars_raw("ZL", d)
    lo = cal36.ct_ns(d, "08:35:00"); hi = cal36.ct_ns(d, "13:13:00")
    b = b[(b["ts_event"] >= lo) & (b["ts_event"] < hi)]
    if len(b) == 0:
        continue
    hl, ll = lims[d]; c = (hl + ll) / 2
    cl = b["close"].astype(float)
    if ((cl > hl) | (cl < ll)).any():
        beyond_dates.append(d)
    near = (cl >= hl - 0.02 * c) | (cl <= ll + 0.02 * c)
    inband[d in whole_set].append(float(near.mean()))
    move[d in whole_set].append(abs(float(cl[-1]) - float(cl[0])) / 1e7)
note = dict(dates_with_close_beyond_a_limit=len(beyond_dates), of_them_whole_date=sum(x in whole_set for x in beyond_dates),
            median_share_of_bars_in_band_whole=float(np.median(inband[True])), median_share_of_bars_in_band_other=float(np.median(inband[False])),
            median_abs_session_move_ticks_whole=float(np.median(move[True])), median_abs_session_move_ticks_other=float(np.median(move[False])),
            n_whole=len(inband[True]), n_other=len(inband[False]))
oof = cal36.oof_dates()
excl_counts = cal36.exclusion_counts(oof)
by_year = collections.Counter(d[:4] for d in whole["F15"])
f60_extra = sorted(set(whole["F60"]) ^ set(whole["F15"]))
json.dump({"excl_counts": excl_counts, "whole_by_year": dict(sorted(by_year.items())), "f60_vs_f15": f60_extra, "per": per, "whole_F15": whole["F15"], "whole_counts": {k: len(v) for k, v in whole.items()},
           "limit_changes": len(chg), "limit_changes_same_front": len(chg_same_front),
           "limit_changes_same_front_weekday": {str(k): v for k, v in sorted(wk.items())}, "band_note": note}, open(W / "e/rule_counts.json", "w"), indent=1)
print("excl", excl_counts, "by year", dict(sorted(by_year.items())), "f60 extra", f60_extra)
print("whole-date no-row counts", {k: len(v) for k, v in whole.items()})
print("same set across labels", {k: set(v) == set(whole['F15']) for k, v in whole.items()})
for k in LABELS:
    p = per[k]; print(k, "grid", p["grid"], "kept", p["rows_kept"], "excl", p["excluded_dates"], "none", p["limits_none"], "r5dates", p["r5_limit_dates"], {x: y for x, y in p["first_rule"].items() if y})
print("limit changes", len(chg), "same front", len(chg_same_front), "weekday Mon=0", dict(sorted(wk.items())))
print("band note", note)
