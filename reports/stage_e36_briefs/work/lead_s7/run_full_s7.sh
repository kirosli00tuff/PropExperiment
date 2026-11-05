#!/bin/bash
# Lead, session 7: full A build, then labels on rc 0. Resumable per date (DONE markers).
cd /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/pipeline || exit 9
L=../lead_s7
date "+start %F %T %Z" >> $L/full_A_s7.log
nice -n 10 uv run python build_features36.py --dates all --processes 2 --summary $L/full_A_s7_summary.json >> $L/full_A_s7.log 2>&1
rc=$?; echo "rc=$rc $(date "+%F %T %Z")" >> $L/full_A_s7.log
if [ $rc -eq 0 ]; then
  date "+start %F %T %Z" >> $L/full_labels_s7.log
  nice -n 10 uv run python build_labels36.py --dates all --features-sha b6c0249d60c7 >> $L/full_labels_s7.log 2>&1
  echo "rc=$? $(date "+%F %T %Z")" >> $L/full_labels_s7.log
fi
