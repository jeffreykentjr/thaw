#!/usr/bin/env bash
# Local continuous play with the same seat renderer on native and the web.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${1:-}" == --verify ]]; then
    shift
    exec .venv/bin/python tools/worlds/verify.py "$@"
fi
exec .venv/bin/python tools/seat/continuous.py "$@"
