#!/bin/bash
# Lead, session 11: full B build on a7a3cff0a685 (raised stop logged in STATE), then B's T/F labels on the 20 B3 dates.
cd /home/kiros-li/Documents/GitHub/PropExperiment || exit 9
L=reports/stage_e36_briefs/work/lead_s7
date "+start %F %T %Z" >> $L/full_B_s11.log
nice -n 10 uv run python reports/stage_e36_briefs/work/implB/build_featB36.py --dates all --workers 2 --max-seconds 1800 >> $L/full_B_s11.log 2>&1
rc=$?; echo "rc=$rc $(date "+%F %T %Z")" >> $L/full_B_s11.log
if [ $rc -eq 0 ]; then
  date "+start %F %T %Z" >> $L/b3_labB_s11.log
  nice -n 10 uv run python reports/stage_e36_briefs/work/implB/build_labB36.py --dates b3 --workers 2 --sigma features:a7a3cff0a685 >> $L/b3_labB_s11.log 2>&1
  echo "rc=$? $(date "+%F %T %Z")" >> $L/b3_labB_s11.log
fi
