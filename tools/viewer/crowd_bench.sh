#!/usr/bin/env bash
# Usage: crowd_bench.sh BIN RECORDING LABEL OUTDIR BUILD_RECORD
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
exec "${PYTHON:-$root/.venv/bin/python}" "$root/tools/viewer/crowd_web_bench.py" \
    "$root/thaw-viewer" "$2" "$4/$3" --native-binary "$1" --build-record "$5"
