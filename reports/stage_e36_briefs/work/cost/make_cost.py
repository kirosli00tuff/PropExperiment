"""Stage E.36 session cost: tokens per model, per worker spawn, per session, delegation share, and the model
confirmation list, for the 14 lead sessions of the stage and every subagent transcript under them.

Adapted from reports/stage_e32b_briefs/work/cost/make_cost.py (E.10 scan). A streamed assistant message is logged
once per content block with growing usage, so the per-field MAXIMUM over a message's records (its final usage) is
kept, keyed by (message id, request id).

Usage: python3 reports/stage_e36_briefs/work/cost/make_cost.py <to ISO UTC> [<from ISO UTC>]
  <to>   exclusive upper bound, e.g. 2026-11-06T12:00:00Z.
  <from> inclusive lower bound, default 2026-10-29T23:40:00Z (stage start: session 1's first record is
         2026-10-29T23:43:51Z). Records before it are left out and counted on their own line.
Writes cost_raw.txt, ret_cost_tokens.md and models_confirmed.md next to this script. Token counts only, from the
transcripts' message.usage fields; nothing is estimated. Reads only usage/metadata fields and *.meta.json files and
prints no message content. Files of running sessions keep growing: re-run at the end.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PROJ = Path.home() / ".claude/projects/-home-kiros-li-Documents-GitHub-PropExperiment"
OUT = Path(__file__).resolve().parent
PDT = ZoneInfo("America/Vancouver")
SESSIONS = (
    (1, "f7d6621d-9f46-492a-af53-fda3f20c9c48"),
    (2, "75d1576b-ef65-416a-9a3f-7c9d779bf662"),
    (3, "d7bf8ff5-055f-4a30-8a9d-336d86570196"),
    (4, "097af3ad-56a0-45a4-90a5-cce4d82a4486"),
    (5, "382ca2cb-cb40-40e5-8b09-efc407dceeff"),
    (6, "3e46bf4a-2ca0-4be1-9154-b74616da7d09"),
    (7, "76d390e4-01af-4954-aa36-db2799885b30"),
    (8, "f5a27538-54e2-4e8a-a973-e384744fcff9"),
    (9, "16c2cb71-7673-475a-bad5-3d616c674125"),
    (10, "5efe1f94-1442-482f-b9c1-0830ff191570"),
    (11, "a6871dcb-29b5-4c19-b1ec-6334c9b7d948"),
    (12, "91dd7183-38dc-4a85-9418-7fe162a0750e"),
    (13, "d7595f27-af34-4aa6-a74b-1df8e6204c8b"),
    (14, "9e7344a1-d49f-4a22-a86f-06bb6f6e3088"),
)
DEFAULT_FROM = "2026-10-29T23:40:00Z"
FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
FABLE_MODEL = "claude-fable-5-1"
REVIEW_WORDS = ("Review", "Recheck", "Verify", "CodeRead", "Reviewer")
EFFORT_SUFFIXES = (("XHigh", "xhigh"), ("Med", "medium"), ("High", "high"), ("Max", "max"))
ZERO = (0, 0, 0, 0)


def parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def pdt(ts: str | None) -> str:
    return "-" if not ts else parse_ts(ts).astimezone(PDT).strftime("%m-%d %H:%M:%S")


def tier(model: str) -> str:
    m = model.lower()
    for name in ("opus", "sonnet", "haiku", "fable"):
        if name in m:
            return name
    return "other"


def effort_of(description: str) -> str:
    for suffix, label in EFFORT_SUFFIXES:
        if description.endswith(suffix):
            return label
    return "?"


def scan(path: Path, lo: str, hi: str) -> dict:
    """Stream one transcript. In-window assistant usage is kept as the per-field max per (message id, request id).
    Records before lo are counted separately (records, messages, tokens); records at or after hi are ignored."""
    per_msg: dict = {}
    model_of: dict = {}
    pre_msg: dict = {}
    pre_records = 0
    no_ts_records = 0
    bad_lines = 0
    stamps: list[str] = []
    for line in path.open(encoding="utf-8"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            bad_lines += 1
            continue
        ts = e.get("timestamp") or ""
        if ts >= hi:
            continue
        in_window = ts >= lo
        if not ts:
            no_ts_records += 1
        elif not in_window:
            pre_records += 1
        else:
            stamps.append(ts)
        msg = e.get("message") or {}
        if e.get("type") != "assistant" or not isinstance(msg, dict) or "usage" not in msg:
            continue
        key = (msg.get("id"), e.get("requestId"))
        target = per_msg if in_window else pre_msg
        u = msg["usage"] or {}
        cur = target.setdefault(key, [0, 0, 0, 0])
        for i, f in enumerate(FIELDS):
            cur[i] = max(cur[i], int(u.get(f) or 0))
        if in_window:
            model_of[key] = msg.get("model", "unknown")
    per_model: dict = defaultdict(lambda: [0, 0, 0, 0])
    msgs: dict = defaultdict(int)
    for key, vals in per_msg.items():
        for i, v in enumerate(vals):
            per_model[model_of[key]][i] += v
        msgs[model_of[key]] += 1
    pre_tokens = sum(sum(v) for v in pre_msg.values())
    return {"per_model": per_model, "msgs": msgs, "keys": set(per_msg), "stamps": stamps,
            "pre_records": pre_records, "no_ts_records": no_ts_records, "pre_msgs": len(pre_msg), "pre_tokens": pre_tokens, "bad_lines": bad_lines}


def worker_meta(path: Path) -> dict:
    """description, agent file, requested model from the sibling .meta.json; empty values when absent."""
    meta = path.with_suffix(".meta.json")
    d: dict = {}
    if meta.exists():
        try:
            d = json.loads(meta.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            d = {}
    return {"description": d.get("description") or "", "agent": d.get("agentType") or "?",
            "model": d.get("model") or "?"}


def add(a, b) -> list[int]:
    return [x + y for x, y in zip(a, b)]


def row(cells: list) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def fmt(v) -> list[str]:
    return [f"{x:,}" for x in v] + [f"{sum(v):,}"]


def models_str(msgs: dict) -> str:
    return ", ".join(f"{m} x{c}" for m, c in sorted(msgs.items())) or "-"


def is_confirm_target(description: str, meta_model: str, agent: str) -> bool:
    d = description.lower()
    return ("fable" in d or "fable" in meta_model.lower() or "fable" in agent.lower()
            or any(w.lower() in d for w in REVIEW_WORDS))


def collect(lo: str, hi: str):
    raw = [f"# make_cost.py window {lo} <= ts < {hi} (UTC); run {datetime.now(timezone.utc).isoformat()}"]
    total_by_model: dict = defaultdict(lambda: [0, 0, 0, 0])
    msgs_by_model: dict = defaultdict(int)
    lead_tier: dict = defaultdict(lambda: [0, 0, 0, 0])
    work_tier: dict = defaultdict(lambda: [0, 0, 0, 0])
    spawns: list[dict] = []
    sess_rows: list = []
    problems: list[str] = []
    notes: list[str] = []
    pre_lines: list[str] = []
    no_ts_by_session: dict = defaultdict(int)
    seen_keys: dict = {}
    dup_keys = 0
    for n, sid in SESSIONS:
        lead_path = PROJ / f"{sid}.jsonl"
        sub_dir = PROJ / sid / "subagents"
        if not lead_path.exists():
            problems.append(f"session {n} ({sid}): main .jsonl missing")
        if not sub_dir.is_dir():
            notes.append(f"session {n} ({sid}): no subagents folder (no worker transcripts to sum)")
        files = [("lead", lead_path)] + [(p.stem, p) for p in sorted(sub_dir.rglob("agent-*.jsonl"))]
        lead, workers = [0, 0, 0, 0], [0, 0, 0, 0]
        all_stamps: list[str] = []
        n_spawns = 0
        for name, path in files:
            if not path.exists():
                continue
            try:
                r = scan(path, lo, hi)
            except (OSError, UnicodeDecodeError) as exc:
                problems.append(f"session {n}: {path.name} unreadable: {exc}")
                continue
            if r["bad_lines"]:
                notes.append(f"session {n} {name}: {r['bad_lines']} unparseable lines skipped")
            if r["pre_records"]:
                pre_lines.append(f"- session {n} {name}: {r['pre_records']} timestamped records before {lo} left "
                                 f"out ({r['pre_msgs']} assistant messages, {r['pre_tokens']:,} tokens)")
            no_ts_by_session[n] += r["no_ts_records"]
            for key in r["keys"]:
                if key in seen_keys and seen_keys[key] != (n, name):
                    dup_keys += 1
                seen_keys[key] = (n, name)
            all_stamps += r["stamps"]
            stamps = sorted(r["stamps"])
            first, last = (stamps[0], stamps[-1]) if stamps else (None, None)
            tot = [0, 0, 0, 0]
            for model, v in r["per_model"].items():
                raw.append(f"s{n} {name} {model} msgs={r['msgs'][model]} first={first} last={last} in={v[0]} "
                           f"out={v[1]} cread={v[2]} ccreate={v[3]} total={sum(v)}")
                tot = add(tot, v)
                total_by_model[model] = add(total_by_model[model], v)
                msgs_by_model[model] += r["msgs"][model]
                bucket = lead_tier if name == "lead" else work_tier
                bucket[tier(model)] = add(bucket[tier(model)], v)
            if name == "lead":
                lead = tot
                continue
            workers = add(workers, tot)
            n_spawns += 1
            meta = worker_meta(path)
            desc = meta["description"] or f"UNNAMED({name})"
            spawns.append({"session": n, "id": name[6:14], "description": desc, "agent": meta["agent"],
                           "req_model": meta["model"], "effort": effort_of(desc), "msgs": dict(r["msgs"]),
                           "first": first, "last": last, "tot": tot})
        s = sorted(all_stamps)
        sess_rows.append((n, sid, lead, workers, s[0] if s else None, s[-1] if s else None, n_spawns))
    pre_lines.append("- records with no timestamp (metadata types such as last-prompt, mode, file-history-snapshot; "
                     "no usage counted from them), per session: "
                     + ", ".join(f"s{k}={v:,}" for k, v in sorted(no_ts_by_session.items())))
    return (raw, total_by_model, msgs_by_model, lead_tier, work_tier, spawns, sess_rows, problems, notes,
            pre_lines, dup_keys)


def build_tables(lo, hi, total_by_model, msgs_by_model, lead_tier, work_tier, spawns, sess_rows, problems, notes,
                 pre_lines, dup_keys) -> tuple[list[str], int]:
    md = ["# Stage E.36 session cost (tokens from transcript message.usage; times America/Vancouver)\n",
          f"[quote removed: 17 words]"
          f"(per-field max over its records). Token counts only, never estimated. Sessions still running when the "
          f"script ran keep growing.\n",
          f"Messages whose (message id, request id) appear in more than one file: {dup_keys}.\n"]
    if problems:
        md.append("MISSING OR UNREADABLE: " + "; ".join(problems) + "\n")
    if notes:
        md += ["Notes:"] + [f"- {x}" for x in notes] + [""]
    md.append("Records left out of the window:")
    md += pre_lines or ["- none"]
    md += ["\n## 1. Tokens per model (lead + workers, 14 sessions)\n",
           row(["Model", "Messages", "Input", "Output", "Cache read", "Cache creation", "Total"]),
           "|---|---|---|---|---|---|---|"]
    allv = [0, 0, 0, 0]
    for model, v in sorted(total_by_model.items()):
        md.append(row([model, f"{msgs_by_model[model]:,}"] + fmt(v)))
        allv = add(allv, v)
    md.append(row(["all", f"{sum(msgs_by_model.values()):,}"] + fmt(allv)))

    md += ["\n## 2. Tokens per session\n",
           row(["Session", "Id", "First record (local)", "Last record (local)", "Lead tokens", "Worker spawns",
                "Worker tokens", "Total"]), "|---|---|---|---|---|---|---|---|"]
    for n, sid, lead, workers, first, last, ns in sess_rows:
        md.append(row([n, sid[:8], pdt(first), pdt(last), f"{sum(lead):,}", ns, f"{sum(workers):,}",
                       f"{sum(lead) + sum(workers):,}"]))

    md += ["\n## 3. One row per worker spawn\n",
           row(["Session", "Description", "Agent file", "Models seen (message.model x records)", "Effort (suffix)",
                "First (local)", "Last (local)", "Input", "Output", "Cache read", "Cache creation", "Total"]),
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in sorted(spawns, key=lambda x: (x["session"], x["first"] or "")):
        md.append(row([s["session"], s["description"], s["agent"], models_str(s["msgs"]), s["effort"],
                       pdt(s["first"]), pdt(s["last"])] + fmt(s["tot"])))
    md.append(f"\nWorker spawns listed: {len(spawns)}.")

    lead_all = sum(sum(v) for v in lead_tier.values())
    work_all = sum(sum(v) for v in work_tier.values())
    grand = lead_all + work_all

    def share(x: int) -> str:
        return f"{x / grand:.1%}" if grand else "-"

    md += ["\n## 4. Delegation share\n", row(["Group", "Tokens", "Share of all tokens"]), "|---|---|---|",
           row(["lead (14 sessions)", f"{lead_all:,}", share(lead_all)]),
           row(["workers (all spawns)", f"{work_all:,}", share(work_all)]), "",
           row(["Model tier", "Lead tokens", "Worker tokens", "Total", "Share of all tokens"]), "|---|---|---|---|---|"]
    for t in sorted(set(lead_tier) | set(work_tier)):
        a, b = sum(lead_tier[t]), sum(work_tier[t])
        md.append(row([t, f"{a:,}", f"{b:,}", f"{a + b:,}", share(a + b)]))
    md.append("[quote removed: 16 words]")
    return md, grand


def build_confirmed(spawns: list[dict]) -> list[str]:
    md = ["# Stage E.36 models confirmed (from transcript message.model)\n",
          f"[quote removed: 17 words]"
          f"whose description holds {', '.join(REVIEW_WORDS)}. Expected model for a Fable spawn: {FABLE_MODEL}. "
          f"A row with any other model is flagged MISMATCH.\n",
          row(["Description", "Session", "Request", "Models seen (message.model x records)", "Flag"]),
          "|---|---|---|---|---|"]
    mismatches = 0
    multi: list[str] = []
    for s in sorted(spawns, key=lambda x: (x["session"], x["first"] or "")):
        if len(s["msgs"]) > 1:
            multi.append(f"- session {s['session']} {s['description']}: {models_str(s['msgs'])}")
        if not is_confirm_target(s["description"], s["req_model"], s["agent"]):
            continue
        bad = any(m != FABLE_MODEL for m in s["msgs"]) or not s["msgs"]
        mismatches += bad
        md.append(row([s["description"], s["session"], s["req_model"], models_str(s["msgs"]),
                       "MISMATCH" if bad else "ok"]))
    md.append(f"\nMISMATCH rows: {mismatches}.")
    md += ["\nSpawns with records from more than one model:"] + (multi or ["- none"])
    return md


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    os.nice(10)
    hi = sys.argv[1]
    lo = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_FROM
    (raw, total_by_model, msgs_by_model, lead_tier, work_tier, spawns, sess_rows, problems, notes, pre_lines,
     dup_keys) = collect(lo, hi)
    md, grand = build_tables(lo, hi, total_by_model, msgs_by_model, lead_tier, work_tier, spawns, sess_rows,
                             problems, notes, pre_lines, dup_keys)
    (OUT / "cost_raw.txt").write_text("\n".join(raw) + "\n", encoding="utf-8")
    (OUT / "ret_cost_tokens.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (OUT / "models_confirmed.md").write_text("\n".join(build_confirmed(spawns)) + "\n", encoding="utf-8")
    print(f"models={len(total_by_model)} spawns={len(spawns)} sessions={len(sess_rows)} problems={len(problems)} "
          f"dup_keys={dup_keys} grand_total={grand:,}")
    for model, v in sorted(total_by_model.items()):
        print(f"{model}: {sum(v):,}")


if __name__ == "__main__":
    main()
