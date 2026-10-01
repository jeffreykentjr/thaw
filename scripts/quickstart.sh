#!/usr/bin/env bash
# One command from a clone to an episode you can watch.
#
#   scripts/quickstart.sh                 # build, play, record, print how to watch
#   VIEWER=1 scripts/quickstart.sh        # also open the native viewer, live
#   scripts/quickstart.sh --smoke [N]     # only the bounded smoke run (N steps)
#
# The default run builds thaw-sim and thaw-bridge (release) and plays one
# episode of the viewer fixture (episodes/test_viewer_fauna.toml: named
# zones, a thaw front, fauna and two floods) with the scripted heuristic,
# which also sends a team message at the start of each trip. It runs in
# real time at TICK_RATE ticks/s (about 30 s at the default 120) through
# tools/viewer/live_demo.sh, so the bridge serves it live while it plays,
# records the spectator stream, and prints the result and the commands to
# replay the recording in the native viewer or watch the next run on the web.
#
# --smoke keeps the older, faster check: the heuristic for N action steps
# (default 40) on route_phased, then a RESULT_JSON line. No bridge, no
# recording.
#
# Environment (default run):
#   CONFIG (test_viewer_fauna)  episode config under episodes/
#   CONTROLLER (chatty)         chatty or heuristic (no messages)
#   TICK_RATE (120)             sim ticks per second
#   OUT (target/quickstart)     where the recording and the result go
#   SHOT                        also save a native viewer screenshot of the
#                               recording at SHOT_TICK (default 1900) here;
#                               builds the viewer, which takes a few minutes
#                               the first time
#   VIEWER (0), SPECTATE_PORT (9110), WS_PORT (9111), PYTHON: as for
#                               tools/viewer/live_demo.sh
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

if [[ -z "${PYTHON:-}" ]]; then
    if [[ -x "$repo_root/.venv/bin/python" ]]; then
        PYTHON="$repo_root/.venv/bin/python"
    else
        PYTHON="python3"
    fi
fi
export PYTHON

if [[ "${1:-}" == "--smoke" ]]; then
    max_steps="${2:-40}"
    echo "quickstart: building thaw-sim (release)..."
    cargo build --release --bin thaw-sim
    echo "quickstart: running the centralized heuristic for ${max_steps} action steps..."
    exec "$PYTHON" tools/baselines/heuristic_agent.py \
        --config route_phased \
        --tick-rate 60 \
        --no-realtime \
        --synchronous \
        --max-steps "${max_steps}" \
        --seed 0
fi

if ! "$PYTHON" -c "import zmq, msgpack, toml" 2>/dev/null; then
    echo "quickstart: $PYTHON needs pyzmq, msgpack and toml:" >&2
    echo "    pip install pyzmq msgpack toml" >&2
    exit 1
fi

CONFIG="${CONFIG:-test_viewer_fauna}"
OUT="${OUT:-$repo_root/target/quickstart}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
REC="$OUT/$CONFIG.thawrec"
RESULT="$OUT/$CONFIG.result.json"
rm -f "$REC" "$RESULT"

CONFIG="$CONFIG" \
CONTROLLER="${CONTROLLER:-chatty}" \
TICK_RATE="${TICK_RATE:-120}" \
MODE=realtime \
RECORD="$REC" \
THAW_METRICS_PATH="$OUT/$CONFIG.metrics.bin" \
    tools/viewer/live_demo.sh | tee "$OUT/$CONFIG.log"

grep -E "^RESULT_JSON" "$OUT/$CONFIG.log" | tail -1 | sed 's/^RESULT_JSON: //' > "$RESULT" || true
if [[ ! -s "$RESULT" ]]; then
    echo "quickstart: the episode produced no RESULT_JSON; see $OUT/$CONFIG.log" >&2
    exit 1
fi
if [[ ! -s "$REC" ]]; then
    echo "quickstart: no recording at $REC" >&2
    exit 1
fi

"$PYTHON" - "$RESULT" "$REC" <<'EOF'
import json, os, sys
r = json.load(open(sys.argv[1]))
print()
print("== result")
print(f"config {r.get('config')}, seed {r.get('seed')}: {r.get('outcome')} "
      f"after {r.get('survival_ticks')} ticks, "
      f"{r.get('total_messages_sent', 0)} team messages")
print(f"recording: {sys.argv[2]} ({os.path.getsize(sys.argv[2]) / 1e6:.1f} MB)")
EOF

if [[ -n "${SHOT:-}" ]]; then
    echo "== screenshot of the recording at tick ${SHOT_TICK:-1900}"
    (cd thaw-viewer && cargo build --release)
    thaw-viewer/target/release/thaw-viewer --frames "$REC" \
        --at-tick "${SHOT_TICK:-1900}" --classic --screenshot "$SHOT"
    echo "saved $SHOT"
fi

cat <<EOF

== watch it
replay (native):  (cd $repo_root/thaw-viewer && cargo run --release -- --frames $REC)
live (native):    VIEWER=1 scripts/quickstart.sh
live (web):       (cd $repo_root/thaw-viewer && trunk serve), open
                  http://127.0.0.1:8080/?live=ws://127.0.0.1:${WS_PORT:-9111}
                  and run scripts/quickstart.sh again; the page reconnects
                  on its own and follows the new episode
EOF
