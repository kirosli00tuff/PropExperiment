# Brief: FixCoderB3-OpusXHigh (lead session 8, 2026-11-04)

Objective (one): apply ruling R-S8-1 to implementation B, rebuild B's full feature tree, and show what changed.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work,
D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- R/stage_e36_protocol_readings.md: "Session 8 rulings" (end of file), R-S5-B2 (lines 326-331), R-S7-2 (lines 361-366).
- W/B4_synth.md lines 341-369 (the finding, the marks, the trace).
- W/FixCoderB2_progress.md, last 15 lines (the build and test commands that worked).
- W/implB/bookB36.py, qi1s, about lines 535-600. Look at W/SynthRerun_logs/scripts/ for the scratch variant and marks_all.py.

Steps. Keep W/FixCoderB3_progress.md, one line per step, times from `date`.
1. Tests first, beside the existing ruling tests (find test_rulings_s5.py). Write the hand values before any run. Streams shaped
   like r3.4 b: (a) bad update as of q - 1 s, both sides change after it, state before each change good, value -1; (b) bad batch
   inside the second, both sides change after it, value +1; (c) bad update, then a first good state and no later change inside
   the second: both sides 0, invalid; (d) a bad state inside a set: invalid (pin of R-S5-B2); (e) the closed-time and other-id
   terms unchanged (pins). Run them on the old module and list which fail.
2. Change bookB36.qi1s as R-S8-1 (i) and (ii) say, marked `# READING R-S8-1`. Nothing else. If you think anything further is
   needed, stop and report it: the lead rules, you do not. Log any sub-choice in W/FeatureCoder2_readings.md under
   "R-S8 fix (FixCoderB3)" as RULES36 rule 8 asks.
3. Run implB's test suite (not the whole repo suite) and give the pass count.
4. Full rebuild of B only, detached, at most 2 processes, nice 10, resumable:
   `setsid nohup` on build_featB36.py --dates all --workers 2 --max-seconds 1800, log W/implB/logs/full_s8.log with an rc line at
   its end. It took 4 min 42 s last time. Check `ps -eo args | grep -E "build_featB36" | grep -vc grep` is 0 first; never run two.
   No heavy run 15:30-16:00 MST: if it cannot end by 15:30, wait and launch at 16:00. Wait for it with a blocking check, without
   a spinning loop, and never kill anything you did not start.
5. Compare the old tree D/implB/features/eee7b1119e28 with the new one on all dates: every feature column and every _day key.
   Counts only, values never printed. Expected 0 differing cells (the ruling's real-data claim); report the true count, and for
   any difference the date, column and cause. Write W/FixCoderB3_scratch/compare_eee7_vs_new.json.
6. Synthetic re-run, seed 3602, from the repo root:
   `nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_features36.py --seed 3602 --stage feat,compare,tb,plants --tag _r4`
   then W/pipeline/tests_b4/attribute_f10_36.py as in W/B4_synth.md r3.6, with _r4. Append "### Run r4 (FixCoderB3)" to W/B4_synth.md:
   differing cells per column (target 0 in all 43), the four marks of r3.4 b on both sides, plants result. The 12 F10_10 plant
   cells belong to the oracle (TestFix, in parallel): report them, do not fix them.

Boundaries: edit only W/implB/ (code, tests), W/FeatureCoder2_readings.md, W/B4_synth.md (append). Do not touch feat36.py or
anything A, tests_b4 code, the protocol readings, the freeze, derived trees other than B's new one and the synth outputs. Do not
move or delete anything under D/implB/features. TestFix edits tests_b4/lt12_*, oracle_feat36.py and test_synth36_features.py in
parallel. No label statistics (rule 4). No commits. Holdout stays sealed; report `unlocks_logged` at the end.

Return (rule 10): paths, the new code sha12, summary of at most 200 words (tests failing on the old module, suite count, build rc
and seconds, changed cells on real data, F10_8 cells on the synthetic stream), and anything unfinished or for the lead to rule.
