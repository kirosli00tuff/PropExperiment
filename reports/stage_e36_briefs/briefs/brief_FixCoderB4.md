# Brief: FixCoderB4-OpusXHigh (lead session 10, 2026-11-04)

Objective (one): apply rulings R-S9-6, R-S9-7 and R-S9-8 to implementation B, with tests first. No build: the lead launches the rebuild. R-S9-5 needs no change in B.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- R/stage_e36_protocol_readings.md lines 424-432: the FD2 rulings, R-S9-9 and R-S9-11. R-S9-9 is a limit on this work: window values at closed marks do not change.
- W/FD2Trace_report.md lines 60-125 (causes K1, K2, K3) and 151-165 (blast radius).
- R/stage_e36_briefs/review/CodeRead_Rest.md lines 48-73 (B1, same defect, with line references and a proposed one-line fix; weigh it, it is not an order), 98-104 (S2), 153-157 (N15).
- W/FixCoderB3_progress.md, last 6 lines (test commands). W/implB/dayB36.py 165-225, W/implB/featB36.py 49-60, 102-131, 160-200, 238-250; follow what those lead to.
Do not read W/pipeline/feat36.py or the fix brief for A: the two implementations stay independent.

Steps. Keep W/FixCoderB4_progress.md, one line per step, times from `date`.
1. Tests first, new file W/implB/tests/test_rulings_s9.py. Write the hand values before any run. Cases:
   (a) R-S9-6: at the closed wall minute i = 211 (12:06) of an early-close axis (close 12:05), O(t) is undefined even when ZS and ZM bars are still fresh; every feature using O(t) is invalid there. List the columns.
   (b) R-S9-7 (i): sigma_zl over a history holding an early-close date pools 210 intervals from that date, not 278, by hand on a small history. Include the interval (12:05, 12:06]: it leaves too.
   (c) R-S9-7 (ii): a fit sample at a closed wall minute leaves the L1.3 fit, by hand.
   (d) R-S9-8: L1.4 at i = 0 on an FD2 axis is invalid when no bar on D was usable at t - 5, with a valid L1.1 at t. Also i = 1..4 stays as R-S9-11 (c) says.
   (e) Pins, passing before and after: F09 at a closed row i in 212..262 is 0 with flag 0 (R-S9-5, B's value today); the window references at a closed mark equal the 12:05 window (R-S9-9); C.3, C.4 and F10.7 masks of R-S5-A4; a regular date's values do not change.
   Run them on the old modules and list which fail. A test that passes on the old modules where you expected failure is a finding: report it.
2. Change the modules as the rulings say, each edit marked `# READING R-S9-x`. Nothing else, and no refactor. Sub-choices go in W/FeatureCoder2_readings.md under "R-S9 fix (FixCoderB4)", as RULES36 rule 8 asks.
3. R-S9-7 (iii): list every consumer of a wall-minute book state in B (file:line, what it uses, whether it now excludes closed minutes). Window sums on the mapped axis are out of scope (R-S9-9); list one only if you find a closed-time update inside it, and then stop and report.
4. Confirm or correct CodeRead_Rest N15 (no closed minute enters the sigma_ZS or sigma_ZM pools). Do not change them: the lead rules.
5. Run implB's test suite, not the repo suite (memory peak 6.9 GB). Give the pass count. If an existing test pins the old behaviour, name it and change it only if the ruling plainly requires it, and say so.

Boundaries: edit only W/implB/ (code and tests), W/FeatureCoder2_readings.md and your progress file. Do not touch W/pipeline/, tests_b4, the protocol readings, the freeze or anything under D. No builds, no real-date computation beyond reading axis facts. No label statistics (rule 4). No commits. Holdout stays sealed; report `unlocks_logged` at the end. If anything further seems needed, stop and report it: the lead rules, you do not.

Return (rule 10): paths, summary of at most 200 words (tests failing on the old modules, suite count, the consumers list in short, the N15 answer), and anything unfinished or for the lead to rule.
