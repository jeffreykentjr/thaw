#!/usr/bin/env bash
# Leaving first person must leave nothing behind: render the seat's
# orthographic camera directly, and again after the view key has gone into
# first person and back, and require identical pixels. First person on the
# full tier adds the atmosphere, SSAO, contact shadows and their prepasses
# to the same camera entity (render_tier.rs), so a leak shows up here.
#
# Usage: tools/viewer/ego_toggle_check.sh BIN [OUTDIR]
#   STAY sets the frames spent in first person (default 20). Exits 1 when
#   the two frames differ, and names how many pixels do.
set -euo pipefail

binary="$(realpath "$1")"
out="$(realpath -m "${2:-$(mktemp -d)}")"
mkdir -p "$out"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root/thaw-viewer"

stay="${STAY:-20}"
idle="$(printf 'idle %.0s' $(seq "$stay"))"
args=(--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 --seat-play
    --world-only --wait-frames 90 --screenshot-size 1280x720)

"$binary" "${args[@]}" --screenshot "$out/direct.png" >"$out/direct.log" 2>&1 &
"$binary" "${args[@]}" --seat-keys "view ${idle}view" --screenshot "$out/toggled.png" \
    >"$out/toggled.log" 2>&1 &
wait

python="${PYTHON:-$root/.venv/bin/python}"
[[ -x "$python" ]] || python=python3
"$python" - "$out/direct.png" "$out/toggled.png" <<'PY'
import sys

import numpy as np
from PIL import Image

a, b = (np.asarray(Image.open(p).convert("RGB"), dtype=np.int16) for p in sys.argv[1:3])
differ = int(np.count_nonzero(np.any(a != b, axis=2)))
if differ:
    print(f"EGO_TOGGLE_DIFFERS: {differ} px of {a.shape[0] * a.shape[1]}")
    sys.exit(1)
print("EGO_TOGGLE_OK: the toggled frame is byte-identical to the direct one")
PY
