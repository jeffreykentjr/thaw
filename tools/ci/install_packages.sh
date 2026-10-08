#!/usr/bin/env bash
# Bound stalled mirrors without accepting incomplete package indexes.
set -euo pipefail

if [ "$#" -eq 0 ]; then
  echo "usage: $0 PACKAGE..." >&2
  exit 2
fi

network_options=(
  -o Acquire::Retries=2
  -o Acquire::http::Timeout=30
  -o Acquire::https::Timeout=30
)
sudo timeout --kill-after=15s 5m apt-get "${network_options[@]}" \
  -o APT::Update::Error-Mode=any update
sudo timeout --kill-after=15s 15m apt-get "${network_options[@]}" install -y --no-install-recommends "$@"
