# Brief: B3Check-OpusXHigh (Stage E.36, lead session 3; launched after FixCoderA and FixCoderB return)

Objective (one): run B3 agreement round r3 between implementation A and implementation B on the 20 B3 dates
(features and labels), trace every disagreement, and check LT12's hand semantics against ruling R-S3-E06.

Read (by section): reports/stage_e36_briefs/RULES36.md (binding); reports/stage_e36_protocol_readings.md (all rulings,
B3 and R-S3); work/B3_agreement.md (runs r1-r2: method, tolerances, causes); work/TestCoder_readings.md and
work/TestCoder_progress.md (your predecessor's scripts and commands); tests_b3/compare_b3.py and its tests;
tests_b4/lt12_cases36.py and the LT12 runner; the fix reports work/FixCoderA_progress.md, work/FixCoderB_progress.md and
the "R-S3 fixes" sections of work/FeatureCoder_readings.md and work/FeatureCoder2_readings.md. You compare the two
implementations, so you may read both codes.

Trees (the lead fills the shas in the launch message): A features <A_SHA>, A labels 04a866e75225; B features <B_SHA>,
B labels 2f79e9945403; under /mnt/large-storage/market_data/PropExperiment/derived/e36/ (features/, labels/,
implB/features/, implB/labels/).

Do:
1. Run compare_b3.py on these trees (target: 0 cells outside the G7 tolerances in every feature and label column;
   day statistics equal). Report per column: cells compared, cells outside tolerance, bit-equal or not.
2. For each disagreement: the rows, the cause (code location in A and in B), and which side departs from which ruling
   or protocol line. Never fix pipeline or implB code; the lead orders fixes.
3. E77 check: do LT12's hand cases encode R-S3-E06 (when t_c is the last bid_1 change, the state set starts at the
   change's own state; old-price states sharing its ts_recv are out)? If a case encodes the other reading, correct
   that case's hand value to follow R-S3-E06 (test code only; record the change), then run LT12 on both
   implementations and report pass/fail per case.
4. Append "## Run r3" to work/B3_agreement.md (never overwrite r1-r2) with the results and the commands; keep
   work/B3Check_progress.md current (`date` times).
Compute: at most 2 processes at nice 10; check `free -m` first (stop below 2 GB). Labels appear only inside equality
comparisons; print agreement counts and mismatch locations only (rule 4). No model fit, no Databento, never touch
derived/e36/proofs/. Return (rule 10): paths, summary <= 200 words, open points.
