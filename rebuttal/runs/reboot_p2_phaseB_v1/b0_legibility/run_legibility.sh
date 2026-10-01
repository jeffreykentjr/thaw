#!/bin/bash
# P2 phase B, B0 legibility: four P2 sets, both hint settings, Luna and Terra,
# 2 repetitions each (p2_design.md section 7 and Amendment 1, item 5).
# Ledger-wide cap 300 USD on rebuttal/runs/reboot_p2_spend.jsonl.
cd "$(dirname "$0")/../../../.."
OUT=rebuttal/runs/reboot_p2_phaseB_v1/b0_legibility
export THAW_AWS_PROFILE=bedrock AWS_REGION=us-east-2
for model in luna terra; do
  if [ "$model" = luna ]; then mid=openai.gpt-5.6-luna; reserve=0.5; else mid=openai.gpt-5.6-terra; reserve=3.0; fi
  for hint in off on; do
    for set in depletion thaw spec scale; do
      .venv/bin/python tools/experiments/legibility_probe.py --set "$set" \
        --division-hint "$hint" --provider mantle --model "$mid" \
        --aws-profile bedrock --aws-region us-east-2 \
        --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl \
        --batch-id "reboot_p2_phaseB_v1_b0_leg_hint${hint}" \
        --max-spend-usd 300 --reserve-usd "$reserve" \
        --out "$OUT/${model}_${set}_hint${hint}.json" \
        > "$OUT/${model}_${set}_hint${hint}.log" 2>&1
      echo "$model $set hint=$hint exit=$? $(tail -1 "$OUT/${model}_${set}_hint${hint}.log")"
    done
  done
done
echo ALL-DONE
