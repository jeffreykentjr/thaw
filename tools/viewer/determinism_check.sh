#!/usr/bin/env bash
# Render the same captures more than once and require identical pixels.
# Usage: tools/viewer/determinism_check.sh BIN [OUTDIR]
#   Two runs of a 15 s follow clip, and three runs each of four stills: a
#   full-map still, a seat still, and the paper's Figure 5 captures (5a: the
#   repel fauna frame, art_repel.thawrec paused at tick 900 following
#   scientist 1 at zoom 1.7; 5b: the active human seat, seat 3244 with
#   --seat-play), both at 1920x1080 with --wait-frames 120 as the paper
#   captures them. Exits 1 and names the frames that differ. A frame
#   counts as different when more than TOLERANCE_PX RGB pixels differ in
#   a clip, or channel bytes in a still (default 16): the GPU can break a
#   depth tie on a single edge pixel either way.
#   In the clip a pixel differs only when a channel moves by more than
#   LEVEL_TOLERANCE levels (default 8). Bevy's bloom settles into one of two
#   states per process, about 1 run in 15, and in the other state the
#   brightest pixels (lit windows, glowing particles) come out 1 to 4
#   levels apart on some frames. The world and effect state was hashed
#   identical frame by frame in both states (2026-10-01, captures under
#   thaw-look-shared/captures/vfx/determinism), and with bloom off 40 runs
#   matched, so the clip tolerates that and still catches a real change.
#   Stills keep the decoded channel-byte comparison.
#   CAMERA=ego runs the first-person set instead (--camera ego): a 10 s
#   walking clip (art_thaw from tick 6180, scientist 1), a 10 s clip of
#   scientist 0 of art_pacing walking out, gathering and working at the
#   station (the hand and a teammate's cargo first come into view
#   mid-clip), and four stills (the
#   repel frame at tick 900, where a leviathan holds the eye's zone; the
#   fauna fixture at tick 2000; the seat at seq 3244; a world-only seat
#   still at tick 400, the dataset frame), and a still with a message arc
#   and its caption up (art_fog at tick 3250 from a fixed eye looking at
#   the recipient, intent.rs). CAMERA=all runs both sets.
set -euo pipefail

binary="$(realpath "$1")"
out="$(realpath -m "${2:-$(mktemp -d)}")"
mkdir -p "$out"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
python="${PYTHON:-$root/.venv/bin/python}"
if ! command -v "$python" >/dev/null 2>&1; then
    echo "Python not found: $python (set PYTHON to the repository virtual environment)" >&2
    exit 2
fi
python="$(realpath -s "$(command -v "$python")")"
export PYTHON="$python"
cd "$root/thaw-viewer"

camera="${CAMERA:-iso}"
case "$camera" in iso | ego | all) ;; *)
    echo "CAMERA must be iso, ego or all" >&2
    exit 2
    ;;
esac
seat=tests/seat_fixtures/session_fog_r60.jsonl
clip_size=(--screenshot-size 1280x720 --wait-frames 20 --clip-fps 30)
# name|viewer arguments
clips=()
stills=()
if [[ "$camera" != ego ]]; then
    clips+=("clip|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 1870 --camera follow --follow 0 --zoom 2.3 --clip-seconds 15")
    stills+=(
        "full|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera full --paused --wait-frames 30"
        "seat|--seat-capture $seat --at-seq 3244 --wait-frames 30"
        "fig5a|--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera follow --follow 1 --zoom 1.7 --paused --wait-frames 120"
        "fig5b|--seat-capture $seat --at-seq 3244 --seat-play --wait-frames 120"
    )
fi
if [[ "$camera" != iso ]]; then
    clips+=(
        "ego_clip|--frames tests/art_fixtures/art_thaw.thawrec --at-tick 6180 --camera ego --follow 1 --clip-seconds 10"
        "ego_work_clip|--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera ego --follow 0 --clip-seconds 10"
    )
    stills+=(
        "ego_repel|--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera ego --follow 1 --paused --wait-frames 120"
        "ego_fauna|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera ego --follow 0 --paused --wait-frames 60"
        "ego_seat|--seat-capture $seat --at-seq 3244 --camera ego --wait-frames 60"
        "ego_dataset|--seat-capture $seat --at-tick 400 --camera ego --world-only --wait-frames 60"
        "ego_arc|--frames tests/art_fixtures/art_fog.thawrec --at-tick 3250 --camera ego --follow 1 --ego-at 0.2564,0.6397,-5.7,6 --paused --wait-frames 60"
    )
fi
clip_names=()
clip_frames=()
for entry in "${clips[@]}"; do
    name="${entry%%|*}"
    clip_names+=("$name")
    read -r -a args <<<"${entry#*|}"
    seconds=0
    for ((i=0; i<${#args[@]}; i++)); do
        if [[ "${args[i]}" == --clip-seconds ]]; then
            seconds="${args[i+1]}"
        fi
    done
    clip_frames+=("$((seconds * 30))")
    for run in a b; do
        rm -f -- "$out/${name}_$run.rgba"
        "$binary" "${args[@]}" "${clip_size[@]}" --clip "$out/${name}_$run.rgba" \
            >"$out/${name}_$run.log" 2>&1
    done
done
names=()
for entry in "${stills[@]}"; do
    name="${entry%%|*}"
    names+=("$name")
    read -r -a args <<<"${entry#*|}"
    for run in 1 2 3; do
        rm -f -- "$out/${name}_$run.png"
        "$binary" "${args[@]}" --screenshot-size 1920x1080 --screenshot "$out/${name}_$run.png" \
            >"$out/${name}_$run.log" 2>&1
    done
done

failed=0
for ((i=0; i<${#clip_names[@]}; i++)); do
    name="${clip_names[i]}"
    if ! "$python" "$root/tools/viewer/capture_pixels.py" clip \
        --width 1280 --height 720 --frames "${clip_frames[i]}" \
        --tolerance-px "${TOLERANCE_PX:-16}" --level-tolerance "${LEVEL_TOLERANCE:-8}" \
        "$out/${name}_a.rgba" "$out/${name}_b.rgba"; then
        failed=1
    fi
done
for name in "${names[@]}"; do
    if ! "$python" "$root/tools/viewer/capture_pixels.py" still \
        --width 1920 --height 1080 --tolerance-bytes "${TOLERANCE_PX:-16}" \
        "$out/${name}_1.png" "$out/${name}_2.png" "$out/${name}_3.png"; then
        failed=1
    fi
done
exit "$failed"
