#!/bin/bash
# P4 A3a legibility, one GPT-6 candidate per invocation, same $330 ledger.
# Usage: run_legibility.sh luna6m|solm
set -euo pipefail
cd "$(dirname "$0")/../../.."
label=$1
case "$label" in
  luna6m) model=openai.gpt-6-luna; reserve=0.50 ;;
  solm) model=openai.gpt-6-sol; reserve=2.00 ;;
  *) echo "refused: P4 legibility uses GPT-6 Luna or Sol only" >&2; exit 2 ;;
esac
out="rebuttal/runs/reboot_p4_phaseB_v1/b0_legibility"
mkdir -p "$out"
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
.venv/bin/python tools/experiments/legibility_probe.py \
  --set corruption --config corrm3_1x \
  --provider mantle --model "$model" --reasoning-effort medium \
  --aws-profile bedrock --aws-region us-east-1 \
  --repetitions 2 --spend-ledger rebuttal/runs/reboot_p4_spend.jsonl \
  --batch-id "reboot_p4_phaseB_v1_b0_leg_${label}_corruption" \
  --max-spend-usd 330 --reserve-usd "$reserve" \
  --out "$out/${label}_corruption.json" \
  > "$out/${label}_corruption.log" 2>&1
