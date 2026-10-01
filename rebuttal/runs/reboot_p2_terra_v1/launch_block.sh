#!/bin/bash
# One P2 Amendment 4 (Terra) block: run_level_matrix.py into its own out-dir under this
# batch, with the phase B instrument (Amendment 1 of docs/reboot/p2_design.md):
# per-agent unless overridden, GPT-5.6 on Mantle, 40,000-token compaction
# budget unless overridden, ledger-wide cap 300 USD on reboot_p2_spend.jsonl.
#
# usage: launch_block.sh BLOCK FAMILY CONDITIONS SEEDS ESTIMATE_USD [extra runner flags...]
#   ESTIMATE_USD is the per-scientist cost floor (--episode-cost-estimate-usd).
#   Extra flags follow the defaults and can add arms, hints, seats, workers,
#   --architecture, --llm-controllers or --llm-context-budget (last one wins).
set -u
cd "$(dirname "$0")/../../.."
BLOCK=$1; FAMILY=$2; CONDITIONS=$3; SEEDS=$4; ESTIMATE=$5; shift 5
OUT=rebuttal/runs/reboot_p2_terra_v1/$BLOCK
mkdir -p "$OUT"
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 AWS_REGION=us-east-2
args=(
  --out-dir "$OUT"
  --batch-id "reboot_p2_terra_v1_$BLOCK"
  --registration none --family "$FAMILY"
  --architecture per-agent
  --llm-controllers terra
  --llm-context-budget 40000
  --conditions "$CONDITIONS" --seeds "$SEEDS"
  --max-spend-usd 300 --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl
  --episode-cost-estimate-usd "$ESTIMATE"
  --sim-binary target/release/thaw-sim --allow-unpushed
  "$@"
)
echo "$(date -u +%FT%TZ) start $BLOCK: ${args[*]}" >> "$OUT/launch.log"
.venv/bin/python tools/experiments/run_level_matrix.py "${args[@]}" >> "$OUT/runner.log" 2>&1
rc=$?
echo "$(date -u +%FT%TZ) end $BLOCK rc=$rc" >> "$OUT/launch.log"
exit $rc
