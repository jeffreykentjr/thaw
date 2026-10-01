#!/bin/bash
# E5 rule checks (legibility) for GPT-6 Luna at medium effort, on the
# four-scientist configs. PAID: each set makes 2 repetitions of model calls.
# Prepared on 2026-09-28 and not run (docs/reboot/four_scientist_setup.md).
# Same ledger and ledger-wide cap as every supplementary block.
#
# usage: run_legibility_e5.sh [SET:CONFIG ...]
#   default: scale:scalem4_1x joint:levm4_1x channel:foglev4_1x corruption:corrm4quiet_1x
# The pass rule is legibility_probe.py's own (at most one wrong answer in
# each of 2 repetitions). A failed set drops its cells from the E5 launch.
set -u
cd "$(dirname "$0")/../../../.."
OUT=rebuttal/runs/arxiv_supp_v1/e5_legibility
mkdir -p "$OUT"
export THAW_AWS_PROFILE=AdminAccess-ACCOUNT_ID THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
PAIRS=("$@")
[ ${#PAIRS[@]} -eq 0 ] && PAIRS=(scale:scalem4_1x joint:levm4_1x channel:foglev4_1x corruption:corrm4quiet_1x)
for pair in "${PAIRS[@]}"; do
  set_name=${pair%%:*}; config=${pair#*:}
  .venv/bin/python tools/experiments/legibility_probe.py --set "$set_name" --config "$config" \
    --division-hint off --provider mantle --model openai.gpt-6-luna \
    --reasoning-effort medium --aws-profile bedrock --aws-region us-east-1 \
    --repetitions 2 --spend-ledger rebuttal/runs/arxiv_supp_v1/e5_spend.jsonl \
    --batch-id "arxiv_supp_v1_e5_leg_${set_name}_${config}" --max-spend-usd 60 --reserve-usd 0.5 \
    --out "$OUT/luna6m_${set_name}_${config}.json" \
    > "$OUT/luna6m_${set_name}_${config}.log" 2>&1
  echo "$set_name $config exit=$? $(tail -1 "$OUT/luna6m_${set_name}_${config}.log")"
done
