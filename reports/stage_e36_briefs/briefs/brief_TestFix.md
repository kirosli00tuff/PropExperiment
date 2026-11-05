# Brief: TestFix-OpusHigh (lead session 8, 2026-11-04)

Objective (one): bring the synthetic plant oracle and LT12 in line with the rulings (R-S8-2, R-S8-3). Test code only.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work, T = W/pipeline/tests_b4,
D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Read, and nothing else whole:
- R/stage_e36_briefs/RULES36.md (all of it; it binds you).
- R/stage_e36_protocol_readings.md: "Session 8 rulings" (end of file), R-S3-E06 (lines 200-205), R-S5-B1 (lines 323-325), R-S5-B2
  (lines 326-331), R-S7-2 (lines 361-366); find R-S5-A3 by grep. F10.7's row is R/stage_e34_zl_protocol_v1.1.md line 433.
- W/B3_agreement.md lines 455-470 (LT12 findings, the 5 probes). W/B4_synth.md lines 329-339, 341-369, 371-373.
- T/oracle_feat36.py around 370-385; T/lt12_cases36.py around 179-182; T/lt12_adapters36.py around 86; W/B3Check_scratch/lt12_per_case.py
  (the probes); W/SynthRerun_logs/scripts/oracle_r3_cs.py (the R-S5-A3 recount, which imports no builder).

Steps. Keep W/TestFix_progress.md, one line per step, times from `date`.
1. Oracle (R-S8-2). Change T/oracle_feat36.py to R-S5-A3's count times; it must import no builder. Before re-running, copy
   D/b4/synth/3602/plants_features_r3.json to D/b4/synth/3602/superseded/plants_features_r3_before_oracle_fix.json. Then
   `nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/tests_b4/run_synth_features36.py --seed 3602 --stage plants --tag _r3`
   from the repo root. Target: 0 of 800 hand cells mismatch, with the recount's reason stated beside each changed hand value.
2. Set TAG in T/test_synth36_features.py to "_r4" (FixCoderB3 writes the _r4 outputs in parallel). Run it once they exist; if they
   do not exist when you finish, say it is pending. The lead re-runs tests_b4 after both of you return.
3. LT12 (R-S8-3). Hand values before any run. Promote B3Check's 5 probes into T/lt12_cases36.py with their hand values. Add R-S8-1
   cases from W/B4_synth.md r3.4 b: bad state before both changes, values -1 and +1; bad update then a first good state and no
   later change, invalid. Bring ref_qi1s in line with R-S3-E06, R-S5-B1, R-S5-B2 (with its M_ZL check), R-S7-2 and R-S8-1. Make
   adapter_b read B's production path (AsOfStates.every_update, dayB36.py:293). Keep the 21 existing cases and their hand values;
   if one must change, stop and report why.
4. Run T/lt12_cross36.py --out W/b4_runs/LT12_r4.json and T/test_lt12_cross36.py, then a per-case table for REF, A and B (pattern:
   W/B3Check_scratch/lt12_per_case.py), written to W/TestFix_lt12_r4.md. Show that each promoted case discriminates: name the
   reading it rejects. FixCoderB3 is changing bookB36 in parallel, so B's R-S8-1 cases may fail until it finishes. Check
   W/FixCoderB3_progress.md and say which. Report any failure on A or REF as a finding; do not change A or B to make it pass.
5. `nice -n 10 uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b4` and give the counts.

Boundaries: edit only T/oracle_feat36.py, T/lt12_cases36.py, T/lt12_adapters36.py, T/test_synth36_features.py and tests of those.
Not feat36.py, not W/implB/, not T/run_synth_features36.py, not the protocol readings, not the freeze. Do not build a real feature
or label tree. At most 2 processes, nice 10. No heavy run 15:30-16:00 MST. No label statistics (rule 4). No commits. Holdout stays
sealed; report `unlocks_logged` at the end.

Return (rule 10): paths, summary of at most 200 words (plants mismatches, LT12 per-case result by implementation, tests_b4 count),
and anything unfinished or for the lead to rule.
