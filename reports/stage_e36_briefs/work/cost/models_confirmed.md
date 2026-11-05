# Stage E.36 models confirmed (from transcript message.model)

Listed: every spawn whose description contains Fable, or whose agent type or model request is fable, or whose description holds Review, Recheck, Verify, CodeRead, Reviewer. Expected model for a Fable spawn: claude-fable-5-1. A row with any other model is flagged MISMATCH.

| Description | Session | Request | Models seen (message.model x records) | Flag |
|---|---|---|---|---|
| AmendReviewer-FableXHigh | 1 | fable | claude-fable-5-1 x11 | ok |
| ProofReviewer-FableXHigh | 2 | fable | claude-fable-5-1 x28 | ok |
| ProofVerify-FableXHigh | 4 | fable | claude-fable-5-1 x43 | ok |
| MathReviewer-FableXHigh | 9 | fable | claude-fable-5-1 x45 | ok |
| PipelineReviewer-FableXHigh | 9 | fable | claude-fable-5-1 x19 | ok |
| CodeReadFeat-FableXHigh | 9 | fable | claude-fable-5-1 x18 | ok |
| CodeReadLab-FableXHigh | 9 | fable | <synthetic> x1, claude-fable-5-1 x21 | MISMATCH |
| CodeReadRest-FableXHigh | 9 | fable | claude-fable-5-1 x25 | ok |
| PipelineRecheck-FableXHigh | 11 | fable | claude-fable-5-1 x57 | ok |
| MathRecheck-FableXHigh | 11 | fable | claude-fable-5-1 x28 | ok |
| VerifyWorker-FableXHigh | 13 | fable | claude-fable-5-1 x28 | ok |
| StatsReviewer-FableXHigh | 14 | fable | claude-fable-5-1 x27 | ok |

MISMATCH rows: 1.

Spawns with records from more than one model:
- session 3 FixCoderA-OpusXHigh: <synthetic> x1, claude-opus-5-5 x28
- session 3 FixCoderB-OpusXHigh: <synthetic> x1, claude-opus-5-5 x29
- session 3 WatchCoder-OpusHigh: <synthetic> x1, claude-opus-5-5 x12
- session 3 FreezeCoder-OpusXHigh: <synthetic> x1, claude-opus-5-5 x19
- session 9 CodeReadLab-FableXHigh: <synthetic> x1, claude-fable-5-1 x21
