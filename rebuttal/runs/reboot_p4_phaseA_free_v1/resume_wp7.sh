#!/usr/bin/env bash
set -euo pipefail
cd ~/Documents/scratch/thaw-p4-phaseb
printf 'WP7 restart %s\n' "$(date -u +%FT%TZ)"
.venv/bin/python tools/probes/p4/run_calib.py \
  --cells docs/reboot/p4_wp2/wp7_a3b_cells.json \
  --out docs/reboot/p4_wp2/wp7_a3b_rows.jsonl --workers 4 \
  --sim-binary target/release/thaw-sim \
  --scratch rebuttal/runs/reboot_p4_phaseA_free_v1/wp7_scratch
printf 'WP7 completed %s\n' "$(date -u +%FT%TZ)"
