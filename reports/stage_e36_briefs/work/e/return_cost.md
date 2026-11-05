From the transcripts' usage fields (W/cost/make_cost.py; W/cost/cost_raw.txt), never estimated. Window: 2026-10-29T23:40:00Z <= ts < 2026-11-05T13:42:10Z UTC (10-29 16:40:00 to 11-05 06:42:10 local). Scan keeps each message's final usage (per-field max over its records). Token counts only, never estimated. Sessions still running when the script ran keep growing. Work after this cutoff (the commit and the last checks) is not counted. The /usage meter is the user's to read.

### Tokens per model

| Model | Messages | Input | Output | Cache read | Cache creation | Total |
|---|---|---|---|---|---|---|
| <synthetic> | 7 | 0 | 0 | 0 | 0 | 0 |
| claude-fable-5-1 | 350 | 10,634 | 1,001,184 | 59,733,285 | 3,904,994 | 64,650,097 |
| claude-opus-5-5 | 3,089 | 6,394 | 5,847,321 | 683,680,835 | 16,126,619 | 705,661,169 |
| claude-sonnet-5-5 | 136 | 282 | 117,158 | 11,167,549 | 1,221,641 | 12,506,630 |
| all | 3,582 | 17,310 | 6,965,663 | 754,581,669 | 21,253,254 | 782,817,896 |

### Tokens per session

| Session | Id | First record (local) | Last record (local) | Lead tokens | Worker spawns | Worker tokens | Total |
|---|---|---|---|---|---|---|---|
| 1 | f7d6621d | 10-29 16:42:49 | 10-29 17:26:52 | 28,363,306 | 11 | 91,682,618 | 120,045,924 |
| 2 | 75d1576b | 10-29 18:54:29 | 10-29 20:52:54 | 24,830,484 | 11 | 322,280,172 | 347,110,656 |
| 3 | d7bf8ff5 | 10-29 20:57:32 | 10-29 21:11:44 | 6,865,778 | 4 | 9,116,149 | 15,981,927 |
| 4 | 097af3ad | 11-04 03:05:08 | 11-04 04:39:14 | 7,904,378 | 5 | 49,115,479 | 57,019,857 |
| 5 | 382ca2cb | 11-04 08:13:04 | 11-04 08:28:17 | 5,870,062 | 0 | 0 | 5,870,062 |
| 6 | 3e46bf4a | 11-04 08:30:07 | 11-04 08:56:47 | 7,877,952 | 3 | 26,988,791 | 34,866,743 |
| 7 | 76d390e4 | 11-04 13:56:44 | 11-04 14:22:50 | 3,786,680 | 1 | 4,321,288 | 8,107,968 |
| 8 | f5a27538 | 11-04 14:25:07 | 11-04 14:49:34 | 3,683,411 | 2 | 14,058,088 | 17,741,499 |
| 9 | 16c2cb71 | 11-04 14:50:07 | 11-04 16:28:42 | 10,617,151 | 10 | 42,114,899 | 52,732,050 |
| 10 | 5efe1f94 | 11-04 18:10:08 | 11-04 18:40:30 | 3,202,268 | 2 | 6,721,283 | 9,923,551 |
| 11 | a6871dcb | 11-05 00:20:52 | 11-05 01:37:09 | 12,551,101 | 5 | 23,798,775 | 36,349,876 |
| 12 | 91dd7183 | 11-05 01:37:37 | 11-05 05:02:07 | 18,023,810 | 1 | 999,351 | 19,023,161 |
| 13 | d7595f27 | 11-05 05:02:35 | 11-05 06:01:57 | 6,940,233 | 4 | 25,753,940 | 32,694,173 |
| 14 | 9e7344a1 | 11-05 06:02:27 | 11-05 06:42:10 | 18,726,821 | 2 | 6,623,628 | 25,350,449 |

### Delegation share

| Group | Tokens | Share of all tokens |
|---|---|---|
| lead (14 sessions) | 159,243,435 | 20.3% |
| workers (all spawns) | 623,574,461 | 79.7% |

| Model tier | Lead tokens | Worker tokens | Total | Share of all tokens |
|---|---|---|---|---|
| fable | 0 | 64,650,097 | 64,650,097 | 8.3% |
| opus | 159,243,435 | 546,417,734 | 705,661,169 | 90.1% |
| other | 0 | 0 | 0 | 0.0% |
| sonnet | 0 | 12,506,630 | 12,506,630 | 1.6% |

Note: cache-read tokens dominate the totals; the shares are by raw token count, not by cost.

One row per worker spawn with all token fields: W/cost/ret_cost_tokens.md section 3.

### Final table

Times are America/Vancouver; dates 10-29 to 11-05 of 2026. Worker times are the first and last transcript records. Job times are from STATE. Tokens are from the transcripts, not estimated; a resumed worker's tokens sit in its spawn's row. Parallel rows overlap, so the rows do not add up to the total.

| Task or agent | Model | Effort | Start | End | Time | Tokens | Status and deviations |
|---|---|---|---|---|---|---|---|
| Lead session 1 (S1 gates, S2, B1 and B2 spawns; usage limit) | claude-opus-5-5 | max | 10-29 16:42:49 | 10-29 17:26:52 | 44.0 m | 28,363,306 | done |
| Lead session 2 (B1-B6 first pass, proof launch, readings sheet; planned wipe) | claude-opus-5-5 | max | 10-29 18:54:29 | 10-29 20:52:54 | 1 h 58 m | 24,830,484 | done |
| Lead session 3 (rulings, fix wave; weekly limit) | claude-opus-5-5 | max | 10-29 20:57:32 | 10-29 21:11:44 | 14.2 m | 6,865,778 | done |
| Lead session 4 (B5 verdict, fix wave; planned wipe) | claude-opus-5-5 | max | 11-04 03:05:08 | 11-04 04:39:14 | 1 h 34 m | 7,904,378 | done |
| Lead session 5 (fix-round rulings; planned wipe) | claude-opus-5-5 | max | 11-04 08:13:04 | 11-04 08:28:17 | 15.2 m | 5,870,062 | done |
| Lead session 6 (fix round 2; user pause) | claude-opus-5-5 | max | 11-04 08:30:07 | 11-04 08:56:47 | 26.7 m | 7,877,952 | done |
| Lead session 7 (fix round 2 close, full builds; planned wipe) | claude-opus-5-5 | max | 11-04 13:56:44 | 11-04 14:22:50 | 26.1 m | 3,786,680 | done |
| Lead session 8 (B3 r3 and synthetic rerun; planned wipe) | claude-opus-5-5 | max | 11-04 14:25:07 | 11-04 14:49:34 | 24.4 m | 3,683,411 | done |
| Lead session 9 (B7 reviews, FD2 trace; usage limit) | claude-opus-5-5 | max | 11-04 14:50:07 | 11-04 16:28:42 | 1 h 39 m | 10,617,151 | done |
| Lead session 10 (fix round 3; lost at pause and reboot) | claude-opus-5-5 | max | 11-04 18:10:08 | 11-04 18:40:30 | 30.4 m | 3,202,268 | done |
| Lead session 11 (rebuilds, r5, rechecks; planned wipe) | claude-opus-5-5 | max | 11-05 00:20:52 | 11-05 01:37:09 | 1 h 16 m | 12,551,101 | done |
| Lead session 12 (LT runs, suites, freeze, C1, C2, C3 launch and end; planned wipe) | claude-opus-5-5 | max | 11-05 01:37:37 | 11-05 05:02:07 | 3 h 24 m | 18,023,810 | done |
| Lead session 13 (P8, D1, D3, D4, VECM; planned wipe) | claude-opus-5-5 | max | 11-05 05:02:35 | 11-05 06:01:57 | 59.4 m | 6,940,233 | done |
| Lead session 14 (date check, reports, D5, return, end checks, commit) | claude-opus-5-5 | max | 11-05 06:02:27 | 11-05 06:42:10 | 39.7 m | 18,726,821 | done |
| AmendReviewer-FableXHigh | claude-fable-5-1 | xhigh | 10-29 16:54:34 | 10-29 17:03:56 | 9.4 m | 1,237,539 | done |
| DataCheck-SonnetMed | claude-sonnet-5-5 | medium | 10-29 16:54:39 | 10-29 16:56:43 | 2.1 m | 911,794 | done |
| DataCoder36-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:01:57 | 10-29 17:24:51 | 22.9 m | 21,423,710 | done |
| FeatureCoder-OpusMax | claude-opus-5-5 | max | 10-29 17:02:03 | 10-29 17:26:27 | 24.4 m | 10,136,961 | stopped at usage limit; re-spawned |
| LabelCoder-OpusMax | claude-opus-5-5 | max | 10-29 17:02:09 | 10-29 17:26:27 | 24.3 m | 14,878,290 | stopped at usage limit; re-spawned |
| FeatureCoder2-OpusMax | claude-opus-5-5 | max | 10-29 17:02:15 | 10-29 17:26:27 | 24.2 m | 8,533,125 | stopped at usage limit; re-spawned |
| LabelCoder2-OpusMax | claude-opus-5-5 | max | 10-29 17:02:21 | 10-29 17:26:28 | 24.1 m | 11,531,512 | stopped at usage limit; re-spawned |
| SearchCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:02:26 | 10-29 17:02:42 | 0.3 m | 293,256 | stopped within a minute: 7 workers, cap 6 |
| SearchCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:05:09 | 10-29 17:19:12 | 14.1 m | 15,629,541 | done; second launch |
| ProofCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:19:37 | 10-29 17:26:28 | 6.8 m | 5,826,255 | stopped at usage limit; re-spawned |
| StatsCostCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 17:25:37 | 10-29 17:26:28 | 0.8 m | 1,280,635 | stopped at usage limit, just started; re-spawned |
| FeatureCoder-OpusMax | claude-opus-5-5 | max | 10-29 19:00:46 | 10-29 20:51:00 | 1 h 50 m | 68,843,192 | done; two fix resumes |
| LabelCoder-OpusMax | claude-opus-5-5 | max | 10-29 19:00:59 | 10-29 19:16:49 | 15.8 m | 13,417,285 | done |
| FeatureCoder2-OpusMax | claude-opus-5-5 | max | 10-29 19:01:12 | 10-29 20:26:40 | 1 h 25 m | 34,978,653 | done; one fix resume |
| LabelCoder2-OpusMax | claude-opus-5-5 | max | 10-29 19:01:25 | 10-29 19:24:30 | 23.1 m | 17,509,382 | done |
| ProofCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:01:37 | 10-29 19:49:28 | 47.9 m | 33,378,428 | done |
| StatsCostCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:01:45 | 10-29 19:18:09 | 16.4 m | 15,714,101 | done |
| DataCounts-SonnetHigh | claude-sonnet-5-5 | high | 10-29 19:18:03 | 10-29 19:55:08 | 37.1 m | 2,653,854 | done; DC3 resumed |
| TestCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:25:38 | 10-29 20:08:47 | 43.1 m | 51,738,864 | phase 1 done; started before feature coders finished |
| SynthTestCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 19:25:47 | 10-29 20:12:35 | 46.8 m | 34,873,440 | done; started before feature coders finished |
| ProofReviewer-FableXHigh | claude-fable-5-1 | xhigh | 10-29 19:50:14 | 10-29 20:05:34 | 15.3 m | 4,139,892 | done |
| ReadingsDrafter-OpusMax | claude-opus-5-5 | max | 10-29 19:55:37 | 10-29 20:44:05 | 48.5 m | 45,033,081 | done |
| FixCoderA-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:06:06 | 10-29 21:11:44 | 5.6 m | 3,277,821 | lost at weekly limit; re-spawned |
| FixCoderB-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:06:12 | 10-29 21:11:00 | 4.8 m | 3,211,793 | lost at weekly limit; re-spawned |
| WatchCoder-OpusHigh | claude-opus-5-5 | high | 10-29 21:08:09 | 10-29 21:09:59 | 1.8 m | 996,356 | lost at weekly limit; re-spawned |
| FreezeCoder-OpusXHigh | claude-opus-5-5 | xhigh | 10-29 21:08:14 | 10-29 21:09:39 | 1.4 m | 1,630,179 | lost at weekly limit; re-spawned |
| FixCoderA-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:12:13 | 11-04 03:40:36 | 28.4 m | 19,789,424 | done |
| FixCoderB-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:12:18 | 11-04 03:24:31 | 12.2 m | 9,238,590 | done |
| ProofVerify-FableXHigh | claude-fable-5-1 | xhigh | 11-04 03:12:23 | 11-04 03:26:55 | 14.5 m | 5,844,093 | done |
| WatchCoder-OpusHigh | claude-opus-5-5 | high | 11-04 03:12:27 | 11-04 03:20:08 | 7.7 m | 2,380,253 | done |
| FreezeCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 03:20:45 | 11-04 03:39:27 | 18.7 m | 11,863,119 | done |
| FixCoderA2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 08:33:31 | 11-04 08:56:02 | 22.5 m | 12,450,526 | stopped by user pause; re-spawned |
| FixCoderB2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 08:33:32 | 11-04 08:55:32 | 22.0 m | 13,200,186 | stopped by user pause; readings completed by lead |
| FreezeFix-SonnetHigh | claude-sonnet-5-5 | high | 11-04 08:33:33 | 11-04 08:36:03 | 2.5 m | 1,338,079 | done |
| FixCoderA2-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:04:39 | 11-04 14:16:41 | 12.0 m | 4,321,288 | done; deviations logged |
| B3Check-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:26:09 | 11-04 14:43:10 | 17.0 m | 7,566,333 | done |
| SynthRerun-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:26:10 | 11-04 14:43:46 | 17.6 m | 6,491,755 | done |
| FixCoderB3-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 14:50:56 | 11-04 15:05:05 | 14.2 m | 4,439,458 | done |
| TestFix-OpusHigh | claude-opus-5-5 | high | 11-04 14:50:57 | 11-04 15:01:06 | 10.2 m | 3,152,968 | done; one follow-up |
| FullCompare-SonnetHigh | claude-sonnet-5-5 | high | 11-04 15:08:47 | 11-04 15:11:06 | 2.3 m | 1,559,464 | done |
| MathReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:08:49 | 11-04 15:48:16 | 39.5 m | 12,173,120 | done |
| PipelineReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:08:51 | 11-04 15:14:53 | 6.0 m | 2,405,672 | done |
| LTRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-04 15:08:54 | 11-04 15:15:36 | 6.7 m | 1,487,244 | done |
| FD2Trace-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 15:12:38 | 11-04 15:27:02 | 14.4 m | 5,459,234 | done |
| CodeReadFeat-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:16:33 | 11-04 15:34:59 | 18.4 m | 3,060,849 | done |
| CodeReadLab-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:16:35 | 11-04 16:28:42 | 1 h 12 m | 3,471,440 | cut by usage limit; report on disk |
| CodeReadRest-FableXHigh | claude-fable-5-1 | xhigh | 11-04 15:29:45 | 11-04 15:50:07 | 20.4 m | 4,905,450 | done |
| FixCoderA3-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 18:15:28 | 11-04 18:28:34 | 13.1 m | 3,699,073 | done |
| FixCoderB4-OpusXHigh | claude-opus-5-5 | xhigh | 11-04 18:15:29 | 11-04 18:40:25 | 24.9 m | 3,022,210 | return lost with session; verified from disk |
| B3Full-OpusHigh | claude-opus-5-5 | high | 11-05 00:43:18 | 11-05 00:53:33 | 10.2 m | 2,364,879 | done |
| SynthR5-OpusHigh | claude-opus-5-5 | high | 11-05 00:43:21 | 11-05 00:52:25 | 9.1 m | 3,282,092 | done |
| LTRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-05 00:43:24 | 11-05 00:53:05 | 9.7 m | 1,453,928 | done |
| PipelineRecheck-FableXHigh | claude-fable-5-1 | xhigh | 11-05 01:03:45 | 11-05 01:20:29 | 16.7 m | 10,328,518 | done |
| MathRecheck-FableXHigh | claude-fable-5-1 | xhigh | 11-05 01:03:47 | 11-05 01:34:24 | 30.6 m | 6,369,358 | done |
| TestRunner-SonnetHigh | claude-sonnet-5-5 | high | 11-05 03:04:08 | 11-05 03:29:44 | 25.6 m | 999,351 | no final return; lead read its logs |
| StatsCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-05 05:11:36 | 11-05 05:31:53 | 20.3 m | 5,274,315 | done |
| VerifyWorker-FableXHigh | claude-fable-5-1 | xhigh | 11-05 05:11:39 | 11-05 05:31:42 | 20.1 m | 4,884,355 | done |
| VecmCoder-OpusXHigh | claude-opus-5-5 | xhigh | 11-05 05:11:42 | 11-05 06:00:11 | 48.5 m | 14,286,171 | done |
| StateDigest-SonnetHigh | claude-sonnet-5-5 | high | 11-05 05:12:33 | 11-05 05:16:17 | 3.7 m | 1,309,099 | done |
| StatsReviewer-FableXHigh | claude-fable-5-1 | xhigh | 11-05 06:10:55 | 11-05 06:30:55 | 20.0 m | 5,829,811 | done |
| CostTable-SonnetHigh | claude-sonnet-5-5 | high | 11-05 06:11:44 | 11-05 06:13:26 | 1.7 m | 793,817 | done |
| S1 gates | lead | - | 10-29 16:43:51 | 10-29 16:51:00 | 7.2 m | - | all pass |
| S2 v1.1 written and hashed | lead | - | 10-29 16:51:00 | 10-29 17:04:58 | 14.0 m | - | GO |
| Readings FINAL, freeze, C1 | lead | - | 11-05 04:09:46 | 11-05 04:13:12 | 3.4 m | - | r010-E36, N 838 -> 1038 |
| Date check, reports drafted | lead | - | 11-05 06:02:50 | 11-05 06:10:50 | 8.0 m | - | K1 finding; drafts for D5 |
| Main suite, Part D tests | job | - | 11-05 06:10:50 | 11-05 06:32:56 | 22.1 m | - | 1 known failure; 121 passed |
| D5 fixes, re-tests, end checks | lead | - | 11-05 06:31:01 | 11-05 06:41:30 | 10.5 m | - | 3 SHOULD FIX applied, S2 ruled; all checks pass |
| Proof run, 40 seeds | job | - | 10-29 20:06:12 | 10-29 22:16:28 | 2 h 10 m | - | rc 0; ran on through the weekly-limit pause |
| Full A build | job | - | 11-04 14:20:05 | 11-04 14:28:19 | 8.2 m | - | rc 0 |
| Rebuilds r5 | job | - | 11-05 00:23:18 | 11-05 00:43:15 | 19.9 m | - | rc 0 |
| LT8 A | job | - | 11-05 00:54:41 | 11-05 04:03:07 | 3 h 08 m | - | rc 0 |
| LT1 A | job | - | - | 11-05 02:37:00 | - | - | rc 0; start not recorded in STATE |
| LT1 B | job | - | 11-05 02:37:51 | 11-05 03:02:39 | 24.8 m | - | rc 0 |
| Suites before C1 | job | - | 11-05 03:04:25 | 11-05 03:32:48 | 28.4 m | - | 1 known failure |
| LT2 r5full | job | - | 11-05 04:04:23 | 11-05 04:08:46 | 4.4 m | - | rc 0 |
| C3 search, 200 configurations | job | - | 11-05 04:14:33 | 11-05 04:59:43 | 45.2 m | - | rc 0; 200 of 200; 3,752.9 s measured |
| P8 select36 | lead script | - | 11-05 05:03:39 | 11-05 05:03:43 | 0.1 m | - | rc 0; K1 |
| PAUSE: Usage limit, session 1 | - | - | 10-29 17:26:41 | 10-29 18:55:00 | 1 h 28 m | - | excluded from work |
| PAUSE: Weekly limit, then reboot | - | - | 10-29 21:09:55 | 11-04 03:05:00 | 125 h 55 m | - | excluded from work |
| PAUSE: Wipe to restart | - | - | 11-04 03:44:01 | 11-04 08:13:00 | 4 h 29 m | - | excluded from work |
| PAUSE: User pause | - | - | 11-04 08:53:00 | 11-04 13:56:00 | 5 h 03 m | - | excluded from work |
| PAUSE: Usage limit, session 9 | - | - | 11-04 16:28:00 | 11-04 18:10:00 | 1 h 42 m | - | excluded from work |
| PAUSE: User pause and reboot | - | - | 11-04 18:44:00 | 11-05 00:20:00 | 5 h 36 m | - | excluded from work |
| **Stage total** | - | - | 10-29 16:43:51 | 11-05 06:42:10 | **13 h 45 m work**, 144 h 13 m paused, 157 h 58 m elapsed; initial estimate about 14 h of work | **782,817,896** (lead 159,243,435, workers 623,574,461) | done |
