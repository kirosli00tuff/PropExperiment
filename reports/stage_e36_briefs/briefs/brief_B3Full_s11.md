# Brief: B3Full-OpusHigh (lead session 11, 2026-11-05)

Objective (one): compare A and B on the final codes, on the whole OOF store and on the 20 B3 dates, and say whether each side's change from its previous code is exactly what the rulings say. Change no implementation.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, D = /mnt/large-storage/market_data/PropExperiment/derived/e36.
Final codes (the lead's rebuilds are finished before you start): A features D/features/bf1ff5ecb006; B features D/implB/features/a7a3cff0a685. Previous trees: A D/features/b6c0249d60c7; B D/implB/features/d9190daf0083. Labels: A new tree under D/labels/ (one folder, read its manifest); B new tree under D/implB/labels/2f79e9945403 unless the manifest says otherwise. The previous A label tree: D/labels_superseded_s9/04a866e75225.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you; rule 4: labels are agreement counts and locations only, never a value or a statistic).
- R/stage_e36_protocol_readings.md lines 424-end (FD2 rulings R-S9-5 to -8, Review rulings R-S9-9 to -11, Session 11 rulings).
- W/B3_agreement.md lines 390-410 and 470-482 (run r3 and its commands). W/b3_runs/r3full.md: lines 1-12 and its feature table. W/FD2Trace_report.md lines 151-165 (blast radius).
- W/pipeline/tests_b3/compare_b3.py: its argparse block only.

Do. Nice 10, at most 2 processes, `free -m` first; write W/B3Full_progress.md, one line per step, times from `date`.
1. Full compare: compare_b3.py --run r5full --families features,day --dates <comma list of the 796 parquet names under A's tree> --day-dates common --a-features D/features/bf1ff5ecb006 --b-features D/implB/features/a7a3cff0a685. Target 0 cells, 0 keys (51 s at r3full).
2. B3: compare_b3.py --run r5 --a-features ... --b-features ... --a-labels <A labels> --b-labels <B labels>. Target 0 disagreements, every column and every _day key.
3. Trace any difference from 1 or 2 to a record, and name the ruling that decides it or say none does. If it touches readings FixCoderB4-2 or R-S11-2, say so first in your return. Do not fix anything.
4. Old against new, per side, features and _day (a small script under W/B3Full_scratch/, not in the pipeline): dates, rows and columns that changed, and the max absolute change per column. Expected from the rulings, and test each one: closed rows i = 211-262 of the half days (F09 family, flags C_11, C_12; R-S9-5, R-S9-6); FD2 i = 0 rows on B only (L1_4, C_11; R-S9-8); sigma_zl on 78 dates, with C_6, L1_3, L2_7, L2_8, L2_9 moving on those dates and nothing else (R-S9-7); sigma_zs and sigma_zm unchanged. Give the actual number of dates where sigma_zl changed and its smallest and largest relative change. Any change outside this list is a finding: report it.
5. Labels, counts only: per label, how many of the 796 parquets are byte-equal to the previous tree. Expected: F15, F30, F60 all equal; T15, T30 differ only on dates where sigma_zl changed. Report the two date sets' difference. Confirm the sigma source in the label manifest is features/bf1ff5ecb006/_day, sigma_zl finite and positive on all 796 OOF dates, 816 _day files. Report the label code_sha12.
6. Counts the readings ask for at the B7 close (R-S9 "Other NOTEs"), flags and counts only: updates_crossed_or_locked_good summed over the 796 _excl files is 0; records_zl > 0 on all dates; definition found on all dates.
7. Also verify FD2Trace's claim from the new label tree, flags only: row_ok and entry_ok are 0 in all five labels on the 164 rows of W/FD2Trace_scratch/s5_flags.tsv.
8. Append "## Run r5" to W/B3_agreement.md (tables, commands, times); never overwrite earlier runs.

Boundaries: read only under D except your own run outputs; no build; nothing under W/pipeline/ or W/implB/ is edited; no label value or statistic; no model fit; no Databento; no commits; no worker spawns. Holdout stays sealed. Other workers run at the same time: W/B4_synth.md, W/B4_leakage.md and tests_b4 are theirs.

Return (rule 10): paths; a summary of at most 200 words (r5full cells and keys; r5 cells; the list in step 4 as confirmed or not; label equality counts; the counts of steps 6 and 7); anything unfinished or for the lead to rule.
