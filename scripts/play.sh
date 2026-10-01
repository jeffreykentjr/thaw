#!/usr/bin/env bash
# Play one scientist's seat in the browser beside a scripted teammate (the
# human seat's first playable: fog_r60_1x, assigned16, messaging on, one
# heuristic-comms teammate). Every flag goes to tools/seat/play.py; see its
# --help. The session record lands in target/sessions/<session>/.
#
#   scripts/play.sh
#   scripts/play.sh --viewer native
#   scripts/play.sh --arm paused --teammate heuristic-mem
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-$ROOT/.venv/bin/python}"
cd "$ROOT"
exec "$PYTHON" tools/seat/play.py "$@"
