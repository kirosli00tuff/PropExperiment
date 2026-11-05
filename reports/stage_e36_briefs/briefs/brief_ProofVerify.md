# Brief: ProofVerify-FableXHigh (Stage E.36, lead session 3; launched after the 40-seed proof run ends)

Objective (one): independently recompute the B5 synthetic-proof verdict from the 40 seeds' saved outputs, and check
the P7.2 threshold arithmetic it used. You did not produce any of this work.

Read (by section): reports/stage_e36_briefs/RULES36.md (binding); protocol reports/stage_e34_zl_protocol_v1.1.md P4.2,
P7.2, P8 (by grep; P8 is the selection rule you re-implement); the E.32 protocol reports/stage_e32_discovery_protocol.md
P4.2 (lines 505-534) and P8 (lines 740-787) for inherited text; reports/stage_e32_briefs/protocol/p7_final.py and
p7_thresholds.py; the declarations in reports/stage_e36_briefs/briefs/brief_ProofCoder.md (plant on F10_1 by position;
null FAILS when Tier A is non-empty in 2 or more of 20 null seeds; planted PASSES when Tier A holds at least one
S_pool F15 or T30 configuration in 14 or more of 20 planted seeds; the SD of the centred null daily Sharpes against
1/sqrt(796) = 0.0354); work/pipeline/run_proofs36.py and select36.py only to locate file formats (do not reuse their
selection functions for your recomputation). Harness functions P7.1 names (screening/, funnel/) may be called.
Data: /mnt/large-storage/market_data/PropExperiment/derived/e36/proofs/ (seed1-20 null, seed101-120 planted; per
configuration OOF predictions, labels, trade lists; per-seed selection output; summary.json) and
reports/stage_e36_briefs/work/B5_proofs.md.

Do:
1. Recompute P7.2's thresholds at N 1038 from the functions P7.1 names (state b_test unrounded; it should be
   0.16696708...), and every G1-G5 input per configuration from the saved OOF outputs alone (daily net P&L series,
   trades a date, mean net per trade, the daily Sharpe, the DSR call's arguments, G4's se, each G5 sub-test).
2. Re-implement the Tier A walk from P8's text and decide Tier A per seed; compare with each seed's saved selection
   output and with summary.json / B5_proofs.md: per seed, agree or not, and every differing number.
3. The verdict counts: null seeds with Tier A non-empty (and failed configurations); planted seeds passing; the SD of
   the centred null daily Sharpes (state the population used and its size) against 0.0354; the best planted daily
   Sharpe per seed. State PASS or FAIL for the null and for the planted proof under the declared criteria.
4. Write reports/stage_e36_briefs/review/ProofVerify.md: method, the numbers, every disagreement with its cause.
These are synthetic data: any statistic is allowed. Never open real-data outcomes (none exist). At most 2 processes at
nice 10 and `free -m` first if you run anything heavy. No Databento. Do not edit any pipeline file or proof output.
Return (rule 10): the path, summary <= 200 words (both verdicts, agreement per seed, b_test), open points.
