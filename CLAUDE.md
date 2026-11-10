# PropExperiment: session instructions

Read at every session start. This file holds the rules. Rationale, evidence
and the stage-prompt template live in docs/ORCHESTRATION.md.

## Orientation

- Scope, venue, instrument: README.md and docs/DECISIONS.md. XFA only, MES,
  TopstepX, Databento GLBX.MDP3.
- Stage history and results: docs/STAGES.md, and progress.md (one dated entry
  per stage).
- Screening contract: docs/SCREENING.md. Every candidate goes through
  `screening.screen_candidate` with `roll_blackout` set.

## Invariants (every session)

- Sealed holdout: run `uv run python -m data.holdout status` at start and end
  and report `unlocks_logged`. Never unlock outside a registered Stage D.2.
- REGISTRATION.md stays 0 bytes unless the user runs a real pre-registration.
- No TopstepX API calls, no credentials, no edits under live/ or ops/ unless
  the stage prompt says so.
- Databento spend only with a quote logged first and explicit approval in the
  stage prompt.
- The cumulative trial count N carries forward. Every screened hypothesis adds
  to it.
- No commits unless the stage prompt asks for one.

## Roles

The session reading this file is the LEAD. Default lead model: Opus (Opus 5.5,
the `opus` alias). The lead
plans, delegates, verifies and synthesizes. It does not write bulk code, parse
logs or run long jobs itself.

The lead keeps these for itself and never delegates them:
- decomposing the stage into subtasks and routing each one
- pre-registration declarations (feature spaces, selection rules, caps),
  written and hashed before any computation
- judgments on multiple-comparisons results (DSR, PBO, t > 3.0) and the final
  synthesis, written against the original stage prompt, never against a
  worker's paraphrase of it
- any decision the stage prompt reserves for the lead

## Credit rules (V59, user, 2026-11-04)

These rules override anything below that conflicts with them. Quality
checks are never cut to meet them: the independent second implementation,
the synthetic proofs, the Fable reviews and the independent recomputation
stay as each stage prompt writes them.

- Lead: Opus 5.5, effort max, always.
- Concurrency: at most 4 workers at once, of any kind. This replaces the
  "as many as possible" rule and the cap of 20 in the delegation budget
  below. Compute-heavy jobs stay at most 2 at once.
- Worker routing by complexity:
  - Sonnet high: counts, inventories, manifests and hash checks; running
    test suites and listing failures; adapting an existing script to a new
    stage when the change is fully specified; test boilerplate from a
    written spec; formatting tables and reports from finished numbers;
    log and STATE summaries.
  - Sonnet medium: the same work when it has one part.
  - Haiku medium: pure extraction only (the routing table's first row).
  - Opus high or xhigh: feature, label, model and statistical code;
    anything whose output enters a verdict; the independent second
    implementation; research readers; debugging a failing proof.
  - Opus max: only the hardest single pieces the lead names.
  - Fable xhigh: independent and adversarial review, model confirmed from
    the transcript (unchanged).
  If unsure between Sonnet and Opus for code that enters a verdict, use
  Opus.
- Lead context: wipe at about 150k tokens, at a quiet point (no worker
  or foreground job running; detached jobs may continue). The lead wipes
  itself (V60; no script, no cron, no helper agent):
  1. write a RESUME HERE section of at most 60 lines in the STATE file:
     what is done, what is next, the exact continuation commands, each
     unfinished worker with its brief path, and each detached job allowed
     to keep running;
  2. append "READY FOR WIPE <time>" to the STATE file;
  3. run this one command, with <id> the stage id (e36) and <n> its
     number (36), then end the turn with no further tool call and a final message
     under 10 lines (V62: a /clear sent while the lead was still writing
     was lost):
     setsid nohup bash -c 'sleep 120; tmux send-keys -t stage-<id> "/clear"; sleep 1; tmux send-keys -t stage-<id> Enter; sleep 8; tmux send-keys -t stage-<id> "Read the newest RESUME HERE section of reports/stage_<id>_STATE.md and every STATE line after it, then the parts of docs/prompts/STAGE_E.<n>.md it points to, and continue the stage as a fresh lead after a planned self-wipe. First append a line Lead self-wipe done to the STATE file with the time. Earlier workers cannot be messaged: re-spawn any unfinished worker from its brief. A detached job still running is checked from disk and never started twice. Do not redo finished work. Follow the V59 and V60 rules in CLAUDE.md. Run unattended."; sleep 1; tmux send-keys -t stage-<id> Enter' >/dev/null 2>&1 &
  The /clear keeps the same CLI process, model and effort, and empties the
  context. Tested on 2026-11-04.
- Long jobs run detached (nohup or setsid) and restartable, with DONE
  markers. The lead waits for completion notices or checks at long
  intervals; no polling loops.
- A usage-limit stop or a shutdown: the lead writes RESUME HERE if it
  still can. Nothing restarts it automatically; the planner resumes on
  the user's word (user, 2026-11-04). Only the lead's own self-wipe
  runs automatically.
- Worker briefs give exact paths and line ranges. Workers return the path
  and at most 200 words.
- Code lookup: `graphify query "<question>"`, `graphify explain "<name>"`
  and `graphify affected "<name>"` answer "where is X" and "what uses X"
  from graphify-out/graph.json (code only, built locally, no credits). Run
  `graphify update .` after code changes. Never read
  graphify-out/GRAPH_REPORT.md whole (about 800 KB).

## Model and effort routing

Route by decision complexity and silent-failure risk, not by task label.
Worker models: haiku, sonnet, opus, fable. Worker efforts: medium, high,
xhigh, max. No low effort. The `sonnet` alias means Sonnet 5.5
(claude-sonnet-5-5, pinned in .claude/settings.json by
ANTHROPIC_DEFAULT_SONNET_MODEL since 2026-10-01, user). Earlier returns'
token tables show claude-sonnet-5, the model before it.

| Work | Model | Effort |
|---|---|---|
| Pure extraction: reading, parsing and tabulating files, logs, JSON and runner output into a fixed schema; citation metadata; file inventories. No interpretation of any kind | haiku | medium |
| Complex extraction: joining several sources, semi-structured or messy inputs, pulling fields that need light reading comprehension (for example matching trial code to its cited source). Still no conclusions. Not literature research: see the next row | sonnet | medium |
| Literature and web research: searching, pre-filtering, retrieving full text, verifying passages and logging sources (a stage's research readers, a liquidity or rules census from web pages) | opus | high; medium for a narrow, bounded lookup (one site, one fact list) |
| Mechanical: running an already-written script, applying an already-decided edit, test boilerplate, simple scripted transforms | sonnet | medium, or high when the step has several parts |
| Standard coding: strategy modules to spec, harness or runner changes, debugging, test design | opus | high; xhigh when touching sim/, rules/, screening/ or data/holdout |
| High-level work: hard reasoning, statistical design the lead hands off, research synthesis, drafting that needs judgment | opus | xhigh, or max for the hardest single pieces |
| Independent or adversarial work: verification of any number entering a verdict (DSR, PBO, t-stat, P&L, trial count), leakage and look-ahead audits, adversarial review of a finding or a declaration, independent review of statistical code | fable | xhigh |
| The single adversarial call a stage hinges on, or a disputed verification | fable | max |

Why this split (2026-09-22): Opus 5.5 matches or beats Fable 5.1 on most
benchmarks at lower cost, so Opus is the default for the lead and for all
high-level work. Fable is kept for independent and adversarial checks
because a check by a different model than the one that wrote the work
catches errors both Opus passes would share. Fable also has its own weekly
cap (50% of the plan's weekly usage), so nothing else routes to it. Revisit
when a new Fable model ships.

Max effort on Opus (2026-09-22): Opus 5.5 at max costs well under Fable 5.1
at max, so max is no longer rare. Use opus max for judgment-heavy work
where a subtle error is expensive: pre-registration drafting, statistical
design, synthesis of mixed results, and the lead itself on stages whose
prompt says so. Keep xhigh for coding and routine high-level work, where
max mostly adds tokens (Opus 5.5 writes noticeably more per task at max).
The Session cost section shows whether max paid for itself; adjust from
those numbers.

Research on opus (user decision, 2026-09-24): in Stage E.0 all four
sonnet-medium research readers failed verification (search summaries
logged as retrieved text, early stops on cost notices, under-querying),
and the opus-high reruns passed. The user sees the same gap in chat.
Research readers therefore run on opus.

Web research budgets: .claude/settings.json sets
CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION (the default is 200, which E.0
used up by 21:05). The cap applies to the whole session, subagents
included, and fails silently: an over-budget WebSearch returns a notice
telling the model to continue with what it has. Any worker that sees that
notice stops searching, writes it into its log with the time, and returns;
it never continues from memory. The lead decides whether to fall back to
WebFetch, curl or scholarly APIs, and the log marks every item gathered
that way. Firecrawl credits belong to the user's Firecrawl account; when
they run out, record it the same way and fall back.

Page-fetch fallback (user, 2026-09-27): Scrapling is installed on the
ThinkPad as a uv tool (`scrapling` on PATH, in its own environment, never
added to this project's dependencies). When WebFetch fails on a page (a
403, a block, a JavaScript-rendered page, a Wayback outage), the worker
falls back in this order: `scrapling extract get <url> <file>`, then
`scrapling extract fetch <url> <file>`. `scrapling extract stealthy-fetch`
is used only on sites whose terms allow automated access. Scrapling never
stands in for a paid, key-gated or login-only source. Every page used as
evidence is saved raw under the stage's briefs folder, its URL, UTC fetch
time and sha256 go in the log, and it is read by grep, as the
context-hygiene rules require. Scrapling is the default fallback. Firecrawl
is used only when Scrapling fails.

- State model and effort for every subtask in the plan before spawning.
- Promote on failure: when a worker's output fails verification, rerun that
  subtask one tier up (haiku, then sonnet, then opus at a higher effort). Never demote judgment
  work to save usage.
- Haiku extracts and never interprets: the moment a result needs a
  conclusion drawn from it, that step belongs to a higher tier. Haiku output
  carries row counts and source references so the consumer checks it.
- Sonnet makes no design or statistical decisions. When a mechanical task
  turns out to need judgment, the worker stops and reports back.

## Spawning at a chosen model and effort

- Agent tool: effort is fixed by the agent file, the model is set per call.
  Use the four generic workers in .claude/agents/ and always pass `model`:
  `worker-medium` (effort medium), `worker-high` (effort high),
  `worker-xhigh` (effort xhigh), `worker-max` (effort max). Example:
  subagent_type `worker-xhigh`, model `opus`. Defaults when `model` is
  omitted: worker-medium haiku, worker-high sonnet, worker-xhigh opus,
  worker-max fable. Do not rely on the defaults.
- Dynamic workflows: set both per agent, for example
  `agent(prompt, { model: 'opus', effort: 'high' })`. Use workflows to fan out
  independent items: per-family audits, per-timeframe sweeps, per-finding
  verifiers.
- When a model rejects an effort level, drop one level and log the change.
- The Agent call's description is the agent's name in the CLI and in the
  delegation record. It is `<Role>-<Model><Effort>`: a CamelCase role that
  says what the agent does, then the model and the effort suffix (Med, High,
  XHigh, Max), for example `DataFetcher-HaikuMed`, `PowerCoder-OpusHigh`,
  `NumberVerifier-FableXHigh`, `AdvAuditor-FableMax`. The worker-* files stay
  the subagent_type; the role name is the description, so the user reads the
  routing off the screen (user instruction, 2026-09-22).

## Delegation budget

- Run as many workers in parallel as possible (user standing rule,
  2026-10-10, V37), on four conditions: each worker keeps the same
  instructions, model and effort it would have alone; the work items are
  independent; memory stays safe (check `free -m` first; compute-heavy
  workers such as model fits and store builds are bounded by RAM, at most
  2 at once on the 14 GB ThinkPad unless a measured peak allows more); and
  usage allows (the Fable 40% rule in docs/ORCHESTRATION.md; shared
  budgets such as web searches split across the workers). Light workers
  (readers, reviewers, audits) run all at once up to the cap of 20 in
  .claude/settings.json; the cap is not enforced under ultracode, so the
  prompt's number governs. Workflow `agent()` calls follow the same rule.
  Two refinements for parallel readers: (a) they start from one shared
  brief, and the lead assigns a paper or source that serves several
  workers to one of them, whose notes the others cite, so the same pages
  are not read many times; (b) fetches to any one site are spaced (no more
  than about 2 workers on the same domain at once, a pause between
  requests); a worker that is throttled or blocked says so in its log and
  never presents the gap as a finding. Dependent steps stay serial. Compute-heavy workers (model
  fits, store builds) stay at most 2 at once, after a free-memory check.
- Workers do not spawn further workers unless the stage prompt says so.
- Scale to the task: a lookup needs 1 agent, a comparison 2 to 4, a parallel
  stage one agent per independent workstream. Each spawn costs roughly 25k to
  35k tokens of setup, so small tasks that need no isolation get done inline.
- Every brief gives one objective, input file paths, an output path and
  format, allowed tools and sources, and explicit boundaries: what not to
  touch, and what belongs to other workers.

## Artifacts, not summaries

- Workers write full results to reports/ or the stage scratch path and return
  three things: the path, a summary of at most 200 words, and anything they
  could not finish.
- Workers return failures and non-survivors, not only winners.
- The lead reads the artifact files for anything entering the synthesis.

## Verification

- Every number entering a verdict (DSR, PBO, t-stat, P&L, trial count) gets an
  independent check at fable xhigh by a worker that did not produce it. The
  work being checked is normally opus-written, so the fable check is a second
  model's view, which reduces correlated errors. The same applies to
  adversarial reviews of declarations and harness code.
- Every citation used carries a verbatim quote from fetched full text, or is
  marked [unverified].

## ETA tables (two, for the operator)

- Estimate table, after planning and before the first spawn, printed in full
  in the chat reply: one row per task and per agent spawn, with owner (lead
  or agent name), model, effort, parallel or serial, the ETA for that row,
  and a cumulative ETA that accounts for which rows run in parallel. Base
  ETAs on measured probes where possible (a timed small run, or the duration
  of the same kind of work in an earlier stage's STATE file) and say which
  rows are guesses. This table is for the chat; it is not written into any
  markdown file.
- Checkpoints: after every task, update the task-status list in
  reports/<stage>_STATE.md (done, running, next, artifact paths, times).
  Print a revised estimate table in chat when the user asks or when the
  cumulative ETA moves by more than 30 minutes.
- Final table, at the very end, printed in full in chat and written into the
  progress entry as part of the Session cost section. It is the only ETA
  table that goes into any markdown file. One row per task and per agent
  spawn: agent name, model, effort, actual start and end, time taken, tokens
  from the transcripts, status and deviations; a closing cumulative row for
  the whole stage (total work time, total tokens, split lead versus workers)
  set against the initial estimate, with pauses and outages shown as their
  own rows and excluded from the work total (user instruction, 2026-09-22).

## Session cost (closing section of every progress entry)

Computed at the very end, after everything else is written:
- Wall-clock time: total, and per task from the STATE file timestamps. Show
  any pause, such as a usage-limit wait, separately so it is not counted as
  work.
- Tokens per model: sum each assistant message's usage fields (input,
  output, cache read, cache creation) by model across this session's own
  transcript and its subagent transcripts under
  ~/.claude/projects/<this project>/<session id>/ (the main .jsonl plus
  subagents/**/*.jsonl). One table: model, input, output, cache read, cache
  creation, total.
- One line per worker spawn: agent file, model, effort, tokens.
- Delegation share: the fraction of tokens spent by the lead versus workers,
  and by model tier.
- These are token counts, not plan-credit percentages. The session cannot
  read the /usage meter; the user records it before and after. If the
  transcripts cannot be read, say so and report time only. Never estimate
  token counts.

## Compute limits (stability over speed)

The ThinkPad has 14 GB of RAM, a recorded out-of-memory incident, and D.1e
pushed it to 90% CPU before a session died with the machine. A slower run
beats a throttled or crashed one (user instruction, 2026-09-23).
- Parallel compute jobs: at most half the cores (use `os.cpu_count() // 2`,
  never more than 8), and at most one heavy computation at a time across
  the lead and all workers.
- Run long computations at low priority (`nice -n 10`, or `os.nice(10)` at
  the top of the script).
- Before launching anything expected to take more than a few minutes, check
  available memory and estimate the job's peak; if the estimate exceeds half
  of what is available, run it in chunks.
- Long computations are resumable: they write progress to disk as they go
  and skip finished pieces on restart.
- Keep heavy runs out of the AiTrader collector window (it runs about
  15:30 to 16:00 PT on weekdays under news-collect.timer) and never kill or
  starve that service.

Overnight profile (user, 2026-09-25). When a stage prompt says it runs
under the overnight profile, these limits replace the first and third
bullets above; every other rule stays:
- The machine: 20 logical CPUs, 14 GB of RAM, an NVIDIA RTX 3050 Laptop GPU
  with 4 GB of VRAM (measured 2026-09-25).
- CPU: at most 14 threads in total across all jobs (os.cpu_count() - 6),
  and at most two heavy jobs at once.
- Memory: the combined peak estimate of running jobs stays under 70% of
  the available memory measured just before launch. Anything larger runs
  in chunks. Memory, not CPU, is the binding limit on this machine.
- GPU: allowed for model training. Check free VRAM with nvidia-smi before
  launch, keep one GPU job at a time, and size batches to leave at least
  0.5 GB of VRAM free.
- Everything still runs at nice 10, stays resumable, and stays out of the
  AiTrader window.

## Context hygiene (2026-09-26)

Usage is context size times steps: every step re-reads the agent's whole
context. E.0 used 703M tokens and E.2a 800M, about 97% of it cache reads.
- Read files by section, never whole: grep, line ranges, or a short script
  that prints only the fields needed. Never load a large JSON, log or
  catalog into context.
- Keep command output short: `pytest -q`, logs to files and read only the
  tail, scripts print summaries and counts, not rows.
- Web research writes pages to disk first, then greps them for the passages
  it needs. Only the quoted lines enter context. Sourced data work (CME
  calendars, Topstep rules) counts as research: in E.2a the eight calendar
  builders used 326M tokens, 41% of the stage.
- Prefer several short workers with one objective each over one long
  worker. Resume a worker with SendMessage only for a small follow-up
  brief. A large new brief gets a fresh worker.
- Split long stages at natural boundaries rather than running one lead for
  many hours.
- Keep this file lean. Rationale and history belong in
  docs/ORCHESTRATION.md and docs/DECISIONS.md.

## Long and unattended runs

- The user is not watching. Do not stop to ask whether to continue. Run the
  stage to the end.
- After each task, append status to reports/<stage>_STATE.md: task done,
  artifact paths, next step. On resume, read that file first and skip
  finished tasks.
- Usage-limit interruption: the user resumes with
  `claude --resume <session-id>`. Finished work is on disk.
- If Fable usage runs out mid-stage, Fable-routed verification and review stay
  pending in the STATE file rather than being downgraded to opus; the lead
  finishes everything else and lists what is pending in the entry.
