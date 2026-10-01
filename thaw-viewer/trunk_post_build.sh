#!/bin/sh
# Trunk post-build hook (Trunk.toml). Trunk injects a script that starts
# the viewer; index.html's loader starts the right build itself, so that
# script comes out. A release build then builds the WebGPU viewer into
# webgpu/ with a nested trunk run (which runs this hook too, marked by
# THAW_WEBGPU_BUILD so it does not recurse).
set -eu
html="$TRUNK_STAGING_DIR/index.html"
sed -i '/^import init from /,/TrunkApplicationStarted/d' "$html"
if [ "$TRUNK_PROFILE" = release ] && [ -z "${THAW_WEBGPU_BUILD:-}" ]; then
    THAW_WEBGPU_BUILD=1 trunk build webgpu.html --release --dist "$TRUNK_STAGING_DIR/webgpu"
fi
