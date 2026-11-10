#!/usr/bin/env bash
# Record the art fixtures (docs/reboot/art_design.md section 5) and trim
# them into thaw-viewer/tests/art_fixtures/. Free: the scripted heuristic,
# synchronous, one action per tick, seed 1. No model calls.
#
#   tools/viewer/record_art_fixtures.sh            # all fixtures
#   WORK=/tmp/art_rec tools/viewer/record_art_fixtures.sh
#
# Environment:
#   WORK      where the full recordings go (default: a temp dir). The fog
#             run's full stride-1 recording is also the 18000-tick
#             performance recording (art_design.md section 5).
#   PYTHON    Python with pyzmq and msgpack (default: .venv/bin/python)
#   SIM       thaw-sim binary (default: target/release/thaw-sim, built here)
#   ONLY      record only this fixture: fauna, thaw, fog, repel, pacing,
#             pacing3, quake, worldstate, pollution, floodroute, corruption,
#             seatweather, deplete, scalem4
#
# Outputs (committed, each under 3 MB):
#   art_fauna.thawrec     test_viewer_fauna, ticks 0..3096 every 4: thaw,
#                         floods, fauna
#   art_thaw.thawrec      thaw_econ133_1x, ticks 6000..12000 every 16: the front
#   art_fog.thawrec       heuristic_comms_FOGR60_k16, ticks 2800..4000 every 2:
#                         fog views and messages
#   art_repel.thawrec     test_viewer_repel, ticks 0..1340 every 2: leviathans
#                         (repelled and departing), stalkers, a grazer
#   art_pacing.thawrec    test_viewer_pacing, a window every 2 ticks: actions
#                         at 1x durations, for the viewer's action beats
#   art_pacing3.thawrec   test_viewer_pacing3, the same with three scientists
#                         (ticks 300..1500 every 2), so the third suit (the
#                         biologist, S2) is on screen
#   art_quake.thawrec     quake_repair_dev to tick 900 with scientist 0 walked
#                         into the quake's zone (tools/viewer/quake_demo.py):
#                         the quake at tick 570, for the rubble
#   art_worldstate.thawrec  route_storm_dev with scheduled events and three
#                         scripted scientists (tools/viewer/worldstate_demo.py),
#                         ticks 1..1200 every 2: a route storm, a cold snap,
#                         pollution from a vent that spreads and is cleaned,
#                         a flood that rises and recedes, a relay built,
#                         damaged by a quake and repaired, a corrupted and
#                         quarantined scientist, and the station's heat failing
#   art_pollution_cleanup.thawrec  pollution_cleanup_event_dev, all 30 ticks:
#                         a vent gather raises pollution in the outpost zone
#                         and the scheduled cleanup event at tick 8 lowers it
#                         (the level also falls with no event at ticks 11
#                         and 25, which must draw no cleanup beat)
#   art_flood_route.thawrec  flood_route_supply_dev, ticks 1..600 every 2:
#                         the flood closes route 0 at tick 120 while the
#                         scientist hauls ore around it
#   art_corruption.thawrec  corr_quarantine_power_dev, ticks 4200..7200 every
#                         8: scientist 1 goes from mimic to sabotage (4278)
#                         to assimilated (6678), spoiled deposits, and the
#                         station's power failing at 7126
#   ../seat_fixtures/session_weather.jsonl  a human-seat session (the seat
#                         bot beside a scripted teammate) on route_storm_dev
#                         with a cold snap over the station from tick 60 and
#                         over zone 2 from tick 200: weather in a seat view
# Also recorded for screenshots (not committed; large):
#   deplete_1x (plague and depletion), scalem4_1x (four scientists).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="$ROOT/thaw-viewer/tests/art_fixtures"
WORK="${WORK:-$(mktemp -d -t thaw_art_rec)}"
ONLY="${ONLY:-}"
if [[ -z "${PYTHON:-}" ]]; then
    PYTHON="$ROOT/.venv/bin/python"
fi
if [[ -z "${SIM:-}" ]]; then
    (cd "$ROOT" && cargo build --release -p thaw-sim)
    SIM="$ROOT/target/release/thaw-sim"
fi
mkdir -p "$OUT" "$WORK"

free_port() {
    "$PYTHON" -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])'
}

# record CONFIG NAME: run the heuristic on CONFIG with the spectator stream
# recorded to $WORK/NAME.thawrec at stride 1.
record() {
    local config="$1" name="$2" port
    port="$(free_port)"
    "$PYTHON" "$ROOT/tools/viewer/record_spectator.py" "tcp://127.0.0.1:$port" \
        -o "$WORK/$name.thawrec" --idle-timeout 30 &
    local rec=$!
    sleep 1
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" \
        THAW_METRICS_PATH="$WORK/$name.metrics.bin" \
        THAW_SIM_EXTRA_ARGS="--zmq-spectate tcp://127.0.0.1:$port --spectate-name $config --spectate-every 1" \
        "$PYTHON" tools/baselines/heuristic_agent.py --config "$config" --seed 1 \
        --synchronous --no-realtime --action-interval-ticks 1 >/dev/null)
    wait "$rec"
}

want() { [[ -z "$ONLY" || "$ONLY" == "$1" ]]; }

if want fauna; then
    record test_viewer_fauna fauna
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/fauna.thawrec" \
        "$OUT/art_fauna.thawrec" --every 4
fi
if want thaw; then
    record thaw_econ133_1x thaw
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/thaw.thawrec" \
        "$OUT/art_thaw.thawrec" --from 6000 --to 12000 --every 16
fi
if want fog; then
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" "$PYTHON" tools/viewer/record_cell.py \
        --cell heuristic_comms_FOGR60_k16 --seed 1 --out-dir "$WORK/fog" \
        --family fog --scripted-k-grid 16 --no-sidecar)
    rec="$(ls "$WORK"/fog/*/recordings/*.thawrec | head -1)"
    cp "$rec" "$WORK/fog.thawrec"
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/fog.thawrec" \
        "$OUT/art_fog.thawrec" --from 2800 --to 4000 --every 2
fi
if want repel; then
    # A scripted driver instead of the heuristic, which neither repels
    # together nor stands still where a stalker lurks.
    port="$(free_port)"
    "$PYTHON" "$ROOT/tools/viewer/record_spectator.py" "tcp://127.0.0.1:$port" \
        -o "$WORK/repel.thawrec" --idle-timeout 30 &
    rec=$!
    sleep 1
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" \
        THAW_SIM_EXTRA_ARGS="--zmq-spectate tcp://127.0.0.1:$port --spectate-name test_viewer_repel --spectate-every 1" \
        "$PYTHON" tools/viewer/fauna_fixture_driver.py --until 1500 >/dev/null)
    wait "$rec"
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/repel.thawrec" \
        "$OUT/art_repel.thawrec" --to 1340 --every 2
fi
if want pacing; then
    record test_viewer_pacing pacing
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/pacing.thawrec" \
        "$OUT/art_pacing.thawrec" --from "${PACING_FROM:-0}" --to "${PACING_TO:-1500}" --every 2
fi
if want pacing3; then
    record test_viewer_pacing3 pacing3
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/pacing3.thawrec" \
        "$OUT/art_pacing3.thawrec" --from 300 --to 1500 --every 2
fi
if want quake; then
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" "$PYTHON" tools/viewer/quake_demo.py \
        --out "$OUT/art_quake.thawrec")
fi
if want worldstate; then
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" "$PYTHON" tools/viewer/worldstate_demo.py \
        --out "$WORK/worldstate.thawrec")
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/worldstate.thawrec" \
        "$OUT/art_worldstate.thawrec" --to 1200 --every 2
fi
if want pollution; then
    record pollution_cleanup_event_dev pollution
    cp "$WORK/pollution.thawrec" "$OUT/art_pollution_cleanup.thawrec"
fi
if want floodroute; then
    record flood_route_supply_dev floodroute
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/floodroute.thawrec" \
        "$OUT/art_flood_route.thawrec" --every 2
fi
if want corruption; then
    record corr_quarantine_power_dev corruption
    "$PYTHON" "$ROOT/tools/viewer/trim_recording.py" "$WORK/corruption.thawrec" \
        "$OUT/art_corruption.thawrec" --from 4200 --to 7200 --every 8
fi
if want seatweather; then
    # A seat session, not a spectator recording: the seat view draws weather
    # from the seat's own observations. The config is route_storm_dev plus
    # two cold snaps, written under a unique name and removed afterwards.
    config="zz_test_seatweather_$$"
    trap 'rm -f "$ROOT/episodes/$config.toml"' EXIT
    cp "$ROOT/episodes/route_storm_dev.toml" "$ROOT/episodes/$config.toml"
    cat >>"$ROOT/episodes/$config.toml" <<'TOML'

[weather]
[[weather.events]]
start_tick = 60
end_tick = 1100
zone_id = 0
energy_drain_per_tick = 0.02
comm_range_multiplier = 0.5

[[weather.events]]
start_tick = 200
end_tick = 900
zone_id = 2
energy_drain_per_tick = 0.02
comm_range_multiplier = 0.5
TOML
    (cd "$ROOT" && THAW_SIM_BINARY="$SIM" "$PYTHON" tools/baselines/llm_agent.py \
        --provider fake --model openai.gpt-5.6-fake --config "$config" --seed 1 \
        --synchronous --no-realtime --sync-tool-mode nonblocking \
        --architecture per-agent --fake-policy heuristic-mem --max-steps 120 \
        --per-agent-serial --messaging on --scripted-seat 1:heuristic-comms \
        --human-seat 0 --seat-bot heuristic-comms --seat-pace-tps 0 \
        --assigned-latency-ticks 16 --step-log "$WORK/seatweather.jsonl" >/dev/null)
    rm -f "$ROOT/episodes/$config.toml"
    trap - EXIT
    "$PYTHON" "$ROOT/tools/viewer/seat_session_fixture.py" \
        "$WORK/seatweather.jsonl.seat_io.jsonl" \
        "$ROOT/thaw-viewer/tests/seat_fixtures/session_weather.jsonl"
fi
if want deplete; then
    record deplete_1x deplete
fi
if want scalem4; then
    record scalem4_1x scalem4
fi
ls -l "$OUT"
echo "full recordings in $WORK"
