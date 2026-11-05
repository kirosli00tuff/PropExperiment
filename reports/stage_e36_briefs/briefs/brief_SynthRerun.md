# Brief: SynthRerun-OpusXHigh (Stage E.36, lead session 3; launched after FixCoderA and FixCoderB return)

Objective (one): re-run the record-level synthetic streams through both feature builders and both label builders on
the new codes, compare, and attribute every remaining difference.

Read (by section): reports/stage_e36_briefs/RULES36.md (binding); reports/stage_e36_protocol_readings.md (all rulings,
B3 and R-S3); work/B4_synth.md (all; section 6 has the rerun commands; section 4 the earlier causes);
work/SynthTestCoder_readings.md and work/SynthTestCoder_progress.md; the fix reports work/FixCoderA_progress.md and
work/FixCoderB_progress.md. Scripts: work/pipeline/tests_b4/ (synth_streams36, synth_source36, oracle_*36,
run_synth_labels36.py, run_synth_features36.py, attribute_f10_36.py). You may read both codes.

Do:
1. Before re-running, MOVE (never delete) the older code folders the comparers would see into a `superseded/`
   subfolder of the same tree, so each side has one code folder; record every move.
2. Run, unchanged scripts, seed 3602 (B4_synth.md section 6): run_synth_labels36.py --stage labels,compare,plants;
   run_synth_features36.py --stage feat,compare,tb,plants --tag _r3; attribute_f10_36.py <folder> _r3. Then run the
   tests_b4 folder (`uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b4`).
3. Report per column: cells compared and differing (A against B, and each against the hand oracles where they
   exist), with the cause of each remaining difference (code location in A and B) and whether a ruling decides it
   (name the side that departs). Expected: the five reading pairs of B4_synth.md section 4 are now decided by
   R-B3-F1..F5 and R-S3-E02/E06/E08/E11/E16/E17/E88; say for each whether its difference is gone.
4. Append "## Run r3" to work/B4_synth.md (never overwrite earlier runs); keep work/SynthRerun_progress.md current.
Never fix pipeline or implB code (report; the lead orders fixes). Synthetic data: any statistic allowed. At most 2
processes at nice 10, `free -m` first. No Databento; never touch derived/e36/proofs/. Return (rule 10): paths,
summary <= 200 words, open points.
