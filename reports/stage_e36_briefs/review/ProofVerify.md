# ProofVerify-FableXHigh: independent recomputation of the E.36 B5 synthetic-proof verdict

Written 2026-11-04 03:24 local (`date` on this machine, /etc/localtime = America/Vancouver, labelled MST = UTC-7;
10:24 UTC). Brief: reports/stage_e36_briefs/briefs/brief_ProofVerify.md. Rules: reports/stage_e36_briefs/RULES36.md.
Model: Fable 5.1 (claude-fable-5-1). I produced none of the work checked here.

## 1. Result in one paragraph

Both proofs reproduce under the declared criteria. Null: Tier A is empty in 20 of 20 null seeds and no configuration
failed, so 0 seeds count against the proof (FAIL needs 2 or more): **PASS**. Planted: an S_pool F15 configuration enters
Tier A in 20 of 20 planted seeds with no failed configuration (PASS needs 14 or more): **PASS**. My Tier A list agrees
with the saved selection output in 40 of 40 seeds, and every per-configuration number I recomputed (800 configurations,
all G1-G5 inputs and sub-tests, DSR, se, the ranking) agrees with selection.json at a relative tolerance of 1e-9; the
counts in summary.json and B5_proofs.md agree with mine. b_test recomputed unrounded from the P7.1 functions at N 1038 is
0.1669670873964729 (the brief's expected 0.16696708...), identical to the value every selection.json pinned. The SD of
the 400 centred null daily Sharpes (20 configurations x 20 seeds, each centred on its configuration's mean over the 20
seeds, 40 no-trade series counted at SR 0) is 0.039507 (population SD) against the reference 1/sqrt(796) = 0.035444;
over the 360 non-constant series it is 0.040806. That SD is a reported figure in P4.2, not a pass criterion; see 6.3.

## 2. What was read and what was re-implemented

Read by section: RULES36.md; protocol v1.1 P4.2 (line 475-477), P6 (484-501), P7.1-P7.2 (504-535), P8 (537-553),
0.3-0.5 (69-126); E.32 P4.2 (505-534), P6 (616-682), P8 (740-787), 0.3 (statistics conventions, 46-81), P7.1 (685-701,
the grid order); reports/stage_e32_briefs/protocol/p7_final.py and p7_thresholds.py (whole; 147 and 191 lines);
funnel/multiple_comparisons.py lines 32-142; screening/stage_e_verdict.py lines 178-230; the ProofCoder brief's
declarations (lines 21-47); work/pipeline/select36.py only for file formats (load_root, lines 392-434, and the `strict`
flag, which is a calendar assertion only) and run_proofs36.py only to locate the centred-SD and oracle outputs
(lines 228-316, 385-423). I did not import or call select36.py or run_proofs36.py.

Re-implemented from the protocol text (reports/stage_e36_briefs/review/ProofVerify_recompute.py, sha256 prefix
2b3ee750bd1dc8f8): G1-G5, the ranking key, the Tier A walk, the funnel, the "best" configuration, the centred SD, and
(as an extra) the Tier B walk under both readings of "continue". Harness functions P7.1 names were called as the
protocol requires: p7_thresholds.trade_dates and required_sharpe, p7_final.se_sharpe, g4_threshold and power,
funnel.multiple_comparisons.expected_max_sharpe and deflated_sharpe_ratio, and screening.stage_e_verdict.moments for
the P6.2 statistics convention (population SD, Sharpe = mean / pstdev, raw kurtosis). The daily t is my own
mean / pstdev x sqrt(n), which is harvey_liu_zhu_verdict's formula.

Inputs: /mnt/large-storage/market_data/PropExperiment/derived/e36/proofs/seed{1-20,101-120}/: ids.txt (20 IDs),
search/<cid>/{stats.json (the `failed` flag only), daily.parquet, trades.parquet, DONE, fold{k}.DONE, fold{k}.attempts},
features/<sha>/_day/<date>.json (sigma_zl), selection.json and selection.DONE (for comparison only), synth/oracle.json
(echoed, not recomputed), and summary.json, run_manifest.json, reports/stage_e36_briefs/work/B5_proofs.md. Synthetic
data only; no real-data outcome exists in this tree and none was opened. No Databento, no edits to any pipeline file or
proof output. The recomputation ran at nice 10 in one process (about 25 s per pass; 10.7 GB available before launch).

## 3. P7.2 threshold arithmetic at N = 1038 (item 1)

T_disc = trade_dates(2020-12-01, 2024-02-29) - 20 = 796; T_test = trade_dates(2017-05-22, 2020-11-30) - 20 = 870 (both
from p7_thresholds.trade_dates on the grains calendars). V_disc = 1/795 = 0.0012578616352201257, V_test = 1/869.

| item | P7.2 table | recomputed (unrounded) | agree |
|---|---|---|---|
| E[max SR] under the null, discovery (expected_max_sharpe(1038, 1/795)) | (not tabled) | 0.11582289021555615 | - |
| E[max SR] under the null, test (expected_max_sharpe(1038, 1/869)) | (not tabled) | 0.11078171244487556 | - |
| G3: DSR > 0.95 as a daily Sharpe = required_sharpe(1038, 796, 1/795, 0, 3) | 0.1746 | 0.17460277196285492 | yes |
| daily t > 3.0 at the test = 3/sqrt(870) | (not tabled) | 0.10170952554312156 | - |
| DSR >= 0.95 at the test = required_sharpe(1038, 870, 1/869, 0, 3) | (not tabled) | 0.1669670873964729 | - |
| **b_test = max of the two (unrounded, pinned)** | 0.166967 | **0.1669670873964729** | yes |
| G4 = g4_threshold(b_test, 796) (binding) | 0.2028 | 0.20279622691690619 | yes |
| binding z = G4 x sqrt(796) (0.4's "5.72") | 5.72 | 5.721585661578415 | yes |
| SR80_test = b_test + z_0.8 se(b_test, 870) (E.32 convention) | 0.1957 | 0.19571542329743702 | yes |
| SR80_test by exact bisection on power (MathReview N1) | 0.1958 | 0.19578943950530983 | yes |
| SR80 discovery = G4 + z_0.8 se(G4, 796) | 0.2330 | 0.2329507915179493 | yes |
| test e80, FH caps 17 / 8 / 4 at h 15 / 30 / 60 = SR80_test x sigma_h / sqrt(k), sigma 20.37 / 28.10 / 38.21 | 0.97 / 1.94 / 3.74 | 0.967 / 1.944 / 3.739 | yes |
| test e80 at h 30, 1 / 2 / 4 trades a date | 5.50 / 3.89 / 2.75 | 5.500 / 3.889 / 2.750 | yes |

b_test is the test-window DSR bar (0.16697), which exceeds the t > 3.0 bar (0.10171), so the DSR bar binds. Every
selection.json and summary.json pins b_test = 0.1669670873964729, bit-identical to mine. n_trials = 1038 and
t_disc = 796 in every selection.json.

## 4. The G1-G5 inputs per configuration (item 1) and the selection rule as implemented (item 2)

Per configuration the daily net series X_D (796 OOF dates, 2020-12-30 .. 2024-02-29, the last 796 of the 816 program
dates in features/_day, checked per seed) was read from daily.parquet and **rebuilt from trades.parquet** (sum of `net`
and count of trades by date, zero on dates without a trade): the rebuilt X_D and n_trades equal daily.parquet exactly
(absolute tolerance 1e-9 on X_D, exact on counts) for all 800 configurations, and no trade date lies outside the 796.
Units: `net` is in ZL ticks after the fee (values such as -2.88 and 3.12 are whole-tick moves less f = 0.88).

- G1: trade_count / 796 >= 1.0 and share of dates with n_trades > 0 >= 0.50.
- G2: mean net per trade = sum(X_D) / trade_count >= 0.50 tick (undefined, hence failed, with no trade).
- Moments: moments(X_D) (population SD; a constant series returns SR 0, skew 0, kurtosis 3).
- G3: deflated_sharpe_ratio(observed_sharpe = SR_d, n_observations = 796, n_trials = 1038, sharpe_variance = 1/795,
  skewness = own skew, kurtosis = own raw kurtosis)["deflated_sharpe_ratio"] > 0.95; SD = 0 or a ValueError (degenerate
  variance term) fails G3. The arguments are stored per configuration in ProofVerify_out.json (`dsr_args`).
- G4: se = sqrt((1 - g3 SR_d + (g4 - 1)/4 SR_d^2) / 795); SR_d - se >= b_test.
- G5 (a): 13 quarters Dec-Feb, Mar-May, Jun-Aug, Sep-Nov (the Dec-Feb quarter keyed by its February year; 2020-12 .. 2024-02
  gives exactly 13), mean daily net > 0 in at least 9. (b): total > 0 and max over the 39 calendar months of
  month_sum / total <= 0.25. (c): for each of the 39 months, t of the series without that month, mean / pstdev x
  sqrt(n), >= 2.5; an undefined t (SD 0) fails. (d): the 796 dates sorted by sigma_zl ascending with ties by date,
  slices 1-265, 266-530, 531-796, mean daily net > 0 in each. sigma_zl came from features/<sha>/_day/<date>.json.
- Ranking of the passers: key (-round(SR_d, 4), trades per date ascending, LOGIT before LGBM, set index (all L = 4),
  h ascending, FH before TB at equal h, grid position in L001A, L001E, L010A, L010E, L100A, L100E, G2050, G2200,
  G3050, G3200).
- Tier A: walk the ranking; take a configuration when its Pearson correlation (numpy corrcoef on the 796-value X_D
  series) with every taken configuration is <= 0.70; stop at 3. The walk log with every rejected candidate's
  correlations is in ProofVerify_out.json (`tier_a_log`).
- "Best" configuration: the first in the same total order over configurations that traded (B5's "among configurations
  that traded"); the alternative that includes no-trade series is shown in the null table.
- Funnel: each gate alone, and G1, G1..G2, ..., G1..G5 in order. A failed configuration (stats.json `failed`) fails G1
  and has no series; none occurred.

All 800 rows (seed, configuration, every input and sub-test above, gate results, rank position, Tier A membership) are
in reports/stage_e36_briefs/review/ProofVerify_configs.csv (sha256 prefix 7bbc64b33a5d57c5).

Readings taken where the text leaves a detail open (rule 8; none changed a value here): (R1) G3 uses a strict ">"
(E.32 P8's sign; p7_final's docstring says ">="; no DSR equals 0.95 to 1e-9). (R2) G5 (c) with an undefined t fails
(no passer had one: `lomo_undefined` is 0 for every configuration with a trade). (R3) G5 (b) fails when total <= 0.
(R4) The tercile tie-break "ties by date" is on the ISO date string. (R5) A no-trade (constant) series is ranked by
the key (SR 0, 0 trades a date) but cannot be a Tier A or Tier B member and is excluded from "best"; including it would
change only the displayed "best SR_d" of 8 null seeds (1, 2, 7, 9, 13, 15, 18, 19) to 0.0000, never a gate, Tier A or
either verdict. (R6) Tier B "continue" read as resuming after the last Tier A member's position in the all-configuration
order; the other reading (restart from the top, skipping Tier A) gives the same Tier B in all 40 seeds.

## 5. Per-seed results and agreement (item 2)

Comparison fields per configuration against selection.json: failed, defined, constant, passes_all, sharpe, t,
trade_count, trades_per_date, dates_with_trade, share_dates_with_trade, mean_net_per_trade, total_net, dsr, se,
sr_lower, G1-G5, moments (n, mean, sd, skew, kurtosis, sharpe), g5 (a, b, c, d, n_quarters, quarters_positive,
max_month_sum, max_month_share, min_lomo_t, lomo_undefined, total, tercile_means); per seed: b_test, n_trials, t_disc,
ranking_all, ranking_pass, tier_a, funnel (alone and in order), best_config and best_sharpe; and, as an extra, tier_b.
Tolerance: relative 1e-9, absolute 1e-12; exact for booleans, lists and names. **Differences found: 0 in 40 seeds.**
Against summary.json: per-seed tier_a, best, b_test, funnel, failed; null tier_a_nonempty, counted_against, the
centred-SD block (n_all, n_live, n_constant, sd_all, sd_all_df, sd_live, sd_live_df, reference); planted
tier_a_nonempty, pass_count, tier_a_counts: **0 differences**. The oracle SR_d summary.json reports equals each seed's
synth/oracle.json (40 of 40; the oracle itself was not recomputed, see 8).

### 5.1 Null seeds (1-20)

| seed | Tier A (mine) | saved Tier A | passers | no-trade cfgs | best (traders) SR_d | best incl. no-trade | funnel G1/..G2/..G3/..G4/..G5 | agree |
|---|---|---|---|---|---|---|---|---|
| 1 | - | - | 0 | 1 | LF15L100E -0.0026 | a no-trade cfg +0.0000 | 9/0/0/0/0 (alone 9/0/0/0/0) | yes |
| 2 | - | - | 0 | 1 | LF15L001A -0.0217 | a no-trade cfg +0.0000 | 9/0/0/0/0 (alone 9/0/0/0/0) | yes |
| 3 | - | - | 0 | 1 | LF15L100E +0.0093 | same | 9/0/0/0/0 (alone 9/1/0/0/0) | yes |
| 4 | - | - | 0 | 1 | LF15G2200 +0.0682 | same | 8/0/0/0/0 (alone 8/1/0/0/0) | yes |
| 5 | - | - | 0 | 1 | LF15G3200 +0.0492 | same | 8/0/0/0/0 (alone 8/2/0/0/0) | yes |
| 6 | - | - | 0 | 1 | LF15G3200 +0.0534 | same | 6/0/0/0/0 (alone 6/1/0/0/0) | yes |
| 7 | - | - | 0 | 1 | LF15G2200 -0.0111 | a no-trade cfg +0.0000 | 6/0/0/0/0 (alone 6/0/0/0/0) | yes |
| 8 | - | - | 0 | 1 | LF15G2050 +0.0653 | same | 6/0/0/0/0 (alone 6/2/0/0/0) | yes |
| 9 | - | - | 0 | 1 | LF15L010A -0.0076 | a no-trade cfg +0.0000 | 8/0/0/0/0 (alone 8/0/0/0/0) | yes |
| 10 | - | - | 0 | 1 | LF15L010E +0.0116 | same | 9/0/0/0/0 (alone 9/1/0/0/0) | yes |
| 11 | - | - | 0 | 7 | LF15G2050 +0.0553 | same | 5/0/0/0/0 (alone 5/2/0/0/0) | yes |
| 12 | - | - | 0 | 6 | LF15G3050 +0.0355 | same | 7/0/0/0/0 (alone 7/1/0/0/0) | yes |
| 13 | - | - | 0 | 1 | LF15L010A -0.0161 | a no-trade cfg +0.0000 | 9/0/0/0/0 (alone 9/0/0/0/0) | yes |
| 14 | - | - | 0 | 1 | LF15L010E +0.0070 | same | 9/0/0/0/0 (alone 9/1/0/0/0) | yes |
| 15 | - | - | 0 | 1 | LF15L010E -0.0110 | a no-trade cfg +0.0000 | 7/0/0/0/0 (alone 7/0/0/0/0) | yes |
| 16 | - | - | 0 | 2 | LF15G2050 +0.0077 | same | 9/0/0/0/0 (alone 9/1/0/0/0) | yes |
| 17 | - | - | 0 | 8 | LF15G2050 +0.0266 | same | 5/0/0/0/0 (alone 5/1/0/0/0) | yes |
| 18 | - | - | 0 | 2 | LF15G2050 -0.0082 | a no-trade cfg +0.0000 | 9/0/0/0/0 (alone 9/0/0/0/0) | yes |
| 19 | - | - | 0 | 1 | LF15G3200 -0.0078 | a no-trade cfg +0.0000 | 7/0/0/0/0 (alone 7/0/0/0/0) | yes |
| 20 | - | - | 0 | 1 | LF15G2050 +0.0196 | same | 9/0/0/0/0 (alone 9/3/0/0/0) | yes |

Best SR_d over the 20 null seeds (traders only): -0.0217, -0.0161, -0.0111, -0.0110, -0.0082, -0.0078, -0.0076,
-0.0026, 0.0070, 0.0077, 0.0093, 0.0116, 0.0196, 0.0266, 0.0355, 0.0492, 0.0534, 0.0553, 0.0653, 0.0682 (B5's list,
value for value). The largest null DSR is 0.0381 (seed 8, LF15G2050) and the largest null SR_d - se is 0.0440 (seed 4,
LF15G2200), against G3 0.1746 and b_test 0.1670: no null configuration comes near G3 or G4. G1 is the first binding
gate under the null (the F15 LOGIT and LGBM configurations trade on few dates; the T30 configurations trade about 9
times a date and pass G1 but lose the fee: their mean SR_d over seeds is -0.16 to -0.22).

### 5.2 Planted seeds (101-120)

| seed | Tier A (mine) | saved Tier A | passers | best SR_d (config) | oracle SR_d (saved) | lowest Tier A DSR / SR_lo | funnel | agree |
|---|---|---|---|---|---|---|---|---|
| 101 | LF15L001E, LF15L100E, LF15G2200 | LF15L001E, LF15L100E, LF15G2200 | 10 | 0.3788 (LF15L001E) | 0.3886 | 0.9999 / 0.2128 (LF15G2200) | 20/20/10/10/10 (alone 20/20/10/10/11) | yes |
| 102 | LF15L001A, LF15G2200 | LF15L001A, LF15G2200 | 9 | 0.3797 (LF15L001A) | 0.3392 | 0.9995 / 0.1971 (LF15G2200) | 20/18/10/9/9 (alone 20/18/10/9/14) | yes |
| 103 | LF15L001E, LF15G3050 | LF15L001E, LF15G3050 | 10 | 0.3379 (LF15L001E) | 0.3252 | 0.9993 / 0.1932 (LF15G3050) | 20/16/10/10/10 (alone 20/16/10/10/11) | yes |
| 104 | LF15L001E, LF15L010A, LF15G3200 | LF15L001E, LF15L010A, LF15G3200 | 10 | 0.3511 (LF15L001E) | 0.3336 | 1.0000 / 0.2502 (LF15G3200) | 20/11/10/10/10 (alone 20/11/10/10/10) | yes |
| 105 | LF15L001E, LF15G2200 | LF15L001E, LF15G2200 | 10 | 0.3841 (LF15L001E) | 0.3432 | 1.0000 / 0.2753 (LF15G2200) | 20/19/10/10/10 (alone 20/19/10/10/17) | yes |
| 106 | LF15L001E | LF15L001E | 6 | 0.3332 (LF15L001E) | 0.3538 | 1.0000 / 0.2957 (LF15L001E) | 20/14/9/6/6 (alone 20/14/9/6/10) | yes |
| 107 | LF15L001E, LF15G2200, LF15G3050 | LF15L001E, LF15G2200, LF15G3050 | 10 | 0.3701 (LF15L001E) | 0.3424 | 1.0000 / 0.2446 (LF15G3050) | 20/18/10/10/10 (alone 20/18/10/10/15) | yes |
| 108 | LF15L001E, LF15L001A, LF15G3200 | LF15L001E, LF15L001A, LF15G3200 | 10 | 0.3155 (LF15L001E) | 0.2851 | 0.9993 / 0.1957 (LF15G3200) | 20/20/10/10/10 (alone 20/20/10/10/13) | yes |
| 109 | LF15L001E, LF15G2050 | LF15L001E, LF15G2050 | 10 | 0.2935 (LF15L001E) | 0.2815 | 1.0000 / 0.2304 (LF15G2050) | 20/13/10/10/10 (alone 20/13/10/10/11) | yes |
| 110 | LF15L001E, LF15G2200 | LF15L001E, LF15G2200 | 7 | 0.3019 (LF15L001E) | 0.2854 | 0.9932 / 0.1682 (LF15G2200) | 20/11/9/7/7 (alone 20/11/9/7/11) | yes |
| 111 | LF15L001E, LF15L001A, LF15G3200 | LF15L001E, LF15L001A, LF15G3200 | 10 | 0.3749 (LF15L001E) | 0.3441 | 1.0000 / 0.2735 (LF15G3200) | 20/16/10/10/10 (alone 20/16/10/10/13) | yes |
| 112 | LF15L001E, LF15G3050 | LF15L001E, LF15G3050 | 10 | 0.3755 (LF15L001E) | 0.3140 | 1.0000 / 0.2725 (LF15G3050) | 20/20/10/10/10 (alone 20/20/10/10/12) | yes |
| 113 | LF15L001E, LF15G3050 | LF15L001E, LF15G3050 | 10 | 0.3181 (LF15L001E) | 0.3136 | 1.0000 / 0.2599 (LF15G3050) | 20/14/10/10/10 (alone 20/14/10/10/11) | yes |
| 114 | LF15L001E, LF15L100A | LF15L001E, LF15L100A | 10 | 0.3686 (LF15L001E) | 0.3425 | 1.0000 / 0.2784 (LF15L100A) | 20/20/10/10/10 (alone 20/20/10/10/16) | yes |
| 115 | LF15L001E, LF15G3200, LF15L001A | LF15L001E, LF15G3200, LF15L001A | 10 | 0.3456 (LF15L001E) | 0.3475 | 1.0000 / 0.2709 (LF15L001A) | 20/20/10/10/10 (alone 20/20/10/10/12) | yes |
| 116 | LF15L001E, LF15L010E, LF15G3050 | LF15L001E, LF15L010E, LF15G3050 | 7 | 0.3467 (LF15L001E) | 0.3668 | 0.9946 / 0.1696 (LF15G3050) | 20/11/10/7/7 (alone 20/11/10/7/10) | yes |
| 117 | LF15L010E, LF15G2050 | LF15L010E, LF15G2050 | 10 | 0.3426 (LF15L010E) | 0.3305 | 1.0000 / 0.2392 (LF15G2050) | 20/16/10/10/10 (alone 20/16/10/10/11) | yes |
| 118 | LF15L001E, LF15G2050 | LF15L001E, LF15G2050 | 10 | 0.3696 (LF15L001E) | 0.3300 | 1.0000 / 0.2343 (LF15G2050) | 20/18/10/10/10 (alone 20/18/10/10/11) | yes |
| 119 | LF15L001E, LF15G2050 | LF15L001E, LF15G2050 | 9 | 0.3520 (LF15L001E) | 0.3144 | 0.9997 / 0.2018 (LF15G2050) | 20/14/10/9/9 (alone 20/14/10/9/11) | yes |
| 120 | LF15L001E, LF15L100A, LF15G2050 | LF15L001E, LF15L100A, LF15G2050 | 10 | 0.3821 (LF15L001E) | 0.3867 | 1.0000 / 0.2823 (LF15G2050) | 20/15/10/10/10 (alone 20/15/10/10/11) | yes |

Tier A membership counts over the 20 planted seeds (mine = summary.json): LF15L001E 18, LF15G2050 5, LF15G2200 5,
LF15G3050 5, LF15L001A 4, LF15G3200 4, LF15L010E 2, LF15L100A 2, LF15L010A 1, LF15L100E 1; every T30 configuration 0.
Mean of the best planted SR_d: 0.3511; mean saved oracle SR_d: 0.3334 (B5's 0.3334). Where Tier A has fewer than 3
members with 3 or more passers (seeds 102, 103, 105, 106, 109, 110, 112, 113, 114, 117, 118, 119), every rejected
passer has correlation above 0.70 with a taken member (the lowest rejecting correlation is 0.704; walk logs in
ProofVerify_out.json). The closest G4 call among Tier A members is seed 110 LF15G2200: SR_d - se = 0.168208 against
b_test 0.166967 (margin 0.00124); that seed's Tier A also holds LF15L001E at SR_lo 0.2667, so no seed's pass rests on
a marginal member.

## 6. Verdict counts (item 3)

### 6.1 Null proof
- Null seeds with Tier A non-empty: 0 of 20. Failed configurations: 0 (800 DONE markers, all status ok). Counted
  against (either): 0. Declared criterion (P4.2, ProofCoder brief): FAIL at 2 or more of 20. **Null proof: PASS.**

### 6.2 Planted proof
- Planted seeds with at least one S_pool F15 or T30 configuration in Tier A: 20 of 20 (all members are S_pool F15).
  Seeds with a failed configuration: 0, so the pass count under B5's counting rule is 20. Declared criterion: PASS at 14
  or more of 20. **Planted proof: PASS.** The best planted daily Sharpe per seed is in 5.2 (range 0.2935-0.3841).

### 6.3 SD of the centred null daily Sharpes (a reported figure in P4.2, not a criterion)
Population: the 400 null daily Sharpes = 20 configurations x 20 null seeds, each centred on its configuration's mean
over the 20 seeds; the 40 no-trade series (constant X_D, SR_d = 0 by moments()) are included at 0. Population SD
(pstdev) = **0.03950654686527676**; with the 20 estimated means removed from the degrees of freedom, x sqrt(400/380) =
0.040533. Over the 360 non-constant series only (each centred on its configuration's mean over its live seeds; 19
configurations have 2 or more live series): 0.04080644849037234 (df-corrected x sqrt(360/341) = 0.041928). Reference
1/sqrt(796) = 0.035444; for per-configuration centring over 20 seeds the reference becomes sqrt(19/20) x 0.035444 =
0.034547. All six figures equal summary.json's centred_sharpe_sd block and B5's sentence. The uncentred SD of the 400
is 0.0916, dominated by the T30 configurations' negative means. Where the 40 constants sit: LF15L001E in 20 of 20
seeds, LF15G2200 4, LF15L001A 3, LF15L010E 3, LF15L010A 2, LF15L100A 2, LF15L100E 2, LF15G3200 2, LF15G2050 1,
LF15G3050 1; every T30 configuration traded in every seed.

For the lead's judgment, not mine: the live centred SD exceeds the centred reference by 18% (about 5 standard errors
of an SD estimated from 360 values, 1/sqrt(2 x 360) = 3.7% each), and the excess sits in the LGBM configurations:
live centred SD 0.0504 over 152 LGBM series against 0.0320 over 208 LOGIT series; by label 0.0449 (F15, 160) against
0.0373 (T30, 200). Per-configuration live SDs run 0.023-0.035 for LOGIT and 0.040-0.060 for LGBM (section 8 of
ProofVerify_consistency.py's output; the values are in ProofVerify_out.json). This bears on how far the P7.2 se
assumptions (independent days, SR near 0 gives se 1/sqrt(796)) describe a null search with tree models; it does not
bear on either verdict, which rest on Tier A membership alone.

## 7. Run-once and hash consistency (extra checks)
- 800 configuration DONE markers, status ok in all; every DONE and every fold DONE carries pipeline_sha
  44fb49e382517ac01162f15f6031797350841e256a0e5fd451d578c679d51060 = run_manifest.json's engine_pipeline_sha.
- 4,800 fold .attempts files each hold exactly one start line: no fold was rerun (P4.2's run-once rule).
- 40 selection.DONE markers carry select36 sha256 00214d5780f0... = the manifest's select36.py entry.
- One start recorded (2026-10-29 20:06:14 PDT, pid 743952, all 40 seeds in the null/planted interleaved order);
  summary written 2026-10-29 22:16:28 PDT; the run log ends with rc=0 at that time.
- Tier B (extra, not in the brief): my "continue" reading reproduces the saved tier_b in 40 of 40 seeds; the
  "restart" reading gives the same two configurations in all 40.

## 8. Open points (nothing here changes a verdict)
1. The oracle SR_d (0.2815-0.3886 per seed, mean 0.3334 against the calibrated 0.35) is echoed from
   synth/oracle.json, not recomputed: it needs the generator's true class probabilities, which are outside "the saved
   OOF outputs". summary.json's values equal the per-seed files.
2. The P3.5 decision rule and the P3.8 fills were not re-simulated from the fold .npz predictions; the check goes from
   the saved trade lists upward (daily series rebuilt from trades, then everything above it). A re-simulation would be
   a different brief.
3. The null dispersion of 6.3 (LGBM null Sharpes about 1.4x the independent-days reference) is reported for the lead;
   P4.2 names it as a report "against 1/sqrt(796)" with no pass bar.
4. The T30 configurations never pass G3 in any planted seed (best T30 DSR 0.912 at seed 115, SR_d 0.164); the plant is
   sized at F15 and the criterion is "F15 or T30", so this is consistent with the declaration, but the planted proof
   says nothing about T30 selection power.
5. Time stamps: `date` on this machine labels America/Vancouver as MST (UTC-7) on 2026-11-04; I report the local
   output with the UTC time beside it.

## 9. Files written (none under the pipeline or proof trees)
- reports/stage_e36_briefs/review/ProofVerify.md (this report)
- reports/stage_e36_briefs/review/ProofVerify_recompute.py (the recomputation; sha256 2b3ee750bd1dc8f8...)
- reports/stage_e36_briefs/review/ProofVerify_consistency.py (hash, attempt, oracle and diagnostic checks)
- reports/stage_e36_briefs/review/ProofVerify_out.json (every recomputed number, walk logs, comparison results;
  1.38 MB; sha256 58f24441ef00540e...)
- reports/stage_e36_briefs/review/ProofVerify_configs.csv (800 rows, one per seed x configuration; sha256
  7bbc64b33a5d57c5...)
