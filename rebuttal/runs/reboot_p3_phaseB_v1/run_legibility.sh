#!/bin/bash
# P3 legibility probes (p3_design.md section 10, entry condition 3: at most
# one wrong answer in each of 2 repetitions). One model on one set per call.
# Ledger-wide cap 270 USD on rebuttal/runs/reboot_p3_spend.jsonl.
#
# usage: run_legibility.sh LABEL MODEL_ID REGION EFFORT RESERVE_USD SET...
#   luna   openai.gpt-5.6-luna us-east-2 low
#   luna6m openai.gpt-6-luna   us-east-1 medium
#   solm   openai.gpt-6-sol    us-east-1 medium
set -u
cd "$(dirname "$0")/../../.."
LABEL=$1; MODEL=$2; REGION=$3; EFFORT=$4; RESERVE=$5; shift 5
OUT=rebuttal/runs/reboot_p3_phaseB_v1/b0_legibility
mkdir -p "$OUT"
for set in "$@"; do
  .venv/bin/python tools/experiments/legibility_probe.py --set "$set" \
    --provider mantle --model "$MODEL" --reasoning-effort "$EFFORT" \
    --aws-profile bedrock --aws-region "$REGION" \
    --repetitions 2 \
    --spend-ledger rebuttal/runs/reboot_p3_spend.jsonl \
    --batch-id "reboot_p3_phaseB_v1_b0_leg_${LABEL}_${set}" \
    --max-spend-usd 270 --reserve-usd "$RESERVE" \
    --out "$OUT/${LABEL}_${set}.json" \
    > "$OUT/${LABEL}_${set}.log" 2>&1
  echo "$LABEL $set exit=$? $(tail -1 "$OUT/${LABEL}_${set}.log")"
done
