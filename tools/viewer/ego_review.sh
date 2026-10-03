#!/usr/bin/env bash
# The first-person review set: six seat positions across the map (replay
# fixtures and the seat fixture), each live (the HUD a player sees) and
# captured (world only, as a dataset frame), at the stock sun and a low sun,
# at a full size and at 640x480. Writes one PNG per frame and one contact
# sheet per size and sun to OUTDIR, for review by eye and by a judge.
#
# Usage: tools/viewer/ego_review.sh BIN OUTDIR
#   FULL sets the full size (default 1920x1080). LOW_SUN sets the low sun's
#   elevation in degrees (default 9; the stock look has 35). JOBS sets the
#   renders run at once (default 4). Needs a display (a headless mutter
#   works) and Python with Pillow for the sheets.
set -euo pipefail

binary="$(realpath "$1")"
out="$(realpath -m "$2")"
mkdir -p "$out"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root/thaw-viewer"
python="${PYTHON:-$root/.venv/bin/python}"
[[ -x "$python" ]] || python=python3
jobs="${JOBS:-4}"
full="${FULL:-1920x1080}"
low="${LOW_SUN:-9}"
seat=tests/seat_fixtures/session_fog_r60.jsonl

# A low sun look: the stock look with only the key's elevation changed.
sed -E "s/(sun: \(azimuth_deg: [0-9.]+, elevation_deg: )[0-9.]+/\1$low.0/" \
    assets/look.ron >"$out/look_low_sun.ron"
grep -q "elevation_deg: $low.0" "$out/look_low_sun.ron"

# name|live arguments|captured arguments (both get --camera ego). The seat
# ticks stand the seat's scientist in zones 2, 3 and 1 and on the route to
# zone 6, away from the station.
positions=(
    "seat250|--seat-capture $seat --at-tick 250 --seat-play|--seat-capture $seat --at-tick 250 --world-only"
    "seat1180|--seat-capture $seat --at-tick 1180 --seat-play|--seat-capture $seat --at-tick 1180 --world-only"
    "seat1900|--seat-capture $seat --at-tick 1900 --seat-play|--seat-capture $seat --at-tick 1900 --world-only"
    "seat3250|--seat-capture $seat --at-tick 3250 --seat-play|--seat-capture $seat --at-tick 3250 --world-only"
    "fauna0|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused --world-only"
    "pacing1|--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused|--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused --world-only"
)

render() {
    local file=$1 sun=$2 size=$3
    shift 3
    local env=()
    [[ $sun == low ]] && env=(THAW_LOOK_FILE="$out/look_low_sun.ron")
    env "${env[@]}" "$binary" "$@" --camera ego --screenshot "$file" \
        --screenshot-size "$size" --wait-frames 60 >"${file%.png}.log" 2>&1 ||
        echo "render failed: $file"
}

n=0
for entry in "${positions[@]}"; do
    IFS='|' read -r name live captured <<<"$entry"
    for sun in stock low; do
        for size in "$full" 640x480; do
            for kind in live captured; do
                args=$live
                [[ $kind == captured ]] && args=$captured
                read -r -a a <<<"$args"
                render "$out/${name}_${kind}_${sun}_${size}.png" "$sun" "$size" "${a[@]}" &
                n=$((n + 1))
                if ((n % jobs == 0)); then wait; fi
            done
        done
    done
done
wait

"$python" - "$out" "$full" <<'EOF'
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out, full = Path(sys.argv[1]), sys.argv[2]
for size in (full, "640x480"):
    for sun in ("stock", "low"):
        files = sorted(out.glob(f"*_{sun}_{size}.png"))
        if not files:
            continue
        tw = 640
        ims = [Image.open(f).convert("RGB") for f in files]
        th = round(tw * ims[0].height / ims[0].width)
        cols = 4
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), "black")
        d = ImageDraw.Draw(sheet)
        for i, (f, im) in enumerate(zip(files, ims)):
            x, y = (i % cols) * tw, (i // cols) * (th + 18)
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 18))
            d.text((x + 4, y + 3), f.stem, fill="white")
        sheet.save(out / f"sheet_{sun}_{size}.png")
        print(f"sheet_{sun}_{size}.png: {len(files)} frames")
EOF
echo "rendered $n frames into $out"
