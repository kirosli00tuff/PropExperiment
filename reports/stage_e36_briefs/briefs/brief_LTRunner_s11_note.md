# Note for LTRunner-SonnetHigh (lead session 11, 2026-11-05)

Read after brief_LTRunner.md; this note wins where they differ.
A_SHA = bf1ff5ecb006. B_SHA = a7a3cff0a685.
Run names: smoke run --run smoke_s11; LT11 outputs WORK/b4_runs/LT11_A_r5.json and LT11_B_r5.json with logs LT11_A_r5.log and LT11_B_r5.log. Skip the LT8 count: it reads bars and records, no bar code changed, and R-S9-4 stands.
Write WORK/b4_runs/LT_long_commands_s11.sh, not the _s6 file, with these run names: LT1 A --run r5a, log LT1_r5a.log; LT1 B --run r5b, log LT1_r5b.log; LT8 recompute A --run r5a, log LT8_r5a.log. Check with bash -n. Do not run it.
Append "## Run r5 (final code, lead session 11)" to WORK/B4_leakage.md. Keep WORK/LTRunner_progress.md (append).
Other workers run at the same time: WORK/B3_agreement.md, WORK/B4_synth.md and tests_b4 are theirs. Before step 1, check `free -m`; at most 2 processes. Same return as the brief, plus projections for the 3 long runs at 1 process with a sibling job, from your smoke timings.
