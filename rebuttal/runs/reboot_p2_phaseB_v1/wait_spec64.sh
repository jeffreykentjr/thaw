#!/bin/bash
cd "$(dirname "$0")"
until grep -q " end " b1_spec64/launch.log 2>/dev/null; do sleep 300; done
grep -h "outcome=" b1_spec64/runner.log
