#!/usr/bin/env bash
# The seat view's screenshots (HS-4a, docs/reboot/human_seat_design.md
# section 15): the committed seat session fixture played to a few points,
# in the art theme with the follow camera on the seat's scientist, plus one
# full-map shot of the seat's fog.
#
#   tools/viewer/seat_shots.sh BIN OUTDIR
#
# BIN is a thaw-viewer binary. Each shot holds still at its cut of the
# capture (--at-tick, or --at-seq to stop right after a turn opens), so two
# runs of one build give identical files.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SESSION="$ROOT/thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl"

BIN="$1"
OUT="$2"
mkdir -p "$OUT"

# name|args
SHOTS=(
    "seat_follow_start_60|--at-tick 60"
    "seat_follow_running_1500|--at-tick 1500"
    "seat_follow_your_turn_3273|--at-seq 3244"
    "seat_full_map_fog_3273|--at-seq 3244 --camera full"
    "seat_end_6225|"
)

for entry in "${SHOTS[@]}"; do
    name="${entry%%|*}"
    args="${entry#*|}"
    # shellcheck disable=SC2086
    (cd "$ROOT/thaw-viewer" && "$BIN" --seat-capture "$SESSION" $args \
        --screenshot "$OUT/$name.png" >/dev/null 2>&1) || echo "FAILED: $name"
done
ls "$OUT"
