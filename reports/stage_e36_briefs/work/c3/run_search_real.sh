#!/bin/bash
# Lead, session 12, C3: the one E36 search. Restart resumes from DONE markers (run_search36.plan). Rc line for p10_watch36.
cd /home/kiros-li/Documents/GitHub/PropExperiment || exit 9
OUT=reports/stage_e36_briefs/work/c3/search_real.log
date "+launch %F %T %Z" >> $OUT
nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/run_search36.py --root /mnt/large-storage/market_data/PropExperiment/derived/e36 --all --registered --max-procs 8 --lgbm-threads 4 --feat-sha bf1ff5ecb006 --label-sha 04a866e75225 >> $OUT 2>&1
echo "rc=$? $(date '+%F %T')" >> $OUT
