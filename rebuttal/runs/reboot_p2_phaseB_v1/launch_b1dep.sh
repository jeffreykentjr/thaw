#!/bin/bash
# B1 on deplete_1x after Amendment 2 (Luna passed the fixed depletion set).
# Split in two out-dirs so it finishes beside B1 and B3.
cd "$(dirname "$0")"
L=./launch_block.sh
$L b1_dep_a deplete luna_DEP_assigned16_peragentnohint 1-5 0.4 --llm-assigned-latency-ticks 16 --llm-division-hint off &
$L b1_dep_b deplete luna_DEP_assigned16_peragentnohint 6-10 0.4 --llm-assigned-latency-ticks 16 --llm-division-hint off &
wait
echo "$(date -u +%FT%TZ) B1 deplete done" >> b1dep_done.log
