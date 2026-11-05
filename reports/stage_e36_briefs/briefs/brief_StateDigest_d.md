# Brief: StateDigest-SonnetHigh (Stage E.36, inputs for the return; extraction, no conclusions)
Objective: extract from reports/stage_e36_STATE.md (about 860 lines; read it in sections of about 150 lines) a digest the lead uses to write reports/E.36_RETURN.md sections 2 to 6. You draw no conclusions and rank nothing. Every item carries its STATE line number. If an item needs judgment, list it under "Needs the lead" with the line number and stop on that item.
Output: reports/stage_e36_briefs/work/d/return_digest.md, at most 300 lines, with these sections:
A. Start checks: the path of the start-check output (reports/stage_e36_briefs/checks.sh and checks_start.txt) and, verbatim, the values for the holdout unlocks_logged, the guard dry check, REGISTRATION.md bytes, harness sha, spend ledger line count and sha256, protocol v1.0 and v1.1 sha256, pipeline freeze sha256, DATABENTO_API_KEY4 present or absent (name only; never open .env or read a key's value), N before and after.
B. Per part, the outcome line and artifact paths as STATE records them: S1, S2 (the diff review), B1, B2, B3 (agreement, each run), B4 (tests), B5 (proofs, null and planted counts), B6 (cost), B7 (each review with its counts by severity and how each BLOCKING and SHOULD FIX item closed), C1, C2, C3.
C. Delegation record, one row per spawn recorded in STATE, all sessions: agent name, agent file, model, effort, agent id, session, start and end, model confirmed from a transcript (and the value) or not recorded, status, deviations. Also reports/stage_e36_briefs/work/cost/ if it holds a list of spawns: say what it holds. Do not compute tokens.
D. Verification: every independent check (who, of what, verdict).
E. Open choices and rulings: every decision logged in STATE as a ruling (R-...), reading, deviation or open choice, one line each, with line numbers, including the carry lists at lines 540-549, 622-624, 694-697, 733-734, 774, 815 and 847-848.
F. Timeline: session number, session id, start and end, each pause and outage with its times, each planned wipe. The times exactly as STATE gives them.
G. Needs the lead.

Rules: read only, except your output and reports/stage_e36_briefs/work/d/StateDigest_progress.md. Do not open any E.31 or E.33 outcome file (prompt S3), any data file, .env, or anything under derived/. No Databento, no commits, no workers. Times from `date` (America/Vancouver) for your own stamps. Never paraphrase a number: copy it.
Return only: the path; at most 100 words; anything you could not find.
