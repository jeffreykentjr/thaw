#!/usr/bin/env bash
# The first-person void check: render the first-person camera at fixed eyes
# across the map, eight headings each, and fail if any pixel shows the
# clear color or the sky shows below the horizon.
#
# Usage: tools/viewer/ego_void_check.sh BIN [OUTDIR]
#   BIN is a built thaw-viewer. Each eye is placed with --ego-at (fractions
#   of the detailed terrain's rectangle, so 0 and 1 are its edges and
#   corners, where the far ring begins) and rendered with --ego-void-probe,
#   which draws the sky pure magenta and clears to pure green with the tone
#   mapping, grade, bloom and vignette off. A frame fails when a pixel is
#   pure green (nothing drew there, not even the sky), or when a magenta
#   pixel lies below the horizon line, the row the camera's pitch puts the
#   horizon on, plus a margin of HORIZON_MARGIN rows (default 2, for the
#   anti-aliased edge). Two worlds are checked: a replay fixture, where the
#   view knows every region, and a seat capture early in its episode, where
#   most regions are still unknown and must draw as plain public ground.
#   Exits 1 and names the frames that failed. With SHEET=1 it also renders
#   the same eyes in the real look and writes contact sheets, one per world
#   and eye row, to OUTDIR/sheet_*.png for review by eye.
#   JOBS sets the renders run at once (default 4).
set -euo pipefail

binary="$(realpath "$1")"
out="$(realpath -m "${2:-$(mktemp -d)}")"
mkdir -p "$out"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root/thaw-viewer"
python="${PYTHON:-$root/.venv/bin/python}"
[[ -x "$python" ]] || python=python3
jobs="${JOBS:-4}"
size=960x540

# name|viewer arguments for the world
worlds=(
    "replay|--frames tests/art_fixtures/art_thaw.thawrec --at-tick 3000 --paused"
    "seat|--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-tick 120"
)
# Eyes: the middle, the corners of the inner field, the terrain edges and
# the terrain corners.
eyes=(0.5,0.5 0.3,0.3 0.7,0.3 0.3,0.7 0.7,0.7 0.5,0 1,0.5 0.5,1 0,0.5 0,0 1,0 0,1 1,1)
headings=(0 45 90 135 180 225 270 315)

render() {
    local name=$1 mode=$2 eye=$3 heading=$4
    shift 4
    local file="$out/${name}_${mode}_${eye/,/_}_${heading}.png"
    local probe=()
    [[ $mode == probe ]] && probe=(--ego-void-probe)
    "$binary" "$@" --camera ego --ego-at "$eye,$heading" "${probe[@]}" --world-only \
        --screenshot "$file" --screenshot-size "$size" --wait-frames 20 \
        >"${file%.png}.log" 2>&1 || echo "render failed: $file"
}

modes=(probe)
[[ "${SHEET:-0}" == 1 ]] && modes+=(look)
for entry in "${worlds[@]}"; do
    name="${entry%%|*}"
    read -r -a args <<<"${entry#*|}"
    for mode in "${modes[@]}"; do
        for eye in "${eyes[@]}"; do
            for heading in "${headings[@]}"; do
                while (($(jobs -rp | wc -l) >= jobs)); do wait -n; done
                render "$name" "$mode" "$eye" "$heading" "${args[@]}" &
            done
        done
    done
done
wait

"$python" - "$out" "${SHEET:-0}" "${HORIZON_MARGIN:-2}" <<'PY'
import glob
import math
import os
import sys

import numpy as np
from PIL import Image

out, sheet, margin = sys.argv[1], sys.argv[2] == "1", int(sys.argv[3])
# The camera (thaw-viewer/src/ego.rs): 75 degrees across, 8 degrees down.
HFOV, PITCH = 75.0, 8.0
failed = []
frames = sorted(glob.glob(os.path.join(out, "*_probe_*.png")))
if not frames:
    sys.exit("no frames rendered")
for path in frames:
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    h, w, _ = a.shape
    tan_half_v = math.tan(math.radians(HFOV / 2)) * h / w
    horizon = h / 2 - math.tan(math.radians(PITCH)) / tan_half_v * h / 2
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    clear = (g >= 250) & (r <= 5) & (b <= 5)
    sky = (r >= 250) & (g <= 5) & (b >= 250)
    rows = np.arange(h)[:, None] > horizon + margin
    low_sky = sky & rows
    problems = []
    if clear.any():
        problems.append(f"{int(clear.sum())} clear-color pixels")
    if low_sky.any():
        ys, _ = np.nonzero(low_sky)
        problems.append(
            f"{int(low_sky.sum())} sky pixels below the horizon (row {horizon:.0f}, lowest {ys.max()})"
        )
    if problems:
        failed.append(f"{os.path.basename(path)}: {', '.join(problems)}")
print(f"checked {len(frames)} frames")
if sheet:
    looks = sorted(glob.glob(os.path.join(out, "*_look_*.png")))
    groups = {}
    for path in looks:
        world, _, fx, fy, heading = os.path.basename(path)[:-4].split("_")
        groups.setdefault((world, f"{fx},{fy}"), []).append((int(heading), path))
    cell = (320, 180)
    keys = sorted(groups)
    per_sheet = 4
    for start in range(0, len(keys), per_sheet):
        chunk = keys[start : start + per_sheet]
        canvas = Image.new("RGB", (cell[0] * 8, cell[1] * len(chunk)))
        for row, key in enumerate(chunk):
            for col, (_, path) in enumerate(sorted(groups[key])):
                canvas.paste(Image.open(path).convert("RGB").resize(cell), (col * cell[0], row * cell[1]))
        name = os.path.join(out, f"sheet_{start // per_sheet:02d}.png")
        canvas.save(name)
        print(f"sheet {name}: " + "; ".join(f"{w} at {e}" for w, e in chunk))
if failed:
    print("EGO_VOID_FAIL")
    for line in failed:
        print("  " + line)
    sys.exit(1)
print("EGO_VOID_OK")
PY
