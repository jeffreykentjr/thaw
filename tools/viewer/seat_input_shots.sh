#!/usr/bin/env bash
# The seat input screenshots (HS-4b with the direct input of
# docs/reboot/human_seat_design.md section 20): the committed seat session
# fixture held at an open turn, with the controls on (--seat-play; a capture
# sends nothing) and scripted steps (--seat-keys, one a frame) putting the
# controls in a state. Every gesture sends at once, so the shots show what
# a click would send, what was just sent, the queue and the call log.
#
#   tools/viewer/seat_input_shots.sh BIN OUTDIR
#
# BIN is a thaw-viewer binary. Each shot holds still at its cut of the
# capture, and the steps are the same keys and clicks a person would use,
# so two runs of one build give identical files.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SESSION="$ROOT/thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl"

BIN="$1"
OUT="$2"
mkdir -p "$OUT"

# The seat's turn 135 at tick 3273: at Zone 1 with three xenoflora slots.
AT="--at-seq 3244"

# name|args|steps
SHOTS=(
    "seat_input_action_bar_3273|$AT|"
    "seat_input_move_target_3273|$AT --camera full|m 3"
    "seat_input_hover_move_3273|$AT|hover=4"
    "seat_input_sent_3273|$AT|zone=4"
    "seat_input_context_3273|$AT|here"
    "seat_input_composer_3273|$AT|c tab tab tab tab text=vent_at_zone_3,_heavy"
    "seat_input_claim_3273|$AT|c right"
    "seat_input_queue_3273|$AT --camera full|zone=4 shift+zone=0"
    "seat_input_log_3273|$AT|zone=4 shift+zone=0 h"
    "seat_input_wait_ticks_3273|$AT|t bksp bksp bksp 4 0"
)

for entry in "${SHOTS[@]}"; do
    IFS='|' read -r name args steps <<<"$entry"
    # shellcheck disable=SC2086
    (cd "$ROOT/thaw-viewer" && "$BIN" --seat-capture "$SESSION" $args --seat-play \
        --seat-keys "$steps" --screenshot "$OUT/$name.png" >/dev/null 2>&1) \
        || echo "FAILED: $name"
done
ls "$OUT"
