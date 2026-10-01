#!/usr/bin/env bash
# Candidate gameplay screenshots for the mechanics paper (a resource, not
# final figures). Renders from the committed viewer fixtures, so the set is
# reproducible:
#
#   docs/reboot/paper_shots/make_shots.sh [VIEWER_BIN]
#
# Output: PNGs beside this script, 1440x860 offscreen captures.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
OUT="$ROOT/docs/reboot/paper_shots"
BIN="${1:-$ROOT/thaw-viewer/target/release/thaw-viewer}"
FIX="$ROOT/thaw-viewer/tests/art_fixtures"
SEAT="$ROOT/thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl"

SHOTS=(
    # 01-04: the world in the default art look, full map
    "01_overview_fauna_flood_t2000|--frames $FIX/art_fauna.thawrec --at-tick 2000"
    "02_thaw_front_t6400|--frames $FIX/art_thaw.thawrec --at-tick 6400"
    "03_thaw_front_t9000|--frames $FIX/art_thaw.thawrec --at-tick 9000"
    "04_thaw_front_t11800|--frames $FIX/art_thaw.thawrec --at-tick 11800"
    # 05-08: joint action, leviathan repel
    "05_leviathan_arrives_t110|--frames $FIX/art_repel.thawrec --at-tick 110"
    "06_joint_repel_t140|--frames $FIX/art_repel.thawrec --at-tick 140"
    "07_stalker_t500|--frames $FIX/art_repel.thawrec --at-tick 500"
    "08_after_repel_t1310|--frames $FIX/art_repel.thawrec --at-tick 1310"
    # 09-12: fog of war and messages
    "09_fog_team_view_t3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog"
    "10_fog_focus_s0_messages_t3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog,messages --focus 0"
    "11_fog_focus_s1_t3600|--frames $FIX/art_fog.thawrec --at-tick 3600 --layers fog --focus 1"
    "12_fog_decisions_t3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog,messages,decisions"
    # 13-15: follow camera close-ups
    "13_follow_s0_repel_t140|--frames $FIX/art_repel.thawrec --at-tick 140 --camera follow --follow 0 --zoom 2.5"
    "14_follow_s0_fauna_t2000|--frames $FIX/art_fauna.thawrec --at-tick 2000 --camera follow --follow 0 --zoom 2.5"
    "15_follow_s1_station_t2000|--frames $FIX/art_fauna.thawrec --at-tick 2000 --camera follow --follow 1 --zoom 2"
    # 16-19: timeline markers and the analysis (classic) look
    "16_markers_world_fauna_t2000|--frames $FIX/art_fauna.thawrec --at-tick 2000 --markers world,fauna,scientists,messages"
    "17_classic_fauna_t2000|--frames $FIX/art_fauna.thawrec --at-tick 2000 --classic"
    "18_classic_thaw_t9000|--frames $FIX/art_thaw.thawrec --at-tick 9000 --classic"
    "19_classic_fog_messages_focus0_t3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog,messages --focus 0 --classic"
    # 20-23: the human seat, exactly what a scientist is shown
    "20_seat_start_t60|--seat-capture $SEAT --at-tick 60"
    "21_seat_running_t1500|--seat-capture $SEAT --at-tick 1500"
    "22_seat_your_turn_t3273|--seat-capture $SEAT --at-tick 3273"
    "23_seat_end_t6225|--seat-capture $SEAT --at-tick 6225"
)
cd "$ROOT/thaw-viewer"
for entry in "${SHOTS[@]}"; do
    name="${entry%%|*}"; args="${entry#*|}"
    # shellcheck disable=SC2086
    "$BIN" $args --screenshot "$OUT/$name.png" >/dev/null 2>&1 || echo "FAILED: $name"
done
ls "$OUT"/*.png | wc -l
