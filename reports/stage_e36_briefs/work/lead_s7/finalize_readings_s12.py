"""[quote removed: 16 words]"""
import hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

R = Path("reports/stage_e36_protocol_readings.md")
now = datetime.now(ZoneInfo("America/Vancouver")).strftime("%H:%M:%S %Z %Y-%m-%d")
text = R.read_text(encoding="utf-8")

OLD_STATUS = ("Status: DRAFT (lead, opened 2026-10-29 17:05 PDT). Finalised and hashed before the B7 pipeline freeze; "
              "its sha256 enters\nthe freeze list and every C1 registration record.")
NEW_STATUS = (f"Status: FINAL (lead session 12, {now}; opened 2026-10-29 17:05 PDT). Hashed before the B7 pipeline "
              "freeze; its sha256 enters\nthe freeze list and every C1 registration record.")
assert text.count(OLD_STATUS) == 1
text = text.replace(OLD_STATUS, NEW_STATUS)

PLACEHOLDER = "(further coder readings to be filled)\n\n"
assert text.count(PLACEHOLDER) == 1
text = text.replace(PLACEHOLDER, "")

CLOSE = f"""
### Session 12: B7 close (lead, written {now}; no outcome read)
R-S12-1 Results at the freeze, by file pointer (PipelineReview SF2; PipelineRecheck condition 1). work/ is reports/stage_e36_briefs/work/. Final codes: A features bf1ff5ecb006, A labels 04a866e75225, B features a7a3cff0a685, B labels 2f79e9945403.
- LT1 A r5a: 200 of 200 pass, 0 columns outside G7, 0 draws with rows after t (work/b4_runs/LT1_r5a.log; DERIVED/b4/lt1/r5a/).
- LT1 B r5b: 200 of 200 pass, 0 columns outside G7; B writes rows after t on all 200 draws, reported only, as in the timing run (work/b4_runs/LT1_r5b.log).
- LT7 r5a: 0 failures on 3,920 decision checks, 195 decided-trade fills, 784 both-side fills, 578 fill-vs-table checks and 392 entry_ok checks; 0 missing inputs (work/b4_runs/LT7_r5a.json).
- LT8 recompute A r5a: 200 of 200 pass, no failed draw; run 2 changed 3,058 column cells, all in L1_1-8 and L2_1-9 (DERIVED/b4/lt8/r5a/summary.json; work/b4_runs/LT8_r5a.log).
- LT8 count r5: 796 dates, 122 of 209,348 grid minutes by ts_event, 0 by ts_recv, unchanged from r3, so R-S9-4 stands (work/b4_runs/LT8_count_r5.json).
- LT11 A and B r5: 796 dates, 209,348 rows, 0 violations, flag-0 row shares F09c 0.24795 and F09p 0.15178, A and B identical (work/b4_runs/LT11_A_r5.json, LT11_B_r5.json).
- LT2 r5full: 796 dates x 5 labels on both sides, 1,465,470 kept rows and entry minutes, 0 violations, 0 unexplained, 0 calendar-disagreement dates, 0 bad feature t_ns on either side (work/b4_runs/LT2_r5full.json).
- DC3 r5: byte-identical to r3 and r2, which closes E67 on the final A code (work/DataCounts/dc3_counts_r5.json).
- Agreement: r5full 0 cells and 0 keys, r5labfull 0 of 3,980 tables (work/B3_agreement.md "Run r5").
- Tests (work/b7_close/): main suite 1 failed, the known tests/test_h6_rod_run.py::test_the_lead_set_constants_and_the_cli_refuses_a_wrong_freeze_sha; 8,113 passed, 8 skipped, 3 xfailed. pipeline/tests 539, tests_b3 12, tests_b4 92, implB/tests 169, lead tools 56, all passed.
R-S12-2 Two reads of the label store before C1, with R-S9-3's standing (P1.2 and RULES36 rule 4 forbid statistics and fits, not values on disk). (a) LT2 ran on the full store before C1, not after it as work/B4_leakage.md "Pending" had planned; no protocol text sets that order, and a failure found now costs no trial. It reads only i, t_ns, entry_ok, row_ok and span_end_ns, and saves counts of rows and violations. (b) search36.load_tables ran over the final stores on all 5 labels (work/lead/dry3/dry_load.py), so every check the search makes when it loads a table was tried before registering; all 5 passed. It printed pass or fail, shapes and fingerprints only. Neither computed nor printed a class share, a mean, a net or a fit.
R-S12-3 R-S9-3's hash check, made concrete. The label manifest holds the code files' sha256s, not table hashes. So at C1 the check is: build_labels36.code_identity() equals the manifest's code_sha12 and code_files; every (label, date) DONE marker carries that sha, on TB labels with the manifest's sigma source; no table file is newer than r5labfull's compare; and a sha256 list of every label and feature table is written at C1 as the reference for later checks. The C1 record states the result.
R-S12-4 LT8's recompute ran on A, the production code; the protocol's text (v1.1:450-454) asks it of the pipeline's features. On B the recompute ran on 3 draws only at r5 (smoke_s11, 3 of 3), and LT1 r5b covers B's truncation on all 200 draws. This is logged so that R-S12-1 is not read as a B result for LT8.

End of the readings: nothing is added after C1 (P0.2).
"""
text = text.rstrip("\n") + "\n" + CLOSE
R.write_text(text, encoding="utf-8")
print("readings FINAL", now, "sha256", hashlib.sha256(R.read_bytes()).hexdigest(), "lines", text.count("\n"))
