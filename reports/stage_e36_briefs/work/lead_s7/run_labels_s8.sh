#!/bin/bash
# Lead, session 8: labels on the final feature tree's sigma. Resumable per (label, date) via DONE markers.
# The earlier B3-scope tree (sigma source features/8262ba0a77e4/_day) was moved aside first, see STATE.
cd /home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/pipeline || exit 9
L=../lead_s7
date "+start %F %T %Z" >> $L/full_labels_s8.log
nice -n 10 uv run python build_labels36.py --dates all --features-sha b6c0249d60c7 >> $L/full_labels_s8.log 2>&1
echo "rc=$? $(date "+%F %T %Z")" >> $L/full_labels_s8.log
