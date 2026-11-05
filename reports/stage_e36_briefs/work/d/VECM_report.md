# Stage E.36 P6.5 VECM report (branch N): which leg adjusts

A report only. Protocol v1.1 lines 494-498: "[quote removed: 24 words]" Nothing here selects, gates or re-ranks anything, and Tier A stays empty whatever these numbers say.

Code sha256 (vecm36.py + run_vecm36.py): 5f8a4f3be1095842b204aed05c0a1ebd29620b761099d98e61f151a8278bc0d1. Per-date file: /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/per_date.parquet, sha256 09ff8a6bd2c471de85d84d049534dcc2c29efadbc0ac93bf798335ed18d28323, 796 rows.

## 1. What the numbers say

**In short.** The fits find a crush-shaped relation and no fast closure of it. They do not show which leg closes it. Read alone, the required numbers would suggest ZL adjusts: alpha_L has the closing sign on 73% of dates, LR rejects on 32% of dates and 15 of 40 windows, and the 40-window mean share is 0.32 (CI 0.12 to 0.53). But when ZL is replaced by another window's ZL, which has no link to the other two legs, the rejection shares come out the same (LR 32.0%, t 39.3%), the closing sign holds more often (82.8%) and the mean share is 0.30, inside that CI. So the required numbers do not separate ZL's share from the estimator's own bias. That comparison rests on the placebo and calibration runs, which go beyond the brief and have no tests of their own. This report selects and gates nothing.

**The relation.** Median beta_S is -8.29 and beta_M 1.50, against physical -9.09 and 2, with physical signs on 572 of 796 dates. Date by date it is noisy: q05 to q95 is -27.9 to 25.5 and -7.8 to 6.0, and both lie within 10% of physical on 34 dates. In the placebo the medians are -0.82 and 0.11, physical signs 41.5%, and none lie within 10%.

**Speed.** Median hl is 248 min (q05 78, q95 768), 328 after the Kendall correction and 652 at physical beta. It is below 30 on no date and below 60 on 15 of 796. The fit can see fast closure at the real noise: at M2's hl of 17.56 (R9) it returns 16.7 (q05 13.9, q95 20.2), with median lambda_1 0.018 against the real 0.0023. Read this as "no fast closure", not as a measured 248 minutes; the placebo gives 259.

**Which leg.**
- **Real numbers:** median s~_L is 0.31, s~_S 0.15, s~_M 0.25. The 40-window mean of s~_L is 0.32 (CI 0.12 to 0.53). alpha_L < 0 holds on 580 of 796 dates and 29 of 40 windows. LR rejects on 257 dates (208 with alpha_L < 0, 49 with alpha_L > 0) and 15 of 40 windows; the CR1 t rejects on 326 dates and 16 of 40.
- **Placebo:** the rejection shares do not separate from it, and the closing sign holds more often there. LR rejects 32.0%, the t 39.3%, alpha_L < 0 holds on 82.8%, and s~_L has mean 0.30 and median 0.20. The real median of 0.31 is higher, but the real 40-window CI holds the placebo's mean.
- **Test quality:** on synthetic windows with hl near 189, LR rejects 9.8% when ZL does not adjust (24.6% with measured tails) and only 24.6% when true s~_L is 0.69.
- **Single windows:** s~_L runs -0.57 to 1.38 (q05 to q95) and lies outside [0, 1] on 336 dates.
- **Physical beta:** LR rejects 7.8% against the placebo's 17%, with median s~_L 0.47 in both.

**Kill lines (never a gate).** s~_L is at or above 0.26 on 53.0% of dates and at or above 0.40 on 44.0% (placebo 45.3% and 35.0%). Dates with the closing sign, LR rejecting, hl < h and s~_L above break-even number 0, 0 and 3 at h = 15, 30, 60.

**Sensitivities.** Lag 4 and the last-segment fit stay close to the primary. One constant per session gives hl 30 and LR 65.8%, but it returns about 38 at true hl 189, 41 under no cointegration and 33 on the placebo, so it says nothing about speed.

**Limits.**
- Overlapping windows are heavily dependent, and rank 1 is imposed, not tested.
- hl ignores Gamma, as M2 writes it.
- The CR1 t also over-rejects (16.0% under H0, 35.4% with measured tails).
- Bootstrap coverage of the 95% CI is 88 of 100 at real scale and 376 of 400 at M2's loadings.
- The kill lines assume z is the physical crush, which only sensitivity (a) satisfies.
- The placebo's 400 fits are dependent, and it removes ZL's contemporaneous correlation with the other two legs while ZS and ZM keep whatever they share, so it is a diagnostic rather than a test with known properties.
- M2's Kendall correction uses the window's total T while the constants are per segment, so hl_c understates the correction when a window has more than one segment (median 2).
- R5 to R8 hold no within-session volatility clustering, and their night scale is assumed.

## 2. The lead's readings, quoted from the brief

- R-V1: "[quote removed: 24 words]"
- R-V2: "Rows (READING R-V2, "clean"[quote removed: 98 words]"
- R-V3: "[quote removed: 29 words]"
- R-V4: "[quote removed: 74 words]"
- R-V5: "[quote removed: 75 words]"

How the code applies R-V4 where the text leaves a choice: a row's constant group is (cal36.segment_id of its date, the row's three instrument_ids). The ids make a date whose bars carry two ids break exactly where they change; when no day session holds two ids this equals plain cal36.segment_id. cal36's segment key also holds the ZL bar ids (its READING DataCoder36-4).

## 3. Data checks over the 816 dates

| root | bars in session, 816 dates | off tick (float tol 1e-6) | off tick (exact) | undefined close | zero volume | two bars on a stamp | dates, two ids in session | dates, two ids in the trade date |
|---|---|---|---|---|---|---|---|---|
| ZS | 236321 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ZL | 235872 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ZM | 236012 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Rows over the 816 dates; a dropped row counts under every reason it meets, so the reasons overlap.

| stamps | rows kept | dropped | no stack (first 6 of a session) | missing bar in stack | marked stamp in stack | two ids in stack |
|---|---|---|---|---|---|---|
| 236640 | 224966 | 11674 | 4896 | 3446 | 3354 | 0 |

Rows kept per date: q05 245.00, median 284.00, q95 284.00, of at most 284. Dates with no row: 0. Dates with a release mark: 86.

ZL bars whose instrument_id differs from the 0.3 front: 0 bars on 0 dates. Segments over the 816 dates (cal36.segment_id): 54.

## 4. All 796 OOF dates (this table applies to all four sets)

The fit does not depend on the feature set: it uses only the three legs' bars. So this one table is every set's all-dates table; section 9 restricts it to the dates each set traded.
Overlapping 20-date windows are heavily dependent: neighbouring dates share 19 of 20 sessions, so the per-date shares and quantiles below are not independent evidence. Section 6's 40 non-overlapping windows are the ones to read for sampling error. A single 20-date window cannot tell s~_L = 0 from s~_L = 1; only the 40-window mean and its calibration carry information.
Quantiles use numpy's linear rule. alpha is on (ZS cents, ZL ticks, ZM ticks) with beta normalised on ZL, so z is in ZL ticks.

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 796 | 0 | 5227 | 5477 | 5556 | 5588 | 5603 | 5513 |
| dates used | 796 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 796 | 0 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 5.0000 | 2.1972 |
| lambda_1 | 796 | 0 | 0.0011 | 0.0017 | 0.0023 | 0.0033 | 0.0052 | 0.0027 |
| lambda*_1 (alpha_L = 0) | 796 | 0 | 0.0005613 | 0.0012 | 0.0017 | 0.0023 | 0.0043 | 0.0020 |
| beta_S (beta_L = 1) | 796 | 0 | -27.92 | -11.95 | -8.2948 | -4.2886 | 25.51 | 5.2646 |
| beta_M | 796 | 0 | -7.8270 | 0.0559 | 1.4993 | 2.7988 | 6.0430 | -1.7352 |
| alpha_S, c/bu per tick of z | 796 | 0 | -0.0003108 | -7.819e-05 | 2.265e-05 | 0.0001504 | 0.0005049 | 5.488e-05 |
| alpha_L, ticks per tick of z | 796 | 0 | -0.0053 | -0.0021 | -0.0006729 | 5.741e-05 | 0.0016 | -0.0012 |
| alpha_M, ticks per tick of z | 796 | 0 | -0.0019 | -0.0006253 | -6.811e-05 | 0.0003318 | 0.0013 | -0.0001845 |
| beta'alpha | 796 | 0 | -0.0088 | -0.0044 | -0.0028 | -0.0018 | -0.0008932 | -0.0034 |
| s_S (plain) | 796 | 0 | -0.8018 | -0.1678 | 0.1562 | 0.6849 | 1.4917 | 0.2539 |
| s_L (plain) | 796 | 0 | -0.4709 | -0.0218 | 0.2896 | 0.7302 | 1.2345 | 0.3383 |
| s_M (plain) | 796 | 0 | -0.3108 | -0.0011 | 0.2760 | 0.7243 | 1.5013 | 0.4078 |
| alpha~_S | 796 | 0 | -0.0003248 | -8.72e-05 | 1.441e-05 | 0.0001317 | 0.0004594 | 3.68e-05 |
| alpha~_L | 796 | 0 | -0.0049 | -0.0020 | -0.0005868 | 7.206e-05 | 0.0016 | -0.0011 |
| alpha~_M | 796 | 0 | -0.0017 | -0.000524 | -3.724e-05 | 0.0003716 | 0.0013 | -0.0001007 |
| beta'alpha~ | 796 | 0 | -0.0072 | -0.0037 | -0.0024 | -0.0016 | -0.000813 | -0.0029 |
| s~_S | 796 | 0 | -0.9716 | -0.2236 | 0.1537 | 0.7347 | 1.6422 | 0.2316 |
| s~_L (headline s_L) | 796 | 0 | -0.5676 | -0.0377 | 0.3100 | 0.7586 | 1.3800 | 0.3601 |
| s~_M | 796 | 0 | -0.4109 | -0.0348 | 0.2499 | 0.7618 | 1.6082 | 0.4083 |
| phi | 796 | 0 | 0.9912 | 0.9956 | 0.9972 | 0.9982 | 0.9991 | 0.9966 |
| hl, min | 795 | 1 | 77.98 | 158.64 | 248.36 | 377.93 | 768.40 | 335.95 |
| phi_c | 796 | 0 | 0.9919 | 0.9964 | 0.9980 | 0.9989 | 0.9998 | 0.9973 |
| hl_c, min | 768 | 28 | 80.90 | 188.01 | 327.97 | 579.01 | 1701 | 744.25 |
| LR (alpha_L = 0) | 796 | 0 | 0.0227 | 0.5779 | 2.1134 | 5.1142 | 12.57 | 3.6800 |
| LR p-value | 796 | 0 | 0.0003914 | 0.0237 | 0.1460 | 0.4471 | 0.8802 | 0.2652 |
| t of alpha_L (CR1) | 796 | 0 | -3.9013 | -2.4366 | -1.3324 | 0.1812 | 2.9322 | -1.0628 |
| CR1 SE of alpha_L | 796 | 0 | 6.833e-05 | 0.0003426 | 0.0006955 | 0.0012 | 0.0024 | 0.0008796 |

beta against physical (-9.09, 1, 2): physical signs (beta_S < 0, beta_M > 0) on 572 of 796 dates; both within 10% of physical on 34.
Sign and range: beta'alpha < 0 on 795 dates, beta'alpha~ < 0 on 795; s~_L in [0, 1] on 460, below 0 on 228, above 1 on 108.

## 5. By calendar year (year of D)

### 2020 (2 dates)

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 2 | 0 | 5414 | 5416 | 5418 | 5419 | 5421 | 5418 |
| dates used | 2 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 2 | 0 | 4.0000 | 4.0000 | 4.0000 | 4.0000 | 4.0000 | 4.0000 |
| lambda_1 | 2 | 0 | 0.0014 | 0.0015 | 0.0018 | 0.0020 | 0.0022 | 0.0018 |
| lambda*_1 (alpha_L = 0) | 2 | 0 | 0.0013 | 0.0015 | 0.0017 | 0.0020 | 0.0021 | 0.0017 |
| beta_S (beta_L = 1) | 2 | 0 | -11.73 | -11.69 | -11.63 | -11.57 | -11.52 | -11.63 |
| beta_M | 2 | 0 | 2.1339 | 2.1373 | 2.1416 | 2.1458 | 2.1493 | 2.1416 |
| alpha_S, c/bu per tick of z | 2 | 0 | -0.0001362 | -0.0001249 | -0.0001109 | -9.681e-05 | -8.556e-05 | -0.0001109 |
| alpha_L, ticks per tick of z | 2 | 0 | 0.0001865 | 0.0001952 | 0.000206 | 0.0002169 | 0.0002256 | 0.000206 |
| alpha_M, ticks per tick of z | 2 | 0 | -0.0016 | -0.0015 | -0.0015 | -0.0015 | -0.0014 | -0.0015 |
| beta'alpha | 2 | 0 | -0.0022 | -0.0020 | -0.0017 | -0.0015 | -0.0013 | -0.0017 |
| s_S (plain) | 2 | 0 | -1.2480 | -1.0774 | -0.8641 | -0.6508 | -0.4801 | -0.8641 |
| s_L (plain) | 2 | 0 | -0.1787 | -0.1585 | -0.1333 | -0.1081 | -0.0880 | -0.1333 |
| s_M (plain) | 2 | 0 | 1.5681 | 1.7589 | 1.9974 | 2.2359 | 2.4267 | 1.9974 |
| alpha~_S | 2 | 0 | -0.0001743 | -0.0001663 | -0.0001564 | -0.0001465 | -0.0001386 | -0.0001564 |
| alpha~_L | 2 | 0 | 5.003e-05 | 6.346e-05 | 8.025e-05 | 9.705e-05 | 0.0001105 | 8.025e-05 |
| alpha~_M | 2 | 0 | -0.0015 | -0.0015 | -0.0015 | -0.0014 | -0.0014 | -0.0015 |
| beta'alpha~ | 2 | 0 | -0.0016 | -0.0014 | -0.0013 | -0.0011 | -0.000913 | -0.0013 |
| s~_S | 2 | 0 | -2.2514 | -1.9845 | -1.6509 | -1.3173 | -1.0504 | -1.6509 |
| s~_L (headline s_L) | 2 | 0 | -0.1250 | -0.1047 | -0.0793 | -0.0540 | -0.0337 | -0.0793 |
| s~_M | 2 | 0 | 2.0841 | 2.3713 | 2.7302 | 3.0892 | 3.3764 | 2.7302 |
| phi | 2 | 0 | 0.9978 | 0.9980 | 0.9983 | 0.9985 | 0.9987 | 0.9983 |
| hl, min | 2 | 0 | 324.01 | 373.42 | 435.19 | 496.95 | 546.37 | 435.19 |
| phi_c | 2 | 0 | 0.9986 | 0.9988 | 0.9990 | 0.9993 | 0.9994 | 0.9990 |
| hl_c, min | 2 | 0 | 512.50 | 695.09 | 923.31 | 1152 | 1334 | 923.31 |
| LR (alpha_L = 0) | 2 | 0 | 0.1162 | 0.1238 | 0.1333 | 0.1428 | 0.1504 | 0.1333 |
| LR p-value | 2 | 0 | 0.6983 | 0.7061 | 0.7158 | 0.7256 | 0.7334 | 0.7158 |
| t of alpha_L (CR1) | 2 | 0 | 0.3655 | 0.3657 | 0.3658 | 0.3660 | 0.3662 | 0.3658 |
| CR1 SE of alpha_L | 2 | 0 | 0.0005092 | 0.0005332 | 0.0005633 | 0.0005933 | 0.0006173 | 0.0005633 |

### 2021 (252 dates)

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 252 | 0 | 5142 | 5392 | 5474 | 5531 | 5591 | 5436 |
| dates used | 252 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 252 | 0 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 6.0000 | 2.4405 |
| lambda_1 | 252 | 0 | 0.0011 | 0.0017 | 0.0025 | 0.0038 | 0.0068 | 0.0031 |
| lambda*_1 (alpha_L = 0) | 252 | 0 | 0.0004959 | 0.0012 | 0.0019 | 0.0032 | 0.0064 | 0.0025 |
| beta_S (beta_L = 1) | 252 | 0 | -23.67 | -11.23 | -8.7853 | -5.7849 | 11.07 | -1.3211 |
| beta_M | 252 | 0 | -4.6616 | 1.2871 | 1.9930 | 2.8484 | 5.2843 | -1.3721 |
| alpha_S, c/bu per tick of z | 252 | 0 | -0.0003994 | -0.0001387 | 1.161e-05 | 0.0001992 | 0.0007034 | 7.313e-05 |
| alpha_L, ticks per tick of z | 252 | 0 | -0.0067 | -0.0027 | -0.0011 | -4.95e-05 | 0.0013 | -0.0017 |
| alpha_M, ticks per tick of z | 252 | 0 | -0.0021 | -0.0014 | -0.0004836 | 0.0001659 | 0.0009709 | -0.000555 |
| beta'alpha | 252 | 0 | -0.0118 | -0.0059 | -0.0038 | -0.0025 | -0.0014 | -0.0048 |
| s_S (plain) | 252 | 0 | -0.9714 | -0.3009 | 0.0934 | 0.5623 | 1.1904 | 0.1330 |
| s_L (plain) | 252 | 0 | -0.3775 | 0.0185 | 0.2600 | 0.6510 | 1.7144 | 0.4069 |
| s_M (plain) | 252 | 0 | -0.3238 | 0.0483 | 0.3590 | 0.8295 | 1.5679 | 0.4602 |
| alpha~_S | 252 | 0 | -0.0003981 | -0.0001645 | -5.744e-06 | 0.0001637 | 0.0006259 | 4.131e-05 |
| alpha~_L | 252 | 0 | -0.0061 | -0.0025 | -0.0009352 | -3.07e-07 | 0.0013 | -0.0015 |
| alpha~_M | 252 | 0 | -0.0019 | -0.0011 | -0.000349 | 0.0002586 | 0.0011 | -0.0003736 |
| beta'alpha~ | 252 | 0 | -0.0092 | -0.0046 | -0.0032 | -0.0021 | -0.0012 | -0.0039 |
| s~_S | 252 | 0 | -1.1869 | -0.4595 | 0.0281 | 0.6321 | 1.4214 | 0.0767 |
| s~_L (headline s_L) | 252 | 0 | -0.3948 | -0.0003027 | 0.2952 | 0.7093 | 1.9412 | 0.4640 |
| s~_M | 252 | 0 | -0.4992 | -0.0097 | 0.3369 | 0.9390 | 1.6449 | 0.4593 |
| phi | 252 | 0 | 0.9882 | 0.9941 | 0.9962 | 0.9975 | 0.9986 | 0.9952 |
| hl, min | 252 | 0 | 58.28 | 118.09 | 180.29 | 281.36 | 499.65 | 279.08 |
| phi_c | 252 | 0 | 0.9889 | 0.9949 | 0.9969 | 0.9983 | 0.9993 | 0.9959 |
| hl_c, min | 247 | 5 | 62.01 | 133.73 | 220.10 | 379.43 | 887.67 | 397.87 |
| LR (alpha_L = 0) | 252 | 0 | 0.0110 | 0.4875 | 1.9000 | 4.6577 | 9.7929 | 3.0634 |
| LR p-value | 252 | 0 | 0.0018 | 0.0309 | 0.1681 | 0.4850 | 0.9164 | 0.2916 |
| t of alpha_L (CR1) | 252 | 0 | -3.5035 | -2.4592 | -1.2673 | -0.1416 | 2.0983 | -1.1060 |
| CR1 SE of alpha_L | 252 | 0 | 0.0001479 | 0.0006042 | 0.0011 | 0.0016 | 0.0036 | 0.0013 |

### 2022 (251 dates)

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 251 | 0 | 5227 | 5514 | 5574 | 5588 | 5624 | 5536 |
| dates used | 251 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 251 | 0 | 1.0000 | 1.0000 | 1.0000 | 3.0000 | 5.0000 | 2.1155 |
| lambda_1 | 251 | 0 | 0.0009708 | 0.0015 | 0.0019 | 0.0028 | 0.0043 | 0.0022 |
| lambda*_1 (alpha_L = 0) | 251 | 0 | 0.0005332 | 0.0011 | 0.0015 | 0.0019 | 0.0028 | 0.0015 |
| beta_S (beta_L = 1) | 251 | 0 | -47.46 | -16.91 | -9.2509 | -5.1502 | 52.83 | 22.28 |
| beta_M | 251 | 0 | -11.01 | 0.4488 | 1.6796 | 3.1814 | 7.0761 | -3.4889 |
| alpha_S, c/bu per tick of z | 251 | 0 | -0.0003286 | -7.934e-05 | 1.144e-05 | 9.803e-05 | 0.0003264 | 1.489e-05 |
| alpha_L, ticks per tick of z | 251 | 0 | -0.0051 | -0.0016 | -0.0002201 | 0.0003606 | 0.0024 | -0.0007314 |
| alpha_M, ticks per tick of z | 251 | 0 | -0.0019 | -0.0004241 | -7.923e-05 | 0.0001648 | 0.0009347 | -0.0002065 |
| beta'alpha | 251 | 0 | -0.0054 | -0.0033 | -0.0023 | -0.0016 | -0.0007356 | -0.0026 |
| s_S (plain) | 251 | 0 | -0.8306 | -0.2392 | 0.2063 | 0.9120 | 1.5749 | 0.3082 |
| s_L (plain) | 251 | 0 | -0.8585 | -0.2031 | 0.1529 | 0.7822 | 1.1609 | 0.2147 |
| s_M (plain) | 251 | 0 | -0.2267 | -0.0095 | 0.3134 | 0.9283 | 1.6372 | 0.4771 |
| alpha~_S | 251 | 0 | -0.0003289 | -8.708e-05 | 1.008e-05 | 9.586e-05 | 0.0003148 | 5.221e-06 |
| alpha~_L | 251 | 0 | -0.0046 | -0.0015 | -0.0002186 | 0.0003642 | 0.0026 | -0.000652 |
| alpha~_M | 251 | 0 | -0.0019 | -0.0003726 | -5.19e-05 | 0.0001688 | 0.0010 | -0.0001539 |
| beta'alpha~ | 251 | 0 | -0.0047 | -0.0028 | -0.0021 | -0.0014 | -0.0006899 | -0.0023 |
| s~_S | 251 | 0 | -1.0311 | -0.2939 | 0.1998 | 0.9655 | 1.8179 | 0.3035 |
| s~_L (headline s_L) | 251 | 0 | -1.0433 | -0.2168 | 0.1417 | 0.8032 | 1.2850 | 0.2174 |
| s~_M | 251 | 0 | -0.2902 | -0.0290 | 0.2794 | 0.9700 | 1.7281 | 0.4791 |
| phi | 251 | 0 | 0.9946 | 0.9967 | 0.9977 | 0.9984 | 0.9993 | 0.9974 |
| hl, min | 251 | 0 | 128.78 | 210.72 | 301.04 | 440.19 | 941.92 | 379.61 |
| phi_c | 251 | 0 | 0.9954 | 0.9974 | 0.9984 | 0.9991 | 1.0000 | 0.9981 |
| hl_c, min | 239 | 12 | 147.18 | 253.56 | 428.85 | 758.74 | 2227 | 962.77 |
| LR (alpha_L = 0) | 251 | 0 | 0.0459 | 0.8334 | 2.4877 | 5.8500 | 12.48 | 3.9444 |
| LR p-value | 251 | 0 | 0.0004113 | 0.0156 | 0.1147 | 0.3613 | 0.8306 | 0.2325 |
| t of alpha_L (CR1) | 251 | 0 | -3.6618 | -2.4382 | -0.9968 | 1.3983 | 3.3206 | -0.5839 |
| CR1 SE of alpha_L | 251 | 0 | 3.848e-05 | 0.0002492 | 0.0005524 | 0.0009459 | 0.0017 | 0.0006658 |

### 2023 (250 dates)

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 250 | 0 | 5357 | 5542 | 5581 | 5595 | 5613 | 5554 |
| dates used | 250 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 250 | 0 | 1.0000 | 1.0000 | 1.0000 | 3.0000 | 4.0000 | 2.0480 |
| lambda_1 | 250 | 0 | 0.0012 | 0.0017 | 0.0023 | 0.0031 | 0.0044 | 0.0025 |
| lambda*_1 (alpha_L = 0) | 250 | 0 | 0.000654 | 0.0012 | 0.0017 | 0.0024 | 0.0036 | 0.0019 |
| beta_S (beta_L = 1) | 250 | 0 | -23.85 | -10.20 | -6.9737 | -3.1250 | 18.35 | -3.9449 |
| beta_M | 250 | 0 | -6.4222 | -0.7957 | 0.8472 | 1.9046 | 5.9520 | -0.6162 |
| alpha_S, c/bu per tick of z | 250 | 0 | -0.0001542 | -3.783e-05 | 5.376e-05 | 0.0001619 | 0.0004495 | 8.498e-05 |
| alpha_L, ticks per tick of z | 250 | 0 | -0.0041 | -0.0018 | -0.0006548 | -7.942e-05 | 0.0012 | -0.0011 |
| alpha_M, ticks per tick of z | 250 | 0 | -0.0009139 | -0.0002775 | 0.0001006 | 0.0005125 | 0.0017 | 0.0001526 |
| beta'alpha | 250 | 0 | -0.0054 | -0.0036 | -0.0026 | -0.0017 | -0.000764 | -0.0028 |
| s_S (plain) | 250 | 0 | -0.4670 | -0.0409 | 0.2266 | 0.7460 | 1.4862 | 0.3468 |
| s_L (plain) | 250 | 0 | -0.3305 | 0.0426 | 0.3517 | 0.7229 | 1.0636 | 0.3788 |
| s_M (plain) | 250 | 0 | -0.4017 | -0.0493 | 0.1161 | 0.5158 | 1.3320 | 0.2744 |
| alpha~_S | 250 | 0 | -0.0001573 | -4.545e-05 | 5.016e-05 | 0.0001474 | 0.0003863 | 7.23e-05 |
| alpha~_L | 250 | 0 | -0.0041 | -0.0016 | -0.000581 | -8.439e-05 | 0.0011 | -0.000998 |
| alpha~_M | 250 | 0 | -0.000915 | -0.0002527 | 0.0001293 | 0.0005254 | 0.0017 | 0.0001773 |
| beta'alpha~ | 250 | 0 | -0.0048 | -0.0033 | -0.0024 | -0.0016 | -0.0007008 | -0.0025 |
| s~_S | 250 | 0 | -0.5326 | -0.0682 | 0.2094 | 0.7792 | 1.5877 | 0.3430 |
| s~_L (headline s_L) | 250 | 0 | -0.3819 | 0.0455 | 0.3438 | 0.7505 | 1.2242 | 0.3889 |
| s~_M | 250 | 0 | -0.4438 | -0.0805 | 0.1192 | 0.5549 | 1.3417 | 0.2681 |
| phi | 250 | 0 | 0.9946 | 0.9964 | 0.9974 | 0.9983 | 0.9992 | 0.9972 |
| hl, min | 249 | 1 | 127.62 | 193.82 | 262.69 | 399.30 | 888.14 | 361.58 |
| phi_c | 250 | 0 | 0.9953 | 0.9972 | 0.9981 | 0.9990 | 1.0000 | 0.9979 |
| hl_c, min | 239 | 11 | 146.60 | 242.21 | 353.48 | 640.10 | 1795 | 934.86 |
| LR (alpha_L = 0) | 250 | 0 | 0.0285 | 0.4995 | 1.5460 | 3.8096 | 11.38 | 3.2672 |
| LR p-value | 250 | 0 | 0.0007433 | 0.0510 | 0.2138 | 0.4797 | 0.8658 | 0.2898 |
| t of alpha_L (CR1) | 250 | 0 | -3.9971 | -2.2720 | -1.4761 | -0.4220 | 2.1093 | -1.2599 |
| CR1 SE of alpha_L | 250 | 0 | 9.691e-05 | 0.0003192 | 0.0005508 | 0.000879 | 0.0017 | 0.0006778 |

### 2024 (41 dates)

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 41 | 0 | 5563 | 5595 | 5602 | 5602 | 5641 | 5602 |
| dates used | 41 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 41 | 0 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 4.0000 | 2.0244 |
| lambda_1 | 41 | 0 | 0.0015 | 0.0023 | 0.0032 | 0.0041 | 0.0070 | 0.0036 |
| lambda*_1 (alpha_L = 0) | 41 | 0 | 0.0010 | 0.0015 | 0.0019 | 0.0023 | 0.0038 | 0.0020 |
| beta_S (beta_L = 1) | 41 | 0 | -15.43 | -4.9659 | -1.2880 | 1.4625 | 12.01 | -1.4670 |
| beta_M | 41 | 0 | -3.6694 | -1.6598 | -0.0989 | 1.8300 | 3.6169 | -0.2423 |
| alpha_S, c/bu per tick of z | 41 | 0 | -0.0001465 | -6.914e-05 | -2.002e-05 | 7.061e-05 | 0.0002429 | 1.217e-05 |
| alpha_L, ticks per tick of z | 41 | 0 | -0.0039 | -0.0031 | -0.0013 | -0.0003961 | 0.0025 | -0.0015 |
| alpha_M, ticks per tick of z | 41 | 0 | -0.0018 | -0.0002719 | 0.0006964 | 0.0009769 | 0.0014 | 0.0002373 |
| beta'alpha | 41 | 0 | -0.0070 | -0.0044 | -0.0035 | -0.0022 | -0.0012 | -0.0036 |
| s_S (plain) | 41 | 0 | -0.0805 | 0.0043 | 0.1107 | 0.2605 | 0.5140 | 0.1531 |
| s_L (plain) | 41 | 0 | -0.4247 | 0.2238 | 0.5435 | 0.7734 | 1.0446 | 0.4502 |
| s_M (plain) | 41 | 0 | -0.0407 | 0.0865 | 0.3274 | 0.7213 | 1.0767 | 0.3967 |
| alpha~_S | 41 | 0 | -0.0001523 | -8e-05 | -2.834e-05 | 6.453e-05 | 0.0001994 | -4.714e-06 |
| alpha~_L | 41 | 0 | -0.0040 | -0.0031 | -0.0012 | -0.000329 | 0.0024 | -0.0015 |
| alpha~_M | 41 | 0 | -0.0014 | -0.0002218 | 0.0006177 | 0.0010 | 0.0015 | 0.0002743 |
| beta'alpha~ | 41 | 0 | -0.0068 | -0.0044 | -0.0029 | -0.0018 | -0.0012 | -0.0034 |
| s~_S | 41 | 0 | -0.1102 | -0.0042 | 0.1073 | 0.2705 | 0.6208 | 0.1569 |
| s~_L (headline s_L) | 41 | 0 | -0.5165 | 0.2184 | 0.5359 | 0.7623 | 1.0681 | 0.4404 |
| s~_M | 41 | 0 | -0.0418 | 0.0742 | 0.3289 | 0.6962 | 1.1363 | 0.4027 |
| phi | 41 | 0 | 0.9930 | 0.9956 | 0.9965 | 0.9978 | 0.9988 | 0.9964 |
| hl, min | 41 | 0 | 99.07 | 158.34 | 200.27 | 317.66 | 563.26 | 257.67 |
| phi_c | 41 | 0 | 0.9937 | 0.9963 | 0.9973 | 0.9985 | 0.9995 | 0.9971 |
| hl_c, min | 41 | 0 | 110.35 | 189.25 | 252.02 | 472.33 | 1356 | 437.32 |
| LR (alpha_L = 0) | 41 | 0 | 0.2466 | 2.0303 | 4.2769 | 12.46 | 27.99 | 8.5424 |
| LR p-value | 41 | 0 | 1.22e-07 | 0.0004149 | 0.0386 | 0.1542 | 0.6195 | 0.1300 |
| t of alpha_L (CR1) | 41 | 0 | -8.4689 | -3.8734 | -2.4151 | -0.9767 | 2.3195 | -2.5969 |
| CR1 SE of alpha_L | 41 | 0 | 0.000254 | 0.0004165 | 0.0006393 | 0.0008977 | 0.0011 | 0.0006661 |

## 6. The 40 non-overlapping windows (D at OOF index 0, 20, ..., 780)

The t-based CI of each mean uses n - 1 degrees of freedom over the defined windows.

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean | 95% CI of mean, lo | hi |
|---|---|---|---|---|---|---|---|---|---|---|
| T, rows | 40 | 0 | 5289 | 5474 | 5555 | 5592 | 5603 | 5513 | 5477 | 5548 |
| dates used | 40 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 40 | 0 | 1.0000 | 1.0000 | 1.5000 | 3.0000 | 5.0000 | 2.2000 | 1.6920 | 2.7080 |
| lambda_1 | 40 | 0 | 0.0013 | 0.0018 | 0.0021 | 0.0036 | 0.0056 | 0.0028 | 0.0023 | 0.0034 |
| lambda*_1 (alpha_L = 0) | 40 | 0 | 0.0005343 | 0.0012 | 0.0018 | 0.0023 | 0.0048 | 0.0021 | 0.0016 | 0.0026 |
| beta_S (beta_L = 1) | 40 | 0 | -29.12 | -12.01 | -9.0383 | -5.7247 | 51.12 | -6.5120 | -17.28 | 4.2595 |
| beta_M | 40 | 0 | -2.8055 | 0.6376 | 1.4531 | 2.7712 | 6.6232 | 1.3643 | -2.2337 | 4.9622 |
| alpha_S, c/bu per tick of z | 40 | 0 | -0.0002408 | -8.527e-05 | 1.947e-05 | 0.0002115 | 0.0005364 | 9.261e-05 | -1.782e-05 | 0.000203 |
| alpha_L, ticks per tick of z | 40 | 0 | -0.0040 | -0.0022 | -0.0003771 | 6.078e-05 | 0.0016 | -0.0010 | -0.0017 | -0.000373 |
| alpha_M, ticks per tick of z | 40 | 0 | -0.0021 | -0.0006434 | -5.642e-05 | 0.0004418 | 0.0014 | -0.0001255 | -0.000461 | 0.00021 |
| beta'alpha | 40 | 0 | -0.0072 | -0.0049 | -0.0029 | -0.0017 | -0.0012 | -0.0037 | -0.0046 | -0.0028 |
| s_S (plain) | 40 | 0 | -1.1937 | -0.2396 | 0.1145 | 0.8769 | 1.3864 | 0.2794 | 0.0423 | 0.5164 |
| s_L (plain) | 40 | 0 | -0.3038 | -0.0368 | 0.1056 | 0.7334 | 1.2325 | 0.3012 | 0.1253 | 0.4771 |
| s_M (plain) | 40 | 0 | -0.2941 | -0.0939 | 0.2445 | 0.7382 | 1.4260 | 0.4194 | 0.2076 | 0.6313 |
| alpha~_S | 40 | 0 | -0.0002714 | -9.725e-05 | -3.91e-06 | 0.0001915 | 0.0004922 | 7.285e-05 | -3.287e-05 | 0.0001786 |
| alpha~_L | 40 | 0 | -0.0041 | -0.0021 | -0.0003634 | 0.0001159 | 0.0016 | -0.0009251 | -0.0016 | -0.0002721 |
| alpha~_M | 40 | 0 | -0.0020 | -0.0004432 | -4.852e-05 | 0.0005626 | 0.0014 | -2.141e-05 | -0.0003536 | 0.0003108 |
| beta'alpha~ | 40 | 0 | -0.0073 | -0.0041 | -0.0028 | -0.0015 | -0.0008897 | -0.0031 | -0.0038 | -0.0024 |
| s~_S | 40 | 0 | -1.3243 | -0.3193 | 0.1485 | 0.8759 | 1.5531 | 0.2402 | -0.0483 | 0.5286 |
| s~_L (headline s_L) | 40 | 0 | -0.4175 | -0.0852 | 0.1095 | 0.7336 | 1.4102 | 0.3217 | 0.1181 | 0.5252 |
| s~_M | 40 | 0 | -0.3813 | -0.1265 | 0.1619 | 0.7579 | 1.5851 | 0.4382 | 0.1792 | 0.6972 |
| phi | 40 | 0 | 0.9928 | 0.9951 | 0.9971 | 0.9983 | 0.9988 | 0.9963 | 0.9954 | 0.9972 |
| hl, min | 40 | 0 | 97.11 | 142.23 | 235.31 | 406.77 | 565.62 | 286.35 | 227.43 | 345.28 |
| phi_c | 40 | 0 | 0.9935 | 0.9959 | 0.9978 | 0.9990 | 0.9995 | 0.9970 | 0.9961 | 0.9979 |
| hl_c, min | 40 | 0 | 108.03 | 168.58 | 311.09 | 702.37 | 1434 | 903.83 | 8.9244 | 1799 |
| LR (alpha_L = 0) | 40 | 0 | 0.0024 | 0.3590 | 1.5534 | 6.0474 | 9.8388 | 3.8098 | 2.1112 | 5.5084 |
| LR p-value | 40 | 0 | 0.0017 | 0.0140 | 0.2137 | 0.5564 | 0.9613 | 0.3297 | 0.2208 | 0.4385 |
| t of alpha_L (CR1) | 40 | 0 | -3.9396 | -2.4247 | -1.1743 | 0.2554 | 2.6018 | -1.0739 | -1.7815 | -0.3663 |
| CR1 SE of alpha_L | 40 | 0 | 5.437e-05 | 0.0004418 | 0.0007583 | 0.0013 | 0.0024 | 0.0008945 | 0.0006781 | 0.0011 |

Session-block bootstrap of s~_L (M2 line 1011): resample the 20 sessions of W(D) with replacement, B = 499, seed 20261105 + window index, each replicate a full refit including beta, percentile 95% CI by numpy's linear rule.
The CI excludes 0 on 5 of 40 windows (0.1250): wholly above 0 on 4, wholly below 0 on 1. Wholly at or above 0.26 on 2, wholly below 0.26 on 3. Fewest defined replicates in a window: 499 of 499. Measured coverage of these intervals at real scale is 88 of 100 (section 11), below the nominal 95%, so they are somewhat narrow and this count reads slightly high.

| window | D | s~_L | CI lo | CI hi | excludes 0 | replicates defined |
|---|---|---|---|---|---|---|
| 0 | 2020-12-30 | -0.1301 | -1.7824 | 1.9674 | False | 499 |
| 1 | 2021-01-29 | 0.9113 | 0.3730 | 1.2284 | True | 499 |
| 2 | 2021-03-01 | 0.2814 | -0.1246 | 0.5920 | False | 499 |
| 3 | 2021-03-29 | -0.0966 | -1.4968 | 0.7331 | False | 499 |
| 4 | 2021-04-27 | 0.0432 | -0.4336 | 0.4695 | False | 499 |
| 5 | 2021-05-25 | 1.1929 | 0.2636 | 1.9188 | True | 499 |
| 6 | 2021-06-23 | 0.0746 | -1.2093 | 1.5033 | False | 499 |
| 7 | 2021-07-22 | 1.9909 | 0.2245 | 2.4350 | True | 499 |
| 8 | 2021-08-19 | 0.1241 | -0.7905 | 1.1033 | False | 499 |
| 9 | 2021-09-17 | -0.0102 | -0.8819 | 1.4150 | False | 499 |
| 10 | 2021-10-15 | -0.1700 | -0.7264 | 1.9916 | False | 499 |
| 11 | 2021-11-12 | 0.7092 | -0.4497 | 1.5097 | False | 499 |
| 12 | 2021-12-13 | -0.3076 | -0.4718 | 0.1398 | False | 499 |
| 13 | 2022-01-11 | 1.1874 | -0.0675 | 1.4357 | False | 499 |
| 14 | 2022-02-09 | 1.4011 | -0.3363 | 2.0950 | False | 499 |
| 15 | 2022-03-10 | -0.4082 | -0.7894 | 0.6139 | False | 499 |
| 16 | 2022-04-07 | 0.0192 | -0.2066 | 1.0828 | False | 499 |
| 17 | 2022-05-06 | -0.3023 | -0.9840 | 0.0138 | False | 499 |
| 18 | 2022-06-06 | 0.8612 | -0.1515 | 1.3140 | False | 499 |
| 19 | 2022-07-06 | 0.8069 | -0.1129 | 1.2385 | False | 499 |
| 20 | 2022-08-03 | 1.5836 | -0.4634 | 3.6544 | False | 499 |
| 21 | 2022-08-31 | -0.0813 | -1.2170 | 1.0293 | False | 499 |
| 22 | 2022-09-29 | -0.1337 | -1.6803 | 1.4033 | False | 499 |
| 23 | 2022-10-27 | 0.0949 | -0.2412 | 0.5220 | False | 499 |
| 24 | 2022-11-25 | -0.0182 | -0.3088 | 1.4642 | False | 499 |
| 25 | 2022-12-23 | -1.0970 | -1.6152 | 0.3385 | False | 499 |
| 26 | 2023-01-25 | 0.4021 | -0.5055 | 1.4797 | False | 499 |
| 27 | 2023-02-23 | 0.0706 | -0.2355 | 1.1046 | False | 499 |
| 28 | 2023-03-23 | -0.5946 | -0.8855 | -0.1157 | True | 499 |
| 29 | 2023-04-21 | 0.3327 | -0.1873 | 1.0261 | False | 499 |
| 30 | 2023-05-19 | -0.3497 | -1.3176 | 1.2588 | False | 499 |
| 31 | 2023-06-20 | 0.8895 | -1.3834 | 4.9854 | False | 499 |
| 32 | 2023-07-19 | 0.6073 | -0.3395 | 1.5338 | False | 499 |
| 33 | 2023-08-16 | 1.1789 | -0.0341 | 1.4930 | False | 499 |
| 34 | 2023-09-14 | 0.1852 | -0.2457 | 0.8446 | False | 499 |
| 35 | 2023-10-12 | 0.0270 | -0.3494 | 0.6888 | False | 499 |
| 36 | 2023-11-09 | 0.3661 | -0.8566 | 1.6892 | False | 499 |
| 37 | 2023-12-08 | 0.6541 | -0.1661 | 1.4221 | False | 499 |
| 38 | 2024-01-09 | 0.5490 | 0.2110 | 0.8789 | True | 499 |
| 39 | 2024-02-07 | 0.0216 | -0.3253 | 1.7009 | False | 499 |

## 7. Weak exogeneity, H0 alpha_L = 0 (primary LR; beside it the CR1 t)

At 5%: LR p < 0.05 (chi-square 1 df); t against t(G - 1), G = dates used. With beta_L = +1 a wide z should make ZL fall, so alpha_L < 0 is the closing sign.

| scope | n def | LR rej n | LR rej share | LR rej alpha_L<0 | LR rej alpha_L>0 | t rej n | t rej share | t rej alpha_L<0 | t rej alpha_L>0 | alpha_L<0 n | alpha_L<0 share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all 796 dates | 796 | 257 | 0.3229 | 208 | 49 | 326 | 0.4095 | 261 | 65 | 580 | 0.7286 |
| 40 windows | 40 | 15 | 0.3750 | 12 | 3 | 16 | 0.4000 | 13 | 3 | 29 | 0.7250 |
| 2020 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2021 | 252 | 77 | 0.3056 | 65 | 12 | 93 | 0.3690 | 80 | 13 | 199 | 0.7897 |
| 2022 | 251 | 96 | 0.3825 | 68 | 28 | 119 | 0.4741 | 84 | 35 | 150 | 0.5976 |
| 2023 | 250 | 62 | 0.2480 | 55 | 7 | 86 | 0.3440 | 73 | 13 | 197 | 0.7880 |
| 2024 | 41 | 22 | 0.5366 | 20 | 2 | 28 | 0.6829 | 24 | 4 | 34 | 0.8293 |

## 8. Kill lines, for reference and never a gate

M2's conditions. Line 938-939: "[quote removed: 36 words]" Line 711: "[quote removed: 27 words]", with D the dislocation in c/bu and m = h / hl. Lines 971-972: "[quote removed: 18 words]" (exactly 0.2618 and 0.405, at D = 1 c/bu).

These lines take z as the physical crush in c/bu. Off physical beta they are only approximate, so line (a) is given as well. hl shares below are of all dates in the scope, an undefined hl counting as not below. "joint h" counts dates with alpha_L < 0, LR rejecting at 5%, hl < h, and s~_L at or above s_L* at D = 1 c/bu for that date's own hl and that h.

| scope | dates | s~_L >= 0.26 | s~_L >= 0.40 | hl undef | hl<15 | hl<30 | hl<60 | hl_c<15 | hl_c<30 | hl_c<60 | joint h15 | joint h30 | joint h60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all 796 dates | 796 | 0.5302 | 0.4397 | 1 | 0 | 0 | 0.0188 | 0 | 0 | 0.0126 | 0 | 0 | 3 |
| 40 windows | 40 | 0.4500 | 0.3750 | 0 | 0 | 0 | 0.0500 | 0 | 0 | 0.0250 | 0 | 0 | 0 |
| 2020 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2021 | 252 | 0.5437 | 0.4286 | 0 | 0 | 0 | 0.0595 | 0 | 0 | 0.0397 | 0 | 0 | 3 |
| 2022 | 251 | 0.4382 | 0.4104 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2023 | 250 | 0.5840 | 0.4560 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2024 | 41 | 0.7073 | 0.6098 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (a) physical beta, all dates | 796 | 0.6482 | 0.5515 | 41 | 0 | 0 | 0.0025 | 0 | 0 | 0 | 0 | 0 | 2 |

## 9. For every set

The fit does not depend on the feature set. Section 4's table applies to S_crush, S_prop, S_book and S_pool alike. Below, the same summary over the dates on which at least one of the set's configurations traded (n_trades > 0 in D/search/<cid>/daily.parquet). By-year and window detail for each set are in VECM_report.json.

All four sets traded on the same 665 dates, so one summary serves all four; the code compares the date lists and would print separate tables if they differed.

Of the 796 OOF dates, 50 are excluded by P1.4 and 81 others carry no trade in any of the 200 configurations (first 2021-01-06, last 2023-08-18). P3.6 rule 5 removes every minute on those 81 dates: reports/stage_e36_null_report.md section 10.

| scope | n def | LR rej n | LR rej share | LR rej alpha_L<0 | LR rej alpha_L>0 | t rej n | t rej share | t rej alpha_L<0 | t rej alpha_L>0 | alpha_L<0 n | alpha_L<0 share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S_crush = S_prop = S_book = S_pool | 665 | 216 | 0.3248 | 174 | 42 | 281 | 0.4226 | 226 | 55 | 482 | 0.7248 |

| scope | dates | s~_L >= 0.26 | s~_L >= 0.40 | hl undef | hl<15 | hl<30 | hl<60 | hl_c<15 | hl_c<30 | hl_c<60 | joint h15 | joint h30 | joint h60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S_crush = S_prop = S_book = S_pool | 665 | 0.5338 | 0.4451 | 1 | 0 | 0 | 0.0060 | 0 | 0 | 0.0045 | 0 | 0 | 0 |

### S_crush = S_prop = S_book = S_pool: 50 configurations, 665 dates with at least one trade

| item | n def | undef | q05 | q25 | median | q75 | q95 | mean |
|---|---|---|---|---|---|---|---|---|
| T, rows | 665 | 0 | 5297 | 5487 | 5565 | 5588 | 5613 | 5524 |
| dates used | 665 | 0 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 | 20.00 |
| segments used (constants) | 665 | 0 | 1.0000 | 1.0000 | 1.0000 | 3.0000 | 5.0000 | 2.0932 |
| lambda_1 | 665 | 0 | 0.0011 | 0.0016 | 0.0022 | 0.0031 | 0.0049 | 0.0025 |
| lambda*_1 (alpha_L = 0) | 665 | 0 | 0.0005374 | 0.0011 | 0.0016 | 0.0023 | 0.0037 | 0.0018 |
| beta_S (beta_L = 1) | 665 | 0 | -28.24 | -11.72 | -7.6902 | -3.6993 | 27.77 | 8.0826 |
| beta_M | 665 | 0 | -8.1157 | -0.2008 | 1.4106 | 2.6036 | 6.0997 | -2.4822 |
| alpha_S, c/bu per tick of z | 665 | 0 | -0.0002649 | -6.914e-05 | 2.224e-05 | 0.00014 | 0.0004578 | 5.091e-05 |
| alpha_L, ticks per tick of z | 665 | 0 | -0.0051 | -0.0021 | -0.0006486 | 6.631e-05 | 0.0014 | -0.0011 |
| alpha_M, ticks per tick of z | 665 | 0 | -0.0018 | -0.0004961 | -2.799e-05 | 0.000365 | 0.0013 | -9.905e-05 |
| beta'alpha | 665 | 0 | -0.0067 | -0.0041 | -0.0027 | -0.0017 | -0.0008486 | -0.0032 |
| s_S (plain) | 665 | 0 | -0.7133 | -0.1565 | 0.1641 | 0.7000 | 1.4816 | 0.2729 |
| s_L (plain) | 665 | 0 | -0.4662 | -0.0336 | 0.3070 | 0.7432 | 1.2545 | 0.3469 |
| s_M (plain) | 665 | 0 | -0.3191 | -0.0174 | 0.2514 | 0.6969 | 1.4456 | 0.3802 |
| alpha~_S | 665 | 0 | -0.0002891 | -7.721e-05 | 1.251e-05 | 0.0001276 | 0.0004268 | 3.462e-05 |
| alpha~_L | 665 | 0 | -0.0048 | -0.0019 | -0.0005719 | 9.579e-05 | 0.0015 | -0.0010 |
| alpha~_M | 665 | 0 | -0.0015 | -0.0004115 | -9.119e-07 | 0.0004071 | 0.0013 | -2.687e-05 |
| beta'alpha~ | 665 | 0 | -0.0059 | -0.0036 | -0.0023 | -0.0015 | -0.0007429 | -0.0027 |
| s~_S | 665 | 0 | -0.9298 | -0.1980 | 0.1632 | 0.7485 | 1.6339 | 0.2523 |
| s~_L (headline s_L) | 665 | 0 | -0.5571 | -0.0434 | 0.3177 | 0.7623 | 1.3898 | 0.3693 |
| s~_M | 665 | 0 | -0.4216 | -0.0573 | 0.2372 | 0.7308 | 1.5277 | 0.3784 |
| phi | 665 | 0 | 0.9933 | 0.9959 | 0.9973 | 0.9983 | 0.9992 | 0.9968 |
| hl, min | 664 | 1 | 103.11 | 168.65 | 260.74 | 396.86 | 807.89 | 352.94 |
| phi_c | 665 | 0 | 0.9940 | 0.9966 | 0.9981 | 0.9990 | 0.9999 | 0.9975 |
| hl_c, min | 640 | 25 | 114.48 | 197.08 | 350.04 | 618.27 | 1758 | 818.85 |
| LR (alpha_L = 0) | 665 | 0 | 0.0238 | 0.5744 | 2.1756 | 5.0317 | 12.46 | 3.6505 |
| LR p-value | 665 | 0 | 0.0004167 | 0.0249 | 0.1402 | 0.4485 | 0.8775 | 0.2620 |
| t of alpha_L (CR1) | 665 | 0 | -3.9666 | -2.5140 | -1.3433 | 0.2324 | 2.9247 | -1.0921 |
| CR1 SE of alpha_L | 665 | 0 | 6.74e-05 | 0.0003337 | 0.0006484 | 0.0011 | 0.0021 | 0.0008101 |

Non-overlapping windows whose D traded: 32; CI of s~_L excludes 0 on 2 of 32.

## 10. Sensitivities

(b) applies R-V2 with a stack of lag + 2 = 6 stamps, so its rows differ from the primary's. (a)'s LR is the LR of alpha_L = 0 given beta_phys, same formula at the fixed vector; (a) and its kill line are the only ones in which z is the physical crush and M2's c/bu arithmetic applies exactly.

| line | n def | median s~_L | median hl | hl undef | median alpha_L | share rejecting (LR) | share rejecting (t) | alpha_L<0 share |
|---|---|---|---|---|---|---|---|---|
| primary (R-V1 to R-V5) | 796 | 0.3100 | 248.36 | 1 | -0.0006729 | 0.3229 | 0.4095 | 0.7286 |
| (a) beta fixed at beta_phys, alpha and Gamma by OLS on the same rows | 796 | 0.4718 | 651.67 | 41 | -0.0003757 | 0.0779 | 0.0791 | 0.7475 |
| (b) lag 4 (VAR(5) reading), stack of 6 stamps | 796 | 0.3187 | 244.78 | 1 | -0.0007058 | 0.3191 | 0.3957 | 0.7236 |
| (c) only W(D)'s dates in the segment of its last date, at least 3 or undefined | 706 | 0.3273 | 217.19 | 91 | -0.0008667 | 0.3414 | 0.4193 | 0.7507 |
| (d) one constant per session | 796 | 0.3936 | 30.19 | 0 | -0.0096 | 0.6583 | 0.7626 | 0.7990 |

## 11. Size and coverage on synthetic data

Truth for R1 to R9: the fit of [removed], the date at the median lambda_1 (0.00294) among the dates with beta_S in [-12, -6] and beta_M in [1, 3]: beta = (-8.484, 1, 1.944), alpha = (-0.000127, -0.002151, -0.001331), hl 188.9 min, s~_L 0.692. Each scenario is 500 windows of 20 sessions, 1130 unobserved minutes between sessions, two constants, with missing bars and release marks at about the real rate, through the same row and fit code.

| scenario | true s~_L | true hl | LR rej | t rej | alpha_L<0 | median lambda_1 | s~_L q05 | median | q95 | hl median | hl q05 | hl q95 | beta_S q05 | q95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 r = 1, as fitted at the truth date | 0.692 | 188.9 | 0.246 | 0.368 | 0.848 | 0.002795 | -0.4893 | 0.6852 | 1.623 | 159.1 | 88.84 | 466.5 | -10.03 | -6.736 |
| R2 r = 1, ZL does not adjust (H0), same beta'alpha | 0.003516 | 188.9 | 0.098 | 0.16 | 0.546 | 0.002981 | -1.425 | 0.05384 | 1.001 | 161 | 92.36 | 406.2 | -9.839 | -7.325 |
| R3 r = 1, ZL does all of it, same beta'alpha | 1.16 | 188.9 | 0.48 | 0.604 | 0.94 | 0.002764 | -0.05615 | 1.048 | 2.223 | 160.2 | 92.92 | 431.2 | -10.01 | -7.081 |
| R4 r = 0, no cointegration at all | n/a | n/a | 0.2 | 0.32 | 0.676 | 0.001477 | -1.104 | 0.2618 | 1.844 | 744.7 | 316.6 | 3835 | -36.4 | 23.06 |
| R5 as R2 with tails and scales measured on the real rows | 0.003516 | 188.9 | 0.246 | 0.354 | 0.584 | 0.00266 | -1.551 | 0.1568 | 1.277 | 142.9 | 74.66 | 423.2 | -16.83 | 0.5269 |
| R6 as R4 with tails and scales measured on the real rows | n/a | n/a | 0.296 | 0.46 | 0.682 | 0.002343 | -0.5504 | 0.2303 | 1.427 | 245.8 | 122 | 632.2 | -38.63 | 20.78 |
| R7 as R2, stress: t(4), session log SD 0.4, shape 0.8 | 0.003516 | 188.9 | 0.252 | 0.356 | 0.56 | 0.002912 | -2.059 | 0.1621 | 1.493 | 140.4 | 72.92 | 489.7 | -14.58 | -1.297 |
| R8 as R4, stress: t(4), session log SD 0.4, shape 0.8 | n/a | n/a | 0.334 | 0.418 | 0.686 | 0.002592 | -0.4975 | 0.24 | 1.383 | 229.5 | 109.9 | 568.8 | -45.51 | 30.46 |
| R9 r = 1, same direction, alpha scaled to M2's hl 17.56 min | 0.692 | 17.56 | 0.976 | 0.96 | 1 | 0.01802 | 0.3916 | 0.7088 | 0.9998 | 16.7 | 13.94 | 20.16 | -8.586 | -8.385 |
| REAL, all 796 dates | n/a | n/a | 0.3229 | 0.4095 | 0.7286 | 0.00229 | -0.5676 | 0.31 | 1.38 | 248.4 | 77.98 | 768.4 | -27.92 | 25.51 |

The same synthetic windows fitted the other two ways, against the real sensitivities (a) and (d). In the simulation "beta known" is the true beta; on the real data (a) uses the physical beta, whose truth is not known.

| scenario | primary: hl median | LR rej | beta known: hl median | LR rej | one constant per session: hl median | LR rej |
|---|---|---|---|---|---|---|
| R1 r = 1, as fitted at the truth date | 159.1 | 0.246 | 167.3 | 0.188 | 37.87 | 0.506 |
| R2 r = 1, ZL does not adjust (H0), same beta'alpha | 161 | 0.098 | 171.1 | 0.056 | 38.82 | 0.512 |
| R3 r = 1, ZL does all of it, same beta'alpha | 160.2 | 0.48 | 170.1 | 0.534 | 37.78 | 0.504 |
| R4 r = 0, no cointegration at all | 744.7 | 0.2 | 1668 | 0.066 | 41.23 | 0.526 |
| R5 as R2 with tails and scales measured on the real rows | 142.9 | 0.246 | 153.8 | 0.056 | 34.28 | 0.51 |
| R6 as R4 with tails and scales measured on the real rows | 245.8 | 0.296 | 614.3 | 0.128 | 38.18 | 0.55 |
| R7 as R2, stress: t(4), session log SD 0.4, shape 0.8 | 140.4 | 0.252 | 148.5 | 0.122 | 30.87 | 0.64 |
| R8 as R4, stress: t(4), session log SD 0.4, shape 0.8 | 229.5 | 0.334 | 577.8 | 0.128 | 32.37 | 0.656 |
| R9 r = 1, same direction, alpha scaled to M2's hl 17.56 min | 16.7 | 0.976 | 17.06 | 0.978 | 13.42 | 0.952 |
| REAL, all 796 dates (a: physical beta) | 248.4 | 0.3229 | 651.7 | 0.07789 | 30.19 | 0.6583 |

Placebo on real bars. Each of the 40 windows' ZS and ZM is paired minute for minute with the ZL of a window k sessions away, k = 20, 40, ..., 200, wrapping inside the 816 dates: 400 fits, heavily overlapping, with real tails, scales and clustering, and no link between ZL and the other two by construction. LR rejects alpha_L = 0 at 0.320 (real 0.323), the CR1 t at 0.393 (real 0.410), alpha_L < 0 at 0.828 (real 0.729); median lambda_1 0.00241 (real 0.00229); median s~_L 0.203, q05 -0.106, q95 0.925 (real 0.310, -0.568, 1.380); median hl 259.0 min, q05 116.0, q95 724.2 (real 248.4, 78.0, 768.4). beta_S median -0.82, q05 -60.65, q95 51.74; beta_M median 0.11, q05 -21.29, q95 16.66; physical signs 0.415, both within 10% of physical 0.000. Median alpha_L -0.00056, mean -0.00093. Share with s~_L at or above 0.26 0.453, at or above 0.40 0.350, inside [0, 1] 0.805; hl below 60 min 0.000. At physical beta: LR 0.170 (real 0.078), median hl 832.7 (real 651.7), alpha_L < 0 at 0.823, median s~_L 0.472. With one constant per session: LR 0.595 (real 0.658), median hl 33.3 (real 30.2).

A first truth rule (median lambda_1 over all dates) gave [removed], beta_M 0.09, where the H0 scenario was explosive (companion root 1.0011) and the run stopped. The rule above replaced it; no real-data number depends on this.

At M2's hypothetical loadings (hl 17.6 min; 500 windows, the test's seeds; these are the numbers behind test_vecm36's bounds): LR rejects at 0.062 under alpha_L = 0 and 1.000 at a large alpha_L; the CR1 t at 0.072 and 1.000.

Bootstrap coverage. At the truth date's parameters (R1), B = 99: the percentile CI covers the true s~_L 0.692 on 88 of 100 windows and excludes 0 on 28. At M2's loadings, B = 99: 376 of 400 windows (183 of 200 from seed 400000, 193 of 200 from seed 500000).

A failed test, disclosed. test_vecm36's coverage test first ran on 30 windows with a guessed bound of 24 and got 23. The seed-range study above shows the CI is close to nominal and that those 30 seeds were an unlucky block (the next blocks of 30 gave 29, 27, 29, 30, 27). The test now runs 100 windows from the same first seed, bound 85, just below the 0.1% binomial quantile at n = 100 and 94% coverage. The code did not change.

R5 and R6 use tails and scales measured on the real rows (D/vecm/anchors.json): t(8), session log SD 0.15, shape 0.37, each drawn independently minute by minute, so they hold no volatility clustering inside a session; the night scale 0.3 is assumed. R7 and R8 keep the first guess as a stress, and that guess was heavier than the data on all three counts. The placebo needs none of these choices.

Added after D5: the placebo's mean s~_L is 0.302, inside the real 40-window CI, and ZS and ZM keep whatever they share in it.

## 12. Tracing a number

Every per-date number is a column of D/vecm/per_date.parquet: T, n_dates, n_segments, lam1, lam_star, beta_S, beta_L, beta_M, alpha_S/L/M, beta_alpha, s_S/L/M (plain), at_S/L/M (alpha~), beta_alphat, st_S/L/M (s~; st_L is the headline s_L), phi, hl, phi_c, hl_c, lr, lr_p, t_alpha_L, se_alpha_L, first_row_ns, last_row_ns; the same fields with prefix a_, b_, c_, d_ for the sensitivities. Rows and drop reasons per date: D/vecm/drops.parquet (all 816 dates). Bootstrap: D/vecm/boot_windows.parquet. To reprint one date's fit: `nice -n 10 uv run python reports/stage_e36_briefs/work/d/vecm/run_vecm36.py one YYYY-MM-DD`. Every table above is computed by report_vecm36.py from those files, and VECM_report.json holds the unrounded values and each set's by-year and window detail.

Conventions an independent re-implementation needs: S_ij = R_i'R_j / T with T the row count; lambda_1 is the largest root; beta = v / v_L; CR1 factor G/(G - 1) x (N - 1)/(N - K) with K = 1 + 3 lag + constants; hl in minutes; p-value erfc(sqrt(LR / 2)).

## 13. Files

| file | sha256 |
|---|---|
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/vecm36.py | ad34e8e556dfbf5b6a5c517787559a556265ad960e3534a11b6c5c3715da7df4 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/run_vecm36.py | a2864d2e962d0cf4d8bbce20433e653e322a361a138f61f841151ad327116fb2 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/report_vecm36.py | 0c49d2f5ca8cf4204cd655f8193941560b86e1aa5af69784b12f7468677f252c |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/calib_vecm36.py | b06f0655c61827792e888ac9e101f64e673e63b4c3a1a0e649fe050a7ad10e32 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/anchors_vecm36.py | 317436041143f84cadb3ee4ba6c570f9a7651612083a20e8e64d3cab1339c780 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/selfcheck_vecm36.py | 7b00987171a1a14c6dbca2ec02e29bb7d40c232ddb06f0ec3d9fc00f211c5571 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/test_vecm36.py | bdc07527bd3e796f95123d28b85884761cacd05d1a50699f8989363493acc4f2 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/test_vecm36.log | b508dd30afc4ed56eedf5c53ad9612cbf8c8d09d472db08c0f988b1b202ea315 |
| /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/d/vecm/selfcheck_vecm36.log | afc14cdb31b423a96b2fea8b25e963287f7ad80777c687e178d036ee570646ea |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/per_date.parquet | 09ff8a6bd2c471de85d84d049534dcc2c29efadbc0ac93bf798335ed18d28323 |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/boot_windows.parquet | 518650fbacaca8cf6a6ce355df3dc690f086bbda3f8f7100713ad994291a0208 |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/drops.parquet | f6fe455be95e0c6bbf0449c8784628b766a7e853328693e233566c44a158c89d |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/calibration.json | 358bbe74b1277944bb02a027a098ea39ecb2f3cc273c790dedc76f0ec3f04955 |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/anchors.json | 8759973ac0e009d07020afbd3c00b9c1c88db5280c735945d8203e18c310a4fa |
| /mnt/large-storage/market_data/PropExperiment/derived/e36/vecm/manifest.json | 4e6286f4000acbe8ece516f20f88f9c096d91be91f6e4df6d5fd6a919e70ae83 |
