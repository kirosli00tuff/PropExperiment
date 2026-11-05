Lead: 14 sessions on claude-opus-5-5 at max effort. One row per spawn, from the transcripts (W/cost/ret_cost_tokens.md section 3); x n is the number of assistant records.

**Reviewers' models.** Every Fable-routed spawn ran on claude-fable-5-1 by its transcripts' message.model (W/cost/models_confirmed.md): AmendReviewer, ProofReviewer, ProofVerify, MathReviewer, PipelineReviewer, CodeReadFeat, CodeReadLab, CodeReadRest, PipelineRecheck, MathRecheck, VerifyWorker and StatsReviewer. The script flags CodeReadLab because its transcript also holds one 0-token <synthetic> stub, written when the usage limit cut it; session 3's four Opus coders show the same stub. No other model appears. This settles STATE lines 748 and 781. STATE holds no agent ids for session 1's AmendReviewer, DataCheck, DataCoder36 and SearchCoder; the transcripts cover them.

| Agent | File | Model from the transcript | Effort | Session | First record | Last record | Status |
|---|---|---|---|---|---|---|---|
| AmendReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x11 | xhigh | 1 | 10-29 16:54:34 | 10-29 17:03:56 | done |
| DataCheck-SonnetMed | worker-medium | claude-sonnet-5-5 x11 | medium | 1 | 10-29 16:54:39 | 10-29 16:56:43 | done |
| DataCoder36-OpusXHigh | worker-xhigh | claude-opus-5-5 x95 | xhigh | 1 | 10-29 17:01:57 | 10-29 17:24:51 | done |
| FeatureCoder-OpusMax | worker-max | claude-opus-5-5 x49 | max | 1 | 10-29 17:02:03 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| LabelCoder-OpusMax | worker-max | claude-opus-5-5 x71 | max | 1 | 10-29 17:02:09 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| FeatureCoder2-OpusMax | worker-max | claude-opus-5-5 x46 | max | 1 | 10-29 17:02:15 | 10-29 17:26:27 | stopped at usage limit; re-spawned |
| LabelCoder2-OpusMax | worker-max | claude-opus-5-5 x57 | max | 1 | 10-29 17:02:21 | 10-29 17:26:28 | stopped at usage limit; re-spawned |
| SearchCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x4 | xhigh | 1 | 10-29 17:02:26 | 10-29 17:02:42 | stopped within a minute: 7 workers, cap 6 |
| SearchCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x72 | xhigh | 1 | 10-29 17:05:09 | 10-29 17:19:12 | done; second launch |
| ProofCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x39 | xhigh | 1 | 10-29 17:19:37 | 10-29 17:26:28 | stopped at usage limit; re-spawned |
| StatsCostCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x14 | xhigh | 1 | 10-29 17:25:37 | 10-29 17:26:28 | stopped at usage limit, just started; re-spawned |
| FeatureCoder-OpusMax | worker-max | claude-opus-5-5 x163 | max | 2 | 10-29 19:00:46 | 10-29 20:51:00 | done; two fix resumes |
| LabelCoder-OpusMax | worker-max | claude-opus-5-5 x69 | max | 2 | 10-29 19:00:59 | 10-29 19:16:49 | done |
| FeatureCoder2-OpusMax | worker-max | claude-opus-5-5 x123 | max | 2 | 10-29 19:01:12 | 10-29 20:26:40 | done; one fix resume |
| LabelCoder2-OpusMax | worker-max | claude-opus-5-5 x83 | max | 2 | 10-29 19:01:25 | 10-29 19:24:30 | done |
| ProofCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x121 | xhigh | 2 | 10-29 19:01:37 | 10-29 19:49:28 | done |
| StatsCostCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x83 | xhigh | 2 | 10-29 19:01:45 | 10-29 19:18:09 | done |
| DataCounts-SonnetHigh | worker-high | claude-sonnet-5-5 x26 | high | 2 | 10-29 19:18:03 | 10-29 19:55:08 | done; DC3 resumed |
| TestCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x153 | xhigh | 2 | 10-29 19:25:38 | 10-29 20:08:47 | phase 1 done; started before feature coders finished |
| SynthTestCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x122 | xhigh | 2 | 10-29 19:25:47 | 10-29 20:12:35 | done; started before feature coders finished |
| ProofReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 2 | 10-29 19:50:14 | 10-29 20:05:34 | done |
| ReadingsDrafter-OpusMax | worker-max | claude-opus-5-5 x134 | max | 2 | 10-29 19:55:37 | 10-29 20:44:05 | done |
| FixCoderA-OpusXHigh | worker-xhigh | claude-opus-5-5 x28 | xhigh | 3 | 10-29 21:06:06 | 10-29 21:11:44 | lost at weekly limit; re-spawned |
| FixCoderB-OpusXHigh | worker-xhigh | claude-opus-5-5 x29 | xhigh | 3 | 10-29 21:06:12 | 10-29 21:11:00 | lost at weekly limit; re-spawned |
| WatchCoder-OpusHigh | worker-high | claude-opus-5-5 x12 | high | 3 | 10-29 21:08:09 | 10-29 21:09:59 | lost at weekly limit; re-spawned |
| FreezeCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x19 | xhigh | 3 | 10-29 21:08:14 | 10-29 21:09:39 | lost at weekly limit; re-spawned |
| FixCoderA-OpusXHigh | worker-xhigh | claude-opus-5-5 x92 | xhigh | 4 | 11-04 03:12:13 | 11-04 03:40:36 | done |
| FixCoderB-OpusXHigh | worker-xhigh | claude-opus-5-5 x60 | xhigh | 4 | 11-04 03:12:18 | 11-04 03:24:31 | done |
| ProofVerify-FableXHigh | worker-xhigh | claude-fable-5-1 x43 | xhigh | 4 | 11-04 03:12:23 | 11-04 03:26:55 | done |
| WatchCoder-OpusHigh | worker-high | claude-opus-5-5 x22 | high | 4 | 11-04 03:12:27 | 11-04 03:20:08 | done |
| FreezeCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x69 | xhigh | 4 | 11-04 03:20:45 | 11-04 03:39:27 | done |
| FixCoderA2-OpusXHigh | worker-xhigh | claude-opus-5-5 x65 | xhigh | 6 | 11-04 08:33:31 | 11-04 08:56:02 | stopped by user pause; re-spawned |
| FixCoderB2-OpusXHigh | worker-xhigh | claude-opus-5-5 x68 | xhigh | 6 | 11-04 08:33:32 | 11-04 08:55:32 | stopped by user pause; readings completed by lead |
| FreezeFix-SonnetHigh | worker-high | claude-sonnet-5-5 x15 | high | 6 | 11-04 08:33:33 | 11-04 08:36:03 | done |
| FixCoderA2-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 7 | 11-04 14:04:39 | 11-04 14:16:41 | done; deviations logged |
| B3Check-OpusXHigh | worker-xhigh | claude-opus-5-5 x38 | xhigh | 8 | 11-04 14:26:09 | 11-04 14:43:10 | done |
| SynthRerun-OpusXHigh | worker-xhigh | claude-opus-5-5 x37 | xhigh | 8 | 11-04 14:26:10 | 11-04 14:43:46 | done |
| FixCoderB3-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 9 | 11-04 14:50:56 | 11-04 15:05:05 | done |
| TestFix-OpusHigh | worker-high | claude-opus-5-5 x22 | high | 9 | 11-04 14:50:57 | 11-04 15:01:06 | done; one follow-up |
| FullCompare-SonnetHigh | worker-high | claude-sonnet-5-5 x18 | high | 9 | 11-04 15:08:47 | 11-04 15:11:06 | done |
| MathReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x45 | xhigh | 9 | 11-04 15:08:49 | 11-04 15:48:16 | done |
| PipelineReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x19 | xhigh | 9 | 11-04 15:08:51 | 11-04 15:14:53 | done |
| LTRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x17 | high | 9 | 11-04 15:08:54 | 11-04 15:15:36 | done |
| FD2Trace-OpusXHigh | worker-xhigh | claude-opus-5-5 x31 | xhigh | 9 | 11-04 15:12:38 | 11-04 15:27:02 | done |
| CodeReadFeat-FableXHigh | worker-xhigh | claude-fable-5-1 x18 | xhigh | 9 | 11-04 15:16:33 | 11-04 15:34:59 | done |
| CodeReadLab-FableXHigh | worker-xhigh | claude-fable-5-1 x21 | xhigh | 9 | 11-04 15:16:35 | 11-04 16:28:42 | cut by usage limit; report on disk |
| CodeReadRest-FableXHigh | worker-xhigh | claude-fable-5-1 x25 | xhigh | 9 | 11-04 15:29:45 | 11-04 15:50:07 | done |
| FixCoderA3-OpusXHigh | worker-xhigh | claude-opus-5-5 x21 | xhigh | 10 | 11-04 18:15:28 | 11-04 18:28:34 | done |
| FixCoderB4-OpusXHigh | worker-xhigh | claude-opus-5-5 x17 | xhigh | 10 | 11-04 18:15:29 | 11-04 18:40:25 | return lost with session; verified from disk |
| B3Full-OpusHigh | worker-high | claude-opus-5-5 x18 | high | 11 | 11-05 00:43:18 | 11-05 00:53:33 | done |
| SynthR5-OpusHigh | worker-high | claude-opus-5-5 x27 | high | 11 | 11-05 00:43:21 | 11-05 00:52:25 | done |
| LTRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x16 | high | 11 | 11-05 00:43:24 | 11-05 00:53:05 | done |
| PipelineRecheck-FableXHigh | worker-xhigh | claude-fable-5-1 x57 | xhigh | 11 | 11-05 01:03:45 | 11-05 01:20:29 | done |
| MathRecheck-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 11 | 11-05 01:03:47 | 11-05 01:34:24 | done |
| TestRunner-SonnetHigh | worker-high | claude-sonnet-5-5 x13 | high | 12 | 11-05 03:04:08 | 11-05 03:29:44 | no final return; lead read its logs |
| StatsCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x23 | xhigh | 13 | 11-05 05:11:36 | 11-05 05:31:53 | done |
| VerifyWorker-FableXHigh | worker-xhigh | claude-fable-5-1 x28 | xhigh | 13 | 11-05 05:11:39 | 11-05 05:31:42 | done |
| VecmCoder-OpusXHigh | worker-xhigh | claude-opus-5-5 x57 | xhigh | 13 | 11-05 05:11:42 | 11-05 06:00:11 | done |
| StateDigest-SonnetHigh | worker-high | claude-sonnet-5-5 x11 | high | 13 | 11-05 05:12:33 | 11-05 05:16:17 | done |
| StatsReviewer-FableXHigh | worker-xhigh | claude-fable-5-1 x27 | xhigh | 14 | 11-05 06:10:55 | 11-05 06:30:55 | done |
| CostTable-SonnetHigh | worker-high | claude-sonnet-5-5 x9 | high | 14 | 11-05 06:11:44 | 11-05 06:13:26 | done |

Resumed by SendMessage, no new spawn: DataCounts DC3, FeatureCoder and FeatureCoder2 fixes, TestFix's follow-up. Workers spawned no further workers. The two implementations were kept apart: Coder-B's briefs and code are under W/implB.
