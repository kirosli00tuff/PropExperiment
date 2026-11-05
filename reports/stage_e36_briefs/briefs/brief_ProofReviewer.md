# Brief: ProofReviewer (Stage E.36, pre-proof review of P8 and the synthetic proofs; Fable 5.1 xhigh)

You are an independent reviewer for the E.36 lead, in a fresh context. You wrote none of this code. Do not spawn
workers; do not ask questions. The 40 production proof searches (P4.2 at N 1038; seeds 1-20 null and 101-120 planted;
E.33 measured 9-13 hours for the same scale) start once this review's BLOCKING and SHOULD FIX items are fixed; a defect
found after they start forces a rerun, so find it now. RULES36.md binds you (firewall rule 1, no outcomes rule 4).

## Object (REPO/reports/stage_e36_briefs/work/pipeline/; REPO = /home/kiros-li/Documents/GitHub/PropExperiment)
synth36.py (the P4.2 synthetic generator, null and planted), run_proofs36.py (the proof runner and its summary),
select36.py (P8; reused from E.33's select33 with one `# E36 CHANGE`, the BH report at q = 0.10; reuse record in
work/reuse/REUSE.md), their tests (tests/test_synth36.py, test_run_proofs36.py, test_select36.py), the author's
readings work/ProofCoder_readings.md (decide nothing; give your view on each), the calibration record
work/ProofCoder_calibration.json and work/B5_proofs.md (the smoke run on a throwaway seed). run_search36.py and
search36.py (the engine the runner calls) were rebuilt from E.33's frozen engine by a mechanical mirror (work/reuse/
REUSE.md shows the make36 --check equality); read them only where the proofs depend on them.

## Standard
Protocol v1.1 reports/stage_e34_zl_protocol_v1.1.md: 0.3 (statistics conventions, tick, f = 0.880, latency), 0.4 (the
P4.2 figure substitutions at N 1038; the binomial figures 0.91 and 0.26 stay), 0.5, P3.3-P3.8, P4.2, P5, P6.1-P6.3,
P7.2 (thresholds at N 1038), P8, P10. For text the ZL protocol inherits: the E.32 protocol
reports/stage_e32_discovery_protocol.md P4.2 (lines 505-534), P3.5, P3.8, P8 (lines 740-787), and
reports/stage_e32_briefs/protocol/p7_final.py. Harness (never edit): screening/stage_e_verdict.py (moments, t_stat,
pbo), funnel/multiple_comparisons.py (deflated_sharpe_ratio). Readings: reports/stage_e36_protocol_readings.md (DRAFT),
reports/stage_e33_protocol_readings.md lines 1-213 (R-L3 and R-L4 concern the proofs). INTERFACE36.md and the
ProofCoder brief briefs/brief_ProofCoder.md (the lead's declarations: the plant on F10_1, OFI_5, chosen by position,
lead declaration R-B5-2; oracle mean daily Sharpe 0.35 net at F15 in the selection variant; null FAILS at 2 or more of
20 seeds with Tier A non-empty; planted PASSES at 14 or more of 20). You may read E.33's review
reports/stage_e33_briefs/review/ProofReview.md to see what was found in the code this was adapted from.

## Check at least
1. P8 exactly as protocol v1.1 states it: G1-G5 (the DSR call's arguments: N 1038, V, T, the configuration's own
   skewness and raw kurtosis, the threshold; G4's se formula and the unrounded b_test at N 1038; each G5 sub-test with
   its date blocks, statistics and tie rules as P8 writes them); failed configurations fail G1; the funnel; the
   total-order ranking and its tie-breaks; the Tier A walk (at most 3, correlation <= 0.70); the Tier B walk; constant
   series; the BH report at q = 0.10 is a report and never a gate.
2. The generator: the real 796 OOF dates with the 20 burn-in dates as history, the real grid G_h(D) and the real P3.6
   exclusion calendar from cal36; the 43 S_pool columns; F15 and T30 labels and per-side outcomes built as P3.3, P3.4
   and P3.8 say on the synthetic touch path with ZL's tick and f; the touch-spread distribution and the mid volatility
   as the brief states; under the null no feature carries any information about the future path (look for any feature
   computed from a window that reaches past t, any shared random draw between features and future increments, or any
   label field leaking into a feature); under the plant only F10_1 carries signal; the oracle (P3.5 with the true class
   probabilities and class means, f, the dead zone, the P3.8 simulation) and its calibration to a mean daily Sharpe of
   0.35 at F15 on seeds outside 1-20 and 101-120; determinism per seed.
3. The runner: seeds 1-20 null and 101-120 planted, each run once per code hash (its run manifest and the resume
   rule), the 20 configurations S_pool x {F15, T30} x the 10 grid points through run_search36 with P6.1's folds and
   embargo, selection at N 1038 with the production thresholds of P7.2; the summary's pass and fail rules, the SD of
   the 400 centred null daily Sharpes against 1/sqrt(796) = 0.0354, and that a failed configuration is visible in the
   summary (it must not pass as an empty Tier A); thread counts (at most 8 in all) and the detached launch command.
4. Whether the tests would fail on wrong code.

You may run the tests and small synthetic probes (non-production seeds only, e.g. 9201-9210, reduced sizes, at most 2
processes, nice 10) under
/tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/75d1576b-ef65-416a-9a3f-7c9d779bf662/scratchpad/proofreview/.
Never run a production seed (1-20, 101-120). Do not edit any pipeline file. Never open implB/ or any E.31/E.33 outcome
file (RULES36 rule 1).

## Output
REPO/reports/stage_e36_briefs/review/ProofReview.md, written as you go: findings graded BLOCKING (would invalidate the
proofs or departs from a declared choice), SHOULD FIX, NOTE, each with file:line, the protocol line, a failure
scenario and a fix; plus what you checked and found correct. Finish within about 40 minutes. Return: the path, counts
by grade, and a summary of at most 200 words.
