# Stage E.36 B5 (iii): published worked examples re-run against the harness and E.36's pipeline A

Worker: StatsCostCoder-OpusXHigh (Opus 5.5, xhigh), re-spawned 2026-10-29 19:01 PDT; this file was first written at 19:15 PDT
(file mtime; times from `date` and file mtimes). Test file: reports/stage_e36_briefs/work/pipeline/tests/test_stats_repro36.py, 30 tests, all pass
(log reports/stage_e36_briefs/work/StatsCostCoder/both_run3.log). The diff from E.33's test file is
reports/stage_e36_briefs/work/reuse/test_stats_repro33_to_test_stats_repro36.diff.

The tests are E.33's test_stats_repro33.py (sha256 c7c3d649..., the same file E.33 froze). The changes are marked
`# E36 CHANGE`:
- lab33 -> lab36 (interval_set, uniqueness_weights), search33 -> search36 (make_folds, EMBARGO), select33 ->
  select36 (bh_holm, reference_thresholds);
- N 838 -> 1038 in `reference_thresholds`. The step-1 Bonferroni value tested does not depend on N;
- one new hand check, select36.bh_holm at the protocol's q = 0.10 (P6 FDR report). The paper prints no q = 0.10
  result, so this is a hand computation, not a reproduction.

Harness code under test (harness v14, never edited; sha256 as listed in reports/stage_e36_briefs/work/reuse/REUSE.md):
funnel/multiple_comparisons.py 6666cf22..., screening/stage_e_verdict.py 54e10a29...; also
screening/stage_e_stats.py (holm_tier_a) and strategy/research/_d1f_decisions.py (holm, benjamini_hochberg), as in
E.33. E.36 code under test: pipeline/search36.py 04dba70a..., pipeline/select36.py 00214d57...,
pipeline/lab36.py 7ab85a8c... (mtime 17:12:59; LabelCoder may still change it. The equality tests were re-run at
the end: see the return).

No page was fetched. Every source is a file E.28 or E.32 had already saved; the PDFs' fetch rows are in
reports/stage_e33_briefs/pages/LOG.md and E.32's page logs. The sha256 values below are of the text files the tests
read, taken between 19:13:12 and 19:14:04 PDT (bounded by the mtime of StatsCostCoder/eq_counts.log and a `date` call).

| source text file (read by the test) | sha256 |
|---|---|
| reports/stage_e32_briefs/pages/M5a_validation/bailey_lopezdeprado_2014_dsr.pdf.txt | 8ef6b4e94c7f540ef6b74df4bc4a71b4d22dc30680d287817c9294b4e62d8f3c |
| reports/stage_e28_briefs/pages/C2_AFML/lopezdeprado_2017_7reasons_slides.txt | b4ebc4eb80ee47775a63cb1cddbb105e16533dc7f2229b8297a656091b6b4afc |
| reports/stage_e32_briefs/pages/M5a_validation/benjamini_hochberg_1995.pdf.txt | 8afb4d73f8b982a12928f4c6d2ba1c03d126ba83deb9f609fef666421cd4a87b |
| reports/stage_e32_briefs/pages/M5a_validation/bailey_borwein_ldp_zhu_2017_pbo.pdf.txt | d0973da2a58cee0f956e1e30b0908e8e39b505dfe1bd779b61125c0a7f7e5644 |
| reports/stage_e32_briefs/pages/M5a_validation/lopezdeprado_2018_10reasons_jpm.pdf.txt | 789734bd8e67836b61fbfdd954e6bd7b5db4f0385f103471808a22cbc79bbb12 (also in E.32 M3_labels/log.tsv) |
| reports/stage_e32_briefs/pages/M3_labels/mlfinpy_Sampling.rst.txt | 3e310b6691837e4cac2d4e4ec7a4b7d4d3e0eff63688773ccc09b62a5c077e5c (also in E.32 M3_labels/log.tsv) |
| reports/stage_e32_briefs/pages/M5a_validation/harvey_liu_2015_backtesting.pdf.txt | 95461ca40f252ad23e0c9930db81641a0a5b916a16368665925ef0b3de34d5a7 |

Each test also checks that the quoted passage is in the saved text (`_source_has`, whitespace-normalised).

## Results

| # | Example (source, location) | Printed value | Reproduced value (code) | Digits matched | Test |
|---|---|---|---|---|---|
| 1 | Bailey and Lopez de Prado 2014, "A NUMERICAL EXAMPLE", pp. 9-10. Inputs: annualised SR 2.5, N 100, V[SR_n] 1/2, T 1250, skew -3, kurtosis 10. Inputs read from the rendered pages (E.33 crops StatsCost/dsr2014_p9*, _p10*) and, as text, from LdP 2017 slides 41-42 | SR0 ~ 0.1132 | 0.11317200194197692 (funnel expected_max_sharpe(100, 0.5/250)) | 4 decimals | test_dsr_example_threshold_sr0_0_1132 |
| 2 | same | DSR ~ 0.9004 | 0.900396834065261 (funnel deflated_sharpe_ratio; screening dsr gives the same value; dsr_table also matches) | 4 decimals | test_dsr_example_0_9004_at_n100, test_stage_e_verdict_dsr_and_dsr_table_reproduce_0_9004 |
| 3 | same, N = 46 | 0.9505 | 0.9505017067788502 | 4 decimals | test_dsr_example_0_9505_at_n46_and_normal_n88 |
| 4 | same, normal returns (skew 0, kurtosis 3), N = 88 | 0.9505 | 0.9504908164437263 | 4 decimals | same |
| 5 | Benjamini and Hochberg 1995, sec. 3.2, p. 295: 15 ordered p-values, q = 0.05 | BH rejects 4; "P(4) = 0.0095 < 4/15 0.05 = 0.013" | 4 rejected; threshold 0.013333... (_d1f benjamini_hochberg); select36.bh_holm also rejects h01-h04 | count exact; threshold to 3 decimals | test_bh_step_up_rejects_four_at_q_0_05, test_select36_bh_holm_helpers |
| 6 | same: Bonferroni "0.05/15 = 0.0033" rejects 3 | 0.0033; 3 rejections | 0.0033333... (holm_tier_a step 1; select36.reference_thresholds gives 0.0033333333333332993) | 4 decimals; count exact | test_bonferroni_threshold_and_holm_reject_three, test_select36_bh_holm_helpers |
| 7 | same: Holm (not printed) | implied 3 (Bonferroni 3 <= Holm <= Hochberg 3) | 3 (holm_tier_a, _d1f holm, select36 bh_holm) | implied, not printed (E.33 K11) | same |
| 8 | Bailey, Borwein, Lopez de Prado and Zhu 2017, sec. 2.1, p. 9: N = 3 rank example | ranks (1, 3, 2) and (1, 2, 3) | the same ranks; omega 0.5, logit 0.0; the program counts lambda <= 0 as overfit (PBO 1.0; E.33 K12) | exact | test_pbo_n3_rank_example |
| 9 | same, Eq. (2.3) and Figure 1: S = 4 gives "the six combinations"; sec. 4: S = 12 gives "924 logits" | 6; 924 | 6; 924 (funnel probability_of_backtest_overfitting n_splits) | exact | test_pbo_split_counts_match_published |
| 10 | same, sec. 4: S = 16 "12, 780 logits" | 12,780 | 12,870 = C(16, 8) = Eq. (2.3). NOT REPRODUCED: the paper's misprint (E.33 K13; E.33 crop StatsCost/pbo2017_p11_eq2_3_combinations.png) | misprint | test_pbo_split_count_s16_paper_misprint_and_eq_2_3 |
| 11 | same, S = 24: "2, 704, 156 logits" | 2,704,156 | 2,704,156 by Eq. (2.3). The program is not run at 2.7 million splits | exact (on Eq. 2.3) | test_pbo_split_count_eq_2_3_reproduces_s12_s24_figures |
| 12 | same, Algorithm 2.3 | (algorithm) | program PBO = the paper's algorithm on 4 random panels; logit signs agree; screening pbo uses 8 contiguous 99-day blocks, 70 splits | exact | test_pbo_program_equals_paper_algorithm_without_ties, test_stage_e_verdict_pbo_uses_8_contiguous_blocks |
| 13 | AFML ch. 4 uniqueness toy example. The book was not obtained; the example is from mlfinpy's docs ("toy example from the book") and the definition from LdP 2017 slides | sequential-bootstrap probabilities after phi = [1]: 0.35714285714285715, 0.21428571428571427, 0.42857142857142855; [1, 2]: 0.45454545454545453, 0.2727272727272727, 0.2727272727272727; [1, 2, 0]: 0.32653061224489793, 0.3061224489795918, 0.36734693877551017 | identical floats from lab36.uniqueness_weights (average uniqueness 5/6, 3/4, 1 for the three labels) | atol 2e-16 (all printed digits) | test_afml_toy_average_uniqueness_with_lab36_weights, test_afml_toy_sequential_bootstrap_probabilities |
| 14 | AFML ch. 7 purged and embargoed K-fold. The book was not obtained; the construction is from LdP 2018 JPM Solution #8 (the three overlap conditions, embargo before purging, "h ~ .01T") | no numeric example exists | search36.make_folds equals the literal three-condition purge plus the embargo on P6.1's design: eval blocks [133, 133, 133, 133, 132, 132], train dates [642, 642, 642, 642, 643, 664], embargo 21 >= ceil(0.01 x 796) = 8 | construction exact | test_search36_folds_equal_afml_purge_and_embargo_construction |
| 15 | moments, t_stat: no published worked example in the four sources | (none) | checked against Harvey and Liu 2015 eq. (1)-(2) on a hand-computed series; population SD convention (0.3) | hand check, not a reproduction | test_moments_and_t_stat_hand_computed, test_statistics_module_population_conventions |
| 16 | NEW (not published): select36.bh_holm at the protocol's q = 0.10 (P6 FDR report) on the paper's 15 p-values | (none) | BH rejects 9 (p(9) = 0.0459 <= 0.06; p(10) = 0.3240 > 0.0667); Holm rejects 3 (0.0095 > 0.10/12); _d1f benjamini_hochberg agrees | hand computation | test_select36_bh_holm_at_protocol_q_0_10_hand_computed |

## Notes
- Every reproduction E.33 made is reproduced again with the E.36 modules, with the same digits. Nothing
  failed. The S = 16 count was already "not reproduced" in E.33: the paper misprints it.
- E.33's lead rulings on these reproductions apply unchanged (INTERFACE36 R-0): K10 (DSR units: daily SR
  2.5/sqrt(250), V 0.5/250, T 1250), K11 (Holm 3 is implied, not printed), K12 (PBO counts lambda <= 0; the
  conservative side), K13 (S = 16 misprint), K14 (the AFML examples come only from secondary or author-restated
  sources and are reported as such; "E.33 D4 stays with the user"; not a gate).
- select36's FDR report calls bh_holm twice, once at its default q = 0.05 and once as `bh_q010` at q = 0.10
  (select36.py lines 373-376). P6 of protocol v1.1 names q = 0.10. Both are reports, never gates.
