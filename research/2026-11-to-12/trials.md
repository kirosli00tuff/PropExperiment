# Counted trials, 1,038 to 1,076

Every configuration run on real data adds one to the program-wide count N, whether it wins, loses or fails to finish.
The backtester took over the count at 1,038 on 2026-11-15; PropExperiment had counted the first 1,038. Since then 38
trials have run, and **none passed the discovery gate**.

- Date: when the trial started, in UTC, as the ledger records it.
- Sharpe: yearly net Sharpe ratio (average return over its volatility) after commission and modelled slippage.
- DSR: deflated Sharpe ratio, a score from 0 to 1 for how surely the result beats the best of N lucky tries, at the N in the same row.
- "did not run": the trial had been counted when the engine refused it for a missing fee row. It read no bar and it still counts.

| Date (UTC) | Stage | Market | Idea | Running total N | Sharpe | DSR | Passed |
|---|---|---|---|---|---|---|---|
| 2026-11-15 | A.A | | ledger opened with PropExperiment's count | 1,038 | | | |
| 2026-11-16 | A.C | MNQ | end-to-end test of the counted-trial path, not a research idea | 1,039 | -1.12 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, weather-forecast revision | 1,040 | -1.00 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, weather-forecast revision | 1,041 | -1.27 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, weather-forecast revision | 1,042 | -1.53 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, weather-forecast revision | 1,043 | -1.73 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,044 | -4.59 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,045 | -4.62 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,046 | -4.24 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,047 | -4.47 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,048 | -4.64 | <0.0001 | no |
| 2026-11-25 | C.H | NG | natural gas, government temperature outlook | 1,049 | -4.67 | <0.0001 | no |
| 2026-11-26 | D.B | YM | last-half-hour momentum | 1,050 | 0.10 | 0.0011 | no |
| 2026-11-26 | D.B | RTY | last-half-hour momentum | 1,051 | 0.07 | 0.0010 | no |
| 2026-11-26 | D.B | NQ | K03, intraday noise band | 1,052 | 0.83 | 0.4338 | no |
| 2026-11-26 | D.B | YM | intraday noise band | 1,053 | -0.18 | 0.0001 | no |
| 2026-11-26 | D.B | RTY | intraday noise band | 1,054 | -0.44 | <0.0001 | no |
| 2026-11-26 | D.B | 6E | currency, fixed time-of-day hold | 1,055 | -1.33 | <0.0001 | no |
| 2026-11-26 | D.B | 6B | currency, fixed time-of-day hold | 1,056 | did not run |  | no |
| 2026-11-26 | D.B | 6B | currency, fixed time-of-day hold | 1,057 | did not run |  | no |
| 2026-11-26 | D.B | 6C | currency, fixed time-of-day hold | 1,058 | did not run |  | no |
| 2026-11-26 | D.B | 6C | currency, fixed time-of-day hold | 1,059 | did not run |  | no |
| 2026-11-26 | D.B | 6J | currency, fixed time-of-day hold | 1,060 | did not run |  | no |
| 2026-11-26 | D.B | 6J | currency, fixed time-of-day hold | 1,061 | did not run |  | no |
| 2026-11-26 | D.B | 6A | currency, fixed time-of-day hold | 1,062 | -0.28 | <0.0001 | no |
| 2026-11-26 | D.B | 6A | currency, fixed time-of-day hold | 1,063 | -1.05 | <0.0001 | no |
| 2026-11-26 | D.B | 6A | currency, fixed time-of-day hold | 1,064 | -0.83 | <0.0001 | no |
| 2026-11-26 | D.B | 6A | currency, fixed time-of-day hold | 1,065 | 0.21 | 0.0025 | no |
| 2026-11-26 | D.B | GC | gold, fixed time-of-day hold | 1,066 | -1.14 | <0.0001 | no |
| 2026-11-26 | D.B | GC | gold, fixed time-of-day hold | 1,067 | -0.36 | <0.0001 | no |
| 2026-11-26 | D.B | GC | gold, last-half-hour momentum | 1,068 | -2.39 | <0.0001 | no |
| 2026-11-26 | D.B | ZF | Treasury note, fixed time-of-day hold | 1,069 | -1.15 | <0.0001 | no |
| 2026-11-26 | D.B | ZF | Treasury note, fixed time-of-day hold | 1,070 | -1.00 | <0.0001 | no |
| 2026-12-17 | E.B | CL | crude oil, fade of the US-day move | 1,071 | -1.08 | <0.0001 | no |
| 2026-12-18 | E.C | GC | intraday noise band | 1,072 | -0.29 | <0.0001 | no |
| 2026-12-18 | E.C | CL | intraday noise band | 1,073 | 0.31 | 0.0149 | no |
| 2026-12-18 | E.C | 6E | intraday noise band | 1,074 | -1.86 | <0.0001 | no |
| 2026-12-18 | E.C | ZW | intraday noise band | 1,075 | -0.30 | <0.0001 | no |
| 2026-12-19 | E.F | NQ | S1, noise band with a VWAP exit | 1,076 | 1.06 | 0.7647 | no |

By stage: A.C 1, C.H 10, D.B 21, E.B 1, E.C 4, E.F 1.
