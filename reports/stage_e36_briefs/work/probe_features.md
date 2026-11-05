# Feature builder probe (FeatureCoder, E.36 B1)

Code: build_features36 / feat36, code_sha12 8262ba0a77e4; output /mnt/large-storage/market_data/PropExperiment/derived/e36/probes/feat36_probe/8262ba0a77e4.
Dates: the median, p90 and maximum of the 816 per-date ZL record counts (E.33 split DONE markers, nearest rank); each pass of each date in a fresh process (nice 10, one BLAS thread).

| probe | date | records (split) | records kept | pass 1 load s | pass 1 stream s | pass 1 wall s | pass 1 peak RSS MB | pass 2 s | pass 2 wall s | pass 2 peak RSS MB | rows |
|---|---|---|---|---|---|---|---|---|---|---|---|
| median | 2022-07-21 | 188,737 | 188,736 | 0.253 | 0.934 | 1.188 | 233.0 | 3.886 | 3.886 | 437.4 | 263 |
| p90 | 2023-03-10 | 249,130 | 249,129 | 0.265 | 1.254 | 1.519 | 262.4 | 5.098 | 5.099 | 436.8 | 263 |
| max | 2021-01-04 | 486,639 | 486,638 | 0.31 | 3.326 | 3.638 | 374.8 | 5.083 | 5.084 | 441.0 | 263 |

Wall s times the child's pass call after its imports; it includes cal36's first-use table loads (the first segment lookup reads the bar ids of all 816 dates), which dominate pass 2 in a fresh process: in a warm builder process the 20 B3 dates' pass 2 took 8.1 s at 2 processes (B3 run 1). Load s + stream s is pass 1's own work; pass 2 reads the 20 history dates' pass-1 tables.
History pass 1 (20 dates per probe date, 2 processes): 2022-07-21 12.6 s, 2023-03-10 15.8 s, 2021-01-04 18.5 s.
Probe total 70.7 s.

## 20-date run (B3 dates, counts only)

Final code: code_sha12 2dd55ec363f4 (run 3, 19:48:50-19:51:59 PDT; pass 1 182.8 s, pass 2 6.3 s at 2 processes;
output /mnt/large-storage/market_data/PropExperiment/derived/e36/features/2dd55ec363f4/). Its 20 parquet and 20
_day files are identical to run 2's (the final edit changed formatting and the BLAS-thread default only). The
probe above ran on 8262ba0a77e4, whose logic is the final code's. Counts below are run 2's = run 3's.

Run 2, code_sha12 8262ba0a77e4, 19:39:10-19:43:11 PDT, 2 processes, nice 10: pass 1 on 319 dates (the 20 B3 dates
and their 20-date look-backs) in 228.7 s, pass 2 on the 20 B3 dates in 11.0 s. Output:
/mnt/large-storage/market_data/PropExperiment/derived/e36/features/8262ba0a77e4/ (20 parquet files, 20 _day json,
319 _p1 tables); run summary derived/e36/probes/feat36_b3_run2_summary.json. Run 1 (ab6510742133, 19:23:32-19:26:53,
before the FeatureCoder-1 staleness revision) gave the same invalid counts and identical sigma_zl/zs/zm on all 20.

- Rows written: 5,260 (20 x 263).
- Invalid values (stored 0) per feature: L1_2 784, L1_3 263, L2_7 263, L2_8 264, L2_9 264, F10_7 104, L1_4 26,
  L1_6 22, L1_1 21, L1_8 21, L1_5 2, L2_5 1, L2_6 1; every other feature 0.
- Family flag 0 rows: C_11 1,048, C_12 265, C_13 104.
- Where: L1.3 and L2.7-L2.9 are invalid on all 263 rows of [removed] (l13 null: fewer than 3 dates of D's segment
  among the 10 before it); L1.2 on 12-111 rows of 17 dates (its 120-minute window reaches overnight minutes where a
  ZS or ZM bar is stale); 2022-07-19 holds the L1.1/L1.4/L1.6/L1.8 rows and the single L2.5/L2.6 rows; F10.7 on 1-12
  rows of 19 dates (qb~ + qa~ = 0).
- Pass-1 counts over the 319 dates: 60,810,034 records (P1.2 drops: rule 1 325, rule 2 4, rule 3 31, total 356);
  0 ts_recv decreases; 6 dates on an FD2 axis (no overnight session: the previous date's day session first); open
  time: 54,205,302 book updates, 0 bad, 0 non-computable OFI pairs, 0 non-computable CR5 pairs or batches, 0
  non-computable sweep tests or refills, 0 ZL id changes inside a window; 5,997,285 trade sets (51 span two
  batches), 1,564,997 buy and 1,560,948 sell sweeps, 802,805 refills. The 25,493 sets counted as "bridge" (not
  tested) are the openings (about 2 a date) and, on the 6 FD2 dates, the previous date's overnight sets, which lie
  off D's axis.
- Real-data cross-check (FeatureCoder self-check, a vectorised recomputation from the raw records; scratch script):
  2021-08-04, 2022-10-10, 2023-12-21, rows i = 30..262: C.3, C.4, TI_5/15/30, OFI_5/15/30 and their
  non-computable pairs, CR5's removals, the 15-minute sweep counts and QI1s agree on every row (0 mismatches),
  sigma_zl agrees exactly. Sweep share: the median pre-trade ask is 1 contract on 2022-10-10, and 3,103 of its 3,112
  buy sweeps traded at least the pre-trade ask size.
- F09 real-data cross-check (own axis and rule-B lookups, wall-clock staleness): 2022-10-10, all 263 rows: L1.1,
  L1.2, L2.1, L2.5 and L1.7 agree on every row (0 mismatches).
- LT1 path (--cutoff-ns 10:00:00.5 CT on 2022-10-10, --prior production): 86 rows, identical to production.

## After the lead's rulings R-B3-F2 and R-B3-F5 (20:12-20:13 PDT)

Code f2e77b7d98d3 (run 5, 20:28:27-20:33:00 PDT; output derived/e36/features/f2e77b7d98d3/): against 2dd55ec363f4,
19 changed cells, all F10_8 at i = 0 (one per date on 19 dates; 2023-09-07's 08:30:01 mark was already invalid), no
other column changed, every other QI mark equal; the 08:30:01 mark is invalid on 20 of 20 dates (R-B3-F2). R-B3-F5
changes no real-data value (no two-id date). sigma_zl, sigma_zs, sigma_zm, fronts, segment, l13 and refs unchanged
on all 20 _day files. Invalid and flag-0 counts as above.

## After the corrected ruling R-B3-F5 (lead 20:34 PDT: P4 G2 per window)

Code 5be8b08cb94a (run 7, 20:46:03-20:50:29 PDT; output derived/e36/features/5be8b08cb94a/): against f2e77b7d98d3,
0 changed cells in every column of the 5,260 rows; sigma_zl, sigma_zs, sigma_zm, fronts, segment, l13 and refs
identical on all 20 _day files. The per-window rule binds only on a two-id leader date or an FD2 window across a
segment boundary, neither of which occurs on the B3 dates.
