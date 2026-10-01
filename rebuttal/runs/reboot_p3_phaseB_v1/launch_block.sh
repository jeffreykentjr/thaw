#!/bin/bash
# One P3 phase B block: run_level_matrix.py into its own out-dir under this
# batch, with the P3 phase B instrument (docs/reboot/p3_design.md sections 8,
# 10, 19 and 20): per agent, full vision unless the config is fogged,
# assigned16 (per-scientist K = 16), paused clock, stateless conversation,
# explicit cache, 40,000-token compaction budget, division hint off,
# condition header off, wake on threat at its fauna default (on). GPT-5.6 on
# Mantle us-east-2; GPT-6 (luna6m, solm) on Mantle us-east-1 by controller.
# One ledger-wide cap: 270 USD on rebuttal/runs/reboot_p3_spend.jsonl.
#
# usage: launch_block.sh BLOCK CONTROLLER EFFORT CONDITIONS SEEDS ESTIMATE_USD [extra runner flags...]
#   EFFORT is the reasoning effort (GPT-5.6 Luna: low; GPT-6: medium, never low).
#   ESTIMATE_USD is the per-scientist cost floor (--episode-cost-estimate-usd).
#   Extra flags follow the defaults (for example --messaging on).
#   P3_OUT_ROOT and P3_LEDGER override the out-dir root and the ledger, for
#   fake-provider checks only.
set -u
cd "$(dirname "$0")/../../.."
BLOCK=$1; CONTROLLER=$2; EFFORT=$3; CONDITIONS=$4; SEEDS=$5; ESTIMATE=$6; shift 6
if [ "$EFFORT" = low ] && [ "$CONTROLLER" != luna ]; then
  echo "refused: GPT-6 never runs at effort low (p3_design.md Amendment 3)" >&2
  exit 2
fi
ROOT=${P3_OUT_ROOT:-rebuttal/runs/reboot_p3_phaseB_v1}
LEDGER=${P3_LEDGER:-rebuttal/runs/reboot_p3_spend.jsonl}
OUT=$ROOT/$BLOCK
mkdir -p "$OUT"
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 AWS_REGION=us-east-2
args=(
  --out-dir "$OUT"
  --batch-id "reboot_p3_phaseB_v1_$BLOCK"
  --registration none --family fauna
  --architecture per-agent
  --llm-controllers "$CONTROLLER"
  --llm-reasoning-effort "$EFFORT"
  --llm-context-budget 40000
  --llm-assigned-latency-ticks 16
  --llm-division-hint off
  --llm-condition-header off
  --conditions "$CONDITIONS" --seeds "$SEEDS"
  --max-spend-usd 270 --spend-ledger "$LEDGER"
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
