#!/bin/bash
# E3 throughput benchmark, as in paper/arxiv/docs/supplementary_experiments.md (E3, Commands).
set -u
cd "$(dirname "$0")/../../../.."
OUT=rebuttal/runs/arxiv_supplementary_20260928/e3_throughput; mkdir -p "$OUT"
{ sysctl -n machdep.cpu.brand_string hw.ncpu hw.physicalcpu \
    hw.perflevel0.physicalcpu hw.perflevel1.physicalcpu hw.memsize
  sw_vers; rustc -V; shasum -a 256 target/release/thaw-sim; git rev-parse HEAD
} > "$OUT/hardware.txt"
echo "$(date -u +%FT%TZ) start load: $(uptime)" >> "$OUT/load.log"
for rep in 1 2 3; do
  for cfg in level0_1x scalem3_1x scalem4_1x; do
    for n in 1 4 16 64; do
      seeds=$(python3 -c "print(','.join(str(i) for i in range(1, $n + 1)))")
      THAW_SIM_BINARY=target/release/thaw-sim .venv/bin/python tools/bench_headless.py \
        --config "$cfg" --seeds "$seeds" --steps 2000 \
        --out "$OUT/${cfg}_n${n}_rep${rep}.json" >> "$OUT/bench.log" 2>&1
      echo "$(date -u +%FT%TZ) done ${cfg} n${n} rep${rep} rc=$? load: $(uptime | sed 's/.*load averages: //')" >> "$OUT/load.log"
    done
  done
done
echo "$(date -u +%FT%TZ) end" >> "$OUT/load.log"
