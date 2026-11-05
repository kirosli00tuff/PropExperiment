#!/bin/bash
cd /home/kiros-li/Documents/GitHub/PropExperiment
export TZ=America/Vancouver
run() { log=$1; shift; echo "start $(date '+%F %T %Z')" > reports/stage_e36_briefs/work/b7_close/$log.start; nice -n 10 uv run pytest -q -p no:cacheprovider "$@" > reports/stage_e36_briefs/work/b7_close/$log 2>&1; echo "rc=$? $(date '+%F %T %Z')" >> reports/stage_e36_briefs/work/b7_close/$log; }
run pytest_pipeline.log reports/stage_e36_briefs/work/pipeline/tests
run pytest_tests_b4.log reports/stage_e36_briefs/work/pipeline/tests_b4
run pytest_implB.log reports/stage_e36_briefs/work/implB/tests
run pytest_lead.log reports/stage_e36_briefs/work/lead/test_freeze36.py reports/stage_e36_briefs/work/lead/test_p10_watch36.py
echo ALLDONE > reports/stage_e36_briefs/work/b7_close/rest.done
