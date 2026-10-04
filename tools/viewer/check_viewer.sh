#!/usr/bin/env bash
# The viewer gate used for every visual change: rustfmt, native and wasm32
# clippy with warnings as errors, and the tests. It is stricter than CI on
# purpose (CI only runs `cargo check` for wasm32), because a native-only
# import or a cfg slip otherwise breaks the web build silently.
#
# Usage: tools/viewer/check_viewer.sh
# With THAW_EGO_VOID_CHECK=BIN it also runs tools/viewer/ego_void_check.sh,
# and with THAW_MOTION_CHECK=BIN tools/viewer/motion_check.sh.
# Needs the wasm32 target: rustup target add wasm32-unknown-unknown
# Honors CARGO_TARGET_DIR (give each agent its own) and PKG_CONFIG_PATH.
# Prints GATE_OK last when everything passed; do not pipe it through tail,
# which hides the exit status.
set -euo pipefail
cd "$(dirname "$0")/../../thaw-viewer"
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
cargo fmt --check
cargo clippy -q -- -D warnings
cargo clippy -q --target wasm32-unknown-unknown -- -D warnings
if ! cargo test -q >"$log" 2>&1; then
    cat "$log"
    exit 1
fi
grep -E 'test result' "$log"
# The first-person void check renders frames, so it needs a display and a
# built viewer; THAW_EGO_VOID_CHECK=BIN runs it with that binary.
if [[ -n "${THAW_EGO_VOID_CHECK:-}" ]]; then
    ../tools/viewer/ego_void_check.sh "$THAW_EGO_VOID_CHECK" >"$log" 2>&1 || {
        cat "$log"
        exit 1
    }
    grep -E 'checked|EGO_VOID' "$log"
fi
# The motion check records clips, so it also needs a display and a built
# viewer; THAW_MOTION_CHECK=BIN runs it with that binary.
if [[ -n "${THAW_MOTION_CHECK:-}" ]]; then
    ../tools/viewer/motion_check.sh "$THAW_MOTION_CHECK" >"$log" 2>&1 || {
        cat "$log"
        exit 1
    }
    grep -E 'frames, ticks|MOTION' "$log"
fi
echo GATE_OK
