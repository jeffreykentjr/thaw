#!/usr/bin/env bash
# Build the web viewer with trunk and check the gzipped wasm against the art
# budget (docs/reboot/art_design.md section 3.5): 6.1 MB, which is the
# pre-art 5.1 MB plus 1.0 MB for all art.
#
#   tools/viewer/wasm_size.sh            # build, measure, check
#   BUDGET_MB=6.1 tools/viewer/wasm_size.sh
#   NO_BUILD=1 tools/viewer/wasm_size.sh # measure the existing dist/
#
# The build uses the viewer's wasm-release profile and wasm-opt -Oz, as
# index.html asks trunk to. Prints the raw and gzipped sizes and exits 1
# past the budget.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BUDGET_MB="${BUDGET_MB:-6.1}"
cd "$ROOT/thaw-viewer"
if [[ -z "${NO_BUILD:-}" ]]; then
    trunk build --release >/dev/null
fi
wasm="$(ls dist/*.wasm | head -1)"
raw=$(wc -c <"$wasm")
gz=$(gzip -9 -c "$wasm" | wc -c)
awk -v raw="$raw" -v gz="$gz" -v budget="$BUDGET_MB" -v f="$wasm" 'BEGIN {
    printf "%s: %.2f MB raw, %.2f MB gzipped (budget %.1f MB)\n", f, raw / 1e6, gz / 1e6, budget
    exit (gz / 1e6 > budget) ? 1 : 0
}'
