#!/usr/bin/env bash
# Fixed 900 x 740 captures of one art override for asset review.
# Usage: tools/viewer/asset_review.sh BIN OUTDIR [ASSET_OVERRIDE_DIR]
# Writes full.png, follow.png (scientist 0) and seat.png (restricted seat).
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
common=(--screenshot-size 900x740 --wait-frames 90 "${override[@]}")
replay=(--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --paused)
rm -f "$out/full.png" "$out/follow.png" "$out/seat.png"
pids=()
"$binary" "${replay[@]}" --camera full "${common[@]}" --screenshot "$out/full.png" >"$out/full.log" 2>&1 &
pids+=($!)
"$binary" "${replay[@]}" --camera follow --follow 0 --zoom 2.3 "${common[@]}" \
    --screenshot "$out/follow.png" >"$out/follow.log" 2>&1 &
pids+=($!)
"$binary" --seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 "${common[@]}" \
    --screenshot "$out/seat.png" >"$out/seat.log" 2>&1 &
pids+=($!)
failed=0
for pid in "${pids[@]}"; do
    if ! wait "$pid"; then failed=1; fi
done
for shot in full follow seat; do
    if [[ ! -s "$out/$shot.png" ]]; then
        echo "missing capture: $shot (see $out/$shot.log)" >&2
        failed=1
    fi
done
if (( failed )); then
    echo "asset review capture failed; inspect $out/*.log" >&2
    exit 1
fi
