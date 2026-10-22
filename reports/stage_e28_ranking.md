# Stage E.28 Part A: the blind firm-contract ranking for limit-order strategies

Stage E.28, 2026-10-21 (PDT). Spec frozen and hashed at 02:14 before any lookup: reports/stage_e28_ranking_spec.md,
sha256 89347e972ee14f637f0504035750ed952dc999e4787d92394ff7decd5a499a5f. Lead rulings v1, written at 15:13 before any
ranking output was read: reports/stage_e28_briefs/A3_lead_rulings.json (sha256 82581c92030d4664...). Lead rulings v2,
written at 16:36 after RankingReviewer-FableXHigh and after the v1 top pair was known:
reports/stage_e28_briefs/A3_lead_rulings_v2.json (sha256 f99b6e9f63de7f22...). This file is the v2 (final) ranking;
the v1 table is kept as reports/stage_e28_briefs/A3_ranking_table_v1.md. Nothing was bought for any pair here; Part B
buys the pilot for the top pair's contract only.

## Result

**Top pair: Topstep x QM (NYMEX E-mini crude oil, 500 barrels), S = 2.484.** Next four, none bought: 2. MFFU x QM
(2.427); 3. Tradeify x QM (2.415); 4. Bulenox x QM (2.388); 5. Lucid x QM (2.353). All five are the same contract,
so the one-contract pilot (QM, mbp-1) informs all of them. The baseline MNQ ranks 14th at its best firm (Topstep)
and 15th at Bulenox.

Why QM: a 12.50 USD tick against fees of about 3.4 USD a round trip at Topstep (0.27 tick a round trip); a break-even
gross edge of 0.32 tick per trade in the limit-order case and 1.32 in the market-order case; Layer 1 score 2.40
(C1 2, C2 3, C3 1, C4 3, C5 4, C6 2). Its weaknesses: thin liquidity (C3 = 1), and its price statistics are not
observed but derived from CL under OC-1 (sigma_1m 2.52 ticks = CL's 6.30 x 0.01 / 0.025).

How the top pair changed (v1 to v2). Under v1, Topstep x QG led (S 2.524). RankingReviewer's RR-01 (a conditional
BLOCKING) noted that every C1(b) evidence field for QG (masked C40) was UNKNOWN while the blind scorer rated it
"medium"; the spec says "Unknown counts as high". Ruling v2 RR-01 applies that sentence literally where every field
is UNKNOWN (only C40 qualifies; confirmed by DeltaReviewer-OpusXHigh, R_delta.md), which drops QG's L1 to 1.85, below
the 2.00 gate. The other v2 rulings (RR-03 grain C6 cap, RR-04 Topstep R by size, RR-05 Lucid fee u-rule) reorder
ranks 6 and below and do not move the top pair. All four were written after the v1 top pair was known; RR-01 is the
literal reading of the spec for a candidate with no evidence, and leaving partly evidenced ratings as rated is a choice
(R_delta.md section a).

Robustness: QM pairs hold ranks 1 to 3 in every variant the script reports except two: under the v1 rulings
Topstep x QG leads (Topstep x QM second), and with OC-1 off (no
sibling-derived statistics) QM drops out of the top five and Topstep x ZM leads (S 2.312), followed by MGC pairs.
QM's place therefore rests on the CL-derived statistics; the pilot measures QM directly and is the check on that
assumption. Under C4_no_transfer, C4_conservative and C6_as_rated, Topstep x QM still leads (S 2.409).

Tax (one line, not scored): no tax-agency page names prop-firm payouts; on the tax agency's general definitions they would
most likely be business income reported with Guide T4002, and sales-tax registration applies above the local threshold of
taxable supplies in four consecutive quarters; whether payouts from a non-resident firm are taxable supplies is
[unverified] (A2_platforms.md section 8). All five firms accept the operator's province residents (A3_facts.md).

## Reviews

- RankingReviewer-FableXHigh (R_rank.md): independent recomputation exact (0 mismatches over 47 candidates and 126
  pairs; economics stable to the seed). 1 BLOCKING (RR-01, conditional), 3 SHOULD FIX (RR-03, RR-04, RR-05), 9 NOTE.
  All four applied in rulings v2.
- DeltaReviewer-OpusXHigh (R_delta.md, E.28b; Fable was not available on the Pro plan): recomputed the v2 top 10
  with its own script (work/REV_delta/rd_rank_recompute.py); top pair and next four confirmed; each v2 ruling applied
  as written. Not finished by it: a field-by-field v1/v2 diff, the rank-10 tie against the tie rule, E for the 37
  rows with a non-numeric input.


## How the ranking was built

- Layer 1 facts: eight contract-family readers (A1_*.md/.json), the owned-bar statistics (A0_contract_stats.*), the
  fact table (A3_facts.json/.md, 47 candidates). Layer 2 facts: five firm readers and a platform reader
  (A2_firm_*.md/.json, A2_platforms.*), the firm-product matrix (A3_firm_products.json, 126 listed 50K pairs).
- Economics: E.19's funnel simulator (prop_econ/) with each firm's standard 50K plan mapped onto it, 20,000 paths per
  pair and case, every threshold confirmed on the 0.01-tick grid (A3_econ.md).
- Blinding: the qualitative criteria (C1, C6, R, A, F, Rel) were rated by a scorer that saw only masked sheets
  (A3_blind_ratings.*); the quantitative criteria come from the script (work/A3_facts/score.py, which refuses to run
  if the spec's hash differs).
- Verification: RankingReviewer-FableXHigh recomputed the table independently (reports/stage_e28_briefs/R_rank.md;
  section "Review" below).

# The ranking table (v2, primary; generated by work/A3_facts/score.py, copied verbatim from stage_e28_briefs/A3_ranking_table.md)

### Layer 1 (all candidates)

| Code | Family | C1 | C2 | C3 | C4 | C5 | C6 | L1 | Gate | u | Fact flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MCL | crude | 1 | 3 | 3 | 3 | 3 | 2 (rated 1) | 2.350 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| QM | crude | 2 | 3 | 1 | 3 | 4 | 2 (rated 1) | 2.400 | pass | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| CL | crude | 0 | 4 | 4 | 3 | 3 | 2 (rated 1) | 2.450 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, median, bid side, random timestamps (session not stated) |
| MNG | natgas | 2 | 3 | 2 | 3 | 3 | 2 | 2.450 | pass | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| QG | natgas | 1 | 2 | 1 | 3 | 3 | 2 | 1.850 | FAIL: L1 < 2.00 | C4:limit_hit_1plus_per_year, C1b:RR-01 | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| NG | natgas | 0 | 3 | 3 | 3 | 3 | 2 | 2.100 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| MGC | metals | 3 | 3 | 3 | 3 | 4 | 2 (rated 1) | 2.950 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| GC | metals | 0 | 4 | 3 | 3 | 4 | 2 (rated 1) | 2.400 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, level-1 median, bid (ask also 4.62) |
| SIL | metals | 3 | 1 | 3 | 2 | 1 | 2 (rated 1) | 2.100 | pass | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published, quarter only |
| SI | metals | 0 | 1 | 3 | 2 | 1 | 2 (rated 1) | 1.350 | FAIL: L1 < 2.00; criterion 0: C1 | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published, quarter only |
| MHG | metals | 2 | 3 | 1 | 3 | 4 | 2 (rated 1) | 2.400 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| HG | metals | 0 | 3 | 3 | 3 | 4 | 2 (rated 1) | 2.200 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| M6E | fx | 1 | 2 | 2 | 3 | 4 | 2 (rated 1) | 2.100 | pass | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| 6E | fx | 0 | 3 | 3 | 3 | 4 | 2 (rated 1) | 2.200 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| M6A | fx | 1 | 2 | 1 | 3 | 4 | 2 (rated 1) | 1.950 | FAIL: L1 < 2.00 | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| 6A | fx | 0 | 3 | 3 | 3 | 4 | 2 (rated 1) | 2.200 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| MET | crypto | 1 | 1 | 3 | 1 | 1 | 2 | 1.450 | FAIL: L1 < 2.00 | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | OC2_published, secondary source citing CME |
| ETH | crypto | 1 | 1 | 2 | 1 | 1 | 2 | 1.300 | FAIL: L1 < 2.00 | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published, single month |
| MBT | crypto | 1 | 3 | 1 | 2 | 4 | 2 | 2.000 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| BTC | crypto | 1 | 3 | 1 | 2 | 4 | 2 | 2.000 | pass | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| M2K | equity | 3 | 2 | 3 | 3 | 2 | 3 | 2.700 | pass | C4:limit_hit_1plus_per_year | ADV_standard_window_not_latest, OC1_derived, OC2_published, derived by reader with assumed trade-date counts, proxy |
| RTY | equity | 1 | 2 | 3 | 3 | 2 | 3 | 2.200 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| MYM | equity | 3 | 2 | 3 | 3 | 2 | 3 | 2.700 | pass | C4:limit_hit_1plus_per_year | ADV_standard_window_not_latest, OC1_derived, OC2_published, derived by reader with assumed trade-date counts, proxy |
| YM | equity | 1 | 2 | 3 | 3 | 2 | 3 | 2.200 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| MNQ | equity | 3 | 2 | 4 | 3 | 1 | 3 | 2.750 | pass | C4:limit_hit_1plus_per_year | OC1_derived, OC2_published, proxy, rounded CME release figure |
| NQ | equity | 1 | 2 | 4 | 3 | 1 | 2 (rated 0) | 2.100 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| 2YY | rates | 1 | 1 | 0 | 2 | 1 | 2 (rated 1) | 1.150 | FAIL: L1 < 2.00; criterion 0: C3 | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published |
| 5YY | rates | 1 | 1 | 0 | 2 | 1 | 2 (rated 1) | 1.150 | FAIL: L1 < 2.00; criterion 0: C3; 60-date gate unknown (not shown) | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published |
| 10Y | rates | 1 | 1 | 1 | 2 | 1 | 2 (rated 1) | 1.300 | FAIL: L1 < 2.00 | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published |
| 30Y | rates | 1 | 1 | 0 | 2 | 1 | 2 (rated 1) | 1.150 | FAIL: L1 < 2.00; criterion 0: C3; 60-date gate unknown (not shown) | C2, C4:limit_hit_1plus_per_year, C4:big_moves_10plus_per_year, C5 | ADV_not_trailing_12m, OC2_published |
| ZT | rates | 0 | 2 | 4 | 3 | 4 | 2 (rated 1) | 2.150 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| ZF | rates | 0 | 3 | 4 | 3 | 4 | 2 (rated 1) | 2.350 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, average not median, side not split |
| ZN | rates | 0 | 3 | 4 | 3 | 3 | 2 (rated 1) | 2.250 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, average not median, side not split |
| ZB | rates | 0 | 3 | 4 | 3 | 3 | 2 (rated 1) | 2.250 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, average not median, side not split |
| MZC | grains | 2 | 1 | 1 | 2 | 2 | 2 (rated 3) | 1.650 | FAIL: L1 < 2.00; 60-date gate fails | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| MZS | grains | 2 | 2 | 1 | 2 | 4 | 2 (rated 3) | 2.050 | FAIL: 60-date gate fails | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| MZW | grains | 2 | 2 | 1 | 2 | 3 | 2 (rated 3) | 1.950 | FAIL: L1 < 2.00; 60-date gate fails | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| MZL | grains | 2 | 3 | 1 | 2 | 4 | 2 (rated 3) | 2.250 | FAIL: 60-date gate fails | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| MZM | grains | 2 | 2 | 1 | 2 | 4 | 2 (rated 3) | 2.050 | FAIL: 60-date gate fails | C3, C4:limit_hit_1plus_per_year | OC1_derived, proxy |
| XC | grains | 2 | 3 | 1 | 2 | 4 | 2 (rated 3) | 2.250 | pass | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| XK | grains | 3 | 3 | 1 | 2 | 3 | 2 (rated 3) | 2.400 | pass | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| XW | grains | 2 | 3 | 0 | 2 | 4 | 2 (rated 3) | 2.100 | FAIL: criterion 0: C3 | C4:limit_hit_1plus_per_year | ADV_not_trailing_12m, OC1_derived, OC2_published, proxy |
| ZC | grains | 0 | 2 | 3 | 2 | 4 | 2 (rated 3) | 1.850 | FAIL: L1 < 2.00; criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, mean not median, mean of the two sides |
| ZS | grains | 0 | 4 | 3 | 2 | 4 | 2 (rated 3) | 2.250 | FAIL: criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, mean not median, per side = bid+ask / 2; more recent than the 2015-16 per-side 62-64 |
| ZW | grains | 0 | 3 | 2 | 2 | 4 | 2 (rated 3) | 1.900 | FAIL: L1 < 2.00; criterion 0: C1 | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, QV_mixed_windows, mean not median, mean of the two sides |
| ZL | grains | 1 | 3 | 2 | 2 | 4 | 2 (rated 3) | 2.150 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |
| ZM | grains | 1 | 3 | 2 | 2 | 4 | 2 (rated 3) | 2.150 | pass | C4:limit_hit_1plus_per_year | OC2_owned_v0_front, proxy |

### Layer 2 and pair score (listed pairs)

| Rank | Firm | Code | E | D | R | A | F | P | Rel | L2 | L1 | S | mu*_lim | mu*_mkt | mu10K | cost/attempt | room | gates | u |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | topstep | QM | 3.17 | 1 | 4 | 2 | 1 | 2 | 3 | 2.569 | 2.400 | 2.484 | 0.32 | 1.32 | 0.54 | 50.53 | 1.64 | ok |  |
| 2 | mffu | QM | 3.01 | 1 | 4 | 2 | 1 | 1 | 3 | 2.454 | 2.400 | 2.427 | 0.35 | 1.35 | 0.90 | 153.00 | 1.64 | ok |  |
| 3 | tradeify | QM | 2.95 | 1 | 4 | 2 | 1 | 1 | 3 | 2.429 | 2.400 | 2.415 | 0.43 | 1.43 | 0.75 | 95.83 | 1.64 | ok |  |
| 4 | bulenox | QM | 2.44 | 2 | 4 | 2 | 1 | 2 | 3 | 2.375 | 2.400 | 2.388 | 0.72 | 1.72 | 1.06 | 175.00 | 2.05 | ok |  |
| 5 | lucid | QM | 2.89 | 1 | 4 | 2 | 1 | 1 | 2 | 2.306 | 2.400 | 2.353 | 0.44 | 1.44 | 0.88 | 120.87 | 1.64 | ok | fee |
| 6 | topstep | ZM | 2.69 | 2 | 4 | 2 | 1 | 2 | 3 | 2.475 | 2.150 | 2.312 | 0.59 | 1.59 | 0.86 | 49.23 | 2.08 | ok |  |
| 7 | topstep | MGC | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.950 | 2.275 | > 4 | > 4 | > 4 | 99.57 | 9.09 | ok |  |
| 8 | bulenox | MGC | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.950 | 2.275 | > 4 | > 4 | > 4 | 175.00 | 11.36 | ok |  |
| 9 | lucid | MGC | 0.31 | 4 | 4 | 2 | 1 | 1 | 2 | 1.573 | 2.950 | 2.262 | 1.78 | 2.78 | > 4 | 120.87 | 9.09 | ok | fee |
| 10 | mffu | ZM | 2.50 | 2 | 4 | 2 | 1 | 1 | 3 | 2.349 | 2.150 | 2.250 | 0.62 | 1.62 | 1.30 | 153.00 | 2.08 | ok |  |
| 11 | mffu | MGC | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.950 | 2.250 | 2.38 | 3.38 | > 4 | 153.00 | 9.09 | ok |  |
| 12 | tradeify | MGC | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.950 | 2.250 | > 4 | > 4 | > 4 | 95.83 | 9.09 | ok |  |
| 13 | lucid | ZM | 2.63 | 2 | 4 | 2 | 1 | 1 | 2 | 2.301 | 2.150 | 2.226 | 0.57 | 1.57 | 1.12 | 120.87 | 2.08 | ok | fee |
| 14 | topstep | MNQ | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.750 | 2.175 | 3.26 | > 4 | > 4 | 165.14 | 4.14 | ok |  |
| 15 | bulenox | MNQ | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.750 | 2.175 | > 4 | > 4 | > 4 | 175.00 | 5.17 | ok |  |
| 16 | tradeify | ZM | 2.08 | 2 | 4 | 2 | 1 | 1 | 3 | 2.180 | 2.150 | 2.165 | 0.92 | 1.92 | 1.31 | 95.83 | 2.08 | ok |  |
| 17 | topstep | ZL | 1.93 | 2 | 4 | 2 | 1 | 2 | 3 | 2.174 | 2.150 | 2.162 | 0.99 | 1.99 | 1.44 | 49.23 | 2.01 | ok |  |
| 18 | tradeify | MNQ | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.750 | 2.150 | 3.86 | > 4 | > 4 | 95.83 | 4.14 | ok |  |
| 19 | mffu | MNQ | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.750 | 2.150 | > 4 | > 4 | > 4 | 153.00 | 4.14 | ok |  |
| 20 | topstep | M2K | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.700 | 2.150 | > 4 | > 4 | > 4 | 168.75 | 11.73 | ok |  |
| 21 | topstep | MYM | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.700 | 2.150 | > 4 | > 4 | > 4 | 168.89 | 10.18 | ok |  |
| 22 | bulenox | M2K | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.700 | 2.150 | > 4 | > 4 | > 4 | 175.00 | 14.66 | ok |  |
| 23 | bulenox | MYM | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.700 | 2.150 | > 4 | > 4 | > 4 | 175.00 | 12.72 | ok |  |
| 24 | lucid | RTY | 2.27 | 1 | 4 | 2 | 1 | 1 | 2 | 2.057 | 2.200 | 2.128 | 0.70 | 1.70 | 1.66 | 120.88 | 1.17 | ok | fee |
| 25 | lucid | YM | 2.28 | 1 | 4 | 2 | 1 | 1 | 2 | 2.062 | 2.200 | 2.131 | 0.70 | 1.70 | 1.62 | 120.93 | 1.02 | ok | fee |
| 26 | bulenox | ZM | 1.79 | 2 | 4 | 2 | 1 | 2 | 3 | 2.115 | 2.150 | 2.133 | 1.08 | 2.08 | 1.50 | 175.00 | 2.60 | ok |  |
| 27 | lucid | MCL | 1.16 | 4 | 4 | 2 | 1 | 1 | 2 | 1.915 | 2.350 | 2.132 | 1.17 | 2.17 | > 4 | 120.87 | 8.15 | ok | fee |
| 28 | mffu | MCL | 0.92 | 4 | 4 | 2 | 1 | 1 | 3 | 1.920 | 2.350 | 2.135 | 1.34 | 2.34 | > 4 | 153.00 | 8.15 | ok |  |
| 29 | tradeify | M2K | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.700 | 2.125 | > 4 | > 4 | > 4 | 95.83 | 11.73 | ok |  |
| 30 | tradeify | MYM | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.700 | 2.125 | > 4 | > 4 | > 4 | 95.83 | 10.18 | ok |  |
| 31 | mffu | M2K | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.700 | 2.125 | > 4 | > 4 | > 4 | 153.00 | 11.73 | ok |  |
| 32 | mffu | MYM | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.700 | 2.125 | > 4 | > 4 | > 4 | 153.00 | 10.18 | ok |  |
| 33 | topstep | NQ | 2.57 | 0 | 3 | 2 | 1 | 2 | 3 | 2.130 | 2.100 | 2.115 | 0.44 | 1.44 | 1.83 | 49.99 | 0.41 | ok |  |
| 34 | topstep | YM | 2.07 | 1 | 3 | 2 | 1 | 2 | 3 | 2.029 | 2.200 | 2.115 | 0.86 | 1.86 | 1.57 | 49.71 | 1.02 | ok |  |
| 35 | topstep | RTY | 2.07 | 1 | 3 | 2 | 1 | 2 | 3 | 2.027 | 2.200 | 2.114 | 0.88 | 1.88 | 1.50 | 49.73 | 1.17 | ok |  |
| 36 | lucid | MNQ | 0.00 | 4 | 4 | 2 | 1 | 1 | 2 | 1.450 | 2.750 | 2.100 | 2.21 | 3.21 | > 4 | 120.87 | 4.14 | ok | fee |
| 37 | mffu | ZL | 1.64 | 2 | 4 | 2 | 1 | 1 | 3 | 2.007 | 2.150 | 2.078 | 1.03 | 2.03 | 2.15 | 153.00 | 2.01 | ok |  |
| 38 | lucid | ZL | 1.86 | 2 | 4 | 2 | 1 | 1 | 2 | 1.994 | 2.150 | 2.072 | 0.94 | 1.94 | 1.87 | 120.87 | 2.01 | ok | fee |
| 39 | mffu | RTY | 1.75 | 1 | 4 | 2 | 1 | 1 | 3 | 1.950 | 2.200 | 2.075 | 0.96 | 1.96 | 2.12 | 153.00 | 1.17 | ok |  |
| 40 | lucid | MYM | 0.00 | 4 | 4 | 2 | 1 | 1 | 2 | 1.450 | 2.700 | 2.075 | 2.34 | 3.34 | > 4 | 120.87 | 10.18 | ok | fee |
| 41 | lucid | M2K | 0.00 | 4 | 4 | 2 | 1 | 1 | 2 | 1.450 | 2.700 | 2.075 | 2.36 | 3.36 | > 4 | 120.87 | 11.73 | ok | fee |
| 42 | tradeify | ZL | 1.50 | 2 | 4 | 2 | 1 | 1 | 3 | 1.951 | 2.150 | 2.051 | 1.20 | 2.20 | 1.85 | 95.83 | 2.01 | ok |  |
| 43 | tradeify | RTY | 1.58 | 1 | 4 | 2 | 1 | 1 | 3 | 1.881 | 2.200 | 2.041 | 1.13 | 2.13 | 1.92 | 95.83 | 1.17 | ok |  |
| 44 | tradeify | YM | 1.58 | 1 | 4 | 2 | 1 | 1 | 3 | 1.884 | 2.200 | 2.042 | 1.13 | 2.13 | 1.90 | 95.83 | 1.02 | ok |  |
| 45 | lucid | NQ | 2.29 | 0 | 4 | 2 | 1 | 1 | 2 | 1.965 | 2.100 | 2.032 | 0.64 | 1.64 | 1.85 | 126.29 | 0.41 | ok | fee |
| 46 | topstep | MNG | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.450 | 2.025 | > 4 | > 4 | > 4 | 100.01 | 12.66 | ok |  |
| 47 | mffu | M6E | 0.97 | 4 | 4 | 2 | 1 | 1 | 3 | 1.936 | 2.100 | 2.018 | 1.31 | 2.31 | > 4 | 153.00 | 20.92 | ok |  |
| 48 | mffu | YM | 1.38 | 1 | 4 | 2 | 1 | 1 | 3 | 1.801 | 2.200 | 2.001 | 1.18 | 2.18 | 2.31 | 153.00 | 1.02 | ok |  |
| 49 | topstep | MHG | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.400 | 2.000 | > 4 | > 4 | > 4 | 99.04 | 10.06 | ok |  |
| 50 | topstep | MCL | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.350 | 1.975 | > 4 | > 4 | > 4 | 111.33 | 8.15 | ok |  |
| 51 | bulenox | MCL | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.350 | 1.975 | > 4 | > 4 | > 4 | 175.00 | 10.18 | ok |  |
| 52 | mffu | NQ | 1.65 | 0 | 4 | 2 | 1 | 1 | 3 | 1.812 | 2.100 | 1.956 | 0.98 | 1.98 | 2.32 | 153.00 | 0.41 | ok |  |
| 53 | tradeify | MCL | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.350 | 1.950 | > 4 | > 4 | > 4 | 95.83 | 8.15 | ok |  |
| 54 | tradeify | NQ | 1.59 | 0 | 4 | 2 | 1 | 1 | 3 | 1.786 | 2.100 | 1.943 | 1.05 | 2.05 | 2.22 | 98.37 | 0.41 | ok |  |
| 55 | bulenox | YM | 0.82 | 1 | 4 | 2 | 1 | 2 | 3 | 1.629 | 2.200 | 1.915 | 1.46 | 2.46 | 2.80 | 175.00 | 1.27 | ok |  |
| 56 | topstep | SIL | 1.00 | 1 | 4 | 2 | 1 | 2 | 3 | 1.700 | 2.100 | 1.900 | - | - | - | - | - | ok | E, D |
| 57 | bulenox | RTY | 0.65 | 1 | 4 | 2 | 1 | 2 | 3 | 1.562 | 2.200 | 1.881 | 1.59 | 2.59 | 2.76 | 175.00 | 1.47 | ok |  |
| 58 | mffu | SIL | 1.00 | 1 | 4 | 2 | 1 | 1 | 3 | 1.650 | 2.100 | 1.875 | - | - | - | - | - | ok | E, D |
| 59 | bulenox | ZL | 0.47 | 2 | 4 | 2 | 1 | 2 | 3 | 1.590 | 2.150 | 1.870 | 1.78 | 2.78 | 2.50 | 175.00 | 2.51 | ok |  |
| 60 | bulenox | M6E | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.100 | 1.850 | > 4 | > 4 | > 4 | 175.00 | 26.14 | ok |  |
| 61 | topstep | M6E | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.100 | 1.850 | > 4 | > 4 | > 4 | 206.90 | 20.92 | ok |  |
| 62 | bulenox | NQ | 0.88 | 0 | 4 | 2 | 1 | 2 | 3 | 1.553 | 2.100 | 1.826 | 1.37 | 2.37 | 3.10 | 175.00 | 0.52 | ok |  |
| 63 | tradeify | M6E | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.100 | 1.825 | > 4 | > 4 | > 4 | 95.83 | 20.92 | ok |  |
| 64 | lucid | SIL | 1.00 | 1 | 4 | 2 | 1 | 1 | 2 | 1.550 | 2.100 | 1.825 | - | - | - | - | - | ok | E, D, fee |
| 65 | topstep | MBT | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.000 | 1.800 | > 4 | > 4 | > 4 | 49.82 | 23.67 | ok |  |
| 66 | bulenox | MBT | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 2.000 | 1.800 | > 4 | > 4 | > 4 | 175.00 | 29.59 | ok |  |
| 67 | mffu | MBT | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 2.000 | 1.775 | > 4 | > 4 | > 4 | 153.00 | 23.67 | ok |  |
| - | bulenox | 6A | 0.08 | 3 | 4 | 2 | 1 | 2 | 3 | 1.533 | 2.200 | 1.867 | 2.17 | 3.17 | 2.75 | 175.00 | 3.62 | L1 gate fails |  |
| - | lucid | 6A | 1.67 | 2 | 4 | 2 | 1 | 1 | 2 | 1.917 | 2.200 | 2.059 | 0.98 | 1.98 | 2.28 | 120.87 | 2.90 | L1 gate fails | fee |
| - | mffu | 6A | 1.56 | 2 | 4 | 2 | 1 | 1 | 3 | 1.975 | 2.200 | 2.087 | 1.03 | 2.03 | 2.39 | 153.00 | 2.90 | L1 gate fails |  |
| - | topstep | 6A | 1.97 | 2 | 4 | 2 | 1 | 2 | 3 | 2.188 | 2.200 | 2.194 | 0.91 | 1.91 | 1.67 | 49.59 | 2.90 | L1 gate fails |  |
| - | tradeify | 6A | 1.38 | 2 | 4 | 2 | 1 | 1 | 3 | 1.903 | 2.200 | 2.052 | 1.26 | 2.26 | 1.96 | 95.83 | 2.90 | L1 gate fails |  |
| - | bulenox | 6E | 0.73 | 2 | 4 | 2 | 1 | 2 | 3 | 1.690 | 2.200 | 1.945 | 1.67 | 2.67 | 2.21 | 175.00 | 2.61 | L1 gate fails |  |
| - | lucid | 6E | 2.12 | 2 | 4 | 2 | 1 | 1 | 2 | 2.099 | 2.200 | 2.149 | 0.78 | 1.78 | 1.76 | 120.87 | 2.09 | L1 gate fails | fee |
| - | mffu | 6E | 2.00 | 2 | 4 | 2 | 1 | 1 | 3 | 2.149 | 2.200 | 2.175 | 0.83 | 1.83 | 1.92 | 153.00 | 2.09 | L1 gate fails |  |
| - | topstep | 6E | 2.35 | 2 | 4 | 2 | 1 | 2 | 3 | 2.342 | 2.200 | 2.271 | 0.74 | 1.74 | 1.23 | 49.53 | 2.09 | L1 gate fails |  |
| - | tradeify | 6E | 1.86 | 2 | 4 | 2 | 1 | 1 | 3 | 2.095 | 2.200 | 2.148 | 1.00 | 2.00 | 1.61 | 95.83 | 2.09 | L1 gate fails |  |
| - | bulenox | CL | 2.26 | 1 | 4 | 2 | 1 | 2 | 3 | 2.202 | 2.450 | 2.326 | 0.76 | 1.76 | 1.44 | 175.00 | 1.02 | L1 gate fails |  |
| - | lucid | CL | 2.95 | 0 | 4 | 2 | 1 | 1 | 2 | 2.231 | 2.450 | 2.341 | 0.40 | 1.40 | 0.86 | 120.91 | 0.82 | L1 gate fails | fee |
| - | mffu | CL | 2.73 | 0 | 4 | 2 | 1 | 1 | 3 | 2.243 | 2.450 | 2.347 | 0.51 | 1.51 | 1.06 | 153.00 | 0.82 | L1 gate fails |  |
| - | topstep | CL | 2.90 | 0 | 4 | 2 | 1 | 2 | 3 | 2.359 | 2.450 | 2.404 | 0.45 | 1.45 | 0.82 | 49.59 | 0.82 | L1 gate fails |  |
| - | tradeify | CL | 2.65 | 0 | 4 | 2 | 1 | 1 | 3 | 2.210 | 2.450 | 2.330 | 0.59 | 1.59 | 0.97 | 95.84 | 0.82 | L1 gate fails |  |
| - | bulenox | GC | 2.18 | 1 | 4 | 2 | 1 | 2 | 3 | 2.170 | 2.400 | 2.285 | 0.82 | 1.82 | 1.43 | 175.00 | 1.13 | L1 gate fails |  |
| - | lucid | GC | 2.85 | 0 | 4 | 2 | 1 | 1 | 2 | 2.188 | 2.400 | 2.294 | 0.46 | 1.46 | 0.93 | 120.87 | 0.91 | L1 gate fails | fee |
| - | mffu | GC | 2.69 | 0 | 4 | 2 | 1 | 1 | 3 | 2.227 | 2.400 | 2.313 | 0.53 | 1.53 | 1.10 | 153.00 | 0.91 | L1 gate fails |  |
| - | topstep | GC | 2.83 | 0 | 3 | 2 | 1 | 2 | 3 | 2.231 | 2.400 | 2.315 | 0.50 | 1.50 | 0.82 | 49.46 | 0.91 | L1 gate fails |  |
| - | tradeify | GC | 2.61 | 0 | 4 | 2 | 1 | 1 | 3 | 2.194 | 2.400 | 2.297 | 0.61 | 1.61 | 1.01 | 95.83 | 0.91 | L1 gate fails |  |
| - | bulenox | HG | 2.39 | 1 | 4 | 2 | 1 | 2 | 3 | 2.255 | 2.200 | 2.227 | 0.74 | 1.74 | 1.13 | 175.00 | 1.26 | L1 gate fails |  |
| - | lucid | HG | 3.01 | 1 | 4 | 2 | 1 | 1 | 2 | 2.355 | 2.200 | 2.277 | 0.37 | 1.37 | 0.81 | 120.87 | 1.01 | L1 gate fails | fee |
| - | tradeify | HG | 2.83 | 1 | 4 | 2 | 1 | 1 | 3 | 2.382 | 2.200 | 2.291 | 0.50 | 1.50 | 0.81 | 95.83 | 1.01 | L1 gate fails |  |
| - | bulenox | M6A | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 1.950 | 1.775 | > 4 | > 4 | > 4 | 175.00 | 36.23 | L1 gate fails |  |
| - | mffu | M6A | 0.50 | 4 | 4 | 2 | 1 | 1 | 3 | 1.752 | 1.950 | 1.851 | 1.64 | 2.64 | > 4 | 153.00 | 28.99 | L1 gate fails |  |
| - | topstep | M6A | 0.00 | 4 | 4 | 2 | 1 | 2 | 3 | 1.600 | 1.950 | 1.775 | > 4 | > 4 | > 4 | 202.81 | 28.99 | L1 gate fails |  |
| - | tradeify | M6A | 0.00 | 4 | 4 | 2 | 1 | 1 | 3 | 1.550 | 1.950 | 1.750 | > 4 | > 4 | > 4 | 95.83 | 28.99 | L1 gate fails |  |
| - | bulenox | MET | 1.00 | 1 | 4 | 2 | 1 | 2 | 3 | 1.700 | 1.450 | 1.575 | - | - | - | - | - | L1 gate fails | E, D |
| - | mffu | MET | 1.00 | 1 | 4 | 2 | 1 | 1 | 3 | 1.650 | 1.450 | 1.550 | - | - | - | - | - | L1 gate fails | E, D |
| - | topstep | MET | 1.00 | 1 | 4 | 2 | 1 | 2 | 3 | 1.700 | 1.450 | 1.575 | - | - | - | - | - | L1 gate fails | E, D |
| - | bulenox | NG | 2.26 | 1 | 4 | 2 | 1 | 2 | 3 | 2.202 | 2.100 | 2.151 | 0.76 | 1.76 | 1.44 | 175.00 | 1.58 | L1 gate fails |  |
| - | lucid | NG | 2.95 | 1 | 4 | 2 | 1 | 1 | 2 | 2.331 | 2.100 | 2.216 | 0.40 | 1.40 | 0.86 | 120.91 | 1.27 | L1 gate fails | fee |
| - | topstep | NG | 2.86 | 1 | 4 | 2 | 1 | 2 | 3 | 2.445 | 2.100 | 2.272 | 0.47 | 1.47 | 0.84 | 49.50 | 1.27 | L1 gate fails |  |
| - | tradeify | NG | 2.61 | 1 | 4 | 2 | 1 | 1 | 3 | 2.295 | 2.100 | 2.198 | 0.61 | 1.61 | 1.00 | 95.83 | 1.27 | L1 gate fails |  |
| - | bulenox | QG | 2.52 | 4 | 4 | 2 | 1 | 2 | 3 | 2.610 | 1.850 | 2.230 | 0.69 | 1.69 | 0.93 | 175.00 | 6.33 | L1 gate fails |  |
| - | lucid | QG | 3.05 | 4 | 4 | 2 | 1 | 1 | 2 | 2.672 | 1.850 | 2.261 | 0.33 | 1.33 | 0.85 | 120.87 | 5.06 | L1 gate fails | fee |
| - | topstep | QG | 3.37 | 4 | 4 | 2 | 1 | 2 | 3 | 2.948 | 1.850 | 2.399 | 0.19 | 1.19 | 0.49 | 92.05 | 5.06 | L1 gate fails |  |
| - | tradeify | QG | 3.13 | 4 | 4 | 2 | 1 | 1 | 3 | 2.804 | 1.850 | 2.327 | 0.33 | 1.33 | 0.61 | 95.83 | 5.06 | L1 gate fails |  |
| - | bulenox | SI | 1.00 | 1 | 4 | 2 | 1 | 2 | 3 | 1.700 | 1.350 | 1.525 | - | - | - | - | - | L1 gate fails | E, D |
| - | lucid | SI | 1.00 | 1 | 4 | 2 | 1 | 1 | 2 | 1.550 | 1.350 | 1.450 | - | - | - | - | - | L1 gate fails | E, D, fee |
| - | tradeify | SI | 1.00 | 1 | 4 | 2 | 1 | 1 | 3 | 1.650 | 1.350 | 1.500 | - | - | - | - | - | L1 gate fails | E, D |
| - | topstep | ZB | 3.58 | 1 | 4 | 2 | 1 | 2 | 3 | 2.732 | 2.250 | 2.491 | 0.11 | 1.11 | 0.20 | 56.99 | 1.33 | L1 gate fails |  |
| - | lucid | ZC | 2.84 | 3 | 4 | 2 | 1 | 1 | 2 | 2.484 | 1.850 | 2.167 | 0.46 | 1.46 | 0.96 | 120.87 | 3.68 | L1 gate fails | fee |
| - | mffu | ZC | 2.75 | 3 | 4 | 2 | 1 | 1 | 3 | 2.551 | 1.850 | 2.201 | 0.50 | 1.50 | 1.04 | 153.00 | 3.68 | L1 gate fails |  |
| - | topstep | ZC | 2.92 | 3 | 4 | 2 | 1 | 2 | 3 | 2.668 | 1.850 | 2.259 | 0.46 | 1.46 | 0.71 | 49.20 | 3.68 | L1 gate fails |  |
| - | tradeify | ZC | 2.69 | 3 | 4 | 2 | 1 | 1 | 3 | 2.527 | 1.850 | 2.188 | 0.58 | 1.58 | 0.89 | 95.83 | 3.68 | L1 gate fails |  |
| - | topstep | ZF | 2.99 | 4 | 4 | 2 | 1 | 2 | 3 | 2.795 | 2.350 | 2.573 | 0.37 | 1.37 | 0.88 | 77.40 | 4.06 | L1 gate fails |  |
| - | topstep | ZN | 3.40 | 2 | 4 | 2 | 1 | 2 | 3 | 2.760 | 2.250 | 2.505 | 0.19 | 1.19 | 0.40 | 65.57 | 2.75 | L1 gate fails |  |
| - | bulenox | ZS | 2.23 | 2 | 4 | 2 | 1 | 2 | 3 | 2.294 | 2.250 | 2.272 | 0.83 | 1.83 | 1.21 | 175.00 | 2.21 | L1 gate fails |  |
| - | lucid | ZS | 2.87 | 1 | 4 | 2 | 1 | 1 | 2 | 2.298 | 2.250 | 2.274 | 0.45 | 1.45 | 0.90 | 120.87 | 1.77 | L1 gate fails | fee |
| - | mffu | ZS | 2.77 | 1 | 4 | 2 | 1 | 1 | 3 | 2.358 | 2.250 | 2.304 | 0.50 | 1.50 | 0.99 | 153.00 | 1.77 | L1 gate fails |  |
| - | topstep | ZS | 2.89 | 1 | 4 | 2 | 1 | 2 | 3 | 2.458 | 2.250 | 2.354 | 0.48 | 1.48 | 0.70 | 49.24 | 1.77 | L1 gate fails |  |
| - | tradeify | ZS | 1.58 | 1 | 4 | 2 | 1 | 1 | 3 | 1.883 | 2.250 | 2.066 | 1.22 | 2.22 | 1.53 | 95.83 | 1.77 | L1 gate fails |  |
| - | topstep | ZT | 2.94 | 4 | 4 | 2 | 1 | 2 | 3 | 2.776 | 2.150 | 2.463 | 0.40 | 1.40 | 0.90 | 77.68 | 4.88 | L1 gate fails |  |
| - | bulenox | ZW | 2.21 | 2 | 4 | 2 | 1 | 2 | 3 | 2.283 | 1.900 | 2.091 | 0.85 | 1.85 | 1.21 | 175.00 | 2.58 | L1 gate fails |  |
| - | lucid | ZW | 2.87 | 2 | 4 | 2 | 1 | 1 | 2 | 2.398 | 1.900 | 2.149 | 0.45 | 1.45 | 0.90 | 120.87 | 2.06 | L1 gate fails | fee |
| - | mffu | ZW | 2.76 | 2 | 4 | 2 | 1 | 1 | 3 | 2.453 | 1.900 | 2.176 | 0.50 | 1.50 | 1.03 | 153.00 | 2.06 | L1 gate fails |  |
| - | topstep | ZW | 2.90 | 2 | 4 | 2 | 1 | 2 | 3 | 2.559 | 1.900 | 2.230 | 0.48 | 1.48 | 0.69 | 49.23 | 2.06 | L1 gate fails |  |
| - | tradeify | ZW | 1.30 | 2 | 4 | 2 | 1 | 1 | 3 | 1.872 | 1.900 | 1.886 | 1.38 | 2.38 | 1.69 | 95.83 | 2.06 | L1 gate fails |  |

### Ties in the primary ranking (equal S at 2 decimals, half-up): 15 group(s)

- S 2.28, ranks 7-8: topstep MGC over bulenox MGC by cost per attempt
- S 2.25, ranks 10-12: mffu ZM over mffu MGC by mu*_lim; mffu MGC over tradeify MGC by mu*_lim
- S 2.18, ranks 14-15: topstep MNQ over bulenox MNQ by mu*_lim
- S 2.15, ranks 18-23: tradeify MNQ over mffu MNQ by mu*_lim; mffu MNQ over topstep M2K by L1; topstep M2K over topstep MYM by cost per attempt; topstep MYM over bulenox M2K by cost per attempt; bulenox M2K over bulenox MYM by contract code
- S 2.13, ranks 24-32: lucid RTY over lucid YM by cost per attempt; lucid YM over bulenox ZM by mu*_lim; bulenox ZM over lucid MCL by mu*_lim; lucid MCL over mffu MCL by mu*_lim; mffu MCL over tradeify M2K by mu*_lim; tradeify M2K over tradeify MYM by contract code; tradeify MYM over mffu M2K by cost per attempt; mffu M2K over mffu MYM by contract code
- S 2.11, ranks 33-35: topstep NQ over topstep YM by mu*_lim; topstep YM over topstep RTY by mu*_lim
- S 2.07, ranks 38-41: lucid ZL over mffu RTY by mu*_lim; mffu RTY over lucid MYM by mu*_lim; lucid MYM over lucid M2K by mu*_lim
- S 2.04, ranks 43-44: tradeify RTY over tradeify YM by cost per attempt
- S 2.03, ranks 45-46: lucid NQ over topstep MNG by mu*_lim
- S 2.00, ranks 48-49: mffu YM over topstep MHG by mu*_lim
- S 1.98, ranks 50-51: topstep MCL over bulenox MCL by cost per attempt
- S 1.88, ranks 57-58: bulenox RTY over mffu SIL by mu*_lim
- S 1.85, ranks 60-61: bulenox M6E over topstep M6E by cost per attempt
- S 1.83, ranks 62-64: bulenox NQ over tradeify M6E by mu*_lim; tradeify M6E over lucid SIL by cost per attempt
- S 1.80, ranks 65-66: topstep MBT over bulenox MBT by cost per attempt

### Top 5 and the MNQ baseline, by variant

- **primary**: 1. topstep QM (S 2.484), 2. mffu QM (S 2.427), 3. tradeify QM (S 2.415), 4. bulenox QM (S 2.388), 5. lucid QM (S 2.353). MNQ: topstep rank 14, lucid rank 36, tradeify rank 18, mffu rank 19, bulenox rank 15. Layer 1 survivors: 19.
- **OC1_off**: 1. topstep ZM (S 2.312), 2. topstep MGC (S 2.275), 3. bulenox MGC (S 2.275), 4. lucid MGC (S 2.262), 5. mffu ZM (S 2.250). MNQ: topstep rank 16, lucid rank 27, tradeify rank 21, mffu rank 22, bulenox rank 17. Layer 1 survivors: 13.
- **C4_conservative**: 1. topstep QM (S 2.409), 2. mffu QM (S 2.352), 3. tradeify QM (S 2.340), 4. topstep ZM (S 2.312), 5. bulenox QM (S 2.313). MNQ: topstep rank 17, lucid rank 38, tradeify rank 20, mffu rank 21, bulenox rank 18. Layer 1 survivors: 15.
- **QV_proxy_only**: 1. topstep QM (S 2.484), 2. mffu QM (S 2.427), 3. tradeify QM (S 2.415), 4. bulenox QM (S 2.388), 5. lucid QM (S 2.353). MNQ: topstep rank 14, lucid rank 36, tradeify rank 18, mffu rank 19, bulenox rank 15. Layer 1 survivors: 19.
- **OC2_published**: 1. topstep QM (S 2.484), 2. mffu QM (S 2.427), 3. tradeify QM (S 2.415), 4. topstep ZM (S 2.387), 5. bulenox QM (S 2.388). MNQ: topstep rank 19, lucid rank 41, tradeify rank 24, mffu rank 25, bulenox rank 20. Layer 1 survivors: 19.
- **D_unknown_0**: 1. topstep QM (S 2.484), 2. mffu QM (S 2.427), 3. tradeify QM (S 2.415), 4. bulenox QM (S 2.388), 5. lucid QM (S 2.353). MNQ: topstep rank 14, lucid rank 36, tradeify rank 18, mffu rank 19, bulenox rank 15. Layer 1 survivors: 19.
- **E_unknown_0**: 1. topstep QM (S 2.484), 2. mffu QM (S 2.427), 3. tradeify QM (S 2.415), 4. bulenox QM (S 2.388), 5. lucid QM (S 2.353). MNQ: topstep rank 14, lucid rank 36, tradeify rank 18, mffu rank 19, bulenox rank 15. Layer 1 survivors: 19.
- **C4_no_transfer**: 1. topstep QM (S 2.409), 2. mffu QM (S 2.352), 3. tradeify QM (S 2.340), 4. topstep ZM (S 2.312), 5. bulenox QM (S 2.313). MNQ: topstep rank 24, lucid rank 43, tradeify rank 27, mffu rank 28, bulenox rank 25. Layer 1 survivors: 18.
- **C6_as_rated**: 1. topstep QM (S 2.409), 2. mffu QM (S 2.352), 3. tradeify QM (S 2.340), 4. topstep ZM (S 2.312), 5. bulenox QM (S 2.313). MNQ: topstep rank 13, lucid rank 33, tradeify rank 18, mffu rank 19, bulenox rank 15. Layer 1 survivors: 16.
- **v1_rulings_only**: 1. topstep QG (S 2.524), 2. topstep QM (S 2.484), 3. tradeify QG (S 2.452), 4. mffu QM (S 2.427), 5. lucid QG (S 2.424). MNQ: topstep rank 33, lucid rank 41, tradeify rank 24, mffu rank 25, bulenox rank 21. Layer 1 survivors: 20.

### Lucid fee reading (ruling RR-05: the all-in fee is unknown, so the spec u-rule applies)

| Code | Fee used (RT, USD, u-rule) | Reading | Rank |
|---|---|---|---|
| 6A | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| 6E | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| CL | 5.98 | u: fee 5.98 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| GC | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| HG | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| M2K | 1.90 | u: fee 1.90 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 41 |
| MCL | 2.12 | u: fee 2.12 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 27 |
| MGC | 2.20 | u: fee 2.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 9 |
| MNQ | 1.90 | u: fee 1.90 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 36 |
| MYM | 1.90 | u: fee 1.90 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 40 |
| NG | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| NQ | 5.76 | u: fee 5.76 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 45 |
| QG | 4.00 | u: fee 4.00 RT (highest at the other firms); economics rerun by the reviewer | - |
| QM | 5.40 | u: fee 5.40 RT (highest at the other firms); economics rerun by the reviewer | 5 |
| RTY | 5.76 | u: fee 5.76 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 24 |
| SI | 6.20 | u: fee 6.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| SIL | 2.84 | u: fee 2.84 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 64 |
| YM | 5.76 | u: fee 5.76 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 25 |
| ZC | 7.20 | u: fee 7.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| ZL | 7.20 | u: fee 7.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 38 |
| ZM | 9.20 | u: fee 9.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | 13 |
| ZS | 15.20 | u: fee 15.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |
| ZW | 17.20 | u: fee 17.20 RT (highest at the other firms); E from A3_econ unchanged (not rerun) | - |

Primary = OC-1 on, OC-2 as decided, and the lead rulings of A3_lead_rulings.json (sha256 82581c92030d46643036383fe66f2755ffbf6f889f71782b39ccc3c7328fcc4e) plus A3_lead_rulings_v2.json (sha256 f99b6e9f63de7f22a83838f7f57b193083a68a835eb7f8f235b456751c4f3b1f): RR-01 C40 C1(b) = high (every C1(b) field unknown, spec: unknown counts as high); RR-03 the 13 grain C6 = 3 ratings resting on an abstract are capped at 2; RR-04 Topstep R from the blind R_by_size (micro 4, non-micro 3); RR-05 Lucid fees by the u-rule (rerun economics where rr_econ_lucidalt.json has the pair, A3_econ unchanged elsewhere, flagged u). The v1 rulings: MNG passes the 60-date gate (OC-A3-1); D with unknown R_d scores 1 (OC-A3-2); each E component with unknown mu scores 1 (OC-A3-3); C4 jump-transfer reading primary (OC-A3-6); C6 floor of 2 for every contract rated below 2, which replaces C25's 0 (OC-6, OC-7). Variants, each flipping one thing against the primary: OC1_off (the spec's literal unknown defaults for sigma_1m, R_d and the r proxy of codes without owned bars; their mu values are unknown, E = 1 by the ruling, flagged); C4_conservative (reader-flagged ambiguous C4 items counted as holding); QV_proxy_only (proxy r for every code); OC2_published (published all-expiry ADV for owned roots); D_unknown_0 (unknown D scores 0); E_unknown_0 (unknown E components score 0); C4_no_transfer (the old reading: no sibling big-move counts); C6_as_rated (no C6 floor, C25 = 0); v1_rulings_only (the four v2 rulings off, reproduces the v1 table; the other variants sit on the new primary). The old C4_jump_transfer variant is now the primary. The v1 table is kept in A3_ranking_table_v1.json and .md.
