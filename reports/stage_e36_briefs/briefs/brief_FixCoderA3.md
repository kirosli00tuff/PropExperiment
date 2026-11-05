# Brief: FixCoderA3-OpusXHigh (lead session 10, 2026-11-04)

Objective (one): apply rulings R-S9-5, R-S9-6 and R-S9-7 to implementation A, with tests first. No build: the lead launches the rebuild.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- R/stage_e36_protocol_readings.md lines 424-432: the FD2 rulings, R-S9-9 and R-S9-11. R-S9-9 is a limit on this work: window values at closed marks do not change.
- W/FD2Trace_report.md lines 60-125 (causes K1, K2, K3) and 151-165 (blast radius).
- R/stage_e36_briefs/review/CodeRead_Feat.md lines 27-60 (SF1, same defect, with line references).
- W/FixCoderA2_progress.md, last 15 lines (test commands that worked). W/pipeline/feat36.py by line range only: 792-796, 1080-1094, 1150-1164, 1281-1297, 1337, 1380, 1420, 1475-1479; follow what those lead to.
Do not read W/implB/ or the fix brief for B: the two implementations stay independent.

Steps. Keep W/FixCoderA3_progress.md, one line per step, times from `date`.
1. Tests first, new file W/pipeline/tests/test_feat36_rs9.py. Write the hand values before any run. Cases:
   (a) R-S9-5: on an early-close axis (close 12:05), an F09 input at a closed row i in 212..262 is judged stale at wall t, so the value is 0 and flag 0.
   (b) R-S9-6: at the closed wall minute i = 211 (12:06), O(t) is undefined even when ZS and ZM bars are still fresh at 12:06; every feature using O(t) is invalid there. List the columns.
   (c) R-S9-7 (i): sigma_zl over a history holding an early-close date pools 210 intervals from that date, not 278, by hand on a small history. Include the interval (12:05, 12:06]: it leaves too.
   (d) R-S9-7 (ii): a fit sample at a closed wall minute leaves the L1.3 fit, by hand.
   (e) Pins, passing before and after: L1.4 at i = 0 on an FD2 axis is invalid (R-S9-8, A's value today); the window references at a closed mark equal the 12:05 window (R-S9-9); a regular date's values do not change.
   Run them on the old module and list which fail. A test that passes on the old module where you expected failure is a finding: report it.
2. Change feat36.py as the rulings say, each edit marked `# READING R-S9-x`. Nothing else, and no refactor. Sub-choices go in W/FeatureCoder_readings.md under "R-S9 fix (FixCoderA3)", as RULES36 rule 8 asks.
3. R-S9-7 (iii): list every consumer of a wall-minute book state in A (file:line, what it uses, whether it now excludes closed minutes). Window sums on the mapped axis are out of scope (R-S9-9); list one only if you find a closed-time update inside it, and then stop and report.
4. Report whether any closed minute enters the sigma_ZS or sigma_ZM pools (`_wall_bars`, the w - 2 fallback, `sigma_bar`). Do not change them: the lead rules. Give counts from code reading or a small hand axis.
5. Run A's feature tests only: `uv run pytest -q` on W/pipeline/tests/test_feat36.py, test_feat36_rs3.py, test_feat36_rs5.py, test_feat36_rs9.py. Give the pass count. If an existing test pins the old behaviour, name it and change it only if the ruling plainly requires it, and say so. Not the repo suite (memory peak 6.9 GB).

Boundaries: edit only W/pipeline/feat36.py, W/pipeline/tests/test_feat36_rs9.py, any pinned test named in step 5, W/FeatureCoder_readings.md and your progress file. Do not touch W/implB/, tests_b4, lab36, cost36, build_* scripts, the protocol readings, the freeze or anything under D. No builds, no real-date computation beyond reading axis facts. No label statistics (rule 4). No commits. Holdout stays sealed; report `unlocks_logged` at the end. If anything further seems needed, stop and report it: the lead rules, you do not.

Return (rule 10): paths, summary of at most 200 words (tests failing on the old module, pass count, the consumers list in short, the sigma_ZS/ZM answer), and anything unfinished or for the lead to rule.
