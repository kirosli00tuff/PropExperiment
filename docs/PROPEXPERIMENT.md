# PropExperiment: the original search, stages A.1 to E.36

This page was the front page of the repository until December 2026. It describes the first program, its
1,038 trials and what its public copy leaves out. The current front page is [README.md](../README.md).

A pre-registered search for an automated futures strategy that could pass
a prop firm's evaluation and then keep a funded account. The first target
is Topstep's Express Funded Account (XFA). No strategy has passed so far.

## What the project is

A **futures contract** is an exchange-traded agreement to buy or sell an
asset (a stock index, a bond, soybean oil) at a later date. CME Group
lists both full-size contracts and **micro** contracts, which are a
fraction of the size and suit small accounts.

A **prop firm** (proprietary trading firm) sells an evaluation. Topstep's
is called the Trading Combine. A trader who passes it receives a **funded
account**, here the XFA, and can request payouts from its profits. The account has
hard rules: every position is flat by 3:10 PM CT each day, a trailing
drawdown limit ends the account, and position size is capped.

The question is whether a rule-based program can pass that evaluation and
then keep the funded account, after costs, more often than chance allows.
I treat it as a research question, not as a product. Every idea is tested
under rules written before the data is seen, and the failures are kept as
results.

Markets tested include CME micro and full-size futures: for example MES
and MNQ (micro S&P 500 and Nasdaq-100), ZM (soybean meal) and ZL (soybean
oil), plus rates, energy, metals, currencies, bitcoin and livestock.
Historical data comes from Databento's CME feed (GLBX.MDP3).

No code in this repository has ever connected to TopstepX or the ProjectX
API, and nothing here has traded.

## How the method works

The design goal is that a lucky backtest cannot pass for an edge.

- **Freeze before data (pre-registration).** Before any result exists,
  the hypothesis, its code, parameters, cost model and pass bar are
  written down, hashed (sha256) and committed. A change after the freeze
  is a logged amendment, hashed before it runs.
- **Every configuration counts in N.** The **trial count N** is the
  number of strategy variants tested so far across the whole project. It
  is never reset. Every registered configuration counts, whether it wins,
  loses or does not finish. Five catalog trials dropped before screening
  for thin data (in E.4b and E.4c) were not counted. The pass bar
  includes a Holm correction within each family of tests (a standard
  adjustment for testing many things at once), the deflated Sharpe ratio
  (DSR, which discounts the best result by how many were tried) and the
  probability of backtest overfitting (PBO). The DSR, and the Sharpe bar
  the later searches derive from it, is computed at the cumulative N, so
  the bar gets stricter as N grows. N was 1038 at the end of this program.
- **Sealed test windows.** A **holdout** is a stretch of data set aside
  and locked in code before research starts. Nothing reads it outside one
  registered test, and every opening is logged. The project's holdouts
  have never been opened (0 unlocks logged as of this copy).
- **Screen, then confirm.** A hypothesis is first screened on one period.
  Only a screen pass can go on to an edge test on a period it has never
  seen. Trials that fail the screen are measured there only to support a
  "no edge" statement.
- **Costs first.** Every result is net of commissions and a measured
  slippage model.
- **Independent review.** In the search stages from E.33 on, code that
  produces a verdict is built twice by separate workers and compared.
  Synthetic data with a planted effect checks that the pipeline finds it,
  and pure noise checks that it does not. A different AI model then
  recomputes every number that enters a verdict and reviews the design
  adversarially. When the second model was not available, a fresh session
  of the same model reviewed instead, and the return says so. See
  [AI_USE.md](../AI_USE.md).

## Results so far

Work runs in stages. Since 2026-09-23 each stage's prompt is committed
before the stage starts (earlier prompts were added afterwards). From
Stage E.1 on, every stage except the stopped E.30 ends with a return
document; earlier stages are recorded in progress.md. "Screen pass" means
the trial became eligible for an edge test at confirmation. Full detail
is in [docs/STAGES.md](STAGES.md) and progress.md.

| Stage | What it did | Result | N after |
|---|---|---|---|
| A.1 | MES data pipeline, cost model, XFA rules engine with hand-computed tests | Built | 0 |
| B, C | Funnel simulator; backtest harness with leakage tests and a sealed holdout | Built | 0 |
| D.1 | 23 MES hypotheses in 5 families | None passed | 23 |
| D.1a | Harness fixes, one shared screening runner | Built | 23 |
| D.1b | A reversal test and a pre-declared data-driven family | Failed; family admitted none | 24 |
| D.1c | Audit of the end-of-day flatten rule | Confirmed; no firm researched allows overnight holds | 24 |
| D.1d | Timeframe audit and coarser-bar sweep | All re-tests failed; sweep admitted none | 31 |
| D.1e | Defined what "MES has no edge" means, before buying data | Design only | 31 |
| D.1f | Frozen 58-test confirmation on 2020-2024 MES | No test passed; six of seven MES classes null | 58 |
| D.1g | Passive-execution test | Not run: not deployable on the XFA | 58 |
| E.0 | Research across 8 CME product clusters; draft catalog | Design only | 58 |
| E.1 | Catalog frozen: 53 members, 158 trials | Frozen | 58 |
| E.2a, E.2b | Rules, calendars, costs and bars for 45 contracts; ML route; harness frozen | Built, independently verified | 58 |
| E.3 | Rates, 44 trials | No screen pass | 102 |
| E.4a | Energy, 12 trials | 1 screen pass (natural gas) | 114 |
| E.4b | Metals, 11 trials (9 counted) | 1 screen pass (micro gold) | 123 |
| E.4c | Currencies, 30 trials (27 counted) | 1 screen pass (euro) | 150 |
| E.5 | Energy and metals confirmation | Energy null; metals stopped (no confirmation window) | 150 |
| E.6 | Bitcoin, 6 trials | No screen pass | 156 |
| E.7 | Equity index, 11 trials | No screen pass | 167 |
| E.8 | Grains and livestock, 27 trials | 1 screen pass, on a single trade | 194 |
| E.9 | Cross-market, 4 trials | 2 weak screen passes | 198 |
| E.10 | Literature for full-session holds; draft catalog | Not screened | 198 |
| E.11 | ML route v2 built on synthetic data only | Built | 198 |
| E.12 | ML route v2 frozen; Gate 0, 273 tests | Fail | 471 |
| E.13 | Scoping: venues, trend and carry, new data sources | Research only | 471 |
| E.14 | Natural gas replication frozen; a second test stopped at its power rule | Nothing run | 471 |
| E.15 | Natural gas replication | Stopped: data could not be bought | 471 |
| E.16 | Five forced-flow rules frozen | Frozen, not run | 471 |
| E.17 | Replication stopped at a frozen guard; five rules run once | All five fail | 478 |
| E.18 | Replication re-registered with one fix | Fail | 480 |
| E.19 | Economics of the evaluation-to-XFA path | Loses money at zero edge at every account size | 480 |
| E.20 | Per-product literature, one momentum test, ML search on 17 products | All fail | 528 |
| E.21 | Multi-day trend and turn-of-month, 4 tests | All fail (two positive but underpowered) | 532 |
| E.22 | The five remaining screen passes taken to confirmation (four null, one not run); a micro trend book frozen and registered as a paper forward test, not started | No edge | 533 |
| E.23 | Intraday triggers held 5 and 20 days | All five null | 538 |
| E.25 | Research on untapped sources | Four ideas on paper, none confirmable | 538 |
| E.24 | Forward-test plumbing and paper-trading adapters | Built; nothing registered | 538 |
| E.26 | Housekeeping: data storage, harness v14 | Done | 538 |
| E.28 | Methods brief; firm-contract ranking; order-book pilot spec | Pilot on hold | 538 |
| E.29 | Several contracts in one account | When only the top-ranked contract has an edge, no basket beats it alone | 538 |
| E.31 | ZM order-book pilot | Fail: edge of -1.23 ticks after fees | 538 |
| E.32 | ZM discovery design; test window sealed; 300-configuration protocol frozen | Design only | 538 |
| E.33, E.33b | ZM pipeline built twice and checked; frozen and registered | Search stopped at 72 of 300 by a compute rule | 838 |
| E.33c | ZM search completed, 300 of 300 | No finalist; best daily Sharpe 0.048 against a bar of 0.201 | 838 |
| E.32b | Re-ranked 103 firm-contract pairs | Recommended one ZL program | 838 |
| E.34 | ZL design; 200-configuration protocol frozen | Design only | 838 |
| E.36 | ZL search, 200 of 200 | None passes; best daily Sharpe 0.052 against a bar of 0.203 | 1038 |

The Sharpe ratio is average return divided by its volatility. Stages E.27,
E.30 and E.35 have no line: E.30 stopped at a usage limit before any
quote and was superseded by E.31, E.35 has a prompt and has not run, and
no record names a Stage E.27.

## Status when this program ended

No strategy has passed. Every cluster of CME products Topstep permits has
been screened and either confirmed null or closed. The order-book
programs on ZM and ZL failed their discovery gates, and their test windows
stay sealed. The last step, Stage E.37, scored 15 candidate ideas on
paper, and none qualified for a test. The search moved to the new
backtester, and the current status is in [README.md](../README.md).
A strategy would
only reach a practice account, and then one evaluation, if it passed
confirmation first.

## What this public copy leaves out

This repository is a cleaned copy of a private research repo. It leaves
out 3,559 files: 1,604 third-party files (saved web pages, downloads and
papers, including 212 paper copies, plus 202 report files that copied
third-party text at length, 41 saved fetch outputs and captures, 2 saved
answers of the data vendor's metadata API, and 2 code modules that held
index history rows); 1,225 data files (vendor and purchased market data
and anything derived from it at row level, including 538 report files:
trade logs with per-trip times and P&L, event logs, vendor definition
fields or sample records, 24 files that held market data rows, 32 files
from hand checks of the math on real dates, 6 run outputs over 5 MB, 8
signal event files, 6 files of per-date order-book counters, a per-date
volatility scale of a dry label run and a trace log of vendor bid and
ask at vendor clock times); two private files (a key-setup script and
the Databento spend ledger); and 728 scratch outputs. The freeze files
still list the sha256 hashes of the excluded files, which show as
missing in this copy. Frozen files that are included verify against
those hashes, except the ones redacted or edited for this copy, which
differ by design. The name check reads 60 freeze files, 58 of which this
copy holds: 2,233 hash entries match this copy, 848 differ, and 7,217
name files that are not in it (757 name files left out of this copy, and
6,460 name market-data store files and run outputs that were never in
the private history). The 848 that differ are 727 entries for 277
redacted files, 43 for 20 files edited in place, and 78 for 56 files
that already differ in the private repo (22 files are in both the first
and the last group). Two more entries are not counted:
reports/stage_e2a_ml_freeze_rulings.md records two hashes for
docs/STAGE_E_ML_DESIGN.md, from before and after its fixes, and the
check skips any hash of that pair that does not match the file; this
copy's file is edited in place, so it skips both. The originals stay in
a private audit repo.

## Layout

The table lists every top-level folder this copy keeps.

| Folder | Contents |
|---|---|
| `data/` | Data adapter, bar building, calendars and the holdout lock (code only) |
| `rules/` | The XFA rules engine: sessions, flatten times, drawdown and size limits |
| `sim/` | Cost and slippage model, fills |
| `funnel/` | Simulator of the evaluation-to-funded-account path |
| `screening/` | The shared screening runner every hypothesis goes through, and harness freezes |
| `strategy/` | The strategy interface and the frozen research members |
| `ml_route/`, `ml_route_v2/`, `pattern_search/` | Machine-learning search pipelines |
| `base_rules/`, `c1_replication/`, `h6_rod/`, `multiday/`, `trigger_hold/`, `microbook/`, `prop_econ/` | One package per later test or study |
| `forward/`, `mdio/` | Paper forward-test adapters and multi-day readers |
| `compute/` | Process limits and job runners |
| `ledger/` | Trial registrations and amendments: the record behind N |
| `tests/` | The test suite |
| `docs/` | Decisions, stage log, prompts, design and criteria documents |
| `reports/` | Stage returns, freeze manifests, reviews; later stages keep their pipeline code under `reports/stage_*_briefs/` |
| `.claude/` | The four worker agent definitions (one per effort level) and the session settings |
| `scripts/` | In the history only: two shell scripts from 2026-11-04, the stage autopilot (a cron job for the planned context wipe) and the stage viewer (a terminal window kept attached to the running stage), both removed under V60 |

The top-level files kept are README.md (this page, at the time), CLAUDE.md (the rules
every session reads), progress.md (one dated entry per stage),
REGISTRATION.md (empty by design: it stays 0 bytes until a real
pre-registration), pyproject.toml and uv.lock (the Python project and its
locked dependencies) and .gitignore. AI_USE.md is new in this copy.

## Running the tests

Python 3.12 and [uv](https://docs.astral.sh/uv/) are required.

```
uv sync
uv run pytest -q
```

On Linux and Windows, `uv sync` installs PyTorch from the CUDA wheel
index, which is a large download. Some tests need the excluded market
data and skip or fail without it: on this copy the suite gives 4,499
passed, 37 skipped, 1 xfailed, 2,637 failed and 178 errors, and all
2,815 failures and errors trace to what was left out (2,691 need
excluded files, 5 of them test modules that import the two index-table
modules left out; 123 read report or test files that were redacted or
left out; 1 needs a commit hash from the private history).

## How it was built

I built this with Claude Code. [AI_USE.md](../AI_USE.md) explains how the
models, prompts and reviews are organized. The rules for every session
are in [CLAUDE.md](../CLAUDE.md), and every decision is logged in
[docs/DECISIONS.md](DECISIONS.md).
