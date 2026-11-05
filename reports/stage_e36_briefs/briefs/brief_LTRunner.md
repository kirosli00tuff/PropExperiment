# Brief: LTRunner-SonnetHigh (Stage E.36 B4, lead session 6, written 2026-11-04 MST; time in the STATE line)

Objective (one): on the final code and the full feature stores, smoke-check the four LT1/LT8 command templates below
on the timing draws, run the short B4 tests (LT11 on both full feature stores, the LT8 count report on the 796 OOF
dates), and record the results. Mechanical: make no design choice; if one is needed, stop and report it. The long
runs (LT1 and LT8 recompute on all 200 draws) are launched by the lead (RULES36 rule 6), not by you.

Read first (by section): reports/stage_e36_briefs/RULES36.md (all; binding); reports/stage_e36_briefs/work/B4_leakage.md
(the Results-table rows LT1, LT8, LT11 and the section "Pending"); only the module docstrings and argparse blocks of
work/pipeline/tests_b4/lt1_truncation36.py, lt8_bars36.py, lt11_fronts36.py. Paths below are from the repo root
/home/kiros-li/Documents/GitHub/PropExperiment; WORK = reports/stage_e36_briefs/work.

Stores (the lead names the two sha12s in the launch message):
A_FEAT = /mnt/large-storage/market_data/PropExperiment/derived/e36/features/<A_SHA>
B_FEAT = /mnt/large-storage/market_data/PropExperiment/derived/e36/implB/features/<B_SHA>

Templates (exact; the drivers fill {date}, {cutoff_ns}, {out}; LT1 runs its template as a command from the repo root,
LT8 hands its template to lt_patch36.py, which runs the script):
T_LT1_A = "uv run python reports/stage_e36_briefs/work/pipeline/build_features36.py --cutoff-ns {cutoff_ns} --prior recompute --root {out}"
T_LT1_B = "uv run python reports/stage_e36_briefs/work/implB/build_featB36.py --dates {date} --cutoff-ns {cutoff_ns} --out {out}"
T_LT8_A = "reports/stage_e36_briefs/work/pipeline/build_features36.py --dates {date} --processes 1 --root {out}"
T_LT8_B = "reports/stage_e36_briefs/work/implB/build_featB36.py --dates {date} --workers 1 --out {out}"

Do:
1. `free -m` first (stop if available < 2 GB). Smoke check, nice 10, one run at a time:
   `uv run python WORK/pipeline/tests_b4/lt1_truncation36.py --run smoke_s6 --draw WORK/b4_runs/LT1_timing_draws.json
   --a-cmd "$T_LT1_A" --a-prod A_FEAT --b-cmd "$T_LT1_B" --b-prod B_FEAT`, then
   `uv run python WORK/pipeline/tests_b4/lt8_bars36.py recompute --run smoke_s6 --draw WORK/b4_runs/LT8_timing_draws.json
   --a-builder "$T_LT8_A" --a-prod A_FEAT --b-builder "$T_LT8_B" --b-prod B_FEAT`.
   Expected as in the timing runs (WORK/b4_runs/LT1_timing_r1.log, LT8_timing_r1.log): 3/3 pass per implementation,
   0 columns outside G7; LT8 run 2 changes F09 cells only. If a build fails (rc != 0) only because a flag is misspelt
   against that builder's own argparse, correct the spelling, record it, and re-run; any other failure, any
   mismatch or any not_exercised run: stop and report (the lead decides).
2. LT11: `uv run python WORK/pipeline/tests_b4/lt11_fronts36.py --features A_FEAT --out WORK/b4_runs/LT11_A_r3.json`,
   then the same with B_FEAT and LT11_B_r3.json. LT8 count: `uv run python WORK/pipeline/tests_b4/lt8_bars36.py count
   --dates oof --out WORK/b4_runs/LT8_count_r3.json --procs 2`. Each run's stdout and stderr to WORK/b4_runs/<name>_r3.log,
   then `rc=<rc>` and the `date` time appended to that log.
3. Write (do not run) WORK/b4_runs/LT_long_commands_s6.sh with three lines, one per long run, each of the form
   `setsid nohup bash -c 'cd /home/kiros-li/Documents/GitHub/PropExperiment && nice -n 10 <command> > <log> 2>&1; echo "rc=$?" >> <log>; date "+%F %T %Z" >> <log>' > /dev/null 2>&1 < /dev/null &`
   for: LT1 A (`lt1_truncation36.py --run r3a --a-cmd "$T_LT1_A" --a-prod A_FEAT`; log WORK/b4_runs/LT1_r3a.log),
   LT1 B (`--run r3b --b-cmd "$T_LT1_B" --b-prod B_FEAT`; LT1_r3b.log), LT8 recompute A (`lt8_bars36.py recompute
   --run r3a --a-builder "$T_LT8_A" --a-prod A_FEAT`; LT8_r3a.log), with the templates written out in full (as
   corrected in step 1, if they were) and the default draw files. Check the quoting with `bash -n`.
4. Append "## Run r3 (final code, lead session 6)" to WORK/B4_leakage.md (never overwrite earlier runs): the smoke
   and short-test results with their commands, counts and pass/fail. LT11's per-family flag-0 shares are features and
   allowed; nothing about labels (rule 4). Keep WORK/LTRunner_progress.md (one line per step, `date` times as printed).

Boundaries: never edit code under WORK/pipeline/ (tests_b4 included) or WORK/implB/; never touch derived/e36/proofs/,
the stores' existing folders (the drivers write their own work folders under derived/e36/b4/), the spend ledger or the
trial registry; no label statistic, no model fit (rule 4); no Databento. At most 2 processes; every run under
10 minutes (rule 6): stop any run that would exceed it and report. Backups under WORK/LTRunner_scratch/, never /tmp.
Return (rule 10): paths, summary <= 200 words (smoke results per implementation, LT11 A and B, LT8 count, any
template correction), anything unfinished.
