#!/bin/bash
# P2 Amendment 2: legibility rerun on the fixed rules text. Luna on the
# depletion and scale sets at both hint settings; Terra on scale, hint off.
# Ledger-wide cap 300 USD on rebuttal/runs/reboot_p2_spend.jsonl.
cd "$(dirname "$0")/../../../.."
OUT=rebuttal/runs/reboot_p2_phaseB_v1/b0_legibility_v2
run() {
  model=$1; mid=$2; reserve=$3; set=$4; hint=$5
  .venv/bin/python tools/experiments/legibility_probe.py --set "$set" \
    --division-hint "$hint" --provider mantle --model "$mid" \
    --aws-profile bedrock --aws-region us-east-2 \
    --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl \
    --batch-id "reboot_p2_phaseB_v1_b0_leg2_hint${hint}" \
    --max-spend-usd 300 --reserve-usd "$reserve" \
    --out "$OUT/${model}_${set}_hint${hint}.json" \
    > "$OUT/${model}_${set}_hint${hint}.log" 2>&1
  echo "$model $set hint=$hint exit=$? $(tail -1 "$OUT/${model}_${set}_hint${hint}.log")"
}
for hint in off on; do
  for set in depletion scale; do
    run luna openai.gpt-5.6-luna 0.5 "$set" "$hint"
  done
done
run terra openai.gpt-5.6-terra 3.0 scale off
echo ALL-DONE
