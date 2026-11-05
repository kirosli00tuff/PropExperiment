# Brief: SynthR5-OpusHigh (lead session 11, 2026-11-05)

Objective (one): re-run the record-level synthetic streams through both feature builders on the final codes, re-run LT12 and the tests_b3 and tests_b4 folders, and report every non-pass with its cause. Change no implementation.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36.
Final codes: A feat36 bf1ff5ecb006; B implB a7a3cff0a685.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- R/stage_e36_protocol_readings.md lines 424-end (the rulings these codes implement).
- W/B4_synth.md lines 195-214 (rerun commands) and lines 418-end ("Run r4", the pattern to follow).
- W/TestFix_lt12_r4.md lines 1-8 (how LT12 was run and tabled). W/pipeline/tests_b4/test_synth36_features.py lines 18-24.

Do. Nice 10, at most 2 processes, `free -m` first; write W/SynthR5_progress.md, one line per step, times from `date`. Logs under W/SynthR5_scratch/logs/.
1. Label codes: check whether A's and B's label code_sha12 changed from what DERIVED/b4/synth/3602/labels_A and labels_B hold. If a code changed, or if sigma on any synthetic date changed, re-run run_synth_labels36.py --seed 3602 --stage labels,compare,plants; say which and why.
2. run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r5, then attribute_f10_36.py DERIVED/b4/synth/3602 _r5. Any move needed for the comparers stays inside DERIVED/b4/synth/3602/ (superseded/, listed), never under D/features, D/labels, D/implB or D/proofs. Target as r4: 0 cells in all 43 columns; plants 0 of 800; day statistics 0.
3. Does the synthetic calendar hold an early-close date or a single-interval (FD2) date? Answer from the generator and the run, with the dates. If it holds neither, say plainly that R-S9-5, -6, -7 and -8 are not exercised by this run, and that only the fixers' unit tests and the real compare carry them.
4. Change the single line TAG = "_r4" to TAG = "_r5" in W/pipeline/tests_b4/test_synth36_features.py (this is the only edit allowed under W/pipeline/).
5. LT12: lt12_cross36.py --out W/b4_runs/LT12_r5.json. Target as r4: 32 cases, REF, A and B 96 of 96.
6. Run (repo root, no PYTHONPYCACHEPREFIX) `uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b3 reports/stage_e36_briefs/work/pipeline/tests_b4`. Give pass, fail and skip counts; list each failure and skip with its cause.
7. Append "### Run r5 (SynthR5)" to W/B4_synth.md in the pattern of Run r4, and a short "Run r5" block to W/TestFix_lt12_r4.md's end only if a case changed. Never overwrite earlier runs.

Boundaries: never fix code under W/pipeline/ or W/implB/ except step 4; report differences, the lead orders fixes. Synthetic data only: any statistic allowed; no real label statistic (rule 4). No build under D/features or D/implB/features; no Databento; no commits; no worker spawns. Other workers run at the same time: W/B3_agreement.md and W/B4_leakage.md are theirs. Holdout stays sealed.

Return (rule 10): paths; a summary of at most 200 words (cells per check, plants, LT12, pytest counts, the answer to step 3); anything unfinished or for the lead to rule.
