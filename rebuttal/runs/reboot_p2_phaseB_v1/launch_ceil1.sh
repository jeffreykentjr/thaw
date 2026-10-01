#!/bin/bash
# Ceiling runs after B1 (Amendment 1, addendum after B1 and B3):
# frontfog_1x on the P1 fog instrument, and the first 3 seeds of the B2a
# sparser arm (assigned64, hint off).
cd "$(dirname "$0")"
L=./launch_block.sh
F=(--llm-assigned-latency-ticks 16 --messaging on)
$L ff_a thawfront luna_FRONTFOG_assigned16_peragentmsg 1-5 0.4 "${F[@]}" &
$L ff_b thawfront luna_FRONTFOG_assigned16_peragentmsg 6-10 0.4 "${F[@]}" &
$L b1_spec64 spec luna_SPEC_assigned64_peragentnohint 1-3 0.4 --llm-assigned-latency-ticks 64 --llm-division-hint off &
wait
echo "$(date -u +%FT%TZ) ceiling runs, first stage, done" >> ceil1_done.log
