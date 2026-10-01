#!/bin/bash
# One block of the GPT-6 debug probes (docs/reboot/gpt6_debug.md): the P1 gate
# arm (fog_r60_1x, per-agent, two scientists, messaging on with wake on
# message, assigned16, division hint on as in the P1 references) at a
# 40,000-token budget with the condition header off. Ledger-wide cap 40 USD
# on reboot_gpt6_debug_spend.jsonl.
#
# usage: launch_block.sh BLOCK CONTROLLER SEEDS ESTIMATE_USD [extra runner flags...]
#   ESTIMATE_USD is the per-scientist cost floor (--episode-cost-estimate-usd).
#   Extra flags follow the defaults (for example --llm-reasoning-effort medium
#   or --llm-max-steps for a smoke).
set -u
cd "$(dirname "$0")/../../.."
BLOCK=$1; CONTROLLER=$2; SEEDS=$3; ESTIMATE=$4; shift 4
OUT=rebuttal/runs/reboot_gpt6_debug_v1/$BLOCK
mkdir -p "$OUT"
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 AWS_REGION=us-east-2
args=(
  --out-dir "$OUT"
  --batch-id "reboot_gpt6_debug_v1_$BLOCK"
  --registration none --family fog
  --architecture per-agent
  --llm-assigned-latency-ticks 16 --messaging on
  --llm-controllers "$CONTROLLER"
  --llm-context-budget 40000
  --llm-condition-header off
  --conditions "${CONTROLLER}_FOGR60_assigned16_peragentmsgnocond" --seeds "$SEEDS"
  --max-spend-usd 40 --spend-ledger rebuttal/runs/reboot_gpt6_debug_spend.jsonl
  --episode-cost-estimate-usd "$ESTIMATE"
  --max-attempts 4
  --sim-binary target/release/thaw-sim --allow-unpushed
  "$@"
)
echo "$(date -u +%FT%TZ) start $BLOCK: ${args[*]}" >> "$OUT/launch.log"
.venv/bin/python tools/experiments/run_level_matrix.py "${args[@]}" >> "$OUT/runner.log" 2>&1
rc=$?
echo "$(date -u +%FT%TZ) end $BLOCK rc=$rc" >> "$OUT/launch.log"
exit $rc
