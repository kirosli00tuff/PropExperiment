"""Counts-only report of implementation B's label build (RULES36 rule 4: no label value, class
share, net or mean is read or printed). Reads the _excl and _info json of a label folder and
prints, per label and in total: grid rows, row_ok, entry_ok, minutes removed by each rule
(first failing rule in rule order, and any rule), the simulation's flag bits per side, LT2
violations, the P1.2 drop counts by rule, book counts and timings. Optionally writes the timing
markdown.

Usage: uv run python reports/stage_e36_briefs/work/implB/report_labB36.py <label_dir>
           [--dates b3|list] [--json OUT] [--timing-md OUT]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

LABELS = ("F15", "F30", "F60", "T15", "T30")
BITS = {1: "entry_fallback", 2: "exit_fallback", 4: "exit_limit_mark", 8: "exit_last_touch_mark",
        16: "entry_not_made", 32: "tb_entry_not_made"}
# keys of the _excl json that hold counts (never a label value)
SIM_KEYS = ("made", *BITS.values(), "flags_zero_on_entry")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def summarise(root: Path, days: list[str]) -> dict:
    out: dict = {"dates": days, "labels": {}, "per_date": {}, "missing": []}
    for label in LABELS:
        tot: Counter[str] = Counter()
        first_entry: Counter[str] = Counter()
        first_row: Counter[str] = Counter()
        any_rule: Counter[str] = Counter()
        sim = {s: Counter() for s in ("long", "short")}
        lt2: Counter[str] = Counter()
        n_dates = 0
        for d in days:
            p = root / label / "_excl" / f"{d}.json"
            if not p.is_file():
                out["missing"].append(f"{label}/{d}")
                continue
            ex = load(p)
            n_dates += 1
            tot.update({"grid_rows": ex["grid_minutes"], "row_ok": ex["rows"],
                        "entry_ok": ex["entry_minutes"],
                        "excluded_dates": int(ex["excluded_date"]),
                        "dates_without_limits": int(not ex["limits_present"]),
                        "tb_same_ts_opposite_touches": ex["tb_same_ts_opposite_touches"],
                        "mid_move_defined": ex["mid_move_defined"]})
            first_entry.update(ex["removed_first_entry_rule"])
            first_row.update(ex["removed_first_row_rule"])
            any_rule.update(ex["removed_any_rule"])
            for s in sim:
                sim[s].update({k: ex["sim"][s][k] for k in SIM_KEYS})
            lt2.update(ex["lt2_violations"])
            out["per_date"].setdefault(d, {})[label] = {
                "rows": ex["rows"], "entry_ok": ex["entry_minutes"],
                "excluded": ex["excluded_date"],
                "removed_first_row_rule": {k: v for k, v in ex["removed_first_row_rule"].items()
                                           if v},
                "flags": {s: {k: ex["sim"][s][k] for k in BITS.values() if ex["sim"][s][k]}
                          for s in ("long", "short")},
                "lt2": sum(ex["lt2_violations"].values())}
        if n_dates:
            out["labels"][label] = {"dates": n_dates, **dict(tot),
                                    "removed_first_entry_rule": dict(first_entry),
                                    "removed_first_row_rule": dict(first_row),
                                    "removed_any_rule": dict(any_rule),
                                    "sim": {s: dict(c) for s, c in sim.items()},
                                    "lt2_violations": dict(lt2)}
    drops: Counter[str] = Counter()
    book: Counter[str] = Counter()
    timing = {}
    for d in days:
        p = root / "_info" / f"{d}.json"
        if not p.is_file():
            continue
        info = load(p)
        drops.update(info["drops"])
        book.update({k: v for k, v in info["book"].items() if isinstance(v, int)})
        timing[d] = {"load": info["seconds_load"], "book": info["seconds_book"],
                     "total": info["seconds_total"], "records": info["records_loaded"],
                     "labels": {k: [v["seconds_label"], v["seconds_lt2"]]
                                for k, v in info["labels"].items()}}
        out["per_date"].setdefault(d, {})["_info"] = {
            "excluded": info["excluded"], "reasons": info["exclusion_reasons"],
            "limits_present": info["limits_present"], "drops_total": info["drops"]["dropped_total"],
            "sigma_source": (info.get("sigma_source") or {}).get("kind")}
    out["drops"] = dict(drops)
    out["book"] = dict(book)
    out["timing"] = timing
    return out


def timing_md(summary: dict, title: str) -> str:
    lines = [f"# {title}", "", "Seconds per date, from each date's _info json (time.time() inside "
             "the worker; wall clock of the run in the builder log).", "",
             "[quote removed: 19 words]",
             "|---|---|---|---|---|---|"]
    for d, t in sorted(summary["timing"].items()):
        lab = "; ".join(f"{k} {a:.3f}/{b:.3f}" for k, (a, b) in sorted(t["labels"].items()))
        lines.append(f"| {d} | {t['records']} | {t['load']:.3f} | {t['book']:.3f} | {lab} | "
                     f"{t['total']:.3f} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--dates", default="b3")
    ap.add_argument("--json", default=None)
    ap.add_argument("--timing-md", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.dates == "b3":
        b3 = json.loads((HERE.parents[1] / "b3_dates.json").read_text(encoding="utf-8"))
        days = list(b3["dates"])
    else:
        days = [x.strip() for x in args.dates.split(",") if x.strip()]
    s = summarise(root, days)
    for label, v in s["labels"].items():
        print(label, json.dumps({k: v[k] for k in ("dates", "grid_rows", "row_ok", "entry_ok",
                                                    "excluded_dates", "dates_without_limits")}))
        print("  first entry rule:", {k: x for k, x in v["removed_first_entry_rule"].items() if x})
        print("  first row rule:  ", {k: x for k, x in v["removed_first_row_rule"].items() if x})
        print("  flags long: ", {k: x for k, x in v["sim"]["long"].items() if x and k in BITS.values()},
              "short:", {k: x for k, x in v["sim"]["short"].items() if x and k in BITS.values()})
        print("  lt2:", v["lt2_violations"] or 0)
    print("drops:", json.dumps(s["drops"]))
    print("missing:", s["missing"])
    if args.json:
        Path(args.json).write_text(json.dumps(s, indent=1, sort_keys=True), encoding="utf-8")
    if args.timing_md:
        Path(args.timing_md).write_text(timing_md(s, "timing"), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
