# Implementation B feature builder: timing (FeatureCoder2, Stage E.36 B2)

Code: implB/build_featB36.py, code_sha12 538af54ecda7 (runs 1, LT1 smoke, peak probe) and ff998a905347 (run 2, final;
only a docstring differs, outputs identical), serial (one process), `nice -n 10`, ThinkPad.
All durations from the builder's own clock (manifest.json runs) and /usr/bin/time. Ends are the log mtimes (PDT); a start is the end minus the measured wall time (B3 run 1: `date` before and after).

| run | when (PDT) | targets | day raws built | day-raw time | target time | wall | peak RSS |
|---|---|---|---|---|---|---|---|
| B3 run 1 (`--dates b3`) | 19:24:58-19:26:30 | 20 | 319 (20 B3 dates + 299 history dates) | 81.12 s (max 0.697 s/date) | 7.62 s | 91.77 s | not measured |
| B3 run 2, final code (`--dates b3`) | 19:39:48-19:41:39 | 20 | 319 | 95.98 s (max 0.878 s/date) | 9.81 s | 110.08 s | not measured |
| B3 run 3, after the B3 rulings (code 055a6b743dcc) | 20:20:55-20:23:08 | 20 | 319 | 120.23 s (max 1.052 s/date) | 10.08 s | 132.79 s | not measured |
| LT1 smoke (2022-01-28, cutoff = row 100) | 19:36:27-19:36:31 | 1 | 1 (the cutoff date; 20 history raws reused) | 0.50 s | 0.46 s | 3.95 s | not measured |
| peak probe (2021-01-04, busiest date: 486,639 records) | 19:36:42-19:36:55 | 1 | 21 | 8.33 s (max 0.752 s/date) | 0.43 s | 12.67 s | 620,112 kB |

Per date: about 0.25 s to compute a day raw (load 0.1-0.3 s + numpy pass) and 0.38 s per target (20 history
raws read + features + parquet + json).

Projection for the production build (816 day raws, 796 OOF parquets + 816 _day json): 816 x 0.25 s + 816 x
0.38 s = about 515 s, so about 9 minutes in one process; with the 540 s default of `--max-seconds` it may need
a second (resuming) run. Two processes (`--workers 2`, parent idle) would halve the day-raw part; peak memory
stays below about 0.7 GB per process.

LT1 smoke (counts only): with every input truncated at t = 10:15 CT on 2022-01-28, rows 0..100 of the
feature table are identical to production (0 of 43 features differ at row 100).
