#!/usr/bin/env bash
# Fixed native, 1080p art-review captures from one viewer binary.
# Usage: tools/viewer/scene_review.sh BIN OUTDIR [ASSET_OVERRIDE_DIR]
set -euo pipefail

if (( $# < 2 || $# > 3 )); then
    echo "usage: $0 BIN OUTDIR [ASSET_OVERRIDE_DIR]" >&2
    exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
binary="$(realpath "$1")"
out="$(realpath -m "$2")"
mkdir -p "$out"
override=()
if (( $# == 3 )); then
    override=(--asset-override "$(realpath "$3")")
fi

cd "$root/thaw-viewer"
common=(--screenshot-size 1920x1080 --wait-frames 120)
"$binary" --frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 \
    --camera full --paused "${override[@]}" "${common[@]}" \
    --screenshot "$out/full.png" >"$out/full.log" 2>&1
"$binary" --frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 \
    --camera follow --follow 0 --zoom 2.3 --paused "${override[@]}" "${common[@]}" \
    --screenshot "$out/follow_s0.png" >"$out/follow_s0.log" 2>&1
for shot in full follow_s0; do
    if grep -q '^capture tick:' "$out/$shot.log" &&
        ! grep -q '^capture tick: 2000$' "$out/$shot.log"; then
        echo "unexpected replay tick in $out/$shot.log" >&2
        exit 1
    fi
done
for seq in 1040 3244; do
    "$binary" --seat-capture tests/seat_fixtures/session_fog_r60.jsonl \
        --at-seq "$seq" "${override[@]}" "${common[@]}" \
        --screenshot "$out/seat_${seq}.png" >"$out/seat_${seq}.log" 2>&1
done
sha256sum "$out"/*.png
