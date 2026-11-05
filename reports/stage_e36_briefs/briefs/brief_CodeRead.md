# Brief: CodeRead (Stage E.36 B7, second pass; Fable xhigh; lead session 9, 2026-11-04)

You are an independent code reader in a fresh context. You wrote none of this code. Do not spawn workers; do not ask questions. RULES36.md binds you.

Why this pass exists. The first-pass PipelineReviewer returned GO, conditional, but says it read the code by targeted ranges, not every function
(review/PipelineReview.md lines 19-28), and leaned on the evidence chain. Two implementations agreeing cannot catch an error both coders share, because
both read the same text. Your objective (one): read the modules your launch message names line by line, every function, and find what that chain cannot.
Reading the whole of your modules IS the task; each scope is small enough. Read in chunks of about 300 lines; do not stop early to save context.

REPO = /home/kiros-li/Documents/GitHub/PropExperiment, W = REPO/reports/stage_e36_briefs/work. Code as it stands on disk.

## Standard
Protocol v1.1 REPO/reports/stage_e34_zl_protocol_v1.1.md, by the sections your modules implement; REPO/reports/stage_e32_discovery_protocol.md for inherited
text; REPO/reports/stage_e36_protocol_readings.md (lead rulings; grep by the name a code comment gives); REPO/reports/stage_e36_briefs/INTERFACE36.md.
Do not re-do the first pass: read review/PipelineReview.md lines 11-30 and its "Checked and found correct" section, and go past them.

## Look for
1. Each formula against its protocol row: inputs, window bounds (open or closed ends), units, signs, clipping order, what counts as invalid.
2. Look-ahead: anything after t reaching a value at t; ts_recv against ts_event; order of operations at equal timestamps.
3. Edge cases the 20 B3 dates would not hold: short sessions and early closes, closed minutes, the first dates of the store, lookbacks across dates or segments,
   empty batches, ties, NaN or zero denominators, a side going empty, a contract roll. Say what each function does on them.
4. Silent failures: a default hiding invalid data, a dropped record with no count, an error swallowed, a branch that cannot run.
5. Tests: for each finding, would an existing test fail on the wrong code? Name the test or say none.

## Output
REPO/reports/stage_e36_briefs/review/CodeRead_<your role>.md, written as you go: a verdict per module (GO or NO GO for the freeze); findings graded BLOCKING, SHOULD FIX,
NOTE, each with file:line, the protocol line, a concrete failure scenario and a fix; then a coverage table listing EVERY function in your modules as read or not read.
A function not read is a gap to report, not a pass.

## Rules
At most 2 processes, nice 10, `free -m` first. You may run targeted test files (`uv run pytest -q -p no:cacheprovider <path>`) and small checks on synthetic data of your
own. On real data, counts and equality checks only (rule 4): no label value, no label statistic. Scratch files under REPO/reports/stage_e36_briefs/review/code_read_scratch/<your role>/.
No builds of any tree. Do not edit code. Do not run compare_b3.py. A sibling worker is tracing one specific disagreement, and you are deliberately not told what it is,
so your read stays independent. No heavy run 15:30-16:00 MST. No commits. Holdout stays sealed.

Return: the path, the verdict per module, counts by grade, every BLOCKING and SHOULD FIX in one line each, the functions not read, and a summary of at most 200 words.
