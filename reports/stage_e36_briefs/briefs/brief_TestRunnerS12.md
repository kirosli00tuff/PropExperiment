# Brief: TestRunner-SonnetHigh (session 12, B7 close)
Objective: run the full test suite and the stage's own test folders once, detached, and list failures. Change nothing.
Repo: /home/kiros-li/Documents/GitHub/PropExperiment. Output folder: reports/stage_e36_briefs/work/b7_close/.
Steps:
1. Check memory: `free -m`. The full suite peaks about 6.9 GB; go only when available >= 8 GB. LT8 runs beside you (never touch it).
2. Start the main suite detached, no PYTHONPYCACHEPREFIX in the environment (it breaks 3 tests):
   setsid nohup bash -c 'cd /home/kiros-li/Documents/GitHub/PropExperiment; nice -n 10 uv run pytest -q -p no:cacheprovider > reports/stage_e36_briefs/work/b7_close/pytest_full.log 2>&1; echo "rc=$? $(date "+%F %T %Z")" >> reports/stage_e36_briefs/work/b7_close/pytest_full.log' >/dev/null 2>&1 &
   Wait with one Bash run_in_background until-loop on the rc line (sleep 60). No polling beyond that. About 20 minutes. Never start it twice: check `ps -eo args | grep pytest | grep -v grep` first.
3. After it ends, run these one at a time, the same way, each with its own log and rc line in the output folder, at nice 10:
   - reports/stage_e36_briefs/work/pipeline/tests -> pytest_pipeline.log
   - reports/stage_e36_briefs/work/pipeline/tests_b4 -> pytest_tests_b4.log
   - reports/stage_e36_briefs/work/implB/tests -> pytest_implB.log
   - reports/stage_e36_briefs/work/lead/test_freeze36.py reports/stage_e36_briefs/work/lead/test_p10_watch36.py -> pytest_lead.log
   Command form: uv run pytest -q -p no:cacheprovider <path(s)>.
   A folder that cannot be collected because of the way it is laid out (name clashes, conftest): report the exact error, do not work around it by editing anything.
4. Write reports/stage_e36_briefs/work/b7_close/pytest_summary.md: for each run, the start and end time (from `date`, America/Vancouver), the last summary line verbatim, the rc, and every failing or erroring test id. Compare the main suite with the known failure tests/test_h6_rod_run.py::test_the_lead_set_constants_and_the_cli_refuses_a_wrong_freeze_sha: say which failures are outside it. Read logs by tail and grep only.
Boundaries: no code, test, config, ledger or data edit; no git; no fix attempts; no reading of label or outcome values; no other process touched. If a failure appears, list it with its short error and stop there: the lead rules. If available memory falls below 2 GB while a run is going, kill only your own pytest and report it.
Return: the summary path and at most 200 words, plus anything you could not finish.
