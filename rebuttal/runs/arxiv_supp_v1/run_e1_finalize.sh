#!/bin/bash
# Alert experiment, after every probe has finished: rerun the branches the
# provider cut short inside their readout window, re-run the continuation
# checks with the current code, then pool every block into e1_all.
set -u
cd "$(dirname "$0")/../../.."
export THAW_AWS_PROFILE=AdminAccess-ACCOUNT_ID THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
TRIGGER=leviathan-sole-sighting
E1=(--registration none --family fauna --architecture per-agent --messaging on
    --llm-controllers luna6m --llm-reasoning-effort medium
    --llm-context-budget 40000 --llm-assigned-latency-ticks 16
    --llm-division-hint off --llm-condition-header off
    --conditions luna6m_FOGLEV_assigned16_peragentmsgnohintnocond
    --fork-trigger "$TRIGGER" --arms true_alert,none
    --replicates 3 --branch-ticks 2400 --horizon-replicates 1
    --max-spend-usd 40 --spend-ledger rebuttal/runs/arxiv_supp_v1/e1_spend.jsonl
    --episode-cost-estimate-usd 0.3 --max-attempts 4
    --sim-binary target/release/thaw-sim --allow-unpushed)
R() { TRIGGER=$2; E=("${E1[@]}"); E=("${E[@]/leviathan-sole-sighting/$TRIGGER}")
  .venv/bin/python tools/experiments/fork_probe.py "${E[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/$1 --batch-id arxiv_supp_v1_$1 --seeds $3 --from-checkpoints --branch-workers 3 >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1
  .venv/bin/python tools/experiments/fork_probe.py "${E[@]}" --out-dir rebuttal/runs/arxiv_supp_v1/$1 --batch-id arxiv_supp_v1_$1 --seeds $3 --analyze-only >> rebuttal/runs/arxiv_supp_v1/e1_main.log 2>&1
  echo "$1 repaired and re-checked, exit $?" >> rebuttal/runs/arxiv_supp_v1/e1_main.log; }
R e1_main leviathan-sole-sighting 12-15 &
R e1_b leviathan-sole-sighting 16-18 &
R e1_c leviathan-sole-sighting 19-20 &
R e1_p1 leviathan-partial-sighting 21-24 &
R e1_p2 leviathan-partial-sighting 25-27 &
R e1_p3 leviathan-partial-sighting 28-30 &
wait
D=rebuttal/runs/arxiv_supp_v1
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir $D/e1_all --batch-id arxiv_supp_v1_e1_all --seeds 12-30 --analyze-only --combine $D/e1_main,$D/e1_b,$D/e1_c,$D/e1_p1,$D/e1_p2,$D/e1_p3 >> $D/e1_main.log 2>&1
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" --out-dir $D/e1_sole --batch-id arxiv_supp_v1_e1_sole --seeds 12-20 --analyze-only --combine $D/e1_main,$D/e1_b,$D/e1_c >> $D/e1_main.log 2>&1
echo "alert experiment pooled" >> $D/e1_main.log
