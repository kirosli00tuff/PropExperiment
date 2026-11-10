# PropExperiment prompt structure

Updated 2026-11-05 (V59 credit rules, V60 self-wipe). The first version
(2026-10-28) is a Claude Doc, "PropExperiment Prompt Structure". This file
is the copy in the repo. When the two differ, this file and CLAUDE.md win.

Every stage is one long, self-contained prompt for an unattended Opus CLI
session on the ThinkPad. The prompt is committed to the repo before launch,
and the stage ends with a fixed return of eight sections.

## How a stage runs

The planning chat (Claude, "Opus") designs and reviews. The CLI session
on the ThinkPad runs the stage. Nothing launches without Kiros's go-ahead.

1. **Plan in chat.** Agree the goal, scope, spend and deadlines with
   Kiros. When a question needs outside evidence, research runs in chat
   and its findings are saved to `reports/stage_eXX_inputs/` as pointers
   to verify.
2. **Write the prompt** to `docs/prompts/STAGE_E.XX.md`, in the anatomy
   below.
3. **Record and publish.** Add a row to `docs/prompts/README.md`, append
   the decisions behind the stage as the next V-entry in
   `docs/DECISIONS.md`, then commit and push before launch.
4. **Green light.** Kiros says go. If he only asks for the prompt, it is
   written and not launched.
5. **Launch** in tmux (see Running sessions), and give Kiros the attach
   command.
6. **Monitor.** The planner checks at milestones only, about every 5 to
   6 hours, through scheduled tasks. Kiros allows the planner to create,
   change and delete scheduled tasks without asking (V60).
7. **Review.** Read sections 1 and 7 of the return. Check the commit for
   data or keys, push it, close the session, and save the key documents
   to the Trading Projects project.
8. **Decide.** Kiros answers the return's decisions, and they become the
   next V-entry. A continuation takes a letter suffix (E.33b) and binds to
   the same frozen protocol.

## Prompt anatomy

A stage prompt has these parts, in this order. Each part sits under a
banner line of `=` characters. The whole prompt lives in
`docs/prompts/STAGE_E.XX.md`.

| # | Part | What it holds |
|---|---|---|
| 1 | Header | `STAGE E.XX "SHORT TITLE IN CAPS"`. A continuation takes a letter: E.28b, E.33b, E.33c. |
| 2 | Opening marker | `BEGIN PROMPT - SUMMARY OF PROMPT` |
| 3 | Summary | One paragraph: why the stage exists, what it does and what it does not do. It states whether any outcome is read, whether anything is bought, and whether N changes. |
| 4 | Decisions in force and Binding | `docs/DECISIONS.md V20 to Vnn`, then the binding documents in priority order: a frozen protocol first, then the prompt. |
| 5 | Read first | The exact files to read before acting, and which sections of each. Large files are read by search, never whole. |
| 6 | Lead | Opus 5.5 at max effort, always. Ultracode on or off. Worker routing per CLAUDE.md "Credit rules (V59)". At most 4 workers at once. |
| 7 | Why this lead and effort | One short paragraph on the risk that justifies the tier. |
| 8 | Usage and time | The launch time, then either the work-stop, return-due and nothing-running times or "no fixed end". The checkpoint file `reports/stage_eXX_STATE.md`, resume from STATE, and the self-wipe at about 150k tokens (V60). |
| 9 | Autonomy line | "Do not stop to ask, and do not use AskUserQuestion. Decide, log the choice under Open choices in the return document, and continue." |
| 10 | Work parts (FIXED HERE) | Numbered parts and steps (Part 0, R1, M1, P1, S1, ...). Each step has one objective, its inputs, its output path and its gates. Seals and freezes come first. Reviews sit at named points, and every BLOCKING and SHOULD FIX item is fixed before the next step. |
| 11 | Scope | "This stage does NOT:", followed by the explicit don'ts: no outcome reads, no sealed windows, no Databento call or spend, no keys, nothing in live/, ops/, TopstepX or the ProjectX API, REGISTRATION.md stays 0 bytes, no push. |
| 12 | Guardrails | Start and end checks, quoted verbatim: git status and log, the holdout status, the REGISTRATION.md size, the harness sha, the spend ledger's line count and sha256, N, and pytest under the 2 GB memory rule. Commits touch only the stage's files. At the end, confirm that no worker or shell is still running. |
| 13 | Delegation plan | A table (Step, Owner, Model, Effort, Parallel or serial, Why this tier), then the standard 7-step block. |
| 14 | Deliverable | The return document, one progress.md entry, one docs/STAGES.md line and one named final commit. No push. |
| 15 | Last instruction | "The last thing before ending: list every open choice in section 6 of the return document." |
| 16 | Closing marker | `END PROMPT` |

## Model routing and effort (V55, V59)

The lead is always Opus 5.5 at max. Every worker's model and effort are
stated in the prompt and stated again before it is spawned. The full
rules are in CLAUDE.md "Credit rules (V59)" and "Model and effort
routing".

| Role | Model | Effort |
|---|---|---|
| Lead: plans, decides, synthesizes, writes the return | Opus 5.5 | max |
| Reviewers and independent verifiers (math, protocol, stats, recomputation) | Fable, model confirmed from the worker's transcript. Opus in a fresh context only if Fable is unavailable, and the return says so. | xhigh |
| Counts, inventories, manifests, hash checks, test runs with a failure list, fully specified adaptations of existing scripts, test boilerplate from a written spec, report formatting, STATE and log summaries | Sonnet | high, or medium for one-part work |
| Pure extraction: parsing files and logs into a fixed schema, with no interpretation | Haiku | medium |
| Feature, label, model and statistics code; anything that enters a verdict; the independent second implementation; research readers; debugging a failed proof | Opus | high or xhigh |
| The hardest single pieces the lead names | Opus | max |

- **When in doubt:** code that enters a verdict goes to Opus, not Sonnet.
- **Worker cap:** at most 4 workers at once, of any kind (V59). At most 2
  heavy compute jobs on the ThinkPad. Stop a job if free memory falls
  below 2 GB.
- **Ultracode:** only when the stage needs it.
- **Quality first:** credit rules never cut a quality step. The two
  independent implementations, the synthetic proofs, the Fable reviews
  and the independent recomputation stay as each prompt writes them. A
  pause is acceptable; a skipped check is not.
- **Lean context:** worker briefs give exact paths and line ranges.
  Workers return a path and at most 200 words. Long jobs run detached
  (setsid or nohup) and restartable, with DONE markers. No polling loops.
- **Code lookup (optional):** `graphify query "<question>"`,
  `graphify explain "<name>"` and `graphify affected "<name>"` answer
  "where is X" and "what uses X" from `graphify-out/graph.json`. The graph
  is built locally and costs no credits. Run `graphify update .` after
  code changes. Never read `graphify-out/GRAPH_REPORT.md` whole (about
  800 KB).
- **Naming:** workers are named by role, model and effort, for example
  `SpecReviewer-FableXHigh` or `FeatureCoder-OpusXHigh`.

## Standing rules every prompt carries

These rules come from the decision log (V20 onward). They appear in every
prompt's Scope and Guardrails, whatever the stage.

- **Pre-registration:** hypotheses, labels, features, grids, budgets and
  pass bars are frozen and hashed (sha256) before any outcome exists. A
  change after a freeze is a logged amendment, hashed before it runs.
- **Trial count N:** every tested configuration is registered in
  `ledger/trial_registrations.jsonl` before it runs. It counts in N
  whether or not it finishes. Selection uses deflated Sharpe at N, Holm
  or FDR, and PBO.
- **Seals:** a read-refusal guard seals the holdout and test windows.
  Nothing reads them outside one registered test, and the holdout status
  is quoted at start and end.
- **Data spend:** Databento is called only with a logged fresh quote, the
  user's explicit approval, a named account and a cap. Purchased data
  goes to `/mnt/large-storage/market_data/PropExperiment/` with a sha256
  manifest, and never into git.
- **Keys and secrets:** keys are checked by variable name only (empty or
  non-empty), and never read, printed, copied or logged. The user edits
  `.env` himself. No secrets go on the large-storage drive.
- **Off-limits:** live/, ops/, TopstepX credentials and the ProjectX API.
  REGISTRATION.md stays 0 bytes.
- **Web sources:** read a site's terms before any automated fetch. Never
  fetch CME's site or archived copies by automation. Blogs, forums and
  videos are pointers, never evidence.
- **Commits:** only the stage's own files, one named final commit, no
  push. The planner reviews the return and pushes. Commit messages end
  with the Co-Authored-By and Claude-Session lines.
- **Honesty:** results are reported as measured, including clean
  negatives, near misses and the lead's own errors. No candidate is
  promoted on a near miss.

## Running sessions

Only one CLI stage runs on the ThinkPad at a time, in its own tmux session
named after the stage. There are no automation scripts and no cron
entries (V60).

**Launch**, after Kiros gives the green light:

```
tmux new-session -d -s stage-eXX -c ~/Documents/GitHub/PropExperiment "bash -i"
~/.local/bin/claude --dangerously-skip-permissions --model opus --effort max
# Ultracode only if needed: /effort, Enter, Tab, s
Read docs/prompts/STAGE_E.XX.md in full and execute it as your prompt. Run unattended.
```

- **Attach command:** every launch or resume ends with the attach command
  for Kiros, for example `tmux attach -t stage-e36`.
- **Self-wipe (V60):** at about 150k tokens, at a quiet point (no worker
  or foreground job running; detached jobs may continue), the lead takes
  four steps:
  1. It writes a RESUME HERE section of at most 60 lines in its STATE
     file: what is done, what is next, the exact continuation commands,
     each unfinished worker with its brief path, and each detached job
     allowed to keep running.
  2. It appends "READY FOR WIPE <time>" to the STATE file.
  3. It runs the one detached command in CLAUDE.md "Credit rules (V59)".
     That command waits 120 seconds (V62), sends /clear to its own tmux pane,
     then sends the resume prompt.
  4. It ends its turn, with a final message under 10 lines.

  The same CLI process continues with an empty context, the same model
  and the same effort. Its first act is to append "Lead self-wipe done
  <time>" to the STATE file.
- **Usage limits, crashes and shutdowns:** nothing restarts
  automatically. The lead writes RESUME HERE if it still can. The planner
  resumes only on Kiros's word, by starting a fresh lead in the stage's
  tmux session with this prompt:

  ```
  Read the newest RESUME HERE section of reports/stage_eXX_STATE.md and
  every STATE line after it, then the parts of docs/prompts/STAGE_E.XX.md
  it points to, and continue Stage E.XX as a fresh lead (reason: <why>).
  Earlier workers cannot be messaged: re-spawn any unfinished worker from
  its brief on disk. A detached job still running is checked from disk
  and never started twice. Do not redo finished work. Follow the V59 and
  V60 rules in CLAUDE.md, including the self-wipe at about 150k tokens.
  Run unattended.
  ```

  The planner then appends "Planner restarted the lead (...)" to the
  STATE file.
- **Pause:** the planner types a "PAUSE requested by the user" note into
  the session. The lead stops its workers in a controlled way, writes
  RESUME HERE, does not run the self-wipe, and ends its turn.
- **Idle compaction** is off for the project (`.claude/settings.json`),
  so an idle lead spends no credits.
- **Planner notes:** a mid-stage change is typed into the session as a
  "Planner note" or "Planner update" that names its source. It is
  recorded in DECISIONS.md when it changes a rule.
- **Closing:** the planner reads sections 1 and 7 of the return, checks
  the commit for data and keys, pushes it, closes the tmux session,
  saves the key documents to the Trading Projects project, and records
  the user's decisions as the next V-entry.

## The return document

Every stage writes `reports/E.XX_RETURN.md` with these eight fixed
sections. It also writes one progress.md entry and one docs/STAGES.md
line.

1. **Summary**, with a word cap set in the prompt (usually 200 to 300
   words): what was done, the key numbers, and what the user must decide.
2. **Guardrail evidence:** the start and end checks quoted verbatim, and
   the order of events.
3. **Results:** the stage's tables, findings and frozen files, with paths
   and sha256.
4. **Delegation record:** every worker with its role, model, effort and
   timing, and each reviewer's model as confirmed from its transcript.
5. **Verification:** each reviewer finding (BLOCKING, SHOULD FIX, NOTE),
   the lead's ruling and the fix.
6. **Open choices:** every decision the lead made on its own, with the
   reason. This list is written last, just before ending.
7. **Decisions for the user:** each with a recommendation, the numbers
   behind it and any deadline (for example "before C1 registration").
8. **Session cost:** the final ETA table and the token counts per model,
   measured from the transcripts, never estimated.

The planner reads sections 1 and 7 first, then pushes. A stage that
cannot finish stops after whole parts. It says exactly what did not run,
and its STATE file holds a way to continue.

## Copy-ready skeleton

Fill the angle-bracket fields. Delete a part only when the stage has
nothing for it, and say so in the summary.

```
STAGE E.XX "<SHORT TITLE IN CAPS>"

BEGIN PROMPT - SUMMARY OF PROMPT

Summary: <why this stage exists, what it does, what it does not do;
outcome reads yes/no; purchases yes/no; N before -> after>.

Decisions in force: docs/DECISIONS.md V20 to V<nn>. Binding: <frozen
protocol (sha256 checked at start)>, this prompt, <other Vs>.

Read first: <files and sections; large files by search only>.

Lead: Opus 5.5, effort max. Ultracode: <on only if needed>.
Routing per CLAUDE.md "Credit rules (V59)": reviewers Fable xhigh, model
confirmed from the transcript (Opus max fresh if unavailable); Sonnet
high or medium for counts, checks, test runs, specified adaptations and
formatting; Haiku medium for pure extraction; Opus high or xhigh for
feature, label, model and statistics code and anything entering a
verdict. At most 4 workers at once; at most 2 heavy compute jobs.

Why this lead and effort: <the risk that justifies the tier>.

Usage and time: launched <time>. Work stops <time>; return by <time>;
nothing running after <time> (or: no fixed end). Checkpoint
reports/stage_eXX_STATE.md after every step. At about 150k tokens of
lead context, at a quiet point, run the V60 self-wipe in CLAUDE.md. After
a usage limit or shutdown, write RESUME HERE and wait; the planner
resumes. Never sacrifice quality to save usage.

Do not stop to ask, and do not use AskUserQuestion. Decide, log the choice
under Open choices in the return document, and continue.

============================================================
PART 0: <SEALS, FREEZES, START GATES> (FIXED HERE)
============================================================
<steps>

============================================================
PART <A..>: <WORK> (FIXED HERE)
============================================================
<numbered steps: objective, inputs, output path, gate; reviews at named
points; BLOCKING and SHOULD FIX fixed before moving on>

============================================================
SCOPE
============================================================
This stage does NOT:
- read any outcome, holdout, embargo or sealed window <unless registered>
- call Databento or spend <unless: account, quote, approval, cap>
- touch live/, ops/, any TopstepX credential or the ProjectX API
- print, copy or log any key. REGISTRATION.md stays 0 bytes.
- push

============================================================
GUARDRAILS
============================================================
Start and end checks quoted verbatim: git status --short, git log
--oneline -3, the holdout status, wc -c REGISTRATION.md, the harness
sha, the spend ledger line count and sha256, N, and uv run pytest -q -p
no:cacheprovider at the end (stop if free memory < 2 GB). Commits touch
only this stage's files. Before ending, confirm no worker or shell runs.

============================================================
DELEGATION PLAN
============================================================
| Step | Owner | Model | Effort | Parallel or serial | Why this tier |
|---|---|---|---|---|---|
| <..> | <Role-ModelEffort> | <..> | <..> | <..> | <..> |

    DELEGATION PLAN (the lead executes this; it does not do worker tasks)
    1. Decompose each part into subtasks with one objective, inputs, output
       path and format, allowed tools, and boundaries.
    2. Route per CLAUDE.md "Credit rules (V59)". State model and effort for
       each subtask before spawning; confirm each reviewer's model from its
       transcript.
    3. Run independent workers at once (V37), at most 4 at a time.
    4. Collect results as files plus short summaries.
    5. Verify with independent reviewers as listed.
    6. Synthesize in the lead against this prompt, and write the synthesis
       to disk before ending.
    7. Unattended run: no pauses to ask. Checkpoint to
       reports/stage_eXX_STATE.md after each step; self-wipe at about 150k
       tokens (V60).

============================================================
DELIVERABLE
============================================================
Write reports/E.XX_RETURN.md, one progress.md entry, one docs/STAGES.md
line, and one final commit "Stage E.XX <title>". No push. Fixed sections:
1. Summary, at most <n> words. 2. Guardrail evidence. 3. Results.
4. Delegation record. 5. Verification. 6. Open choices. 7. Decisions for
the user, each with a recommendation. 8. Session cost, never estimated.

The last thing before ending: list every open choice in section 6.

END PROMPT
```
