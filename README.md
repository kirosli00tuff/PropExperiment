# PropExperiment

Can a rule-based futures strategy pass a prop firm's evaluation and then keep the funded account, after costs, more often
than luck allows? This repository holds the search for an answer and the backtester built for it.

**Status, 19 December 2026: 1,076 counted trials, and none has passed.** The search for new strategies is paused. Nothing here has traded.

## Terms

- A **futures contract** is an exchange-traded agreement to buy or sell something (a stock index, natural gas, gold) at a
  later date. The markets here are on CME Group exchanges.
- A **prop firm** sells an evaluation. A trader who passes it gets a funded account with hard rules, such as a drawdown
  limit that closes the account, and can request payouts from its profits.
- A **trial** is one strategy configuration run on real data. **N** counts all of them across the whole project and never
  resets. The more trials there are, the better the best one looks by luck alone, so the bar rises with N.
- The **discovery gate** is the test a trial must pass before it counts as a possible edge. It uses the **deflated Sharpe
  ratio** (how surely the result beats the best of N lucky tries) and a **power test** (whether the gain is large enough to
  tell from luck in that many trades).
- A **confirmation read** is one registered test on data that has never been read. The backtester's ledger holds none so
  far. The original search ran its own confirmation tests, and none of them passed.

## How the parts fit together

| Part | What it is |
|---|---|
| [The original search](docs/PROPEXPERIMENT.md) | September to November 2026, trials 1 to 1,038: about 50 stages across CME markets, with the code, frozen rules and stage reports in the top-level folders |
| [backtester/](backtester/README.md) | The backtester that took over the count at 1,038. It has a hash-chained trial ledger, prop-firm rules and a Monte Carlo simulation of evaluations. It runs on synthetic data out of the box |
| [research/2026-11-to-12/](research/2026-11-to-12/README.md) | A summary of each stage since 13 November, and [every trial from 1,038 to 1,076](research/2026-11-to-12/trials.md) |
| [S1 and K03](research/s1_k03_results.md) | The two best results so far, with their code and the [rule frozen before the run](research/s1_rule.md) |

The two programs share one count. An idea tested in either one raises the bar for both.

## What has been found

- **No strategy has passed.** Most ideas lose after costs. Many earn a little before costs, and commission and slippage
  take all of it.
- **S1 is the best result.** It is a port of a published intraday momentum rule to Nasdaq-100 futures. Its yearly net Sharpe
  ratio is 0.68 after a haircut (a cut for the number of candidates tried). It did not clear the gate: it fails the power
  test, and its deflated Sharpe ratio is 0.7647, where 0.95 is needed.
- **K03 is the same idea with a simpler exit.** It scores 0.38 on the same measure. The two correlate at 0.86, so they do
  not add up to two edges.

## Run the demo

You need Python 3.12 and [uv](https://docs.astral.sh/uv/). The demo builds synthetic price data, so it needs no market data
and no account.

```
cd backtester
uv sync
uv run pfb demo           # build synthetic bars, check a strategy, run it, simulate a prop account
uv run pfb demo --dash    # the same, then open the dashboard on http://127.0.0.1:8501
uv run pytest -q
```

The top-level folders are a separate Python project with its own `pyproject.toml`. Many of its tests need market data that
is not published, so they fail in this copy; [docs/PROPEXPERIMENT.md](docs/PROPEXPERIMENT.md) gives the counts.

## How the method works

- **Rules first.** The hypothesis, code, costs and pass bar are written down, hashed and committed before a trial runs.
- **Every trial counts,** whether it wins, loses or crashes.
- **Closed data stays closed.** The data reader refuses any bar inside a reserved window.
- **Costs are in every figure:** commission and measured slippage, plus a stress run with extra slippage.
- **A second model checks.** Where possible, a different AI model from the one that did the work reviews each result.
  See [AI_USE.md](AI_USE.md).

## What this copy leaves out

This is a cleaned copy of private working repositories. It leaves out:

- market data, and anything built from it bar by bar, including trade lists and daily results;
- keys, account details and spending;
- papers and web pages by other people, which are cited instead;
- data windows that have not been read, and plans for reading them;
- ideas that are still open, apart from S1 and K03;
- the simulated money value of prop-firm accounts;
- the working notes behind the stages since 13 November, which appear here as summaries.

The ledger in `backtester/` starts empty. The real one is private, and
[the trial table](research/2026-11-to-12/trials.md) gives its dates and totals.

## License

This repository is under the MIT license ([LICENSE](LICENSE)). `backtester/` keeps its own copy
([LICENSE](backtester/LICENSE)). Packages bundled with its web app, and passages quoted from other people's work, stay under
their own terms.

Nothing here is investment advice.
