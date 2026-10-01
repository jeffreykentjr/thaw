#!/bin/bash
# The fork-and-inject alert experiment: sources 12 to 20, then 21 to 25 if
# fewer than 16 fork points passed the continuation checks. The seed-11 pilot
# found no fork point: both leviathans were first seen by two scientists at once.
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
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/e1_main --batch-id arxiv_supp_v1_e1_main --seeds 12-20 --branch-workers 6 --llm-workers 3 >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1
echo "main exit $?"
n=$(.venv/bin/python -c "import json; print(json.load(open('rebuttal/runs/arxiv_supp_v1/e1_main/report.json')).get('fork_points_passed', 0))" 2>/dev/null || echo 0)
echo "fork points passed after seeds 12-20: $n" >> rebuttal/runs/arxiv_supp_v1/e1_main.log
if [ "${n:-0}" -lt 16 ]; then
  .venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/e1_main --batch-id arxiv_supp_v1_e1_main --seeds 21-25 --branch-workers 6 --llm-workers 3 >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1
  echo "top-up exit $?" >> rebuttal/runs/arxiv_supp_v1/e1_main.log
fi
