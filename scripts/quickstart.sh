#!/usr/bin/env bash
# One-command centralized smoke path for Thaw.
#
# Builds the sim (release) and runs the scripted heuristic controller over the
# full team for a short, bounded episode: it launches thaw-sim, registers and
# drives both scientists through gather -> process -> deposit, and prints a
# RESULT_JSON summary. This is the fast way to confirm the benchmark works
# end to end without hand-writing a multi-client ZMQ agent.
#
# Usage: scripts/quickstart.sh [max_steps]
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

max_steps="${1:-40}"

echo "quickstart: building thaw-sim (release)..."
cargo build --release --bin thaw-sim

echo "quickstart: running the centralized heuristic for ${max_steps} action steps..."
exec python3 tools/baselines/heuristic_agent.py \
    --config route_phased \
    --tick-rate 60 \
    --no-realtime \
    --synchronous \
    --max-steps "${max_steps}" \
    --seed 0
