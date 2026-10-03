#!/usr/bin/env bash
# The viewer gate used for every visual change: rustfmt, native and wasm32
# clippy with warnings as errors, and the tests. It is stricter than CI on
# purpose (CI only runs `cargo check` for wasm32), because a native-only
# import or a cfg slip otherwise breaks the web build silently.
#
# Usage: tools/viewer/check_viewer.sh
# With THAW_EGO_VOID_CHECK=BIN it also runs tools/viewer/ego_void_check.sh.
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
cargo test -q 2>&1 | tee "$log" | grep -E 'test result'
if grep -q FAILED "$log"; then exit 1; fi
# The first-person void check renders frames, so it needs a display and a
# built viewer; THAW_EGO_VOID_CHECK=BIN runs it with that binary.
if [[ -n "${THAW_EGO_VOID_CHECK:-}" ]]; then
    ../tools/viewer/ego_void_check.sh "$THAW_EGO_VOID_CHECK" >"$log" 2>&1 || {
        cat "$log"
        exit 1
    }
    grep -E 'checked|EGO_VOID' "$log"
fi
echo GATE_OK
