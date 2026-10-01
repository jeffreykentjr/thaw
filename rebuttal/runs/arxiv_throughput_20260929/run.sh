#!/bin/bash
# Headless throughput for the arXiv appendix, 2026-09-29: idle machine, release
# build of reboot/manifesto, level0_1x, 19,200 ticks per copy, 5 repetitions.
set -eu
cd "$(dirname "$0")/../../.."
D=rebuttal/runs/arxiv_throughput_20260929
export THAW_SIM_BINARY=$PWD/target/release/thaw-sim
{ sysctl -n machdep.cpu.brand_string hw.ncpu hw.memsize; sw_vers -productVersion; git rev-parse HEAD; shasum -a 256 target/release/thaw-sim; } > $D/hardware.txt
for rep in 1 2 3 4 5; do
  for n in 1 4 16; do
    seeds=$(seq -s, 1 $n | sed 's/,$//')
    for k in 1 4 16 64; do
      steps=$((19200 / k))
      uptime >> $D/load.log
      .venv/bin/python tools/bench_headless.py --config level0_1x --seeds "$seeds" \
        --steps $steps --ticks-per-step $k --out $D/n${n}_k${k}_rep${rep}.json
    done
  done
done
echo done >> $D/load.log
