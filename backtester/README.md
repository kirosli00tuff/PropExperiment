# PropFirmBacktester (pfb)

A laptop-scale backtester for intraday CME futures strategies that also prices the prop-firm side of a
strategy: the probability of passing an evaluation, days to pass, the cost of getting funded and the expected
value per account purchase, per firm and plan. It is built to be driven both by a person (a local web app or a
Streamlit dashboard) and by an AI coding agent (one CLI command or MCP tool call that returns one JSON object).

It lives in the `backtester/` folder of the combined PropExperiment repository and is a Python project of its own:
nothing else in the repository is needed to install or run it. **Run every command on this page from `backtester/`.**

It runs end to end on synthetic data: `uv run pfb demo` builds a small synthetic bar store and
exercises the whole pipeline in a few seconds. Real use needs your own licensed bar data (see Limitations).

## What it does

- **Global trial registry.** Every configuration evaluated on real data is a counted trial in an append-only,
  hash-chained ledger (`ledger/registry.jsonl`), so the program has one global trial count N. A trial needs a
  registered hypothesis file (strategy hash, roots, windows, parameter grid, budget, cost model, power inputs)
  committed before it runs; N rises before the engine starts, so a crashed run still counts.
- **Deflated statistics and power gates.** Every run reports the probabilistic and deflated Sharpe ratio (DSR
  deflated at the live N) and the minimum backtest length. A trial must state a minimum detectable edge before
  it runs (a power check at begin), and the result reports the realized power test after it.
- **Prop-firm Monte Carlo.** Day-path resampling of the strategy's own per-minute equity through a rule engine
  for 21 firm plans in `config/firms/` (five firms: bulenox, lucid, mffu, topstep, tradeify): trailing and
  end-of-day drawdowns, daily loss limits, consistency rules, payout gates, fees and resets. Outputs carry Monte
  Carlo standard errors, and a firm-by-plan EV matrix covers every plan.
- **Costs that include event windows.** Per-minute slippage tables plus per-firm commissions; fills inside a
  scheduled-release window pay an event cost from a pinned release calendar; cost stress (+1 and +2 ticks a
  side) on every run.
- **Look-ahead checks.** A static allowlist lint of the strategy file (numpy, polars and math only, no I/O), a
  truncation-invariance check on synthetic and real bars, and planted-future canaries that a leaky engine
  would fail.
- **Analysis suite.** Random-entry baselines, walk-forward folds, parameter-neighbourhood runs, breakdowns and a
  sizing table, all fixed by the hypothesis before any trial.
- **Book report.** `pfb book <book_id>` reads several registered strategies as one pooled account: the daily net under the
  plan's contract cap, the gate, the realized power, a check of the stated correlation and, on request, the prop Monte
  Carlo. It adds nothing to N.
- **Confirmation ledger.** A separate, much smaller error budget for one-time tests on data nothing in the program has
  read. The budget is 0.05 over the program's whole life, each read is registered in advance, and a pinned script computes
  its verdict. The gateway refuses the reserved window to everything else. The ledger here holds no confirmation read. The
  rule is section 9 of `docs/TRIALS.md`, and the design with its simulations is `docs/design/GATE_V2.md`.
- **Four front ends, one service layer.** CLI (`pfb ...`), an MCP server (`python -m pfb.mcp`, stdio), the local web app
  and the dashboard all call `pfb.app`, so they return the same result contract (`docs/result.schema.json`).

## Architecture

```mermaid
flowchart TD
    CLI["CLI (pfb ...)"] --> APP
    MCP["MCP server (stdio)"] --> APP
    DASH["Streamlit dashboard"] --> APP
    WEB["Web app, in the browser or the native window"] --> API["local API (127.0.0.1)"]
    API --> APP
    APP["pfb.app (service layer, result contract)"] --> RUNNER
    APP --> REG
    APP --> PROP
    APP --> BOOK["book report"]
    REG --> CONFIRM["confirmation ledger"]
    RUNNER["runner: lint, look-ahead, begin, run, finish"] --> REG["registry: hash-chained ledger, global N"]
    RUNNER --> ENGINE["engine: Numba bar kernel, fills, equity"]
    RUNNER --> SUITE["analysis suite (S1-S7)"]
    ENGINE --> COSTS["costs: slippage tables, fees, event windows"]
    ENGINE --> GATEWAY["data gateway: closed windows, hashes, int ticks"]
    PROP["prop: rule engine and Monte Carlo"] --> FIRMS["config/firms/*.toml (dated rules)"]
    GATEWAY --> STORE[("bar store (parquet): demo store or your own")]
```

The binding design is `docs/ADR-001_architecture.md`; the trial rules are `docs/TRIALS.md`; the prop Monte Carlo
is `docs/PROP_MC.md` with the rule schema in `docs/PROP_RULES_SCHEMA.md`; the analysis suite is
`docs/ANALYSIS_SUITE.md`.

## Quick start (synthetic data)

Requirements: Python 3.12 and [uv](https://docs.astral.sh/uv/).

    uv sync
    uv run pfb demo           # build the demo store, read it, check, run, prop MC; prints a summary and the run id
    uv run pfb demo --dash    # the same, then the dashboard on http://127.0.0.1:8501 (Ctrl-C stops it)

`pfb demo` builds a seeded synthetic bar store (MNQ and NQ, about 850k one-minute bars) into `data/demo/`
(git-ignored), reads it through the normal data gateway (an open range, then a range the closed-window table
refuses), runs `pfb check` on `strategies/reference_breakout.py`, one synthetic run with the analysis suite and a
prop Monte Carlo on one plan at a fixed seed. Synthetic runs are logged in the ledger and add nothing to N. To
return the ledger to its committed state afterwards: `git checkout ledger/registry.jsonl`.

Writing your own strategy:

    uv run pfb new my_orb                                        # strategies/my_orb.py from the template
    uv run pfb check strategies/my_orb.py                        # lint + look-ahead check; logs nothing
    uv run pfb run strategies/my_orb.py --kind synthetic --json  # one JSON object on stdout; N unchanged

## Web app and native window

    uv run pfb app                # serves the app on 127.0.0.1 and opens it in the browser (Ctrl-C stops it)
    uv run pfb app --no-browser   # prints the address only

The app walks through one backtest: paste a strategy, check it, pick the data windows, preview the hypothesis and run. It
also lists earlier runs with their equity, trades, robustness checks and prop results. The built page is in the repository,
so this needs no Node. The server listens on 127.0.0.1 only and every request needs the random token of that launch. A run
that counts as a trial asks for confirmation and shows N before and after.

`app/desktop/` holds an optional native window for Linux (Tauri) around the same app. It starts the API of this checkout,
shows the page and stops the API when the window closes. To build it you need Node, the Rust toolchain and WebKitGTK, and a
working `.venv` from `uv sync`:

    cd app/desktop && npm ci && npx tauri build

The AppImage and the .deb land in `app/desktop/src-tauri/target/release/bundle/`. On the first start the window asks for the
`backtester` folder. Closing it during a run asks first, and a trial that had begun still counts in N.

To change the web app, edit `app/web/src` and rebuild with `cd app/web && npm ci && npm test && npm run build`. The packages
in the bundle and their licences are in `app/web/public/THIRD_PARTY_NOTICES.txt`.

## Two worked examples: S1 and K03

`strategies/s1_nq_noise_vwap.py` and `strategies/k03_nq_noise.py` port a published intraday momentum rule (Zarattini, Aziz
and Barbon, 2024) to Nasdaq-100 futures. Each has its hypothesis file in `hypotheses/`. They show what a full trial
looks like: the strategy, the hypothesis with its costs and power inputs, and the
[results on real data](../research/s1_k03_results.md). Neither cleared the gate.

Without market data you can still check them and run them on synthetic bars:

    uv run pfb check strategies/s1_nq_noise_vwap.py
    uv run pfb run strategies/s1_nq_noise_vwap.py --kind synthetic --json

AGENTS.md is the guide for contributors and AI coding agents (commands, the result contract, the trial rules).

## Screenshots of the dashboard (synthetic demo data)

The Backtest page: a strategy pasted, checked (lint, look-ahead, synthetic run) without touching N.

![Backtest page after the check](docs/img/backtest_check.png)

The Runs page: a run's KPIs, equity and drawdown, the prop Monte Carlo row, costs and every warning.

![Runs page with a run's results](docs/img/runs_results.png)

Run detail and the prop Monte Carlo page:

![Run detail](docs/img/run_detail.png)

![Prop Monte Carlo](docs/img/prop_mc.png)

## Design choices

- **Integer ticks and cents.** Prices are int64 ticks per instrument and money is integer cents; time is UTC
  nanoseconds plus the CME trade date and the Chicago session clock. A float never carries money and never
  decides a rule boundary, so a drawdown floor or a daily loss limit cannot be crossed by rounding.
- **One global N.** Multiple testing is the main way a backtest lies. Every real-data configuration counts once,
  across all strategies and sessions, and the DSR is deflated at that N. Exact replays add nothing; a replay
  under changed code counts as new.
- **Closed windows.** Every bar read goes through one gateway that refuses rows inside the holdout and embargo
  windows of `config/closed_windows.toml` (pinned by sha256), by label and by timestamp, so a mislabelled row
  cannot slip through. Store files are hash-checked against their catalog pins.
- **Refusals as data.** A rule violation is not an exception trace: every entry point returns
  `{"status": "refused", "error": {"code", "reason"}}` (exit 2 on the CLI), so an agent can read why and act.
- **Fills that cannot flatter.** A signal at a bar's close fills at the next bar's open; a limit target needs a
  one-tick trade-through; a stop fills at the worse of the stop and the open; inside a bar the worst case is
  assumed; no position crosses a session or a roll.
- **Deterministic seeds.** Synthetic bars, the look-ahead check, baselines and the Monte Carlo are seeded; the
  seed is in every record, and a trial runs at the seed its hypothesis states.
- **Rules in config, not code.** Firm rules live in dated TOML files with the date they were read and the date
  they took effect; a plan's sha256 goes into each prop record.

## Limitations

- **Synthetic demo only.** The repository ships no market data. The demo store, cost tables
  (`config/demo/`) and release calendar are fictional values generated in code; results on them say nothing
  about any market. Real use needs your own licensed one-minute bar data in the store layout the gateway reads
  (`config/paths.example.toml` is the template for `config/paths.toml`).
- **Firm rules change.** The configs in `config/firms/` are dated snapshots and will go stale; check each firm's
  current terms before relying on a figure. Some rules the firms do not publish are assumed, and the run says so
  in its warnings.
- **Model limits.** No order-book simulation: costs are per-minute averages, event costs cover only calendar
  releases, and stops in fast markets are optimistic. The prop Monte Carlo resamples the strategy's own days,
  so its standard errors say nothing about whether that history represents the future.
- **Not investment advice.** This is research software. Nothing here claims or implies that any strategy is
  profitable. The figures from real data in this repository are summaries: the
  [results of S1 and K03](../research/s1_k03_results.md) and the
  [table of trials](../research/2026-11-to-12/trials.md). They are historical simulations, and no strategy in them passed the
  gate.

## Development

    uv run ruff check .
    uv run pyright
    uv run pytest -q

CI (`.github/workflows/backtester.yml` at the root of the combined repository) runs the same three in `backtester/`
when a push or pull request changes it.

## License

MIT. See LICENSE. The built web app also contains third-party packages under the MIT and Apache 2.0 licences; their notices
are in `app/web/dist/THIRD_PARTY_NOTICES.txt`.
