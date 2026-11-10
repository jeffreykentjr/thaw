#!/usr/bin/env bash
# The look review set from one viewer binary, captured sequentially by default:
#
#   1080p frames at the fixed review cameras (full map and S0 follow of
#   art_fauna.thawrec at tick 2000, and the seat_1040 and seat_3244
#   restricted-seat frames of session_fog_r60.jsonl, exactly as
#   scene_review.sh takes them), each also scaled to 900 pixels and rendered
#   in a 900-pixel window (*_win900), a HUD state gallery from the seat
#   session, a 15-second 1080p follow clip at quarter speed (travel, Gather
#   and Process) as WebM with a frame strip and a 10 fps strip of the first
#   Gather, and one labeled contact sheet.
#
# Usage:
#   tools/viewer/shotset.sh BIN OUTDIR [--asset-override DIR] [--no-clip]
#       [--no-hud] [--jobs N] [--compare BEFORE_DIR [TARGET_DIR]] [--no-compare]
#   tools/viewer/shotset.sh - OUTDIR [--compare BEFORE_DIR [TARGET_DIR]]
#   (also [--framing-ref DIR]: the set whose framing.json the guard uses,
#   and [--web DIST]: load a `trunk build --release` DIST in headless
#   Chromium on the real GPU with web_check.py, both renderers, into
#   OUTDIR/web/, and fail the run on any failed request or page exception)
#
# With BIN given as "-" nothing is captured and OUTDIR must hold an earlier
# set. Every run writes compare_<target>.png per target frame: the BEFORE_DIR
# frame, this set's frame and the owner-approved target side by side
# (full, hud_full, follow_s0, seat_1040, seat_3244 and hud_seat; the HUD
# targets are painted over full and seat_3244), with stats_<target>.json
# from judge_stats.py (this frame as the candidate, BEFORE as the best).
# BEFORE_DIR defaults to the base captures of the look sprint and
# TARGET_DIR to the approved targets, both in $THAW_LOOK_SHARED (the
# team's shared output folder; see docs/reboot/VISUAL_PLAYBOOK.md).
#
# The art bible's measure_targets.py scores each world camera's HUD-free
# frame (<camera>_world.png) against its pass band (measure_<camera>.txt),
# leaving out the #0E141B HUD blocks of the targets; the hit counts label
# the contact sheet. framing.json holds each scientist's screen position
# per review camera, and a move over 20 px from the reference is flagged.
# It is taken from tools/viewer/art_bible/ with the targets in
# docs/reboot/art_shots/game_look_targets/, or from origin/main
# when this checkout does not have them yet.
#
# Frames need no warm-up flag: every capture waits until the world has
# loaded and its pipelines have compiled.

set -euo pipefail

usage() {
    awk '/^# Usage:/{on=1} on&&/^#$/{exit} on' "$0" | sed 's/^# \{0,1\}//' >&2
    exit 2
}

(( $# >= 2 )) || usage
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
python="${PYTHON:-$root/.venv/bin/python}"
[[ -x "$python" ]] || { echo "repository Python unavailable: $python" >&2; exit 1; }
bin_arg="$1"
if [[ "$bin_arg" != "-" ]]; then bin_arg="$(realpath "$bin_arg")"; fi
out="$(realpath -m "$2")"
shift 2
override=()
clip=1
hud=1
jobs=1
# Default beside the main checkout, also when run from a linked worktree.
common="$(git -C "$root" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)"
main="${common:+$(dirname "$common")}"; main="${main:-$root}"
shared="${THAW_LOOK_SHARED:-$main/../thaw-look-shared}"
framing_ref=""
web_dist=""
before="$shared/captures"
target="$shared/targets"
while (( $# )); do
    case "$1" in
        --asset-override) override=(--asset-override "$(realpath "$2")"); shift 2 ;;
        --no-clip) clip=0; shift ;;
        --no-hud) hud=0; shift ;;
        --jobs) jobs="$2"; shift 2 ;;
        --compare)
            before="$(realpath "$2")"
            target=""
            shift 2
            if (( $# )) && [[ "$1" != --* ]]; then
                target="$(realpath "$1")"
                shift
            fi
            ;;
        --no-compare) before=""; target=""; shift ;;
        --framing-ref) framing_ref="$(realpath "$2")"; shift 2 ;;
        --web) web_dist="$(realpath "$2")"; shift 2 ;;
        *) usage ;;
    esac
done

start=$(date +%s.%N)
mkdir -p "$out"
cd "$root/thaw-viewer"
rec=tests/art_fixtures/art_fauna.thawrec
seat=tests/seat_fixtures/session_fog_r60.jsonl
cameras=(full follow_s0 seat_1040 seat_3244)
font="$root/thaw-viewer/assets/fonts/ibm-plex-sans/IBMPlexSans-SemiBold.ttf"

# name|size|viewer args
shots=()
if [[ "$bin_arg" != "-" ]]; then
    binary="$(realpath "$bin_arg")"
    # *_world: the same camera and tick with the HUD hidden, which is what
    # the pass band measures; the HUD frames stay for the sheets.
    for size in 1920x1080 900x506 world; do
        suffix=""
        [[ "$size" == 900x506 ]] && suffix="_win900"
        if [[ "$size" == world ]]; then
            suffix="_world"
            size="1920x1080 --world-only"
        fi
        shots+=(
            "full$suffix|$size|--frames $rec --at-tick 2000 --camera full --paused"
            "follow_s0$suffix|$size|--frames $rec --at-tick 2000 --camera follow --follow 0 --zoom 2.3 --paused"
            "seat_1040$suffix|$size|--seat-capture $seat --at-seq 1040"
            "seat_3244$suffix|$size|--seat-capture $seat --at-seq 3244"
        )
    done
    # seat_3244 again, HUD hidden, with the rig mirrored (key from the screen
    # right, as its target was painted): the pass band scores its
    # sun-dependent checks on this frame (measure_targets.py SUN_CHECKS).
    shots+=(
        "seat_3244_world_mirror|1920x1080 --world-only --sun-azimuth 100 --fill-azimuth 280|--seat-capture $seat --at-seq 3244"
    )
    # The biologist (S2, the third suit), which only art_pacing3.thawrec has:
    # processing at the camp (tick 400) and gathering at Moss Hollow (1480).
    # In the art set and the contact sheet, not the pass band.
    pacing3=tests/art_fixtures/art_pacing3.thawrec
    shots+=(
        "s2_camp|1920x1080|--frames $pacing3 --at-tick 400 --camera follow --follow 2 --zoom 2.3 --paused"
        "s2_moss|1920x1080|--frames $pacing3 --at-tick 1480 --camera follow --follow 2 --zoom 2.3 --paused"
    )
    if (( hud )); then
        # The seat HUD in the states seat_shots.sh and seat_input_shots.sh
        # show: start, a running turn, an open turn with the controls, a
        # hovered move, the composer, the queue on the full map, the call log
        # and the end screen.
        at="--seat-capture $seat --at-seq 3244 --seat-play"
        shots+=(
            "hud_start|1920x1080|--seat-capture $seat --at-tick 60"
            "hud_running|1920x1080|--seat-capture $seat --at-tick 1500"
            "hud_turn|1920x1080|$at"
            "hud_hover_move|1920x1080|$at --seat-keys hoverkey=move"
            "hud_composer|1920x1080|$at --seat-keys c~tab~tab~tab~tab~text=vent_at_zone_3,_heavy"
            "hud_queue|1920x1080|$at --camera full --seat-keys zone=4~shift+zone=0"
            "hud_log|1920x1080|$at --seat-keys zone=4~shift+zone=0~h"
            "hud_end|1920x1080|--seat-capture $seat"
        )
    fi
fi

take() {
    local name="$1" size="$2" args="$3"
    local steps=()
    # --seat-keys takes one argument of space-separated steps; the table
    # writes the spaces as tildes.
    if [[ "$args" == *"--seat-keys "* ]]; then
        steps=(--seat-keys "$(sed 's/.*--seat-keys \([^ ]*\).*/\1/; s/~/ /g' <<<"$args")")
        args="$(sed 's/ --seat-keys [^ ]*//' <<<"$args")"
    fi
    rm -f "$out/$name.png"
    # shellcheck disable=SC2086
    if ! "$binary" $args "${steps[@]}" "${override[@]}" --screenshot-size $size \
        --wait-frames 1 --screenshot "$out/$name.png" >"$out/$name.log" 2>&1; then
        echo "FAILED: $name (see $out/$name.log)" >&2
        return 1
    fi
    if [[ ! -s "$out/$name.png" ]]; then
        echo "MISSING: $name (see $out/$name.log)" >&2
        return 1
    fi
}

# record_clip NAME REC TICK SECONDS TICKS_PER_S: a follow clip of S0 as
# NAME.webm, NAME_frames/ (every 5th frame as lossless PNG), NAME_strip.png
# (one frame every 2.5 s), NAME_beat.png (the first 3 s at 10 fps, cropped
# to the middle of the map area, where the follow camera keeps S0 within its
# dead zone) and NAME.log (the camera and every scientist's screen position
# per frame). The viewer runs on a fixed 1/30 s clock (devtools.rs); the raw
# frames keep their order and count (no setpts, which drops frames here).
record_clip() {
    local name="$1" rec_file="$2" tick="$3" seconds="$4" speed="$5"
    local fifo="$out/.$name.fifo"
    local failed=0
    rm -f "$fifo"
    rm -f "$out/$name.webm" "$out/${name}_strip.png" "$out/${name}_beat.png"
    mkfifo "$fifo"
    mkdir -p "$out/${name}_frames"
    rm -f "$out/${name}_frames"/*.png
    # shellcheck disable=SC2016
    SVT_LOG=1 ffmpeg -loglevel error -xerror -y -f rawvideo -pix_fmt rgba -s 1920x1080 -r 30 -i "$fifo" \
        -filter_complex "[0:v]split=4[a][b][c][d];\
[b]select='not(mod(n\,75))',scale=640:-1,tile=6x1[s];\
[c]select='between(n\,0\,89)*not(mod(n\,3))',crop=960:600:340:219,scale=320:-1,tile=6x5[k];\
[d]select='not(mod(n\,5))'[f]" \
        -map "[a]" -fps_mode passthrough -c:v libsvtav1 -preset 8 -crf 20 -pix_fmt yuv420p "$out/$name.webm" \
        -map "[s]" -frames:v 1 -update 1 "$out/${name}_strip.png" \
        -map "[k]" -frames:v 1 -update 1 "$out/${name}_beat.png" \
        -map "[f]" -fps_mode passthrough -start_number 0 "$out/${name}_frames/f%03d.png" &
    local encoder=$!
    "$binary" --frames "$rec_file" --at-tick "$tick" --camera follow \
        --follow 0 --zoom 2.3 "${override[@]}" --screenshot-size 1920x1080 --wait-frames 20 \
        --clip "$fifo" --clip-seconds "$seconds" --clip-fps 30 --clip-speed "$speed" \
        >"$out/$name.log" 2>&1 || {
        echo "FAILED: $name (see $out/$name.log)" >&2
        failed=1
        kill "$encoder" 2>/dev/null || true
    }
    if ! wait "$encoder"; then
        echo "FAILED: $name encode" >&2
        failed=1
    fi
    for file in "$out/$name.webm" "$out/${name}_strip.png" "$out/${name}_beat.png"; do
        if [[ ! -s $file ]]; then failed=1; fi
    done
    if (( ! failed )); then
        local expected actual
        expected=$(awk -v seconds="$seconds" 'BEGIN { printf "%.0f", seconds * 30 }')
        if ! actual=$(ffprobe -v error -count_frames -select_streams v:0 \
            -show_entries stream=nb_read_frames -of default=noprint_wrappers=1:nokey=1 \
            "$out/$name.webm") || [[ "$actual" != "$expected" ]]; then
            echo "FAILED: $name encode has ${actual:-unknown} frames; expected $expected" >&2
            failed=1
        fi
    fi
    rm -f "$fifo"
    return "$failed"
}

# The review clips, one after the other (each is a full-size GPU stream).
# clip: art_pacing.thawrec (ordinary action durations and travel) from tick
# 400 at half speed (30 ticks/s, one frame a tick): Gather at Rime Shelf, the
# walk home, Deposit and Process. clip_1x: the same recording at game speed
# (60 ticks/s) from tick 1100: the walk out to Moss Hollow, Gather, the walk
# back to the station door and Process.
record_clips() {
    record_clip clip tests/art_fixtures/art_pacing.thawrec 400 10 30
    record_clip clip_1x tests/art_fixtures/art_pacing.thawrec 1100 6.5 60
}

if [[ "$bin_arg" != "-" ]]; then
    export -f take
    export binary out
    export asset_override_dir="${override[1]:-}"
    capture_failed=0
    if (( clip )); then
        record_clips &
        clip_pid=$!
    fi
    # One process per shot; the GPU is shared, so run a few at a time.
    printf '%s\n' "${shots[@]}" | xargs -P "$jobs" -d '\n' -I{} bash -c '
        IFS="|" read -r name size args <<<"$1"
        override=()
        if [[ -n $asset_override_dir ]]; then override=(--asset-override "$asset_override_dir"); fi
        take "$name" "$size" "$args"' _ {} || capture_failed=1
    if (( clip )); then
        wait "$clip_pid" || capture_failed=1
    fi
    if (( capture_failed )); then
        echo "review capture failed; inspect $out/*.log" >&2
        exit 1
    fi
    if (( clip )); then
        for name in clip clip_1x; do
            [[ -f "$out/$name.log" ]] && "$python" "$root/tools/viewer/clip_metrics.py" \
                "$out/$name.log" --json "$out/${name}_metrics.json" || true
        done
    fi
    if [[ -f "$out/hud_log.png" ]]; then
        # A 2x crop of the call log card for judging it, from the card's own
        # UI rectangle as the capture logged it (capture ui: log_stack X Y W
        # H), with a 12 px margin.
        read -r lx ly lw lh < <(sed -n 's/^capture ui: log_stack \([0-9-]*\) \([0-9-]*\) \([0-9]*\) \([0-9]*\)$/\1 \2 \3 \4/p' \
            "$out/hud_log.log" | head -1) || true
        if [[ -n "${lh:-}" ]]; then
            magick "$out/hud_log.png" -crop "$((lw + 24))x$((lh + 24))+$((lx - 12))+$((ly - 12))" \
                +repage -scale 200% "$out/hud_log_panel.png"
        else
            echo "WARNING: hud_log.log has no call log rectangle; no hud_log_panel.png" >&2
        fi
    fi
    if [[ -f "$out/hud_hover_move.png" && -f "$out/hud_turn.png" ]]; then
        # The Move key (1920x1080 layout: x 615-690, y 950-1040) must look
        # hovered, not like the plain turn frame.
        key_diff=$(magick compare -metric AE -fuzz 2% \
            \( "$out/hud_hover_move.png" -crop 75x90+615+950 \) \
            \( "$out/hud_turn.png" -crop 75x90+615+950 \) null: 2>&1 |
            sed -n 's/.*(\([0-9.e+]*\)).*/\1/p' || true)
        # compare exits 1 when the images differ; the pixel count is in ().
        if [[ -z "$key_diff" ]] || awk -v d="$key_diff" 'BEGIN { exit !(d < 50) }'; then
            echo "WARNING: hud_hover_move shows no hover on the Move key ($key_diff px differ)" >&2
        fi
    fi
    # The 900-pixel review frames are the 1080p frames scaled down, so the
    # HUD reads as it would on a small view of the real layout; *_win900
    # are native renders in a 900-pixel window, whose HUD lays out anew.
    for name in "${cameras[@]}"; do
        [[ -f "$out/$name.png" ]] &&
            magick "$out/$name.png" -filter Lanczos -resize 900x "$out/${name}_900.png" &
    done
    wait
    for shot in full follow_s0; do
        if ! grep -q '^capture tick: 2000$' "$out/$shot.log"; then
            echo "unexpected replay tick in $out/$shot.log" >&2
            exit 1
        fi
    done
    captured=$(date +%s.%N)
fi

# target frame : this set's frame (the HUD targets were painted over the
# full map and seat 3244 captures).
pairs=(full:full hud_full:full follow_s0:follow_s0 seat_1040:seat_1040
    seat_3244:seat_3244 hud_seat:seat_3244)
# The judge's numbers, started first so they overlap the rest: this frame
# against the before frame and the target. judge_stats.py reruns itself
# under a numpy that computes correctly (see its header).
stat_jobs=()
if [[ -n "$before" ]]; then
    for pair in "${pairs[@]}"; do
        goal="${pair%%:*}"
        name="${pair#*:}"
        [[ -f "$out/$name.png" && -f "$before/$name.png" ]] || continue
        goal_file=()
        [[ -n "$target" && -f "$target/$goal.png" ]] && goal_file=("$target/$goal.png")
        [[ "$goal" == "$name" || ${#goal_file[@]} -gt 0 ]] || continue
        "$python" "$root/tools/viewer/judge_stats.py" "$out/$name.png" "$before/$name.png" \
            "${goal_file[@]}" >"$out/stats_$goal.json" &
        stat_jobs+=($!)
    done
fi

# The framing guard: every scientist's screen position in each review
# frame (from the capture log) goes to framing.json, and a camera whose
# actors moved more than 20 px from the reference set is flagged. The
# reference is --framing-ref DIR, else the newest checkpoint with a
# framing.json.
if [[ -z "$framing_ref" ]]; then
    framing_ref="$(ls -td "$shared"/checkpoints/*/ 2>/dev/null | while read -r d; do
        [[ -f "$d/framing.json" && "$(realpath "$d")" != "$out" ]] && { echo "$d"; break; }
    done || true)"
fi
"$python" - "$out" "${framing_ref:-}" "${cameras[@]}" <<'PY'
import json, os, re, sys
out, ref, cams = sys.argv[1], sys.argv[2], sys.argv[3:]
framing = {}
for cam in cams:
    log = os.path.join(out, cam + ".log")
    if not os.path.exists(log):
        continue
    actors = {}
    for line in open(log, errors="replace"):
        m = re.match(r"capture actor: (\d+) (-?[\d.]+) (-?[\d.]+)", line)
        if m:
            actors[m.group(1)] = [float(m.group(2)), float(m.group(3))]
    framing[cam] = actors
json.dump(framing, open(os.path.join(out, "framing.json"), "w"), indent=1)
old = {}
if ref and os.path.exists(os.path.join(ref, "framing.json")):
    old = json.load(open(os.path.join(ref, "framing.json")))
    print(f"framing reference: {ref}")
for cam, actors in framing.items():
    shown = ", ".join(f"S{k} {x:.0f},{y:.0f}" for k, (x, y) in sorted(actors.items()))
    moved = []
    for k, (x, y) in actors.items():
        if k in old.get(cam, {}):
            ox, oy = old[cam][k]
            d = ((x - ox) ** 2 + (y - oy) ** 2) ** 0.5
            if d > 20:
                moved.append(f"S{k} moved {d:.0f} px from {ox:.0f},{oy:.0f}")
    print(f"framing {cam}: {shown or 'no actor on screen'}")
    for m in moved:
        print(f"WARNING: framing drift in {cam}: {m}", file=sys.stderr)
PY

# The art bible's pass band per world camera (measure_targets.py).
bible_script="$root/tools/viewer/art_bible/measure_targets.py"
bible_root="$root"
if [[ ! -f "$bible_script" || ! -d "$root/docs/reboot/art_shots/game_look_targets" ]]; then
    bible_root="$out/.bible"
    rm -rf "$bible_root"
    mkdir -p "$bible_root"
    if git -C "$root" archive origin/main tools/viewer/art_bible \
        docs/reboot/art_shots/game_look_targets 2>/dev/null | tar -x -C "$bible_root"; then
        bible_script="$bible_root/tools/viewer/art_bible/measure_targets.py"
    else
        bible_script=""
        echo "note: no art bible here or on origin/main; skipping the pass band" >&2
    fi
fi
declare -A band=()
measure_jobs=()
if [[ -n "$bible_script" ]]; then
    for name in "${cameras[@]}"; do
        [[ -f "$out/${name}_world.png" ]] || continue
        mirror=""
        [[ -f "$out/${name}_world_mirror.png" ]] && mirror="$out/${name}_world_mirror.png"
        # Its own numpy guard: the repo venv miscomputes on large arrays.
        uv run --quiet --no-project --with 'numpy>=2.3' --with pillow python3 "$bible_script" \
            --targets "$bible_root/docs/reboot/art_shots/game_look_targets" \
            --check "$out/${name}_world.png" --camera "$name" \
            ${mirror:+--mirrored "$mirror"} >"$out/measure_$name.txt" 2>&1 &
        measure_jobs+=($!)
    done
    for job in "${measure_jobs[@]}"; do
        wait "$job" || true
    done
    for name in "${cameras[@]}"; do
        [[ -f "$out/measure_$name.txt" ]] || continue
        hits="$(sed -n 's/.*: \([0-9]*\/[0-9]*\) pass-band checks hold/\1/p' "$out/measure_$name.txt")"
        band[$name]="${hits:-?}"
        echo "pass band $name: ${hits:-failed (see measure_$name.txt)}"
    done
    [[ "$bible_root" == "$out/.bible" ]] && rm -rf "$bible_root"
fi

# The contact sheet: the review cameras at both sizes, the HUD gallery and
# the clip strip, each tile labeled with its file name and, for the 1080p
# world cameras, the pass-band hits.
tiles=()
for name in "${cameras[@]}"; do
    for f in "$out/$name.png" "$out/${name}_900.png" "$out/${name}_win900.png"; do
        [[ -f "$f" ]] && tiles+=("$f")
    done
done
for f in "$out"/s2_*.png "$out"/hud_*.png; do
    [[ -f "$f" ]] && tiles+=("$f")
done
sheet_opts=(-font "$font" -background '#1b1d22' -fill '#e8e8e8' -depth 8 -quality 10)
if (( ${#tiles[@]} )); then
    # Shrink the tiles in parallel first; montage itself is single-threaded.
    mkdir -p "$out/.thumbs"
    printf '%s\n' "${tiles[@]}" | xargs -P "$jobs" -I{} sh -c \
        'magick "$1" -resize 640x360 -quality 10 "$2/.thumbs/$(basename "$1")"' _ {} "$out"
    labeled=()
    for f in "${tiles[@]}"; do
        base="$(basename "$f" .png)"
        label="$base"
        [[ -n "${band[$base]:-}" ]] && label="$base   pass band ${band[$base]}"
        labeled+=(-label "$label" "$out/.thumbs/$base.png")
    done
    montage -pointsize 18 "${sheet_opts[@]}" -geometry +6+6 -tile 4x \
        "${labeled[@]}" "$out/contact.png"
    if [[ -f "$out/clip_strip.png" ]]; then
        magick "$out/contact.png" \( "$out/clip_strip.png" -resize "$(identify -format %w "$out/contact.png")x" \
            -background '#1b1d22' -fill '#e8e8e8' -font "$font" -pointsize 18 \
            label:'clip: art_pacing S0 follow at 0.5x (30 ticks/s), ticks 400 to 700, one frame every 2.5 s (clip_1x: 1x from tick 1100)' -gravity center -append \) \
            -append +repage -depth 8 -quality 10 "$out/contact.png"
    fi
    rm -rf "$out/.thumbs"
fi

if [[ -n "$before" ]]; then
    for pair in "${pairs[@]}"; do
        goal="${pair%%:*}"
        name="${pair#*:}"
        [[ -f "$out/$name.png" && -f "$before/$name.png" ]] || continue
        [[ "$goal" == "$name" || ( -n "$target" && -f "$target/$goal.png" ) ]] || continue
        cols=("$before/$name.png" "$out/$name.png")
        labels=("before: $name" "after: $name${band[$name]:+, pass band ${band[$name]}}")
        if [[ -n "$target" && -f "$target/$goal.png" ]]; then
            cols+=("$target/$goal.png")
            labels+=("target: $goal")
        fi
        args=()
        for i in "${!cols[@]}"; do
            args+=(-label "${labels[$i]}" "${cols[$i]}")
        done
        montage -pointsize 22 "${sheet_opts[@]}" -geometry 960x540+6+6 \
            -tile "${#cols[@]}x1" "${args[@]}" "$out/compare_$goal.png" &
    done
    wait
fi

web_failed=0
if [[ -n "$web_dist" ]]; then
    # The web bundles, checked in a real browser: a web-only regression
    # (a panic on load, art fetched from the wrong place) shows up here.
    mkdir -p "$out/web"
    if ! uv run --quiet --no-project --with websocket-client python3 \
        "$root/tools/viewer/web_check.py" "$web_dist" "$out/web" --wait 20 --early 1.0 \
        >"$out/web/web_check.txt" 2>&1; then
        web_failed=1
    fi
    if grep -q "EXCEPTION\|panicked" "$out/web/web_check.txt"; then
        web_failed=1
    fi
    sed 's/^/web: /' "$out/web/web_check.txt"
    if (( web_failed )); then
        echo "FAILED: web check (see $out/web/web_check.txt)" >&2
    fi
fi

end=$(date +%s.%N)
if [[ -n "${captured:-}" ]]; then
    printf 'captures %.1f s, total %.1f s -> %s\n' "$(bc <<<"$captured - $start")" \
        "$(bc <<<"$end - $start")" "$out"
else
    printf 'total %.1f s -> %s\n' "$(bc <<<"$end - $start")" "$out"
fi
(( web_failed == 0 ))
