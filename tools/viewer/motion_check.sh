#!/usr/bin/env bash
# The motion check: record fixed clips from the test fixtures with the
# motion log, measure them with tools/viewer/motion_metrics.py, and fail if
# any gated number is worse than the committed baseline
# (tools/viewer/motion_baseline.json) by more than its allowance. The
# baseline holds main's numbers, frame counts and tick spans when it was
# recorded; the allowances and the targets the motion work aims for are in
# GATES in motion_metrics.py, and the targets are reported, not enforced.
# A viewer that fails, a clip that ends short, or a number that stops being
# measured fails the check. Camera modes, drawn actor and bone sample counts,
# and measured action identities must also retain the baseline's coverage.
#
# Usage: tools/viewer/motion_check.sh BIN [OUTDIR]
#   BIN is a built thaw-viewer (release recommended). Needs a display, like
#   every capture. Each clip is recorded once (the motion log is a function
#   of the replay ticks, so a second run gives the same numbers); the RGBA
#   frames go to /dev/null.
#   UPDATE=1 rewrites the baseline from this run: do that only when a
#   change is meant to move the numbers, and say so in the commit.
#   JOBS sets the clips recorded at once (default 1).
set -euo pipefail

binary="$(realpath "$1")"
out="$(realpath -m "${2:-$(mktemp -d)}")"
mkdir -p "$out"
rm -f "$out"/*.failed
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root/thaw-viewer"
python="${PYTHON:-$root/.venv/bin/python}"
[[ -x "$python" ]] || { echo "Missing repository Python: $python" >&2; exit 1; }
jobs="${JOBS:-1}"

# name|viewer arguments
clips=(
    "iso_follow|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 1870 --camera follow --follow 0 --zoom 2.3 --clip-seconds 15"
    "iso_work|--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera follow --follow 0 --zoom 2.3 --clip-seconds 10"
    "ego_walk|--frames tests/art_fixtures/art_thaw.thawrec --at-tick 6180 --camera ego --follow 1 --clip-seconds 10"
    "ego_work|--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera ego --follow 0 --clip-seconds 10"
    "ego_fauna|--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2700 --camera ego --follow 1 --clip-seconds 10"
)

record() {
    local name=$1
    shift
    "$binary" "$@" --screenshot-size 1280x720 --wait-frames 20 --clip-fps 30 --clip /dev/null \
        >"$out/$name.log" 2>&1 || touch "$out/$name.failed"
}

names=()
for entry in "${clips[@]}"; do
    name="${entry%%|*}"
    names+=("$name")
    read -r -a args <<<"${entry#*|}"
    while (($(jobs -rp | wc -l) >= jobs)); do wait -n; done
    record "$name" "${args[@]}" &
done
wait

failed=0
for name in "${names[@]}"; do
    if [[ -e "$out/$name.failed" ]]; then
        echo "clip failed: $name (see $out/$name.log)"
        failed=1
    fi
done
if ((failed)); then
    echo MOTION_FAIL
    exit 1
fi

logs=()
for name in "${names[@]}"; do logs+=("$out/$name.log"); done
update=()
[[ "${UPDATE:-0}" == 1 ]] && update=(--update)
"$python" "$root/tools/viewer/motion_metrics.py" --check "$root/tools/viewer/motion_baseline.json" \
    "${update[@]}" --json "$out/motion.json" "${logs[@]}"
