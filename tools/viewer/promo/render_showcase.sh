#!/usr/bin/env bash
# Render showcase specs with Blender: render_showcase.sh OUT_DIR NAME...
# NAME is tools/viewer/promo/specs/NAME.json, layered over specs/base.json.
# Meshes come from thaw-viewer/assets/mesh (THAW_MESH_DIR overrides). Blender
# 5.2.1 comes from THAW_BLENDER or tools/viewer/blender_path.py. Runs four at
# a time and prints each WROTE line or error.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
out="$(mkdir -p "$1" && cd "$1" && pwd)"; shift
blender="${THAW_BLENDER:-$(python3 -c "import sys; sys.path.insert(0, '$here/..'); import blender_path; print(blender_path.find_blender())")}"
mkdir -p "$out/logs"
pids=()
for n in "$@"; do
  THAW_PROMO_OUT="$out" "$blender" -b --python "$here/showcase.py" -- \
    "$here/specs/base.json" "$here/specs/$n.json" > "$out/logs/$n.txt" 2>&1 &
  pids+=($!)
  if [ ${#pids[@]} -ge 4 ]; then wait "${pids[0]}"; pids=("${pids[@]:1}"); fi
done
wait
for n in "$@"; do grep -E "WROTE|Error|Traceback" "$out/logs/$n.txt" | sed "s/^/$n: /"; done
