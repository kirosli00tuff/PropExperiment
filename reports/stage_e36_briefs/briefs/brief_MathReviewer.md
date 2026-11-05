# Brief: MathReviewer (Stage E.36 B7, second bullet; Fable 5.1 xhigh, model confirmed from the transcript)

You are an independent reviewer for the E.36 lead, in a fresh context. You wrote none of this code. Do not spawn
workers; do not ask questions; decide conservatively and say so. RULES36.md binds you.

## Objective (prompt B7, second bullet)
1. Recompute by hand 10 feature values (at least 4 from F10, from raw MBP-1 records) and 10 labels, on trade dates of
   your own choice, and compare them with both implementations: Coder-A (production, pipeline/) and Coder-B
   (independent, implB/).
2. Recompute the B5 threshold arithmetic.

## 1. Hand recomputation (REPO = /home/kiros-li/Documents/GitHub/PropExperiment)
- Choose your dates among the 20 B3 dates (REPO/reports/stage_e36_briefs/b3_dates.json), where both implementations'
  tables exist. Choose the decision times yourself and record why.
- "By hand" means a short, explicit script of your own that reads raw records through the raw loaders of
  REPO/reports/stage_e36_briefs/work/pipeline/data36.py (load_zl_raw, load_bars_raw, zl_definitions; every read goes
  through guard36), applies the P1.2 drops itself, and computes each value step by step from the protocol text. Do
  not import or copy any feature or label code from pipeline/ (feat36, lab36, build_*) or implB/. Print the
  intermediate quantities (batches, touch states, window sums, the trailing references, the L1.3 fit, the touch prices
  at t + L and at the exit, the barrier crossing) to your work files, not to your context.
- Cover: at least one feature from each block C, F09c, F09p, F10, including the hard ones: F10.7 QI1s (book states
  per lead ruling R-B3-F1, the pre-open rule R-B3-F2), F10.9 CR5 (batch-scoped removals; DataCounts DC2 found that
  in 10.42% of at-touch fills the touch-size reduction appears only in a later batch: check how the protocol text and
  both implementations treat that case), an OFI with its trailing 20-date reference (and R-B3-F3's one-sided-pair
  rule if a case occurs), a sweep or refill (F10.10/F10.11), the L1.3 fit, and a window across the 08:30 open on the
  open-time axis; labels of both types (FH and TB), at least one TB with a barrier hit, the exclusion flags (entry_ok,
  row_ok) of at least two minutes near a release window or the limit band (2022-10-21 fails the limit rule all day),
  and the P3.7 weight of at least two rows.
- Compare with Coder-A's tables (features: /mnt/large-storage/market_data/PropExperiment/derived/e36/features/<sha>/,
  labels: .../derived/e36/labels/<sha>/<LABEL>/) and Coder-B's (.../derived/e36/implB/features/<sha>/,
  .../implB/labels/<sha>/<LABEL>/): use the code shas the lead names in your launch message (the final ones after the
  B3 fixes).
- Tolerance (protocol G7): features within 1e-9 relative (1e-12 absolute near 0); labels and classes exactly.
- No outcomes before registration (RULES36 rule 4): label VALUES appear only inside these equality checks. Never
  compute or report a class share, mean net or any other statistic of labels.

## 2. B5 threshold arithmetic
Recompute independently, from the formulas, not from the code under review: protocol v1.1 P7.2's thresholds at
N 1038 (SR0, G3, b_test unrounded and its pinned 0.166967, G4; T_disc 796, T_test 870) with the functions P7.1 names
(reports/stage_e32_briefs/protocol/p7_final.py); P4.2's figures under protocol 0.4's substitutions at N 1038 and the
binomial figures 0.91 and 0.26; 1/sqrt(796) = 0.0354; and the plant calibration of
REPO/reports/stage_e36_briefs/work/ProofCoder_calibration.json against work/pipeline/synth36.py (the oracle's class
probabilities and class means, beta 0.6224, its precision).

## Standard
Protocol v1.1 REPO/reports/stage_e34_zl_protocol_v1.1.md (0.3, P1.2-P1.4, P3, P4, P4.2, P7.2), the E.32 protocol for
inherited text, E.33's lead readings lines 1-213 (INTERFACE36 section 0), REPO/reports/stage_e36_briefs/INTERFACE36.md,
and the lead's readings file REPO/reports/stage_e36_protocol_readings.md. Judge each side's reading against the text.

## Output
REPO/reports/stage_e36_briefs/review/MathReview.md, written as you go: a table of the 10 features and 10 labels (date,
time, ID, your value, A's value, B's value, agree or not, and for each disagreement which side matches the protocol
and why), the arithmetic checks, and findings graded BLOCKING, SHOULD FIX or NOTE with file:line where code is at
fault. Work files under REPO/reports/stage_e36_briefs/review/math_work/. Compute: nice 10, one process, `free -m`
first; the proof job (8 threads) may be running: never stop it. Return: the path, the counts (features agreeing with
A, with B; labels likewise; findings by grade) and a summary of at most 200 words.
