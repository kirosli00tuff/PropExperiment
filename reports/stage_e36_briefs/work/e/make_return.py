"""Stage E.36: fill W/e/return_body.md into reports/E.36_RETURN.md. Run after D5, the end checks and make_cost.py.
Tables come from their files; prose from W/e/return_body.md, return_verif.md, return_open.md, return_item13.md,
final_table.md. Lead script, session 14."""
import re
from pathlib import Path
W = Path("reports/stage_e36_briefs/work"); E = W / "e"
body = (E / "return_body.md").read_text()
ds = (W / "d/D_stats.md").read_text().splitlines()
sel = (W / "d/selection_table_200.md").read_text().splitlines()
# DIST: the D3 rows that matter, verbatim from D_stats.md section 2
keep = ("| series |", "|---|---|---|---|---|---|---|---|", "| real, all 200 ", "| real, with trades ", "| real, S_pool x {F15, T30} (the null's own grid), all ",
        "| null per-configuration, all ", "| null F15, all ", "| null T30, all ", "| null per-seed maxima over 20 configurations, among those that traded ")
i0 = ds.index("## 2. D3: the 200 real SR_d beside B5's null"); i1 = ds.index("### 2.1 The null, verified from B5_proofs.md and the files")
sec = ds[i0:i1]
rows = [x for x in sec if x.startswith(keep)]
lines_ = next(x for x in sec if x.startswith("Lines (source"))
dist = "\n".join(rows) + "\n\n" + re.sub(r" Source: .*$", "", lines_)
# TOP10: the first 10 rows of the selection table
hdr = next(k for k, x in enumerate(sel) if x.startswith("| rank |"))
top10 = "\n".join(sel[hdr:hdr + 12])
def rd(n):
    p = E / n
    return p.read_text().strip() if p.exists() else f"[MISSING {n}]"
# OPEN: the lead's list, then every R- entry, its first sentence, from the readings file
rd_lines = Path("reports/stage_e36_protocol_readings.md").read_text().splitlines()
ents = []; cur = None
for x in rd_lines:
    m = re.match(r"^(R-[A-Za-z0-9/-]+)\b", x)
    if m and not x.startswith("R-* ") and m.group(1) not in ("R-S5-A3,",):
        if cur: ents.append(cur)
        cur = [m.group(1), x[len(m.group(1)):].strip()]
    elif cur is not None and x.strip() and not x.startswith("#"):
        if len(cur[1]) < 170: cur[1] += " " + x.strip()
    else:
        if cur: ents.append(cur); cur = None
if cur: ents.append(cur)
rlist = "\n".join(f"- {a}: {b[:170].rstrip()}..." for a, b in ents)
opn = rd("return_open.md").replace("{{RLIST}}", rlist).replace("{{RCOUNT}}", str(len(ents)))
out = (body.replace("{{DIST}}", dist).replace("{{TOP10}}", top10).replace("{{CHECKS}}", rd("return_checks.md"))
       .replace("{{D5_ITEM13}}", rd("return_item13.md")).replace("{{DELEG}}", rd("return_deleg.md")).replace("{{VERIF}}", rd("return_verif.md"))
       .replace("{{OPEN}}", opn).replace("{{COST}}", rd("return_cost.md")))
assert "{{" not in out, re.findall(r"\{\{.*?\}\}", out)
Path("reports/E.36_RETURN.md").write_text(out)
s1 = out[out.index("## 1. Summary"):out.index("## 2. Guardrail evidence")]
print("return lines", out.count("\n"), "summary words", len(s1.split()) - 3, "R entries", len(ents), "missing", re.findall(r"\[MISSING [a-z0-9_.]+\]", out))
