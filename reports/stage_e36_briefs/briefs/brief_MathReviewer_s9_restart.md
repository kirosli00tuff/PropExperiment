# Restart note for MathReviewer-FableXHigh (lead session 9, 2026-11-04)

Read after brief_MathReviewer.md; this note wins where they differ. That brief predates the fix rounds.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work,
D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Final code. Use only these trees:
- A: feat36 b6c0249d60c7. Features D/features/b6c0249d60c7/ (816 dates). Labels D/labels/04a866e75225/<LABEL>/ (796 dates x 5, sigma from
  features/b6c0249d60c7/_day).
- B: implB d9190daf0083. Features D/implB/features/d9190daf0083/ (all dates). Labels D/implB/labels/2f79e9945403/<LABEL>/ (the 20 B3 dates
  only; label code unchanged).
So labels stay on the 20 B3 dates, as the brief says. For features the limit is lifted: at least 3 of your feature values fall on dates outside
those 20, and at least 1 of those on an FD2 date (W/B3_agreement.md lines 439-448; for example 2020-12-24, 2021-07-06, 2022-11-25), because B3
holds no FD2 date.

State of the stage:
- B5 is PASS: the 40 production proof seeds finished (W/B5_proofs.md, review/ProofVerify.md). No proof job is running; ignore the brief's
  remarks about one. Your section 2 still stands: recompute the thresholds from the formulas, not from those files.
- Rulings since the brief are in R/stage_e36_protocol_readings.md: "Fix-round rulings" (R-S5-*, from line 276), "Session 7 rulings" (R-S7-*,
  from line 350), "Session 8 rulings" (R-S8-*, from line 390), "Session 9 rulings" (R-S9-*, end of file). Earlier ones (R-B3-F*, R-S3-*) are in the same file. Read by section.
- R-S8-1 overrules a coder's stricter check (FeatureCoder2-8's bad term in F10.7 QI1s): the lead chose A's values for both implementations.
  You may object. Judge it against F10.7's text (R/stage_e34_zl_protocol_v1.1.md line 433), R-S5-B2 and R-S7-2. The case: W/B4_synth.md
  lines 341-369.
- Agreement so far: B3 r3 0 disagreements on the 20 dates (W/B3_agreement.md, "Run r3"); synthetic runs r3 and r4 (W/B4_synth.md).
- Not exercised by the synthetic stream, so your hand values are worth most here: R-S3-E02, R-S3-E11, R-S3-E16 (L1.7), R-S3-E17, R-S3-E88,
  R-S7-1. Cover as many as real dates allow, and name any you could not reach.
- LT results are not ready. They reach you in the re-check round, if one is needed.

Rules for this run: at most 2 processes, nice 10, `free -m` first, targeted test files only, no builds of any tree. Do not run compare_b3.py:
a sibling worker (FullCompare) runs the full-tree comparison. Do not write under W/pipeline/, W/implB/ or the protocol readings. No label
statistics (rule 4). A disagreement is a finding for the lead to rule on; do not fix anything.

Return per the brief's last line. The lead confirms your model from the transcript, so you need not report it.
