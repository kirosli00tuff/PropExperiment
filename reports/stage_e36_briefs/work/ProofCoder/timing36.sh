#!/usr/bin/env bash
# Stage E.36 B5 timing runs (ProofCoder): all 20 proof configurations on two throwaway seeds outside 1-20 and
# 101-120 (9002 null, 9003 planted), at most 2 processes, for the per-seed and 40-seed projection.
set -u
REPO=/home/kiros-li/Documents/GitHub/PropExperiment
LOG=$REPO/reports/stage_e36_briefs/work/ProofCoder/timing.log
cd "$REPO"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for spec in "9002 null" "9003 planted"; do
  set -- $spec
  PD=/mnt/large-storage/market_data/PropExperiment/derived/e36/probes/proofs_timing_$2
  echo "seed $1 ($2) start $(date '+%Y-%m-%d %H:%M:%S %Z') avail_MB $(free -m | awk 'NR==2{print $7}')" >> "$LOG"
  nice -n 10 uv run python reports/stage_e36_briefs/work/pipeline/run_proofs36.py --seeds "$1" --kind "$2" \
    --proofs-dir "$PD" --summary "reports/stage_e36_briefs/work/ProofCoder/timing_B5_$2.md" --max-procs 2 \
    --lgbm-threads 4 >> "$LOG" 2>&1
  rc=$?
  echo "seed $1 rc=$rc $(date '+%Y-%m-%d %H:%M:%S %Z')" >> "$LOG"
  [ $rc -eq 0 ] || exit $rc
done
echo "end $(date '+%Y-%m-%d %H:%M:%S %Z')" >> "$LOG"
