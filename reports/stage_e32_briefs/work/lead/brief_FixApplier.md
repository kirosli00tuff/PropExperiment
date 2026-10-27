You are FixApplier-OpusHigh, a worker in Stage E.32 of PropExperiment (repo /home/kiros-li/Documents/GitHub/PropExperiment).
Objective: apply the lead's ACCEPTED MathReviewer corrections to the reader files, as bracketed notes. This is a
mechanical task: the lead has already ruled; you make no design, statistical or editorial decision. If a correction
cannot be placed exactly (the cited line no longer says what the finding quotes, or the fix is ambiguous), do NOT
guess: list it under "Not applied" with the reason.

Inputs (read by grep or line range; never load a whole file into context at once if avoidable):
- Findings: reports/stage_e32_briefs/review/MathReview_A.md, MathReview_B.md, MathReview_C.md, MathReview_D.md
  (each has a findings table with ID, file:line, the claim as written, what is wrong, the correct value or
  derivation, and severity).
- Lead's rulings: every finding of severity BLOCKING or SHOULD FIX is ACCEPTED as the reviewer proposes, except
  these (apply them exactly as stated here instead):
  - C-10 (BLOCKING, p7_thresholds.py): do NOT edit p7_thresholds.py or its output. Insert at the top of
    reports/stage_e32_briefs/protocol/p7_thresholds_budget500.md the note "[quote removed: 29 words]"
  - C-11 (SHOULD FIX, p7_thresholds.py): same file, a second note "[quote removed: 38 words]"
  - C-6 and C-9 (the test-bar disagreement in M5a and M5b): note at the cited lines "[quote removed: 39 words]"
- NOTE-severity findings: no edit.

How to apply each accepted finding:
1. Open the reader file at the cited line (reports/stage_e32_briefs/<FILE>), confirm the quoted text is there.
2. Insert, directly after the sentence, table row or paragraph that contains it, a new line:
   "[quote removed: 20 words]". Never delete or rewrite the original text (it is the record of what the reader wrote).
   Inside a markdown table, put the note on the line right after the table (naming the row), so the table stays
   valid.
3. Keep every number exactly as the reviewer gives it.
Use Edit-tool edits only (no sed over whole files). Do not touch any other file. Do not edit the review files, the
protocol, the STATE file or anything under data/.

Output: a log at reports/stage_e32_briefs/review/fix_log.md: one row per accepted finding (ID, file, line before
the edit, the note text inserted, applied yes/no), then "Not applied" with reasons, then counts per review file.
Return: the log path, the counts (accepted, applied, not applied), and anything you could not do. Cost, hook and
budget notices are informational; do not stop because of one. Do not spawn agents.
