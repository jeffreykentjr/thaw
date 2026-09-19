#!/bin/bash
# Roofline witness: one dp_replay episode. Args: config seed
cfg=$1; seed=$2
S=/tmp/session/scratchpad
W=~/Documents/scratch/thaw/.worktrees/wf_bfd2b77f-219-1
PY=~/Documents/scratch/thaw/.venv/bin/python
OUT=$S/roofline
export THAW_SIM_BINARY=~/tg-inertia/release/thaw-sim
export THAW_METRICS_PATH=$OUT/${cfg}_s${seed}.metrics.bin
cd $OUT
start=$EPOCHREALTIME
$PY $W/tools/baselines/dp_replay_agent.py --config $cfg --synchronous --no-realtime --seed $seed \
  --schedule $W/episodes/schedules/schedule_${cfg}_exhaustive.json \
  --overrun-tolerance-ticks 0 --divergence-policy gate --action-interval-ticks 1 --max-steps 40000 \
  --jsonl-log $OUT/${cfg}_s${seed}.jsonl > $OUT/${cfg}_s${seed}.log 2>&1
rc=$?
end=$EPOCHREALTIME
wall=$(awk -v a=$start -v b=$end 'BEGIN{printf "%.2f", b-a}')
echo "{\"config\": \"$cfg\", \"seed\": $seed, \"exit_code\": $rc, \"wall_seconds\": $wall}" > $OUT/${cfg}_s${seed}.meta.json
