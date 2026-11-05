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
