#!/bin/bash
# The fork-and-inject alert experiment, sources run in parallel: seed 12 is done
# in e1_main; 13 to 20 run as three probes in their own out-dirs, then 21 to 25
# if fewer than 16 fork points passed across all of them.
# The seed-11 pilot found no fork point: both leviathans were first seen by two scientists at once.
set -u
cd "$(dirname "$0")/../../.."
export THAW_AWS_PROFILE=AdminAccess-ACCOUNT_ID THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
E1=(--registration none --family fauna --architecture per-agent --messaging on
    --llm-controllers luna6m --llm-reasoning-effort medium
    --llm-context-budget 40000 --llm-assigned-latency-ticks 16
    --llm-division-hint off --llm-condition-header off
    --conditions luna6m_FOGLEV_assigned16_peragentmsgnohintnocond
    --fork-trigger leviathan-sole-sighting --arms true_alert,none
    --replicates 3 --branch-ticks 2400 --horizon-replicates 1
    --max-spend-usd 40 --spend-ledger rebuttal/runs/arxiv_supp_v1/e1_spend.jsonl
    --episode-cost-estimate-usd 0.3 --max-attempts 4
    --sim-binary target/release/thaw-sim --allow-unpushed)
P() { .venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/$1 --batch-id arxiv_supp_v1_$1 --seeds $2 --branch-workers 3 >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1; echo "$1 seeds $2 exit $?" >> rebuttal/runs/arxiv_supp_v1/e1_main.log; }
P e1_main 13-15 &
P e1_b 16-18 &
P e1_c 19-20 &
wait
n=$(.venv/bin/python -c "
import json
t=0
for d in ('e1_main','e1_b','e1_c'):
    try: t+=json.load(open(f'rebuttal/runs/arxiv_supp_v1/{d}/report.json')).get('fork_points_passed',0)
    except Exception: pass
print(t)")
echo "fork points passed after seeds 12-20: $n" >> rebuttal/runs/arxiv_supp_v1/e1_main.log
if [ "${n:-0}" -lt 16 ]; then
  P e1_d 21-23 &
  P e1_e 24-25 &
  wait
fi
echo "alert experiment done" >> rebuttal/runs/arxiv_supp_v1/e1_main.log
