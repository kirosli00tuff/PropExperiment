#!/bin/bash
# Stage E.36 end check: full pytest once, then the Part D test folders the suite may not collect. Lead, session 14.
cd /home/kiros-li/Documents/GitHub/PropExperiment
W=reports/stage_e36_briefs/work/e
LOG=$W/pytest_end.log; LOG2=$W/pytest_d.log
rm -f $W/suite.DONE
( while sleep 20; do a=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo); if [ "$a" -lt 2048 ]; then echo "2 GB RULE: stopped at $(date '+%H:%M:%S') available ${a} MB" >> $LOG; pkill -f 'pytest -q -p no:cacheprovider' ; break; fi; done ) &
G=$!
echo "start $(date '+%H:%M:%S %Z %Y-%m-%d') avail $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) MB" > $LOG
nice -n 10 uv run pytest -q -p no:cacheprovider > >(tail -60 >> $LOG) 2>&1
rc=$?
sleep 2
echo "rc=$rc end $(date '+%H:%M:%S %Z')" >> $LOG
kill $G 2>/dev/null
echo "start $(date '+%H:%M:%S')" > $LOG2
PYTHONPYCACHEPREFIX=$W/pyc nice -n 10 uv run pytest -q -p no:cacheprovider reports/stage_e36_briefs/work/d/stats reports/stage_e36_briefs/work/d/vecm/test_vecm36.py > >(tail -15 >> $LOG2) 2>&1
rc2=$?
sleep 2
echo "rc=$rc2 end $(date '+%H:%M:%S')" >> $LOG2
rm -rf $W/pyc
date '+%H:%M:%S' > $W/suite.DONE
