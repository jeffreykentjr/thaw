#!/bin/bash
# Supplementary arXiv experiments E4 and E2 (paper/arxiv/docs/supplementary_experiments.md,
# "A shared launch wrapper"). One ledger-wide cap of 110 USD on
# rebuttal/runs/arxiv_supplementary_20260928/spend.jsonl for every block.
# usage: launch_block.sh BLOCK FAMILY CONDITIONS SEEDS ESTIMATE_USD [runner flags...]
#   ESTIMATE_USD is the per-scientist cost floor (--episode-cost-estimate-usd).
#   Later flags override the defaults (argparse keeps the last value).
set -u
cd "$(dirname "$0")/../../.."
BLOCK=$1; FAMILY=$2; CONDITIONS=$3; SEEDS=$4; ESTIMATE=$5; shift 5
OUT=rebuttal/runs/arxiv_supplementary_20260928/$BLOCK
mkdir -p "$OUT"
export THAW_AWS_PROFILE=AdminAccess-ACCOUNT_ID THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
args=(
  --out-dir "$OUT" --batch-id "arxiv_supplementary_20260928_$BLOCK"
  --registration none --family "$FAMILY" --architecture per-agent
  --llm-controllers luna6m --llm-reasoning-effort medium
  --llm-context-budget 40000 --llm-condition-header off
  --conditions "$CONDITIONS" --seeds "$SEEDS"
  --max-spend-usd 110 --spend-ledger rebuttal/runs/arxiv_supplementary_20260928/spend.jsonl
  --episode-cost-estimate-usd "$ESTIMATE" --max-attempts 4
  --sim-binary target/release/thaw-sim --allow-unpushed
  "$@"
)
echo "$(date -u +%FT%TZ) start $BLOCK: ${args[*]}" >> "$OUT/launch.log"
.venv/bin/python tools/experiments/run_level_matrix.py "${args[@]}" >> "$OUT/runner.log" 2>&1
rc=$?
echo "$(date -u +%FT%TZ) end $BLOCK rc=$rc" >> "$OUT/launch.log"
exit $rc
