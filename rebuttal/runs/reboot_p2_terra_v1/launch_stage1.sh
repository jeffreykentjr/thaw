#!/bin/bash
# Amendment 4, stage 1: Terra seeds 1 and 2 on each arm, one runner per seed.
cd "$(dirname "$0")"
L=./launch_block.sh
S=(--llm-assigned-latency-ticks 64 --llm-division-hint off)
F=(--llm-assigned-latency-ticks 16 --messaging on)
$L spec64_s1 spec terra_SPEC_assigned64_peragentnohint 1 5 "${S[@]}" &
$L spec64_s2 spec terra_SPEC_assigned64_peragentnohint 2 5 "${S[@]}" &
$L ff_s1 thawfront terra_FRONTFOG_assigned16_peragentmsg 1 5 "${F[@]}" &
$L ff_s2 thawfront terra_FRONTFOG_assigned16_peragentmsg 2 5 "${F[@]}" &
wait
echo "$(date -u +%FT%TZ) stage 1 done" >> stage1_done.log
