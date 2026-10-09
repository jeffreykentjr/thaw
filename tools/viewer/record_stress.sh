#!/usr/bin/env bash
# Free fixture only. Requires an explicit matching SIM; builds nothing.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
: "${SIM:?Set SIM to the current-source thaw-sim binary}"
exec "${PYTHON:-$root/.venv/bin/python}" "$root/tools/viewer/record_stress.py" "$1" --sim "$SIM"
