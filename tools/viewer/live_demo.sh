#!/usr/bin/env bash
# Live spectator demo: the scripted heuristic plays an episode while
# thaw-viewer follows it over the WebSocket bridge.
#
#   tools/viewer/live_demo.sh                 # realtime, latstress_1x, seed 42
#   MODE=sync tools/viewer/live_demo.sh       # as fast as the heuristic steps
#   VIEWER=1 tools/viewer/live_demo.sh        # also launch the native viewer
#   RECORD=run.thawrec tools/viewer/live_demo.sh   # and record the stream
#
# Environment:
#   CONFIG (latstress_1x)   episode config name under episodes/
#   CONTROLLER (heuristic)  heuristic, or chatty: the same heuristic plus a
#                           team message per trip (tools/viewer/chatty_heuristic.py)
#   SEED (42)               episode seed
#   MODE (realtime)         realtime: the sim runs at TICK_RATE ticks/s and
#                           the heuristic acts asynchronously;
#                           sync: manual-step, one heuristic step per tick
#   TICK_RATE (60)          sim tick rate in realtime mode
#   EVERY (1)               publish a spectator frame every N ticks
#   SPECTATE_PORT (9110)    sim spectate PUB port (fixed: the bridge starts
#                           before the sim; runners with parallel sims write
#                           {spectate_port} in THAW_SIM_EXTRA_ARGS instead,
#                           see thaw-viewer/README.md)
#   WS_PORT (9111)          bridge WebSocket port
#   PYTHON                  Python with pyzmq and msgpack (default: .venv)
#   VIEWER (0)              1 starts the native viewer against the bridge
#   RECORD                  path of a .thawrec to record alongside
#   START_DELAY (3)         seconds between the bridge start and the episode,
#                           time to open a viewer before the first tick
#
# The script builds the sim and the bridge (release), starts the bridge,
# prints the viewer commands, runs the episode and stops the bridge when
# the heuristic finishes.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CONFIG="${CONFIG:-latstress_1x}"
CONTROLLER="${CONTROLLER:-heuristic}"
SEED="${SEED:-42}"
MODE="${MODE:-realtime}"
TICK_RATE="${TICK_RATE:-60}"
EVERY="${EVERY:-1}"
SPECTATE_PORT="${SPECTATE_PORT:-9110}"
WS_PORT="${WS_PORT:-9111}"
VIEWER="${VIEWER:-0}"
RECORD="${RECORD:-}"
START_DELAY="${START_DELAY:-3}"
if [[ -z "${PYTHON:-}" ]]; then
    if [[ -x "$ROOT/.venv/bin/python" ]]; then
        PYTHON="$ROOT/.venv/bin/python"
    else
        PYTHON="python3"
    fi
fi

SPECTATE="tcp://127.0.0.1:$SPECTATE_PORT"
WS="ws://127.0.0.1:$WS_PORT"

echo "== building thaw-sim and thaw-bridge (release)"
(cd "$ROOT" && cargo build --release -p thaw-sim -p thaw-bridge)

PIDS=()
cleanup() {
    for pid in "${PIDS[@]}"; do
        kill "$pid" 2>/dev/null || true
    done
}
trap cleanup EXIT INT TERM

echo "== starting thaw-bridge: $SPECTATE -> $WS"
"$ROOT/target/release/thaw-bridge" --spectate "$SPECTATE" --listen "127.0.0.1:$WS_PORT" &
PIDS+=($!)

RECORDER_PID=""
if [[ -n "$RECORD" ]]; then
    "$PYTHON" "$ROOT/tools/viewer/record_spectator.py" "$SPECTATE" -o "$RECORD" \
        --idle-timeout 30 &
    RECORDER_PID=$!
    PIDS+=("$RECORDER_PID")
fi

cat <<EOF

== watch it
native:  (cd $ROOT/thaw-viewer && cargo run --release -- --live $WS)
web:     (cd $ROOT/thaw-viewer && trunk serve)
         then open http://127.0.0.1:8080/?live=$WS

EOF

if [[ "$VIEWER" == "1" ]]; then
    (cd "$ROOT/thaw-viewer" && cargo build --release)
    "$ROOT/thaw-viewer/target/release/thaw-viewer" --live "$WS" &
    PIDS+=($!)
fi

sleep "$START_DELAY"

HEURISTIC_ARGS=(--config "$CONFIG" --seed "$SEED")
case "$MODE" in
    realtime) HEURISTIC_ARGS+=(--tick-rate "$TICK_RATE") ;;
    sync) HEURISTIC_ARGS+=(--synchronous --no-realtime --action-interval-ticks 1) ;;
    *) echo "MODE must be realtime or sync" >&2; exit 2 ;;
esac

case "$CONTROLLER" in
    heuristic) AGENT=tools/baselines/heuristic_agent.py ;;
    chatty) AGENT=tools/viewer/chatty_heuristic.py ;;
    *) echo "CONTROLLER must be heuristic or chatty" >&2; exit 2 ;;
esac

echo "== running the $CONTROLLER controller on $CONFIG (seed $SEED, $MODE)"
cd "$ROOT"
THAW_SIM_BINARY="$ROOT/target/release/thaw-sim" \
THAW_METRICS_PATH="${THAW_METRICS_PATH:-/tmp/thaw-live-demo-metrics.bin}" \
THAW_SIM_EXTRA_ARGS="--zmq-spectate $SPECTATE --spectate-name $CONFIG --spectate-every $EVERY" \
    "$PYTHON" "$AGENT" "${HEURISTIC_ARGS[@]}" | grep -E "^RESULT_JSON" || true

# Give the bridge and any viewer a moment to deliver the end message, and
# the recorder time to see it and close its file.
sleep 2
if [[ -n "$RECORDER_PID" ]]; then
    for _ in $(seq 1 50); do
        kill -0 "$RECORDER_PID" 2>/dev/null || break
        sleep 0.2
    done
fi
echo "== done"
