# Restart note for PipelineReviewer-FableXHigh (lead session 9, 2026-11-04)

Read after brief_PipelineReviewer.md; this note wins where they differ. That brief predates the fix rounds.

R = /home/kiros-li/Documents/GitHub/PropExperiment/reports, W = R/stage_e36_briefs/work,
D = /mnt/large-storage/market_data/PropExperiment/derived/e36.

Final code:
- A: feat36 b6c0249d60c7. Features D/features/b6c0249d60c7/ (816 dates). Labels D/labels/04a866e75225/ (796 dates x 5).
- B: implB d9190daf0083. Features D/implB/features/d9190daf0083/ (all dates). Labels D/implB/labels/2f79e9945403/ (the 20 B3 dates; label code unchanged).

State of the stage (what changed in your evidence list):
- B5 is PASS. The 40 production proof seeds finished: W/B5_proofs.md, the independent recomputation review/ProofVerify.md, D/proofs/summary.json.
  No proof job is running; ignore the brief's remarks about one. Judge the design, and also say whether the verdict follows from the report.
  The lead's open items on B5: R/stage_e36_STATE.md lines 540-541 (items (a)-(c)).
- Rulings since the brief are in R/stage_e36_protocol_readings.md: "Fix-round rulings" (R-S5-*, from line 276), "Session 7 rulings" (R-S7-*,
  from line 350), "Session 8 rulings" (R-S8-*, from line 390), "Session 9 rulings" (R-S9-*, end of file). The file stays a DRAFT until the freeze.
- R-S8-1 overrules a coder's stricter check (FeatureCoder2-8's bad term in F10.7 QI1s). You may object: focus 3 asks whether each ruling is
  the conservative reading the binding order supports, and this is one where the lead chose the less strict side. The case:
  W/B4_synth.md lines 341-369; F10.7 is R/stage_e34_zl_protocol_v1.1.md line 433.
- B3: W/B3_agreement.md "Run r3" (0 disagreements on the 20 dates; stream-count gaps traced to definitions). B3 holds no FD2 date; R-S8-4's
  full-tree comparison is running under a sibling worker (FullCompare), and its result comes to you in the re-check round.
- B4: W/B4_synth.md, runs r3 and r4 (r4 is FixCoderB3's, after R-S8-1). LT12 was rebuilt under R-S8-3: W/TestFix_lt12_r4.md, W/b4_runs/LT12_r4.json.
- Not exercised by the synthetic stream: R-S3-E02, R-S3-E11, R-S3-E16 (L1.7), R-S3-E17, R-S3-E88, R-S7-1. This answers part of your focus 5.
  Say whether any of them needs a planted case before the freeze.
- LT1, LT7, LT8 and LT11 on the final shas have not run yet. Their code is yours to review now; their results come in the re-check round. Your
  verdict therefore states what it is conditional on: a GO here means GO, subject to those results.

Rules for this run: at most 2 processes, nice 10, `free -m` first, targeted test files only (not the whole suite: it peaks near 7 GB), no
builds of any tree. Do not run compare_b3.py. Do not edit code. No label statistics (rule 4).

Return per the brief's last line. The lead confirms your model from the transcript, so you need not report it.
