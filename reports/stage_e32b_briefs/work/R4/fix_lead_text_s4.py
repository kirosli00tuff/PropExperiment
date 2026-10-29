"""Session-4 lead corrections after the RecsAssembler's Lead check (2026-10-29 09:22 PDT): exact replacements in the
lead's own text, applied identically to work/R4/lead_sections.md and reports/stage_e32b_recommendations.md (where the
text appears verbatim); each count is checked (lead file exactly 1; recommendations file >= 1, reported)."""
from pathlib import Path

B = Path(__file__).resolve().parents[2]
FILES = [B / "work/R4/lead_sections.md", B.parent / "stage_e32b_recommendations.md"]
REPS = [
    ("(NQ, ZN, 6E, CL, GC) on ZL without a pass",
     "[quote removed: 19 words]"),
    ("6E, CL, GC and ZC on M2K and RTY at 60 minutes and longer",
     "[quote removed: 23 words]"),
    ("(MNQ: read by E.20 and E.21;", "(MNQ: read by E.16, E.20, E.21, C1b and E.23;"),
    ("[quote removed: 20 words]",
     "[quote removed: 23 words]"),
    ("dates after 2024-03 the test's daily hurdle rises",
     "dates of 2024-03..2025-03 (2026-06-17 onward is also unread) the test's daily hurdle rises"),
    ("the test runs on MNQ and RTY over their 273 unread dates,",
     "the test runs on MNQ and RTY over their unread 2024-03..2025-03 and 2026-06-17+ dates,"),
]
for f in FILES:
    s = f.read_text()
    for a, b in REPS:
        n = s.count(a)
        if f.name == "lead_sections.md":
            assert n == 1, (f.name, n, a[:50])
        print(f.name, n, "x", a[:48])
        s = s.replace(a, b)
    f.write_text(s)
