# Brief: FixCoderA-OpusXHigh (Stage E.36, lead session 3, 21:05 PDT 2026-10-29)

Objective (one): apply the lead's rulings R-S3-E11, R-S3-E16, R-S3-E17 and R-S3-E88 to pipeline A (Coder-A's
features), with tests, then rebuild the 20 B3 dates and re-run DC3. You are a fresh worker continuing FeatureCoder's
code; FeatureCoder's session cannot be messaged.

Read first (by section): reports/stage_e36_briefs/RULES36.md (all; binding) and INTERFACE36.md (the parts you touch);
reports/stage_e36_protocol_readings.md, sections "B3 rulings" and "Ruling-sheet rulings (lead session 3...)" (the
rulings you apply, verbatim; R-B3-F1..F5 are already in A's code); protocol reports/stage_e34_zl_protocol_v1.1.md
lines 355-445 (G1-G4, F09, C, F10); reports/stage_e36_briefs/work/readings_ruling_sheet.md entries E11 (lines 264-279),
E16 (311-325), E17 (327-337), E88 (762-778); work/FeatureCoder_readings.md and work/FeatureCoder_progress.md (your
predecessor's choices, build commands and test names). Code: work/pipeline/feat36.py, build_features36.py,
work/pipeline/tests/test_feat36.py (and any test file of feat36 that exists).

Do:
1. R-S3-E11: one sweep test per trade set, at the F_LAST record at or after the set's last T, counted at that batch
   end's ts_recv; the refill window opens there. R-S3-E16: L1.7 invalid when, inside its 15-minute window, a root's
   bars carry two instrument ids. R-S3-E17: C.3, C.4 and F10.7 at a decision minute after an early halt are read as of
   the wall minute; where that state is not a valid book the value is invalid (never a copied halt-time state).
   R-S3-E88: a refill test is not computable when (i) it would read a bad state (its batch, or the state before it, is
   bad) and a computable sweep at its price on its side, or a not-computable set, lies within the 100 ms before it; or
   (ii) its states are good, it makes p the touch again, no computable sweep at p matches, and a not-computable set
   lies within the 100 ms before it. Mark each change `# READING R-S3-Exx`.
2. Hand-built tests, one or more per ruling, answers computed by hand inside the test, each failing on the old code
   (say so). Run feat36's whole test set: `uv run pytest -q -p no:cacheprovider <files>`.
3. Rebuild the 20 B3 dates with the new code (same command form as FeatureCoder's final 20-date build; `nice -n 10`,
   ONE process: the lead's 8-process proof job is running). Report: new code sha12, output tree under
   /mnt/large-storage/market_data/PropExperiment/derived/e36/features/<sha12>/, and changed cells per column against
   tree 5be8b08cb94a (counts and locations only; features are allowed on real data); sigma, fronts, segment, l13
   equal or not.
4. Re-run DC3 on the final code: reports/stage_e36_briefs/work/DataCounts/dc3.py unchanged (see work/DC_counts.md for
   its use); write the new counts to work/DataCounts/dc3_counts_r2.json (never overwrite dc3_counts.json) and report
   the per-bucket differences against dc3_counts.json.
5. Append a section "R-S3 fixes (FixCoderA)" to work/FeatureCoder_readings.md: what changed, tests, any new sub-choice
   (rule 8; the lead rules it). Keep work/FixCoderA_progress.md current (one line per step, `date` times).

Boundaries: pipeline A only. Never open anything under work/implB/, work/FeatureCoder2_*, work/LabelCoder2_*, or
derived/e36/implB/ (implementation independence). Do not touch lab36.py, build_labels36.py, search36, select36,
run_search36, synth36, run_proofs36, cost36, guard36, data36, cal36 (report if a fix seems to need one). Never touch
derived/e36/proofs/ or the running proof job. No label statistic, no model fit (rule 4). Superseded trees stay in place.
Return (rule 10): paths, summary <= 200 words (new sha12, tests, changed cells per column, DC3 differences), anything
unfinished, readings added.

## Restart addendum (lead session 4, 2026-11-04 03:11:05 MST; overrides the lines above where they conflict)
- Your first attempt (started 21:06-21:09 PDT 2026-10-29) was cut by the usage limit after reading only. It wrote the
  start lines of work/FixCoderA_progress.md and changed no other file (the lead checked every action in its
  transcript). Append a "restart" line to that progress file and continue there. The copy of feat36.py it put in /tmp is gone (reboot); a backup copy, if you want one, goes under work/FixCoderA_scratch/, never /tmp.
- The 40-seed proof run ENDED (rc=0 at 22:16:28 PDT 2026-10-29). Read "the running proof job" above as ended; never
  touch derived/e36/proofs/ or run_proofs36.py all the same.
- Step 3 compute: up to 3 processes at nice 10 (replaces "ONE process"), `free -m` first; stop if available memory
  falls below 2 GB. The other fix coder may rebuild at the same time (at most 2 heavy jobs at once).
- The system clock now prints America/Vancouver as MST (UTC-7, the same offset as PDT); log `date` output as printed.
