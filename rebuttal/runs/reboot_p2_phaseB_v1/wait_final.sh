#!/bin/bash
# Waits for the header bridge, the frontfog block and the spec64 stage 2.
cd "$(dirname "$0")"
until [ -f hdr_done.log ] && [ -f ceil1_done.log ] && [ -f spec64b_done.log ]; do sleep 300; done
echo "all remaining blocks done $(date -u +%FT%TZ)"
