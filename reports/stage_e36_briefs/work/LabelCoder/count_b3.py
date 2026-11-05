"""Counts-only summary of a label build on the B3 dates (RULES36 rule 4: rows, row_ok rows, entry_ok minutes,
exclusions by rule, flags by bit, made counts; never a label value, class share, net or mean).

Reads only the _excl/<D>.json files of DERIVED/labels/<code_sha12>/<LABEL>/ (each holds counts only).

Usage (repo root):
  uv run python reports/stage_e36_briefs/work/LabelCoder/count_b3.py --sha 04a866e75225 --labels F15,F30,F60
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LABEL_ROOT = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36/labels")
B3_DATES = REPO / "reports" / "stage_e36_briefs" / "b3_dates.json"


def summarise(sha: str, label: str, dates: list[str]) -> list[str]:
    folder = LABEL_ROOT / sha / label
    tot = {"dates": 0, "rows": 0, "row_ok": 0, "entry_ok": 0, "excluded_dates": 0, "limits_none_dates": 0}
    first: dict[str, int] = {}
    anyr: dict[str, int] = {}
    flags: dict[str, int] = {}
    made: dict[str, int] = {}
    missing = []
    for d in dates:
        path = folder / "_excl" / f"{d}.json"
        if not path.exists():
            missing.append(d)
            continue
        e = json.loads(path.read_text(encoding="utf-8"))
        tot["dates"] += 1
        tot["rows"] += int(e["grid_minutes"])
        tot["row_ok"] += int(e["rows_kept"])
        tot["entry_ok"] += int(e["entry_ok_minutes"])
        tot["excluded_dates"] += int(bool(e["excluded_date"]))
        tot["limits_none_dates"] += int(bool(e["limits_none"]))
        for k, v in e["rows_removed_first_rule"].items():
            first[k] = first.get(k, 0) + int(v)
        for k, v in e["rows_removed_by_rule"].items():
            anyr[k] = anyr.get(k, 0) + int(v)
        for s in ("long", "short"):
            made[s] = made.get(s, 0) + int(e["made_counts"][s])
            for k, v in e["flag_counts"][s].items():
                flags[f"{s}:{k}"] = flags.get(f"{s}:{k}", 0) + int(v)
    return [
        f"{label} {tot}",
        f"  removed, first failing rule: {first}",
        f"  removed, every failing rule: {anyr}",
        f"  made: {made}",
        f"  flags by bit: {flags}",
        f"  missing _excl files: {missing}",
    ]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--labels", default="F15,F30,F60,T15,T30")
    args = ap.parse_args()
    dates = list(json.loads(B3_DATES.read_text(encoding="utf-8"))["dates"])
    print(f"code_sha12 {args.sha}; B3 dates {len(dates)}; counts only (RULES36 rule 4)")
    for label in [x.strip() for x in args.labels.split(",") if x.strip()]:
        print("\n".join(summarise(args.sha, label, dates)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
