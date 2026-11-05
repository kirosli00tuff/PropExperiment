"""E.36: list each subagent transcript of this session: description, models seen (message.model), assistant record
count, first and last record times (America/Vancouver). Reads only metadata fields; prints no message content."""
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SESSION = sys.argv[1] if len(sys.argv) > 1 else "f7d6621d-9f46-492a-af53-fda3f20c9c48"
D = Path.home() / ".claude/projects/-home-kiros-li-Documents-GitHub-PropExperiment" / SESSION / "subagents"
TZ = ZoneInfo("America/Vancouver")

def t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(TZ).strftime("%H:%M:%S") if s else "-"

for f in sorted(D.glob("agent-*.jsonl"), key=lambda p: p.stat().st_mtime):
    meta = {}
    m = f.with_suffix(".meta.json")
    if m.exists():
        try:
            meta = json.loads(m.read_text())
        except Exception:
            pass
    desc = meta.get("description") or meta.get("agentType") or "?"
    models, n_asst, first, last = Counter(), 0, None, None
    for line in f.open():
        try:
            r = json.loads(line)
        except Exception:
            continue
        ts = r.get("timestamp")
        if ts:
            first = first or ts
            last = ts
        if r.get("type") == "assistant":
            n_asst += 1
            mod = (r.get("message") or {}).get("model")
            if mod:
                models[mod] += 1
    print(f"{f.stem[6:14]} {desc:32s} {t(first)}-{t(last)} asst={n_asst:4d} models={dict(models)}")
