#!/bin/bash
# Replay check (tools/seat/replay_session.py) on one finished episode of this
# batch: re-lands every command at its recorded tick in a fresh paused sim
# and compares results, score, snapshot and metrics hashes. Needs the seed's
# metrics log, so seed 1 of a block (the pruning keeps seed 1).
#
# usage: replay_check.sh BLOCK CONDITION SEED OUT_JSON
set -u
cd "$(dirname "$0")/../../.."
BLOCK=$1; COND=$2; SEED=$3; OUT=$4
D=rebuttal/runs/reboot_p3_phaseB_v1/$BLOCK/$COND
SLUG=${COND}_s${SEED}_a1
TMP=$(mktemp -d)
gunzip -c "$D/traces/$SLUG.jsonl.gz" > "$TMP/trace.jsonl"
.venv/bin/python tools/seat/replay_session.py "$TMP/trace.jsonl" \
  --result "$D/logs/$SLUG.log" --metrics "$D/metrics/$SLUG.bin" \
  --sim-binary target/release/thaw-sim --out "$OUT"
rc=$?
rm -rf "$TMP"
exit $rc
