#!/bin/bash
# Pilot of the fork-and-inject alert experiment: one source seed.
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
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/e1_s11 --batch-id arxiv_supp_v1_e1_s11 --seeds 11 --dry-run
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/e1_s11 --batch-id arxiv_supp_v1_e1_s11 --seeds 11 --branch-workers 6 >> rebuttal/runs/arxiv_supp_v1/e1_s11.log 2>&1
echo "pilot exit $?"
