#!/usr/bin/env bash
# Screenshots of the seat's storage, handoff and team board keys: a seat
# capture from tools/seat/board_actions.py (seat_capture.jsonl in its session
# directory) held at an open turn, with the controls on (--seat-play; a
# capture sends nothing) and scripted steps putting them in a state, as
# tools/viewer/seat_input_shots.sh does for the standing commands.
#
#   tools/seat/board_shots.sh BIN CAPTURE OUTDIR
#
# BIN is a thaw-viewer binary. The cuts are the scripted session's turns
# (board_actions.BoardBrain): the note unclaimed at tick 3, claimed at tick
# 5, cargo and a teammate in reach at tick 11, at the station with cargo at
# tick 285 and with the cache full at tick 287. Each cut is the message that
# opens the turn at that tick, looked up in the capture, since the sequence
# numbers shift with the session's pings.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

BIN="$1"
SESSION="$(realpath "$2")"
OUT="$3"
mkdir -p "$OUT"

# The sequence number of the message that opens the turn at a tick.
turn_seq() {
    "${PYTHON:-python3}" - "$SESSION" "$1" <<'PY'
import json
import sys

for line in open(sys.argv[1]):
    message = json.loads(line)
    if message.get("type") == "turn" and message.get("tick") == int(sys.argv[2]):
        print(message["seq"])
        break
else:
    sys.exit(f"no turn opens at tick {sys.argv[2]}")
PY
}

# name|tick|steps
SHOTS=(
    "board_keys_note_claim_share_t3|3|"
    "board_key_hover_share_t3|3|hoverkey=share"
    "board_claim_picker_t3|3|/"
    "board_share_picker_t3|3|;"
    "board_note_card_t3|3|n text=ore_at_the_ridge,_two_loads"
    "board_note_sent_t3|3|n text=ore_at_the_ridge enter"
    "board_release_picker_t5|5|\\"
    "board_give_picker_t11|11|u"
    "board_give_sent_t11|11|u 1"
    "board_keys_store_t285|285|"
    "board_store_sent_t285|285|s"
    "board_keys_take_t287|287|"
    "board_actions_here_t287|287|here"
)

for entry in "${SHOTS[@]}"; do
    IFS='|' read -r name tick steps <<<"$entry"
    seq="$(turn_seq "$tick")"
    (cd "$ROOT/thaw-viewer" && "$BIN" --seat-capture "$SESSION" --at-seq "$seq" --seat-play \
        --seat-keys "$steps" --screenshot "$OUT/$name.png" >/dev/null 2>&1) \
        || echo "FAILED: $name"
done
ls "$OUT"
