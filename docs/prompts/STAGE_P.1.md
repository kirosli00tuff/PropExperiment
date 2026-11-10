STAGE P.1 "PUBLIC EXTRACTION: A CLEAN PROPEXPERIMENT FOR THE PROFILE (NO OUTCOMES, NO PUSH)"

BEGIN PROMPT - SUMMARY OF PROMPT

Summary: PropExperiment is public and linked from Kiros's GitHub profile,
which readers will see. The current repo is not fit
for that:
- every one of its 193 commits carries Kiros's personal email;
- it holds third-party content: 507 saved HTML pages, 132 PDFs of papers,
  text copies of pages and papers, and vendor CSVs (Nikkei, VXN) under
  data/vendor/;
- it holds about 800 binary data files (parquet, npz, npy and others),
  some derived from purchased Databento data.
The planner's history scan (2026-11-10, gitleaks 8.30.1, 192 commits)
found no live secret:
- 460 hits sit inside saved HTML pages, which this stage removes;
- 28 non-HTML hits are field names such as "source_key", "API timing" and
  "data_access", plus a "FAKE_KEY = TEST..." fixture in
  tests/_compute_fixtures.py;
- custom patterns found no GitHub, Firecrawl, Anthropic or AWS key, no
  private key, no .env in any commit, and no home location.
This stage follows AiTrader's Stage P.1 pattern (option A, V62). It builds
a clean extraction as a new local repo with git-filter-repo, from an
allowlist, with frozen files kept at their paths so their hashes verify. It
also writes a first-person README draft and an AI_USE document, and
verifies everything in a fresh clone. It does not touch GitHub. The
planner and Kiros do the GitHub steps after review. No outcome is read,
nothing is bought, and N stays at 1038.

Decisions in force: docs/DECISIONS.md V20 to V62. Binding, in this order:
- this prompt;
- the never-public rule (Trading Projects doc
  claude/PUBLIC_PROFILE_REVIEW_2026-11-05.md section 4, copied below);
- CLAUDE.md "Credit rules (V59)" and V60.

Never public: API keys, .env files, ~/Archive-secrets, keystores and
wallet keypairs; vendor data, purchased data and anything derived from it
at row level; saved third-party pages and papers; phone numbers, the home
location and the personal email address; broker, prop-firm and wallet
account details or balances; a real company's branding without
permission.

Read first:
- docs/prompts/PROMPT_STRUCTURE.md, CLAUDE.md "Credit rules (V59)"
- ~/.cache/propexp_pub/gitleaks_history.json and scan2.out (the planner's
  scan: counts and paths only; never print a match value)
- AiTrader's docs/prompts/STAGE_P.1.md Parts A and C and
  publish/llm-news-drift/extract.sh, read only, as the model to copy.
  Never write in AiTrader.
- docs/STAGES.md (by search) for the README's results table

Lead: Opus 5.5, effort max. No Ultracode. Routing per V59:
- Inventory and classification tables, counts and hash checks: Sonnet
  high.
- The extraction script: Opus xhigh.
- README and AI_USE drafts: Opus high.
- Reviews: Fable xhigh, model confirmed from the transcript (Opus max in
  a fresh context if Fable is unavailable, and say so).
- At most 3 workers at once (the week's usage is short). At most 2 heavy
  jobs.

Why this lead and effort: a missed file is published for good. The
allowlist and its proofs need care; the rest is mechanical.

Usage and time: launched on Kiros's go. Finish before 2026-11-12 22:00
America/Vancouver, so that AiTrader's C.2b attempt 3 (about 2026-11-13)
runs alone. Run nothing heavy on weekdays from 23:00 to 23:45
America/Vancouver (AiTrader's collector). Usage is short this week: keep
the stage lean, never at the cost of a check. Checkpoint
reports/p1_STATE.md after every step. Self-wipe at about 150k tokens by
CLAUDE.md V60, with sleep 120 before the /clear and a final message under
10 lines (V62). After a usage limit, write RESUME HERE and wait; the
planner resumes. Do not rely on claude-auto-retry.

Shell rules for this stage (unattended):
- Never use rm or rmdir with a glob, a relative path or an unguarded
  variable. Use literal absolute paths, "${VAR:?}", or
  find <absolute dir> -mindepth 1 -delete.
- Large scratch goes under ~/.cache/propexp_pub/, never /tmp.
- gh is not needed. If any tool calls it, first run
  export XDG_RUNTIME_DIR=/run/user/$(id -u) DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus

Do not stop to ask, and do not use AskUserQuestion. Decide, log the choice
under Open choices in the return document, and continue. Mark anything
that is Kiros's call in the drafts as [owner: confirm].

============================================================
PART 0: START GATES (FIXED HERE)
============================================================

0.1 Start checks, quoted verbatim: git status --short, git log --oneline
-3, tmux ls, the holdout status, wc -c REGISTRATION.md, N from
ledger/trial_registrations.jsonl, free -m, gitleaks version and
git-filter-repo --version (both in ~/.local/bin).
0.2 Write reports/p1_STATE.md and the estimate table.

============================================================
PART A: INVENTORY AND ALLOWLIST (FIXED HERE)
============================================================

A1 Inventory (Inventory-SonnetHigh). For every path that ever existed in
history (git log --all --name-only), record: path, last size, extension,
and a class:
- code (the Python packages, tests/, pyproject.toml, uv.lock);
- record (docs/, CLAUDE.md, README.md, progress.md, REGISTRATION.md,
  ledger/trial_registrations.jsonl, ledger/trial_amendments.jsonl,
  ledger/ml_v2_config_ledger.jsonl, .claude/settings.json,
  .claude/agents/);
- report (reports/ text written by the program: returns, STATE files,
  protocols, briefs, reviews, freeze lists, frozen code, small JSON
  results);
- third_party (saved HTML, PDFs, text copies of pages or papers such as
  *_stripped.txt, pages/ and datasrc_pages/ folders, research folders of
  papers, data/vendor/);
- data (parquet, npz, npy, dbn, zst, feather, arrow, pkl, and CSV or JSON
  that holds market data rows);
- secret_or_private (.env*, scripts/set_databento_key3.sh,
  ledger/databento_spend.jsonl, anything with account details);
- scratch (*_scratch/ folders, graphify-out/, .claude/worktrees/, stray
  root outputs: balt_full.json, ni_full.json, d_*.out, report.md,
  .coverage).
Output: reports/p1_inventory.csv plus counts by class. Any path the rules
do not settle is listed for the lead.

A2 The lead rules every unsettled path and writes publish/ALLOWLIST.txt:
- include code, record and report;
- exclude third_party, data, secret_or_private and scratch;
- a report file that quotes third-party text at length, or holds market
  data rows, is excluded, or replaced by a redacted copy under
  publish/redacted/ that keeps its structure and drops the rows or quotes.
  Short quotes (under about 15 words, with a source) stay.
Write the allowlist as filter-repo --paths-from-file lines (literal,
glob: and regex:). Write publish/EXCLUDED.md: each excluded class, its
count, and why.

A3 Frozen files. List every freeze or hash file (*.sha256, freeze
JSONs, pipeline freeze lists, protocol hashes). For each, state whether
every file it hashes is in the allowlist. A frozen file that is
third-party or data is excluded anyway: record the hash so a reader can
see what was frozen, and say where the original lives (the private audit
repo).

============================================================
PART B: EXTRACTION (FIXED HERE)
============================================================

B1 publish/extract.sh (ExtractCoder-OpusXHigh), modelled on AiTrader's
publish/llm-news-drift/extract.sh. It must:
- clone PropExperiment into ~/.cache/propexp_pub/work/ and never touch
  the working repo;
- run git-filter-repo with the allowlist, mapping publish/redacted/<path>
  onto <path>;
- apply a mailmap: "kirosli00tuff <[personal email removed]>" becomes
  "kirosli00tuff <249804683+kirosli00tuff@users.noreply.github.com>",
  for author and committer. The Claude co-author lines stay as recorded;
- keep the full history from the first commit (2026-09-17), with paths
  unchanged;
- write the result to ~/Documents/GitHub/PropExperiment-public.
Determinism: run it twice into two directories and confirm identical
commit hashes.

============================================================
PART C: PUBLIC DOCUMENTS (FIXED HERE)
============================================================

C1 README.md (ReadmeWriter-OpusHigh), first person, in Kiros's voice,
for a reader who is not a trader. It covers: what the project is (a
pre-registered search for an automated strategy that could pass and keep
prop-firm funded accounts, Topstep XFA first), how the method works
(freeze before data, every configuration counted in N, sealed test
windows, independent review), a results table from docs/STAGES.md (every
line closed so far, with N), the honest status (no strategy has passed),
the layout of the folders, and how to run the tests. The planner's
facts: no code ever connected to TopstepX or the ProjectX API; markets
tested include CME micro and full-size futures (for example MES, MNQ, ZM
and ZL). Mark anything uncertain [owner: confirm].
C2 AI_USE.md (same worker), the three points Kiros asked for:
- the code is generated and written with Claude Code and its CLI
  options (models, effort levels, subagents, self-wipe);
- how prompts are structured, the organization of the repo and its
  markdown files (link docs/prompts/PROMPT_STRUCTURE.md, CLAUDE.md,
  DECISIONS.md, STAGES.md);
- Kiros personally reviews every line of code written afterwards
  [owner: confirm the exact wording].
C3 publish/metadata.json: the repo description, suggested as "Automated
CME futures research for prop-firm funded accounts (Topstep XFA). Every
strategy is frozen before it sees data." [owner: confirm], and topics.
The extraction places README.md and AI_USE.md at the root in one final
commit, "Public README and AI-use statement".

============================================================
PART D: VERIFY IN A FRESH CLONE (FIXED HERE)
============================================================

D1 Clone the result into ~/.cache/propexp_pub/verify/. Then:
- gitleaks git --redact --log-opts="--all": zero findings, or each one
  ruled in writing (no match value printed);
- no path from the excluded classes in any commit
  (git log --all --name-only), checked against EXCLUDED.md;
- no blob larger than 5 MB;
- grep the history (blobs and commit messages and metadata) for
  "[personal email removed]", the home location words, phone-number patterns that are
  not data, and account-number patterns: zero hits, or each ruled;
- no file with an extension of the data or third_party class.
D2 Freeze checks: run every freeze check from A3 that the clone can run
and record match or not; list the ones that need excluded data.
D3 Tests: uv sync, then uv run pytest -q -p no:cacheprovider (2 GB
rule). Record pass, skip and fail counts. A failure caused by excluded
data is documented, not fixed.

============================================================
PART E: REVIEW (FIXED HERE)
============================================================

E1 LeakReviewer-FableXHigh: from the verify clone and EXCLUDED.md alone,
hunt for anything never public that survived (third-party text, data
rows, personal details, account details). BLOCKING items are fixed in the
allowlist or redactions, and Parts B and D re-run.
E2 FactReviewer-FableXHigh: check every number and claim in README.md
and AI_USE.md against docs/STAGES.md, the returns and DECISIONS.md.

============================================================
SCOPE
============================================================

This stage does NOT:
- call gh, change any GitHub repo or its visibility, create a repo, or
  push anything anywhere
- rewrite or change the working PropExperiment repo's history, or edit
  any earlier report, frozen file, code or test in it
- write anything in AiTrader or its publish/ folder, or edit the profile
- read any outcome, holdout or sealed window, or open purchased data
  beyond its file names and sizes
- call Databento or any paid API, or print, copy or log any key or any
  gitleaks match value
- push. The planner pushes the working repo's new files after review.

============================================================
GUARDRAILS
============================================================

Start and end checks quoted verbatim, as in 0.1. At the end also record:
the public repo's commit count, first and last commit, every author and
committer identity, its size, and the D1 results. Commits in the working
repo touch only publish/, reports/p1_* and reports/P.1_RETURN.md. Before
ending, confirm that no worker, job or shell is still running.

============================================================
DELEGATION PLAN
============================================================

| Step | Owner | Model | Effort | Parallel or serial | Why this tier |
|---|---|---|---|---|---|
| 0 gates | lead | opus | max | first | reserved |
| A1 inventory | Inventory-SonnetHigh | sonnet | high | first wave | classification by fixed rules |
| A2, A3 rulings and allowlist | lead | opus | max | after A1 | a missed file is permanent |
| B1 extract.sh | ExtractCoder-OpusXHigh | opus | xhigh | after A2 | history rewrite on a copy |
| C1-C3 docs | ReadmeWriter-OpusHigh | opus | high | parallel with B1 | judgment in drafting |
| D verify | lead, with scripts | opus | max | after B, C | proofs |
| E1 leak review | LeakReviewer-FableXHigh | fable | xhigh | after D | independent hunt |
| E2 fact review | FactReviewer-FableXHigh | fable | xhigh | parallel with E1 | independent check |
| Return | lead | opus | max | last | reserved |

    DELEGATION PLAN (the lead executes this; it does not do worker tasks)
    1. Decompose each part into subtasks with one objective, inputs, output
       path and format, allowed tools, and boundaries.
    2. Route per CLAUDE.md "Credit rules (V59)". State model and effort for
       each subtask before spawning; confirm each reviewer's model from its
       transcript.
    3. Run independent workers at once (V37), at most 3 at a time.
    4. Collect results as files plus short summaries.
    5. Verify with independent reviewers as listed.
    6. Synthesize in the lead against this prompt, and write the synthesis
       to disk before ending.
    7. Unattended run: no pauses to ask. Checkpoint to reports/p1_STATE.md
       after each step; self-wipe by V60 with sleep 120 (V62).

============================================================
DELIVERABLE
============================================================

Write publish/ (ALLOWLIST.txt, EXCLUDED.md, redacted/, extract.sh,
README.md, AI_USE.md, metadata.json), reports/p1_inventory.csv,
reports/P.1_RETURN.md, one progress.md entry, one docs/STAGES.md line,
and one final commit "Stage P.1 public extraction". No push. The local
repo ~/Documents/GitHub/PropExperiment-public is left built and verified.

Fixed sections:
1. Summary, at most 250 words: what is in and out (counts by class), the
   D1 results, the freeze and test results, and what Kiros must confirm.
2. Guardrail evidence.
3. Results: the inventory counts, the rulings, the freeze table, the
   verify results.
4. Delegation record, with each reviewer's confirmed model.
5. Verification: each review finding, the ruling and the fix.
6. Open choices.
7. Decisions for the user, each with a recommendation, including every
   [owner: confirm] item and the GitHub steps for the planner (rename the
   original to a private audit repo, create the public repo under the
   PropExperiment name, push, set metadata).
8. Session cost, from the transcripts, never estimated.

The last thing before ending: list every open choice in section 6.

END PROMPT
