#!/usr/bin/env bash
# The art screenshot set (docs/reboot/art_design.md section 5): fixed ticks
# on the committed art fixtures and the bundled sample, in one theme or both.
#
#   tools/viewer/art_shots.sh BIN OUTDIR [classic|art|both]
#   tools/viewer/art_shots.sh --compare DIR_A DIR_B
#
# BIN is a thaw-viewer binary. Shots are named <shot>_<theme>.png. With
# --compare, every PNG present in both directories is compared byte for
# byte and the script fails on the first difference: the flag-off identity
# check runs the old and the new build into two directories and compares
# their classic shots.
#
# Every shot is deterministic: the viewer holds still at --at-tick, and
# pulses run on replay time (ART-0), so two runs of one build on one
# machine give identical files.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FIX="$ROOT/thaw-viewer/tests/art_fixtures"

if [[ "${1:-}" == "--compare" ]]; then
    a="$2"
    b="$3"
    n=0
    fail=0
    for f in "$a"/*.png; do
        name="$(basename "$f")"
        [[ -f "$b/$name" ]] || continue
        n=$((n + 1))
        if ! cmp -s "$f" "$b/$name"; then
            echo "DIFFERS: $name"
            fail=1
        fi
    done
    echo "compared $n shots"
    exit "$fail"
fi

BIN="$1"
OUT="$2"
THEMES="${3:-both}"
mkdir -p "$OUT"

# name|args
SHOTS=(
    "sample_1800|--at-tick 1800"
    "fauna_2000|--frames $FIX/art_fauna.thawrec --at-tick 2000"
    "fauna_markers_2000|--frames $FIX/art_fauna.thawrec --at-tick 2000 --markers world,fauna"
    "thaw_6400|--frames $FIX/art_thaw.thawrec --at-tick 6400"
    "thaw_9000|--frames $FIX/art_thaw.thawrec --at-tick 9000"
    "thaw_11800|--frames $FIX/art_thaw.thawrec --at-tick 11800"
    "fog_team_3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog"
    "fog_messages_focus0_3308|--frames $FIX/art_fog.thawrec --at-tick 3308 --layers fog,messages --focus 0"
    "fog_focus1_3600|--frames $FIX/art_fog.thawrec --at-tick 3600 --layers fog --focus 1"
    "repel_110|--frames $FIX/art_repel.thawrec --at-tick 110"
    "repel_140|--frames $FIX/art_repel.thawrec --at-tick 140"
    "repel_500|--frames $FIX/art_repel.thawrec --at-tick 500"
    "repel_1310|--frames $FIX/art_repel.thawrec --at-tick 1310"
)

# The art theme is the default since D9; classic takes --classic. A build
# from before D9 has classic as its default and no --classic flag, so the
# flag is passed only to a binary that lists it, and the identity check can
# still render an old build. Every build takes --art.
CLASSIC_FLAG=""
if "$BIN" --help 2>/dev/null | grep -q -- "--classic"; then
    CLASSIC_FLAG="--classic"
fi

run_theme() {
    local theme="$1" flag="$CLASSIC_FLAG"
    [[ "$theme" == "art" ]] && flag="--art"
    for entry in "${SHOTS[@]}"; do
        local name="${entry%%|*}" args="${entry#*|}"
        # shellcheck disable=SC2086
        (cd "$ROOT/thaw-viewer" && "$BIN" $args $flag --screenshot "$OUT/${name}_$theme.png" \
            >/dev/null 2>&1) || echo "FAILED: $name ($theme)"
    done
}

case "$THEMES" in
    classic) run_theme classic ;;
    art) run_theme art ;;
    both) run_theme classic; run_theme art ;;
    *) echo "themes: classic, art or both" >&2; exit 2 ;;
esac
ls "$OUT"
