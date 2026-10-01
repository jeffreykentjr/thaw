#!/bin/bash
# B1a twin variant with the regrowth line (Amendment 2): econ_m133_b50_1x
# with --llm-node-regrowth-rule on, seeds 1-10 as the deplete_1x block.
cd "$(dirname "$0")"
L=./launch_block.sh
A=(--llm-assigned-latency-ticks 16 --llm-division-hint off --llm-node-regrowth-rule on)
$L b1_twinrg_a deplete luna_E133B50_assigned16_peragentnohintregrow 1-5 0.4 "${A[@]}" &
$L b1_twinrg_b deplete luna_E133B50_assigned16_peragentnohintregrow 6-10 0.4 "${A[@]}" &
wait
echo "$(date -u +%FT%TZ) B1 twin variant done" >> b1twinrg_done.log
