#!/bin/bash
# Lead, session 11: full A build on bf1ff5ecb006, then labels on its _day sigma. Resumable per date (DONE markers).
# The label store 04a866e75225 of session 8 (sigma source b6c0249d60c7) was moved aside first, see STATE.
cd /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/pipeline || exit 9
L=../lead_s7
date "+start %F %T %Z" >> $L/full_A_s11.log
nice -n 10 uv run python build_features36.py --dates all --processes 2 --summary $L/full_A_s11_summary.json >> $L/full_A_s11.log 2>&1
rc=$?; echo "rc=$rc $(date "+%F %T %Z")" >> $L/full_A_s11.log
if [ $rc -eq 0 ]; then
  date "+start %F %T %Z" >> $L/full_labels_s11.log
  nice -n 10 uv run python build_labels36.py --dates all --features-sha bf1ff5ecb006 >> $L/full_labels_s11.log 2>&1
  echo "rc=$? $(date "+%F %T %Z")" >> $L/full_labels_s11.log
fi
