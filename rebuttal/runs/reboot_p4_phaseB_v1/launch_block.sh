#!/bin/bash
# P4 phase B: one metered GPT-6-only block. See README for the gate and arms.
# Usage: launch_block.sh BLOCK CONTROLLER CONDITIONS SEEDS PER_SEAT_ESTIMATE [extra flags]
set -euo pipefail
cd "$(dirname "$0")/../../.."
block=$1; controller=$2; conditions=$3; seeds=$4; estimate=$5; shift 5
if [[ "$controller" != "luna6m" && "$controller" != "solm" ]]; then
  echo "refused: P4 uses GPT-6 Luna or Sol at medium effort only" >&2
  exit 2
fi
out="rebuttal/runs/reboot_p4_phaseB_v1/$block"
mkdir -p "$out"
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
args=(
  --out-dir "$out" --batch-id "reboot_p4_phaseB_v1_$block"
  --registration none --family corruption --architecture per-agent
  --llm-controllers "$controller" --llm-reasoning-effort medium
  --llm-context-budget 40000 --llm-assigned-latency-ticks 24
  --llm-scripted-seat victim:heuristic
  --llm-division-hint off --llm-condition-header off
  --conditions "$conditions" --seeds "$seeds"
  --max-spend-usd 330 --spend-ledger rebuttal/runs/reboot_p4_spend.jsonl
  --episode-cost-estimate-usd "$estimate"
  --max-attempts 4 --sim-binary target/release/thaw-sim
  "$@"
)
printf '%s start %s: %s\n' "$(date -u +%FT%TZ)" "$block" "${args[*]}" >> "$out/launch.log"
.venv/bin/python tools/experiments/run_level_matrix.py "${args[@]}" >> "$out/runner.log" 2>&1
printf '%s end %s rc=0\n' "$(date -u +%FT%TZ)" "$block" >> "$out/launch.log"
# The runner writes SHA256SUMS before this wrapper's final log line, and its
# own final stdout can follow the checksum pass. Refresh only those two log
# entries after both files are closed; episode evidence hashes are unchanged.
if [[ -f "$out/SHA256SUMS" ]]; then
  .venv/bin/python - "$out" <<'PY'
import hashlib
import sys
from pathlib import Path

folder = Path(sys.argv[1])
sums = folder / "SHA256SUMS"
updated = []
for line in sums.read_text().splitlines():
    digest, sep, name = line.partition("  ")
    if sep and name in ("launch.log", "runner.log"):
        digest = hashlib.sha256((folder / name).read_bytes()).hexdigest()
    updated.append(f"{digest}  {name}" if sep else line)
sums.write_text("\n".join(updated) + "\n")
PY
fi
