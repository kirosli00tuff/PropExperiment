"""Fill counts/2%-checks/flags into the livestock calendar using data.hist_calendar's parser (read only)."""
import json, hashlib
from datetime import date, timedelta
from pathlib import Path
from data.hist_calendar import parse_hist_calendar
import data.calendars.livestock as FROZEN

OUT = Path("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e16_calendars/hist2010_livestock.json")
SCR = Path("/tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/4a9d3866-b27d-4996-9f9a-acc98193de69/scratchpad")
d = json.loads(OUT.read_text())
d["counts"] = {}
tmp = SCR / "livestock_copy.json"; tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
cal = parse_hist_calendar(tmp.read_bytes(), "livestock", tmp)

def wk(a, b):
    return [a + timedelta(n) for n in range((b - a).days + 1) if (a + timedelta(n)).weekday() < 5]

def share(a, b):
    w = wk(a, b)
    trade = [x for x in w if cal.is_trade_date(x) or x in cal.unsourced]
    u = [x for x in w if x in cal.unsourced]
    return {"window": [str(a), str(b)], "weekdays": len(w), "trade_dates_incl_unsourced": len(trade),
            "unsourced": len(u), "share_of_weekdays": round(len(u) / len(w), 5),
            "share_of_trade_dates": round(len(u) / len(trade), 5)}

srcs = d["sources"]
dorman = {k for k, v in srcs.items() if v["kind"] == "broker-hosted CME PDF"}
images = {k for k, v in srcs.items() if v["kind"].startswith("broker page (image")}
def sens(excl, years_lost):
    days = set(cal.unsourced)
    for e in d["entries"]:
        if e["source"] in excl and e["name"] != "Regular Monday open (first session of the week)":
            days.add(date.fromisoformat(e["day"]))
    for f in d["no_entry_findings"]:
        if f["source"] in excl:
            days.add(date.fromisoformat(f["day"]))
    for y in years_lost:
        days |= {x for x in wk(date(y, 1, 1), date(y, 12, 31)) if date(2010, 6, 1) <= x <= date(2019, 5, 31)}
    w = wk(date(2010, 6, 1), date(2019, 5, 31))
    return {"unsourced": len(days & set(w)), "share_of_weekdays": round(len(days & set(w)) / len(w), 5)}

lo, hi = date(2019, 5, 1), date(2019, 5, 31)
fz = {str(k): [v.kind.name, None if v.halt_ct is None else str(v.halt_ct)[:5]] for k, v in FROZEN.HOLIDAYS.items() if lo <= k <= hi}
mn = {str(k): [v.kind.name, None if v.halt_ct is None else str(v.halt_ct)[:5]] for k, v in cal.holidays.items() if lo <= k <= hi}
fs = [s for s in FROZEN.SESSIONS if s.valid_from <= hi and (s.valid_to is None or s.valid_to >= lo)]
ms = [s for s in cal.sessions if s.valid_from <= hi and (s.valid_to is None or s.valid_to >= lo)]
overlap = {"window": [str(lo), str(hi)], "frozen_entries": fz, "my_entries": mn, "entries_equal": fz == mn,
           "frozen_late_opens": len(getattr(FROZEN, "LATE_OPENS", {}) or {}),
           "my_late_opens_in_window": [str(k) for k in cal.scheduled_late_opens if lo <= k <= hi],
           "segments_equal": [s.segments for s in fs] == [s.segments for s in ms],
           "day_session_ct_equal": [s.day_session_ct for s in fs] == [s.day_session_ct for s in ms],
           "frozen_sha256": hashlib.sha256(Path(FROZEN.__file__).read_bytes()).hexdigest()}
c = dict(cal.counts)
c.pop("file_counts", None)
c["two_pct_check"] = {
    "coverage": share(date(2010, 6, 1), date(2019, 5, 31)),
    "e14_window": share(date(2010, 6, 7), date(2019, 4, 30)),
    "LE_window_U2": share(date(2010, 7, 1), date(2019, 4, 30)),
    "HE_window_U2": share(date(2017, 7, 3), date(2019, 4, 30)),
    "rule": "at most 2% of window weekdays unsourced (brief_calendars.md (a))",
    "sensitivity_if_broker_hosted_CME_PDFs_rejected": sens(dorman, [2010, 2011, 2012]),
    "sensitivity_if_image_transcriptions_rejected": sens(images, []),
}
c["overlap_2019_05_vs_frozen_livestock_py"] = overlap
d["counts"] = c
d["flags_for_lead"] = [
    "[quote removed: 46 words]",
    "[quote removed: 36 words]",
    "[quote removed: 17 words]",
    "[quote removed: 38 words]",
    "[quote removed: 42 words]",
    "[quote removed: 18 words]",
    "[quote removed: 25 words]",
    "[quote removed: 27 words]",
    "[quote removed: 36 words]",
]
d["notes_for_e17"] = [
    "[quote removed: 55 words]",
    "[quote removed: 57 words]",
    "[quote removed: 38 words]",
    "[quote removed: 27 words]",
]
OUT.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
tmp.write_text(OUT.read_text())
cal2 = parse_hist_calendar(tmp.read_bytes(), "livestock", tmp)
print("reparse ok; sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
print(json.dumps(c["two_pct_check"]))
print(json.dumps(overlap))
