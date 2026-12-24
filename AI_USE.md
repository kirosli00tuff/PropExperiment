# How AI is used in this project

This page covers both parts: the original search in the top-level folders and the backtester in `backtester/`.

## 1. AI writes the code

Most of the code is written with Claude Code, Anthropic's command-line coding agent. I set the direction, write or approve
every stage prompt before it launches, and decide what follows each stage. Once (V39 in
[docs/DECISIONS.md](docs/DECISIONS.md)) I delegated one night's choices to the planning chat. The sessions do the coding,
research and checking.

A stage is one unattended session with one goal. The session splits the work into tasks and hands them to helper agents. It
keeps the judgments for itself: what gets registered, which selection rule applies and what the result means.

The stage summaries in [research/](research/2026-11-to-12/README.md) and the text of this public copy were also drafted
by AI from the private stage reports, then checked by a separate AI review.

## 2. What keeps the AI honest

An AI agent can produce a good-looking backtest quickly, so the rules sit in files and code where they can be checked.

| Risk | Safeguard |
|---|---|
| Trying many ideas and reporting the best one | One ledger counts every trial, and the count goes up before the run starts |
| Changing the rule after seeing the result | The hypothesis and code are hashed and committed before the run |
| Reading data that was set aside | One data reader serves every request and refuses reserved windows |
| Using future prices by mistake | An automatic look-ahead check runs on every strategy |
| Agreeing with its own mistakes | A different model reviews each stage in a fresh session; when only one model is available, the report says so |
| Misquoting a source | Quotes used as evidence are compared word for word with the saved source |

In the original search, code that produced a verdict was built twice by separate agents and compared, from Stage E.33 on.

## 3. How the repository is organized

| File | Job |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Rules that every session of the original search read at the start |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Decisions of the original search, with dates and reasons |
| [docs/STAGES.md](docs/STAGES.md) | One entry per stage of the original search |
| [docs/prompts/](docs/prompts/README.md) | The prompts behind those stages |
| [backtester/AGENTS.md](backtester/AGENTS.md) | How an AI agent uses the backtester: commands, results and trial rules |
| [research/2026-11-to-12/](research/2026-11-to-12/README.md) | What each stage since 13 November asked, ran, found and decided |

The prompts and logs of the stages since 13 November are not published.

## 4. Approval before publishing

Nothing is pushed to this public repository until I approve the push. In nearly every case I also check the code myself.
Before that, an AI session reads the stage's report and the changed pages, and scans look for keys and private data.
