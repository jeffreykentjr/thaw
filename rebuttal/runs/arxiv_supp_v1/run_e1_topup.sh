#!/bin/bash
# Alert experiment top-up: seeds 21 to 30 with the partial-sighting trigger
# (docs/reboot/fork_resume.md), because the sole-sighting rule gave too few
# fork points. Three probes in their own out-dirs.
set -u
cd "$(dirname "$0")/../../.."
export THAW_AWS_PROFILE=AdminAccess-ACCOUNT_ID THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
E1=(--registration none --family fauna --architecture per-agent --messaging on
    --llm-controllers luna6m --llm-reasoning-effort medium
    --llm-context-budget 40000 --llm-assigned-latency-ticks 16
    --llm-division-hint off --llm-condition-header off
    --conditions luna6m_FOGLEV_assigned16_peragentmsgnohintnocond
    --fork-trigger leviathan-partial-sighting --arms true_alert,none
    --replicates 3 --branch-ticks 2400 --horizon-replicates 1
    --max-spend-usd 40 --spend-ledger rebuttal/runs/arxiv_supp_v1/e1_spend.jsonl
    --episode-cost-estimate-usd 0.3 --max-attempts 4
    --sim-binary target/release/thaw-sim --allow-unpushed)
P() { .venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/$1 --batch-id arxiv_supp_v1_$1 --seeds $2 --branch-workers 3 >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1; echo "$1 seeds $2 exit $?" >> rebuttal/runs/arxiv_supp_v1/e1_main.log; }
P e1_p1 21-24 &
P e1_p2 25-27 &
P e1_p3 28-30 &
wait
echo "alert experiment top-up done" >> rebuttal/runs/arxiv_supp_v1/e1_main.log
