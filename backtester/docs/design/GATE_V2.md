# GATE_V2: the confirmation ledger

Why the trial gate has a second door, how the door works and what the simulations say about it. The rule in force is
docs/TRIALS.md section 9 (R1 to R9); the code is src/pfb/confirm/ and src/pfb/registry/confirm*.py, and the simulation
code is src/pfb/analysis/ (gate_v2.py, gate_sim.py, gate_stat.py, gate_fgrid.py, book_gate.py, neff.py). Every simulated
figure here comes from synthetic data. No confirmation read has been registered.

Notation: Phi = normal CDF, q(p) = Phi^-1(p), b(N) = pfb.metrics.stats.bracket(N), alpha = 0.05 one-sided, power 0.80,
z_b = q(0.80) = 0.842, d = net edge per trade in units of the per-trade standard deviation (sigma). The worked figures
use N 1049.

## 1. Summary

- The discovery gate asks a rule for t = b(N) + 2.486 k: 5.76 at N 1049, and 5.95 on one year at 250 trades a year. 55 %
  of that t is the allowance for luck in the search, b(1049) = 3.27.
- A better honest gate does not come from reordering trials, from an effective N or from pooling. It comes from where the
  test is run. A rule tested once, registered in advance, on data that nothing in the program has read needs no allowance
  for the search that found it. Its multiplicity is the number of such confirmation reads, kept in a ledger that spends
  0.05 once over the program's whole life.
- The first confirmation read needs t 2.97 in the studentized form (2.80 before the guard factor of 1.5) against 5.76, and
  3.6 to 4.4 in the betting form, which is valid by proof when no date loses more than twice the registered bound. At 250
  trades a year on one year the net edge needed falls from 0.407 sigma to 0.196 (studentized) or 0.28 (betting, loss bound
  6 sigma). Later reads pay more: t 3.38 at read 2.
- Small edges stay out of reach on short windows. A rule with a net edge of 0.0575 sigma at 252 trades a year has power
  0.148 at read 1 on one year and 0.352 on three.

Discovery is unchanged: N, the deflated Sharpe ratio and the power gate work as before.

## 2. What the present bar is made of

N enters through b(N), the expected maximum of N null z-scores, in two places: the minimum edge of the power gate and the
deflated Sharpe ratio. The t at N 1049 is 5.755 at k = 1 and 5.953 on one year at 250 trades a year (k = 1.08). Of the
5.953, the luck part is 3.269 (55 %) and the power part 2.684 (45 %).

b grows like sqrt(2 ln N): 48 % of it is already paid at N 10. Read as a test of "all 1049 trials are null and
independent", the critical value b + 1.645 = 4.914 has size 0.00047, not 0.05: the gate adds a full single-test margin to
the mean of the largest null z instead of taking its 95 % point (3.90). Section 5 says why that is not a free gift.

## 3. The mechanism

| part | rule |
|---|---|
| budget (R1) | one ledger for the whole program, 0.05 in all, never reset |
| read (R2) | one ledger record: index j, k members, one window W, one test form, the studies consulted. The index is spent at registration |
| level (R3) | alpha_j = 0.05 / (j (j + 1)), divided by k inside the read |
| statistic (R4) | the member's daily net over every trade date of W, in the betting form (R4-e, the default) or the studentized form (R4-t) |
| power gate (R5) | registration refuses a read whose target edge is under the read's minimum edge |
| window (R6) | no bar of W read by anything, W outside every consulted study's sample, named whole, opened once, starting after the rule was fixed |
| discovery (R7) | unchanged; a confirmation trial also counts in N |
| replication (R8) | a published rule fixed before any data of its root class is read may go straight to a read |
| closed doors (R9) | no re-run, no second read on a window, no member change; a pinned script computes the verdict |

The levels of the first five reads are 0.025, 0.00833, 0.00417, 0.0025 and 0.00167. Their sum over all reads is 0.05.

**Betting form (R4-e).** Start with K = 1 and multiply it on each date by max(0, 1 + lam x_t), where x_t is the day's net
and lam = min(mu / s^2, 0.5 / L) is fixed at registration. PASS when K reaches k / alpha_j. If the member has no edge and
no date can lose more than 1 / lam, Ville's inequality bounds the chance of a PASS by alpha_j / k for any distribution and
any dependence between dates. L is a statement about the rule and its fills. The data can break it and can never confirm
it.

**Studentized form (R4-t).** p is the largest of three one-sided p-values: 1 - PSR(0) with the series' own skewness and
kurtosis, Student's t, and Newey-West at 5 lags. PASS when p <= alpha_j / (1.5 k). It is allowed only at member levels of
0.00833 or more, with at least 136 trades at level 0.025 and 250 below it. The simulations support it there and refute it
at stricter levels.

### Choices made at adoption

- Budget 0.05; levels R3 with no cap on the number of reads and no recycling of a passed read's level.
- R4-e is the default; R4-t only inside its simulated region.
- The strict window rule: a bar of any root dated in W disqualifies W, and so does a cost-calibration read.
- No change to the discovery gate, no effective N and no lifetime budget there.

Considered and not adopted: a fixed cap of M reads at 0.05 / M each; recycling the level of a passed read; a looser window
rule by asset class (it rests on an independence assumption, and a leak of 0.1 lifts a 0.041 rate to 0.079); dividing the
replication level by the number of published candidates considered.

## 4. Simulation

### False passes over the program's life

Shape: 1049 null trials in 27 families, with within-family and between-family correlations (0, 0), (0.5, 0), (0.9, 0),
(0.5, 0.2) and (0.9, 0.2); 200,000 simulated program lives a cell. The table gives the rate of at least one false PASS in M
reads when every rule is null and each read sends the best discovery trial of its block, at k = 1:

| levels | M 1 | M 2 | M 5 | M 10 | M 20 | M 50 |
|---|---|---|---|---|---|---|
| R3, 0.05 / (j (j + 1)) | 0.0248 | 0.0329 | 0.0406 | 0.0449 | 0.0467 | 0.0485 |
| fixed cap, M 10 | 0.0050 | 0.0099 | 0.0244 | 0.0493 | 0.0488 | 0.0488 |
| 0.05 at every read | 0.0493 | 0.0967 | 0.2254 | 0.4011 | 0.6397 | 0.9240 |
| 0.05 / j (live count) | 0.0493 | 0.0730 | 0.1086 | 0.1372 | 0.1659 | 0.2037 |
| b(j) + 1.645 | 0.0493 | 0.0635 | 0.0747 | 0.0803 | 0.0835 | 0.0861 |

R3 stays at or under 0.05 in all five cells for k = 1, 2, 4 and 8 and under the worst dependence. The selection is strong
(the trial sent has a mean discovery z of 3.25 at M 1) and does not move the rate, because the confirmation data are
independent of it. The loopholes are the ways to lose that independence (R3 at M 5, clean rate 0.041):

| loophole | rate | closed by |
|---|---|---|
| re-run after a FAIL on the same window, 2 / 5 / 10 tries | 0.081 / 0.189 / 0.343 | R9, R6(d) |
| window chosen after a look, best of 2 / 4 | 0.080 / 0.154 | R6(c) |
| peeking at an accruing window, 4 looks (studentized form) | 0.107 | R6(c) |
| a ledger per product, 5 reads on each of 3 / 6 ledgers | 0.119 / 0.223 | R1 |
| window not really never-read, leak 0.1 / 0.3 / 0.5 | 0.079 / 0.225 / 0.475 | R6(a) |
| published effect, window overlapping its sample by 0.25 / 0.4 / 1.0 | 0.276 / 0.428 / 1.000 (level 0.025) | R6(b) |

Replication on a fresh window, taking the largest of the published effects, gives 0.0247 at level 0.025. Picking a
candidate by its published figures needs no correction when R6(b) holds.

### Power

One real rule with normal trades, for example sizes and lengths. The columns are at guard 1, and R4-t's guard of 1.5 lowers
each a little (0.819 becomes 0.771). R4-t is not allowed at read 5; that column is for comparison.

| d (sigma), trades a year | years | discovery gate | read 1 | read 2 | read 5 |
|---|---|---|---|---|---|
| 0.034, 323 | 1 / 3 | 0.000 / 0.000 | 0.089 / 0.184 | 0.037 / 0.091 | 0.010 / 0.030 |
| 0.0575, 252 | 1 / 3 | 0.000 / 0.000 | 0.148 / 0.352 | 0.069 / 0.208 | 0.022 / 0.088 |
| 0.118, 252 | 1 / 3 | 0.001 / 0.048 | 0.465 / 0.901 | 0.301 / 0.802 | 0.144 / 0.621 |
| 0.20, 250 | 1 / 3 | 0.040 / 0.714 | 0.885 / 1.000 | 0.779 / 0.999 | 0.590 / 0.994 |
| 0.41, 250 | 1 | 0.942 | 1.000 | 1.000 | 1.000 |

### Size of the member statistic

The grid has 10 trade laws (8 jump shapes and two reflected-gamma laws) by 14 pairs of trades a year and years, 50,000
simulated reads a cell. The table gives the smallest number of expected trades in W from which every cell keeps its size
within nominal + 2 SE; 50 is the grid's smallest cell.

| statistic, guard | level 0.025 | 0.00833 | 0.0025 |
|---|---|---|---|
| PSR, Student and Newey-West, guard 1 | 500 | 750 | 2475 |
| the same, guard 1.5 (R4-t) | 136 | 250 | refuted: 1.19 x nominal at 250 trades on 1,000,000 reads |
| Student and Newey-West only, guard 2 | 136 | 250 | 495 |
| Johnson's modified t, guard 1.5 | 250 | 750 | 1000 |
| Hall's transformation, guard 1.5 | 250 | 750 | 2475 |
| bootstrap-t (up to 252 days only), guard 1.5 | 250 | none | not run |
| betting form with the cap on lam (R4-e) | 50 | 50 | 50 |
| betting form without the cap | 250 | 363 | 363 |

A rerun of the kept R4-t cells on a fresh seed (400,000 reads a cell, all 10 laws) put none above nominal + 2 SE. The worst
law (jump, skewness -2, kurtosis 20) gave 0.954 x nominal at 136 trades and level 0.025, 0.868 x at 250 trades and 0.0125,
and 0.914 x at 250 trades and 0.00833. At level 0.0025 with 250 trades it gave 1.171 x, so R4-t stops at 0.00833.

No studentized statistic holds its size at guard 1 under 500 trades. The cause is the rare large loss that the sample does
not contain, and no statistic computed from the sample alone can repair that over all laws. R4 therefore either states a
region or uses a bound.

The betting form held its size in all 1,132 checks, down to level 0.0005. Its price is power. The edge must be
f t_e / sqrt(trades), where t_e solves the closed form of R5 and f is a simulated factor: at a loss bound of 6 sigma and
read 1, 1.37 at 250 trades, 1.19 at 500, 1.15 at 1000 and 1.10 at 2475. That is 1.3 to 1.5 times the edge R4-t needs inside
its region. Under about 100 trades f exceeds 2 and the read is refused. A loss bound under 6 sigma breaks the size (at 2
sigma, 1.11 to 1.17 x nominal).

## 5. Why the discovery gate was left alone

At one moment, the chance that the best of 1049 independent null trials clears q(1 - 0.05 / 1049) = 3.90 is 0.0488, and a
rule would then need t 4.74 instead of 5.76. That is a snapshot. A program judges each trial at the count of its day, so
the honest quantity is the sum of the per-trial sizes over the whole stream:

| rule for trial i | spent on trials 1 to 1049 | spent on the next 1,000 / 10,000 / about a million |
|---|---|---|
| present, b(i) + 1.645 | 0.0916 (0.0824 of it on the first ten) | 0.00109 over the whole million |
| snapshot, 0.05 / i | 0.377 | 0.0335 / 0.118 / 0.343: it never stops growing |

The present gate is a valid and very strict online rule: from N 1049 it spends about 0.001 in a million further trials. A
softer discovery gate would spend error on data that has already been searched, where the p-value of a rule chosen after
earlier looks is not exactly valid. The budget belongs in the confirmation ledger, where unread data make each test valid
whatever the search was.

## 6. Effective N: estimated, not adopted

Correlated trials are fewer than they look, so an effective N was estimated from 352 stored trial series and bounds for the
other 697 trials. The estimates run from 167 (a clustering method that under-counts on independent data) through 477 and 641
to 1029 of 1049. The one-year t at 250 trades a year would move from 5.953 at 1049 to 5.80 at 641 and 5.36 at 167. b grows
with log N, so even the lowest estimate leaves the bar near 5.4. Only the full count is valid under any dependence.

## 7. The pooled book

A registered book is one pre-registered test of the pooled daily net of its K members. In a confirmation read it is one
member (k = 1) whatever K is. A PASS confirms the pooled series only; no member inherits it. `pfb book` applies the plan's
contract cap in a fixed member order, recomputes the power from realized inputs, and requires the stated correlation to be
at or above the one-sided 90 % upper bound of the one measured on discovery data.

The bar is on the pooled t and does not move with K. Pooling raises the pooled t by sqrt(k_eff), with
k_eff = k / (1 + (k - 1) rho), and never past t_one / sqrt(rho). Net edge needed per rule (sigma a trade, 250 trades a year
each, one year; discovery gate | read 1 at guard 1):

| rho | 1 rule | 3 rules | 6 rules | 12 rules |
|---|---|---|---|---|
| 0.0 | 0.407 / 0.184 | 0.220 / 0.104 | 0.153 / 0.073 | 0.108 / 0.052 |
| 0.3 | 0.407 / 0.184 | 0.283 / 0.132 | 0.247 / 0.117 | 0.228 / 0.108 |
| 0.5 | 0.407 / 0.184 | 0.319 / 0.148 | 0.296 / 0.138 | 0.284 / 0.133 |

A member without an edge always lowers the pooled t, and one member with a large dollar standard deviation turns the book
back into that member. The size does not depend on the stated rho (0.052 to 0.056 at nominal 0.05), but the power does: a
stated rho of 0.1 against a true 0.5 drops it from 0.82 to 0.47.

## 8. Relation to the literature

- White (2000), Hansen (2005) and Romano and Wolf (2005) test all candidates jointly on one sample by the bootstrap law of
  the maximum. This gate tests one chosen candidate on later unread data and spends alpha over time.
- The deflated Sharpe ratio (Bailey and Lopez de Prado, 2014) deflates by an expected maximum of N trials on one sample. A
  confirmation read uses no N.
- Harvey, Liu and Zhu (2016) calibrate hurdles to literature-wide counts. The ledger controls the family-wise rate over its
  own stream and needs no estimate of untried strategies.
- Holdout reuse (Dwork and others, 2015; Blum and Hardt, 2015) allows adaptive reuse of one holdout through noise and a
  budget. This ledger adds no noise, so each set is fixed before its window is read and a window is read once.
- Online family-wise error control (Tian and Ramdas, 2021) fixes the levels in advance, which is R3.
- Two-stage genetics designs (Skol and others, 2006) split one population at random. Here stage 2 is a later period, so a
  PASS speaks about W only.
- The betting form follows Shafer (2021), Waudby-Smith and Ramdas (2024), and Ramdas, Grunwald, Vovk and Shafer (2023). It
  departs from them in registering a loss bound that the data can break, where they assume a known one. The ruin rule and
  its product bound are this design's own derivation.

## 9. Assumptions and open risks

1. Never-read is a property of process. The gateway enforces it for this code only; a bar store opened by other code is
   outside its control.
2. R4-e rests on the registered loss bound. Where a date can lose more than 1 / lam, the promise is multiplied by the
   product given in R4.
3. R4-t is simulated, not proved, on independent dates. Volatility clustering was not simulated. R4-e needs neither
   assumption.
4. A PASS says the member had an edge in W. It does not say the edge is alive now.
5. The ledger covers PASS verdicts of reads only. Discovery positives stay under the discovery gate.
6. All edge and power figures of sections 1, 4 and 7 use normal trades and are lower bounds on the edge needed.
7. The power gate R5 protects windows, not the error rate: a read that cannot pass wastes unread data.
8. The cost model is registered before the read. If it was calibrated on dates inside W, the net series has seen W.
9. Skewed members were not simulated for the pooled book.
