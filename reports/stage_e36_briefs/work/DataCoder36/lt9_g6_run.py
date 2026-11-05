"""DataCoder36 real-data counts (brief deliverable 4 a-b; no outcome): LT9 record drops by rule over
the 816 dates and the G6 clock report (per month median, p1, p99 of ts_recv - ts_event for ZL
MBP-1). One process, one month at a time, nice 10, resumable (per-month JSON under
DERIVED/dc/datacoder36/), stops after --max-minutes.

Usage: uv run python lt9_g6_run.py run [--max-minutes 8] | report
"""

# ruff: noqa: I001, E501 - report text lines
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "reports" / "stage_e36_briefs" / "work" / "pipeline"))

import guard36 as g  # noqa: E402
import data36 as d36  # noqa: E402
import cal36  # noqa: E402

OUT = g.DERIVED / "dc" / "datacoder36"
WORK = REPO / "reports" / "stage_e36_briefs" / "work"
NS = g.NS
VARIANTS = (
    "all",
    "no_flag_rule1",
    "kept",
)  # all records; without F_SNAPSHOT/F_BAD_TS_RECV (E33:G6-1); kept


def _stats(delta_ns: np.ndarray) -> dict:
    if len(delta_ns) == 0:
        return {"n": 0}
    p1, med, p99 = np.percentile(delta_ns, [1, 50, 99])
    return {
        "n": int(len(delta_ns)),
        "median_ms": float(med) / 1e6,
        "p1_ms": float(p1) / 1e6,
        "p99_ms": float(p99) / 1e6,
        "n_over_1s": int(np.count_nonzero(delta_ns > NS)),
        "n_negative": int(np.count_nonzero(delta_ns < 0)),
    }


def run_month(month: str, days: list) -> dict:
    per_date, deltas = {}, defaultdict(list)
    for day in days:
        d36.ORDER_LOG.clear()
        arr = d36.load_zl_raw(day)
        dec = d36.ORDER_LOG.get(f"ZL {day}", 0)
        masks = d36.drop_masks(arr, cal36.zl_front(day))
        kept, counts = d36.drop_records(arr, day)
        counts["ts_recv_decreases"] = int(dec)
        per_date[day.isoformat()] = counts
        delta = arr["ts_recv"] - arr["ts_event"]
        deltas["all"].append(delta)
        deltas["no_flag_rule1"].append(delta[~masks["rule1"]])
        deltas["kept"].append(kept["ts_recv"] - kept["ts_event"])
    g6 = {v: _stats(np.concatenate(deltas[v])) for v in VARIANTS}
    return {"month": month, "dates": len(days), "per_date": per_date, "g6": g6}


def cmd_run(max_minutes: float) -> int:
    os.nice(10)
    OUT.mkdir(parents=True, exist_ok=True)
    g.check_path(OUT)
    by_month: dict[str, list] = defaultdict(list)
    for day in cal36.trade_dates():
        by_month[f"{day:%Y-%m}"].append(day)
    t0, done = time.time(), 0
    for month, days in sorted(by_month.items()):
        path = g.check_path(OUT / f"month_{month}.json")
        if path.is_file():
            done += 1
            continue
        if time.time() - t0 > max_minutes * 60:
            print(f"stopping after {max_minutes} min; {done} of {len(by_month)} months done")
            return 3
        res = run_month(month, days)
        tmp = path.with_name(f".{path.name}.tmp")
        tmp.write_text(json.dumps(res) + "\n", encoding="utf-8")
        tmp.replace(path)
        done += 1
        print(f"{month}: {len(days)} dates, {time.time() - t0:.0f} s", flush=True)
    print(f"all {done} months done")
    return 0


def _load_all() -> list[dict]:
    files = sorted(OUT.glob("month_*.json"))
    if len(files) != 39:
        raise SystemExit(f"{len(files)} month files, expected 39: run first")
    return [json.loads(g.check_path(f).read_text(encoding="utf-8")) for f in files]


def cmd_report() -> int:
    months = _load_all()
    per_date = {d: c for m in months for d, c in m["per_date"].items()}
    assert len(per_date) == 816, len(per_date)
    keys = list(d36.DROP_KEYS) + ["ts_recv_decreases"]
    tot = {k: sum(c[k] for c in per_date.values()) for k in keys}
    rule3_dates = {d: c["rule3"] for d, c in sorted(per_date.items()) if c["rule3"]}
    r1_dates = {d: c["rule1"] for d, c in sorted(per_date.items()) if c["rule1"]}
    r2_dates = {d: c["rule2"] for d, c in sorted(per_date.items()) if c["rule2"]}
    lines = [
        "# LT9 real record-drop counts (protocol v1.1 P1.2, P4.1 LT9; DataCoder36)",
        "",
        "Counts only (no outcome). Source: E.33's ZL split derived/e33/split/ZL, all 816 trade dates, loaded with",
        "data36.load_zl_raw and dropped with data36.drop_records (code reports/stage_e36_briefs/work/pipeline/).",
        "[quote removed: 16 words]",
        "Script: reports/stage_e36_briefs/work/DataCoder36/lt9_g6_run.py; per-month JSON under",
        f"{OUT}.",
        "",
        "## Totals over the 816 dates",
        "",
        "| count | records |",
        "|---|---|",
    ]
    lines += [f"| {k} | {tot[k]:,} |" for k in keys]
    lines += [
        "",
        "Rule 1 = F_SNAPSHOT (32) or F_BAD_TS_RECV (8); rule 2 = ts_event before 2020-11-30T22:00:00Z or",
        "ts_recv - ts_event above 86,400 s; rule 3 = instrument_id not D's ZL front (cal36.zl_front).",
        "",
        f"## Dates with rule-3 drops ({len(rule3_dates)} dates, {sum(rule3_dates.values())} records)",
        "",
        "| date | rule3 records |",
        "|---|---|",
    ]
    lines += [f"| {d} | {n} |" for d, n in rule3_dates.items()]
    dist = sorted(Counter(c["rule1"] for c in per_date.values()).items())
    lines += [
        "",
        f"## Rule-1 drops per date ({len(r1_dates)} dates with any)",
        "",
        "| rule1 records on a date | dates |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in dist]
    lines += [
        "",
        f"## Dates with rule-2 drops ({len(r2_dates)} dates)",
        "",
        "| date | rule2 | ts_event early | delta > 86,400 s | rule1 |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {d} | {n} | {per_date[d]['rule2_ts_event_before_seal_end']} | "
        f"{per_date[d]['rule2_delta_over_86400s']} | {per_date[d]['rule1']} |"
        for d, n in r2_dates.items()
    ]
    lines += [
        "",
        "## Per month",
        "",
        "[quote removed: 19 words]",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for m in months:
        s = {k: sum(c[k] for c in m["per_date"].values()) for k in keys}
        lines.append(
            f"| {m['month']} | {m['dates']} | {s['records']:,} | {s['rule1']} | {s['rule2']} | "
            f"{s['rule3']} | {s['rule1_and_rule2']} | {s['total']} | {s['kept']:,} |"
        )
    (WORK / "LT9_drops.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    g6 = [
        "[quote removed: 16 words]",
        "",
        "Counts and clock statistics only (no outcome). All 816 trade dates, E.33's ZL split (data36.load_zl_raw).",
        "Percentiles: numpy.percentile (linear interpolation), in milliseconds. Three record sets: `all` (every",
        "record), `no rule 1` (without F_SNAPSHOT / F_BAD_TS_RECV, E.33 reading G6-1), `kept` (after all three",
        "[quote removed: 17 words]",
        "Bars carry no ts_recv (P4 G6), so only the ZL MBP-1 feed is reported.",
        "",
    ]
    for v, title in (
        ("kept", "kept (after P1.2 drops)"),
        ("no_flag_rule1", "no rule 1 (E.33 G6-1)"),
        ("all", "all records"),
    ):
        g6 += [
            f"## {title}",
            "",
            "[quote removed: 18 words]",
            "|---|---|---|---|---|---|---|",
        ]
        for m in months:
            s = m["g6"][v]
            g6.append(
                f"| {m['month']} | {s['n']:,} | {s['median_ms']:.3f} | {s['p1_ms']:.3f} | "
                f"{s['p99_ms']:.3f} | {s['n_over_1s']} | {s['n_negative']:,} |"
            )
        n1 = sum(m["g6"][v]["n_over_1s"] for m in months)
        nn = sum(m["g6"][v]["n_negative"] for m in months)
        g6 += ["", f"Total n_over_1s {n1:,}; total n_neg {nn:,}.", ""]
    (WORK / "G6_clock_report.md").write_text("\n".join(g6) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "totals": tot,
                "rule3_dates": len(rule3_dates),
                "rule1_dates": len(r1_dates),
                "rule2_dates": len(r2_dates),
            }
        )
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("--max-minutes", type=float, default=8.0)
    a = ap.parse_args()
    return cmd_run(a.max_minutes) if a.cmd == "run" else cmd_report()


if __name__ == "__main__":
    raise SystemExit(main())
