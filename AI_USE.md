# How AI is used in this project

## 1. The code is written with Claude Code

Most of the code is generated and written with Claude
Code, Anthropic's command-line coding agent. I set the direction, write or approve every stage prompt before
it launches, and decide what follows each stage's return; once (V39 in
docs/DECISIONS.md) I delegated one night's choices to the planning chat.
The sessions do the coding, research and checking.

Each stage runs as one unattended Claude Code session, the **lead**. The
lead plans the stage, splits it into tasks and hands each task to a
**subagent** (a worker with its own context). The lead keeps for itself
the decisions that need judgment: pre-registration content, selection
rules and the final synthesis.

Each subagent is started with a chosen model and effort level (how much
reasoning the model spends). The table gives the current rules, in force
since 2026-11-04; the settings of earlier stages are listed in
[docs/prompts/README.md](docs/prompts/README.md):

| Role | Model | Effort |
|---|---|---|
| Lead | Opus | max |
| Code that enters a verdict, statistics, research reading, the independent second implementation | Opus | high or xhigh |
| Counts, inventories, test runs, fully specified edits | Sonnet | medium or high |
| Pure extraction into a fixed format | Haiku | medium |
| Independent recomputation and adversarial review | Fable | xhigh, max for the one call a stage hinges on |

Reviews run on a different model from the one that wrote the work, so
that errors both passes would share are more likely to be caught. When
the second model is not available, a fresh session of the same model
reviews instead, and the return says so. The reviewer's model is
confirmed from its transcript, not from its own report. At most four
workers run at once.

Long stages outlast one context window. When the lead's context reaches
about 150k tokens, it **self-wipes**: it writes a "RESUME HERE" section to
the stage's STATE file, then clears its own context and reads that
section back as a fresh lead. Finished work stays on disk and is never
redone.

## 2. How prompts and the repository are organized

Since 2026-09-23, every stage starts as one self-contained prompt,
written in a planning chat and committed under `docs/prompts/` before
the session launches; earlier prompts were added to the folder
afterwards. Each prompt now follows a fixed anatomy: a summary that says
whether any outcome is read, anything is bought or N changes; the
decisions in force; the files to read first; the lead's model and
effort; numbered work parts with their inputs, outputs and gates; an
explicit list of what the stage does not do; start and end checks; a
delegation table; and the deliverables. The guide is
[docs/prompts/PROMPT_STRUCTURE.md](docs/prompts/PROMPT_STRUCTURE.md).

The markdown files have fixed jobs:

| File | Job |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Rules every session reads at start: invariants, roles, model and effort routing, delegation, verification, compute limits |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Every locked decision, most of them numbered (V1 to V62), with its date and reason |
| [docs/STAGES.md](docs/STAGES.md) | One line per stage: what it did and its result, with N |
| `progress.md` | One dated entry per stage; from D.1e on, each includes its time and token cost |
| `docs/prompts/` | The exact prompt behind every stage, with an index |
| `reports/` | Each stage's return document, STATE file, freeze manifests and reviews |

From Stage E.1 on, each stage ends with a return document, one progress
entry, one line in docs/STAGES.md and one named commit; the exception is
E.30, which stopped at a usage limit. The decisions taken on the return
become the next entry in docs/DECISIONS.md.

## 3. Human review

From now on I review every code change before it is committed.
