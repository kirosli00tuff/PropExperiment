# Brief: CostTable-SonnetHigh (Stage E.36, session cost tables; lead, session 14, 2026-11-05)

Objective: adapt reports/stage_e32b_briefs/work/cost/make_cost.py to Stage E.36 so that it sums every lead session and subagent of this stage, run it once to test it, and leave it so the lead can re-run it at the very end with one command. Counts only: no conclusions, no estimates. If a transcript cannot be read, say so; never estimate a token count.

Read: that script (257 lines, read it in full; it is short); ~/.claude/projects/-home-kiros-li-Documents-GitHub-PropExperiment/memory/resumed-session-transcripts.md; CLAUDE.md section "Session cost" (grep the heading, read about 20 lines); reports/stage_e36_briefs/work/cost/agent_models.py.
Write only under reports/stage_e36_briefs/work/cost/ : make_cost.py (adapted, with the same scan: per-field maximum per (message id, request id)), and its outputs.

The 14 lead sessions, in order (folder ~/.claude/projects/-home-kiros-li-Documents-GitHub-PropExperiment/):
1 f7d6621d-9f46-492a-af53-fda3f20c9c48; 2 75d1576b-ef65-416a-9a3f-7c9d779bf662; 3 d7bf8ff5-055f-4a30-8a9d-336d86570196; 4 097af3ad-56a0-45a4-90a5-cce4d82a4486; 5 382ca2cb-cb40-40e5-8b09-efc407dceeff; 6 3e46bf4a-2ca0-4be1-9154-b74616da7d09; 7 76d390e4-01af-4954-aa36-db2799885b30; 8 f5a27538-54e2-4e8a-a973-e384744fcff9; 9 16c2cb71-7673-475a-bad5-3d616c674125; 10 5efe1f94-1442-482f-b9c1-0830ff191570; 11 a6871dcb-29b5-4c19-b1ec-6334c9b7d948; 12 91dd7183-38dc-4a85-9418-7fe162a0750e; 13 d7595f27-af34-4aa6-a74b-1df8e6204c8b; 14 9e7344a1-d49f-4a22-a86f-06bb6f6e3088.
Stage start: first record of session 1, 16:43:51 PDT 2026-10-29 (2026-10-29T23:43:51Z). Default lower bound 2026-10-29T23:40:00Z; if a session's transcript holds records before that bound, they are left out and counted in a line of their own. Upper bound: the first argument. Session 14 is running now, and so are its workers: their files keep growing, and that is expected.

Check each session id's folder and main .jsonl exist; a missing one is listed, never guessed. If a usage record's session or spawn is split across a resumed transcript (see the memory), follow what the memory says.

Output, W = reports/stage_e36_briefs/work:
- W/cost/ret_cost_tokens.md: (1) one table of tokens per model: model, input, output, cache read, cache creation, total; (2) one table of tokens per session: lead tokens, worker tokens, total, first and last record time in America/Vancouver; (3) one row per worker spawn: session, description as named, agent file if the meta holds it, models seen in message.model with record counts, effort as the description's suffix says, first and last record time, input, output, cache read, cache creation, total; (4) delegation share: lead versus workers, and by model tier.
- W/cost/models_confirmed.md: every spawn whose description contains Fable or whose subagent type or model request was fable or any review or verify role (Review, Recheck, Verify, CodeRead, Reviewer), one row each: description, session, models seen with record counts. A row showing any model other than claude-fable-5-1 is flagged MISMATCH. Also a line for any spawn with records from more than one model.
- W/cost/cost_raw.txt as the original writes it.

Allowed: reading those transcripts' metadata and usage fields only. Print no message content. Do not read a transcript whole into context: scripts print counts. Boundaries: no other file is edited; no re-run of any stage job; no pytest; no commit; no spawning. Run at nice 10.

Return: the paths, the exact command for the re-run, and at most 200 words: totals, any missing transcript, any MISMATCH, anything not finished.
