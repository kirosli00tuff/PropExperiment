#!/usr/bin/env bash
# Stage E.36 B5 smoke run (ProofCoder): throwaway seed 9001 (planted, outside 1-20 and 101-120), one configuration
# end to end at 2 processes, then fold-6 timing probes (1 process) of the other proof configuration types.
# Output: DERIVED/probes/proofs_smoke/, work/ProofCoder/smoke_B5.md, work/ProofCoder/smoke.log.
set -u
REPO=/home/kiros-li/Documents/GitHub/PropExperiment
PD=/mnt/large-storage/market_data/PropExperiment/derived/e36/probes/proofs_smoke
LOG=$REPO/reports/stage_e36_briefs/work/ProofCoder/smoke.log
cd "$REPO"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "start $(date '+%Y-%m-%d %H:%M:%S %Z') avail_MB $(free -m | awk 'NR==2{print $7}')" >> "$LOG"
nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/run_proofs36.py --seeds 9001 --kind planted \
  --configs E36-LF15L100E --proofs-dir "$PD" --summary reports/stage_e36_briefs/work/ProofCoder/smoke_B5.md \
  --max-procs 2 >> "$LOG" 2>&1
rc=$?
echo "smoke rc=$rc $(date '+%Y-%m-%d %H:%M:%S %Z')" >> "$LOG"
[ $rc -eq 0 ] || exit $rc
for cid in E36-LF15G3050 E36-LT30L100E E36-LT30G3050; do
  echo "probe $cid start $(date '+%Y-%m-%d %H:%M:%S %Z') avail_MB $(free -m | awk 'NR==2{print $7}')" >> "$LOG"
  nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/run_search36.py --root "$PD/seed9001" \
    --probe "$cid" --max-procs 1 --lgbm-threads 4 >> "$LOG" 2>&1
  echo "probe $cid rc=$? $(date '+%Y-%m-%d %H:%M:%S %Z')" >> "$LOG"
done
echo "end $(date '+%Y-%m-%d %H:%M:%S %Z')" >> "$LOG"
