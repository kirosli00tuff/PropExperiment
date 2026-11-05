#!/bin/bash
cd /home/kiros-li/Documents/GitHub/PropExperiment || exit 9
L=reports/stage_e36_briefs/work/SynthRerun_logs
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
date "+tests_b4 start %F %T %Z" >> $L/pytest_r3.status
nice -n 10 uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b4 > $L/pytest_tests_b4_r3.log 2>&1
echo "tests_b4 rc=$? $(date '+%F %T %Z')" >> $L/pytest_r3.status
date "+tests_b3 start %F %T %Z" >> $L/pytest_r3.status
nice -n 10 uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/pipeline/tests_b3 > $L/pytest_tests_b3_r3.log 2>&1
echo "tests_b3 rc=$? $(date '+%F %T %Z')" >> $L/pytest_r3.status
