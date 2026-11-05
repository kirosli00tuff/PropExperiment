# Brief: PipelineRecheck-FableXHigh (Stage E.36 B7 re-check; lead session 11, 2026-11-05)

You are an independent reviewer in a fresh context. You wrote none of this code and you did not review it before. Do not spawn workers; do not ask questions. Your verdict decides whether the pipeline may be frozen (prompt B7, docs/prompts/STAGE_E.36.md lines 189-200): GO, or NO GO with the items that must change. R/stage_e36_briefs/RULES36.md binds you (firewall rule 1, no outcomes rule 4).

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36. Protocol: R/stage_e34_zl_protocol_v1.1.md. Readings: R/stage_e36_protocol_readings.md (still a draft until the freeze).

Object: the fix round on the final codes, and the evidence for them.
- Code: A feat36 bf1ff5ecb006 (W/pipeline/feat36.py; grep "READING R-S9"; tests W/pipeline/tests/test_feat36_rs9.py). B implB a7a3cff0a685 (W/implB/dayB36.py, W/implB/featB36.py; grep "READING R-S9"; tests W/implB/tests/test_rulings_s9.py; old modules W/FixCoderB4_scratch/backup_d9190daf0083/).
- Rulings: readings file lines 414-end (Session 9, FD2, Review and Session 11 rulings). Earlier rulings by grep when one cites another.
- Sub-readings: W/FeatureCoder_readings.md "R-S9 fix (FixCoderA3)" and W/FeatureCoder2_readings.md "R-S9 fix (FixCoderB4)".
- Why: W/FD2Trace_report.md (all), and its limits in section 8.
- Evidence: W/B3_agreement.md "Run r5", W/b3_runs/r5full.md, W/b3_runs/r5.md, W/b3_runs/r5labfull.md (labels on all 796 dates, R-S11-5, R-S11-6; B3Full had not seen it); W/B4_synth.md "Run r5"; W/b4_runs/LT12_r5.json; W/B4_leakage.md "Run r5" (LT smoke, LT11). The long leak tests (LT1, LT7, LT8) are running now and their results are not ready: your GO is conditional on them, and the lead reads them against the targets in W/B4_leakage.md.
- Earlier reviews: R/stage_e36_briefs/review/PipelineReview.md, CodeRead_Feat.md, CodeRead_Lab.md, CodeRead_Rest.md, MathReview.md. Read their findings by section. The first PipelineReview pass was partial by its own words; the CodeRead reports were added to cover the code.

Focus:
1. For each of R-S9-5 to -9, R-S9-11, R-S11-1 and R-S11-2: is it the conservative reading the binding order supports (protocol v1.1, then the prompt, V43, V50, V51, V55, V56, V58, then E.33 for what it cites)? Do both codes implement it, and did nothing else move? R-S9-7 above all: it moves values on 78 dates. Check its reach through sigma_ZL: C.6, L2.7-L2.9, L1.3 and the TB barrier, and look for any reader of sigma_ZL or a wall-minute book state that the fixers' consumer lists leave out. R-S11-2 chose the less strict side on purpose; say whether you object.
2. R-S9-9 keeps windows at closed marks on the mapped axis, and corrects the effect sentences of R-S3-E17 and R-S5-A4. Does the record support that, and is the size stated correctly? R-S9-3 (the full label store exists before C1) and R-S9-10 (silent feed gap): are they sound?
3. The FD2 finding: all 164 differing rows have row_ok 0 and entry_ok 0 in all five labels (B3Full recomputed this; see "Run r5"). Recompute it yourself from the flag columns only (W/FD2Trace_scratch/s5_flags.tsv lists the rows). Does anything else reach a search row from those rows, for example the fit samples or the trailing references?
4. N-C1: confirm from the code that the P6.4 runner never re-simulates a TB barrier through cost36 at L = 0.3 s (W/pipeline/search36.py, run_search36.py, select36.py; follow the calls).
5. Is any BLOCKING or SHOULD FIX item from the five earlier reports still open on disk? For each, name the ruling or the code line that closes it. Check the lead's "Other NOTEs: no change" against the NOTEs themselves: is one of them more than a note?
6. The tests: do the new tests in test_feat36_rs9.py and test_rulings_s9.py pin hand values independent of the code, on real early-close and FD2 axes? Say what no test or compare exercises. Run those two files, targeted.
7. Read the agreement evidence: does "0 cells" in r5full, r5 and r5labfull mean what the lead will say it means? Check the compare's coverage on the 796 dates, and whether anything that matters is outside what compare_b3 compares.

Rules: at most 2 processes, nice 10, `free -m` first; targeted test files only (the whole suite peaks near 7 GB); no builds of any tree; do not run compare_b3.py; no edits under W/pipeline/ or W/implB/ or the readings; no label value or statistic except the flag counts in focus 3; no Databento. Scratch under R/stage_e36_briefs/review/recheck_scratch/Pipeline/. Times from `date`, America/Vancouver. A long LT job may be running: never stop one.

Output: R/stage_e36_briefs/review/PipelineRecheck.md, written as you go: the verdict at the top, then findings graded BLOCKING, SHOULD FIX or NOTE with file:line, what you read and what you did not. Return the path and a summary of at most 200 words. The lead confirms your model from the transcript.
