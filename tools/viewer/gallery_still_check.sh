#!/usr/bin/env bash
# The HUD holds still in captures (thaw-viewer/src/ui/clock.rs): shoot the
# seat and replay UI galleries twice with the world hidden, waiting a
# different number of frames per state each time, and require the same
# HUD pixels in every shot. Then take the plain --screenshot entry points
# (a seat capture watching and at the controls, and a replay follow) at two
# --wait-frames counts each, world included, and require the same frame up
# to TOLERANCE_PX differing pixels (default 16, as determinism_check.sh):
# the GPU can break a depth tie on a single world edge pixel either way.
#
#   tools/viewer/gallery_still_check.sh BIN OUTDIR
#
# BIN is a thaw-viewer binary. Exits 1 and names the shots that differ.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BIN="$1"
OUT="$2"
PY="${PYTHON:-$ROOT/.venv/bin/python}"
[ -x "$PY" ] || PY=python3
cd "$ROOT/thaw-viewer"

shoot() {
    local frames=$1 dir=$2
    THAW_GALLERY_HUD_ONLY=1 THAW_GALLERY_FRAMES=$frames "$BIN" \
        --seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 --seat-play \
        --ui-gallery "$dir/seat" > "$dir/seat.log" 2>&1
    THAW_GALLERY_HUD_ONLY=1 THAW_GALLERY_FRAMES=$frames "$BIN" \
        --frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 \
        --camera follow --follow 0 --zoom 2.3 \
        --ui-gallery "$dir/replay" > "$dir/replay.log" 2>&1
    local seat=(--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244)
    local follow=(--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000
        --camera follow --follow 0 --zoom 2.3)
    local wait=$((frames * 3 / 4))
    mkdir -p "$dir/shot"
    "$BIN" "${seat[@]}" --screenshot-size 1920x1080 --wait-frames "$wait" \
        --screenshot "$dir/shot/seat_watch.png" > "$dir/shot/seat_watch.log" 2>&1
    "$BIN" "${seat[@]}" --seat-play --screenshot-size 1920x1080 --wait-frames "$wait" \
        --screenshot "$dir/shot/seat_play.png" > "$dir/shot/seat_play.log" 2>&1
    "$BIN" "${follow[@]}" --screenshot-size 1920x1080 --wait-frames "$wait" \
        --screenshot "$dir/shot/follow.png" > "$dir/shot/follow.log" 2>&1
}

rm -rf "$OUT"
mkdir -p "$OUT/short" "$OUT/long"
shoot 40 "$OUT/short"
shoot 97 "$OUT/long"

"$PY" - "$OUT" "${TOLERANCE_PX:-16}" <<'PY'
import sys
from pathlib import Path
from PIL import Image, ImageChops

out = Path(sys.argv[1])
tolerance = int(sys.argv[2])
expected = {Path(gallery) / f"{state}_{width}.png"
            for gallery, states in (
                ("seat", "idle targeting composer alert details title pause settings debrief_win debrief_loss".split()),
                ("replay", "replay title pause settings debrief".split()))
            for state in states for width in (1920, 900)}
expected.update(Path("shot") / f"{name}.png" for name in ("seat_watch", "seat_play", "follow"))
shots = sorted(expected)
bad = []
for wait in ("short", "long"):
    actual = {p.relative_to(out / wait) for p in (out / wait).rglob("*.png")}
    if actual != expected:
        bad.append(f"{wait}: missing {sorted(map(str, expected - actual))}; unexpected {sorted(map(str, actual - expected))}")
for rel in shots:
    if not all((out / wait / rel).is_file() for wait in ("short", "long")):
        continue
    a = Image.open(out / "short" / rel).convert("RGB")
    b = Image.open(out / "long" / rel).convert("RGB")
    if a.size != b.size:
        bad.append(f"{rel}: image sizes differ: {a.size}, {b.size}")
        continue
    diff = ImageChops.difference(a, b)
    box = diff.getbbox()
    if not box:
        continue
    # The HUD-only gallery must match exactly; a frame with the world may
    # differ on a few edge pixels.
    allowed = tolerance if rel.parts[0] == "shot" else 0
    count = sum(1 for px in diff.getdata() if px != (0, 0, 0))
    if count > allowed:
        bad.append(f"{rel}: {count} pixels differ in {box}")
# The followed scientist stands in the same place at either wait: the
# gallery's camera snaps to its target rather than easing toward it.
import json
for gal in ("seat", "replay"):
    try:
        a = json.loads((out / "short" / gal / "actor_clear.json").read_text())["actor_at"]
        b = json.loads((out / "long" / gal / "actor_clear.json").read_text())["actor_at"]
    except (OSError, KeyError, ValueError) as e:
        bad.append(f"{gal}: no actor_clear.json ({e})")
        continue
    # Modal screens intentionally suppress actor inspection.
    actor_states = ("idle", "targeting", "alert") if gal == "seat" else ("replay",)
    names = {f"{state}_{width}" for state in actor_states for width in (1920, 900)}
    if len(a) != len(b) or [row[0] for row in a] != [row[0] for row in b]:
        bad.append(f"{gal}: actor rows differ between waits")
        continue
    if len(a) != len(names) or {row[0] for row in a} != names:
        bad.append(f"{gal}: actor rows do not cover the requested states")
        continue
    for (shot, p), (_, q) in zip(a, b):
        if max(abs(p[0] - q[0]), abs(p[1] - q[1])) > 0.5:
            bad.append(f"{gal}/{shot}: the scientist moved from {p} to {q} between waits")
print(f"{len(shots)} shots compared")
for line in bad:
    print(line)
sys.exit(1 if bad or not shots else 0)
PY
