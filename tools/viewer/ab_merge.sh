#!/usr/bin/env bash
# A/B one candidate branch against the integration tip for the look review.
#
# Usage: tools/viewer/ab_merge.sh BRANCH LABEL
#   e.g. tools/viewer/ab_merge.sh wip/look-terrain terrain_snow2
# BRANCH is measured as pushed (origin/BRANCH): commit and push first, and
# pass it without the origin/ prefix. Use a new LABEL for every run.
#
# It pins A (the integration tip) and B (A merged with BRANCH) at the start,
# builds both release binaries fresh in a worktree and target dir of their
# own, stops with BUILD FAILED or MERGE CONFLICT instead of measuring a stale
# binary, captures both sides with that side's own shotset (world-only frames,
# no clips, no HUD states), prints the art-bible pass-band hits per camera,
# and runs the framing guard (scientists moved over 20 px).
#
# Accept rule: no camera may lose a check in B against A. Quote the == A and
# == B lines from this output when reporting, and confirm both binaries are
# newer than the run start.
#
# Environment:
#   THAW_LOOK_BASE    integration ref (default origin/main)
#   THAW_LOOK_SHARED  shared output folder (binaries, ab/LABEL/{A,B}, logs)
#   THAW_AB_ROOT      where the A/B worktrees go (default: .worktrees
#                     in the main checkout, even when run from a worktree)
#   THAW_AB_TARGETS   where their cargo target dirs go (default: each A/B
#                     worktree's own thaw-viewer/target)
#   AB_BEFORE, AB_TARGET  optional --compare directories for shotset
#   PKG_CONFIG_PATH   passed through (needed on machines without wayland-devel)
set -euo pipefail
[[ $# -eq 2 ]] || { sed -n '2,28p' "$0"; exit 2; }
BR=$1; LABEL=$2
repo="$(cd "$(dirname "$0")/../.." && pwd)"
# The main checkout, also when this runs from a linked worktree.
main="$(dirname "$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir)")"
BASE="${THAW_LOOK_BASE:-origin/main}"
S="${THAW_LOOK_SHARED:-$main/../thaw-look-shared}"
TRACK=${BR##*/}
W="${THAW_AB_ROOT:-$main/.worktrees}/thaw-ab-$TRACK"
# Never inherit the caller's target: A and B must build in this worktree's own.
export CARGO_TARGET_DIR="${THAW_AB_TARGETS:+$THAW_AB_TARGETS/$TRACK}"
CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$W/thaw-viewer/target}"
mkdir -p "$S/ab" "$(dirname "$W")"
# Everything below also goes to $S/ab/LABEL.summary, the file to quote from.
exec > >(tee "$S/ab/$LABEL.summary") 2>&1
[ -d "$W" ] || git -C "$repo" worktree add -q --detach "$W" "$BASE"
cd "$W" && git fetch -q origin
# Pin both sides now, so a tip or branch that moves mid-run cannot mix trees.
A_REV=$(git rev-parse "$BASE"); B_REV=$(git rev-parse "origin/$BR")
echo "A = $BASE $(git rev-parse --short "$A_REV"); B = $A_REV + $BR $(git rev-parse --short "$B_REV")"
git checkout -q --detach "$A_REV"
rm -rf "$S/ab_${LABEL}_A.bin" "$S/ab_${LABEL}_B.bin" "$S/ab/$LABEL" "$S/ab/$LABEL.A.log" "$S/ab/$LABEL.B.log"
( cd thaw-viewer && cargo build --release -q ) || { echo "BUILD FAILED (A)"; exit 4; }
cp "$CARGO_TARGET_DIR/release/thaw-viewer" "$S/ab_${LABEL}_A.bin"
git merge -q --no-edit "$B_REV" || { echo "MERGE CONFLICT"; git merge --abort; exit 3; }
M_REV=$(git rev-parse HEAD)
( cd thaw-viewer && cargo build --release -q ) || { echo "BUILD FAILED (B)"; exit 4; }
cp "$CARGO_TARGET_DIR/release/thaw-viewer" "$S/ab_${LABEL}_B.bin"
compare=(--no-compare)
[[ -n "${AB_BEFORE:-}" ]] && compare=(--compare "$AB_BEFORE" ${AB_TARGET:+"$AB_TARGET"})
# Each side is captured with its own tree's shotset, so capture flags match the binary.
git checkout -q --detach "$A_REV"
tools/viewer/shotset.sh "$S/ab_${LABEL}_A.bin" "$S/ab/$LABEL/A" --no-clip --no-hud "${compare[@]}" \
    > "$S/ab/$LABEL.A.log" 2>&1 || true
git checkout -q --detach "$M_REV"
tools/viewer/shotset.sh "$S/ab_${LABEL}_B.bin" "$S/ab/$LABEL/B" --no-clip --no-hud "${compare[@]}" \
    > "$S/ab/$LABEL.B.log" 2>&1 || true
for s in A B; do
    echo "== $s"
    for c in full follow_s0 seat_3244 seat_1040; do
        printf '%s ' "$c"
        grep -o '[0-9]*/12' "$S/ab/$LABEL/$s/measure_$c.txt" 2>/dev/null | head -1 || echo '?'
    done
done
# Framing guard: B's scientists against A's, same cameras and ticks.
tools/viewer/shotset.sh - "$S/ab/$LABEL/B" --no-compare --framing-ref "$S/ab/$LABEL/A" 2>&1 \
    | grep -E '^WARNING: framing|^framing ' || true
