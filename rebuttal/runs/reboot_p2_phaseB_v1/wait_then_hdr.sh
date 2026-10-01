#!/bin/bash
# Waits for the B0, B1 and B3 blocks, then launches the header bridge.
cd "$(dirname "$0")"
until [ -f b1b3_done.log ] && [ -f b0_done.log ] && [ -f b1dep_done.log ] && [ -f b1twinrg_done.log ]; do sleep 300; done
nohup bash ./launch_hdr.sh > /dev/null 2>&1 &
disown
echo "B1/B3 done; header bridge launched $(date -u +%FT%TZ)"
