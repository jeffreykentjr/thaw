#!/bin/bash
# B0 episode blocks (Luna). Legibility decided the cells: Luna failed the
# depletion and scale sets, so no DEP or SM4 smoke (p2_design.md section 7,
# entry condition 3).
cd "$(dirname "$0")"
L=./launch_block.sh
$L b0_ctl thawfront luna_E133B50_assigned16_peragentnohint,luna_E133B50_assigned16_peragent 1-3 0.4 \
  --llm-assigned-latency-ticks 16 --llm-division-hint off,on --llm-workers 2 &
$L b0_spec spec luna_L0_assigned16_peragentnohint,luna_SPEC_assigned16_peragentnohint 1-3 0.4 \
  --llm-assigned-latency-ticks 16 --llm-division-hint off --llm-workers 2 &
$L b0_thaw thawfront luna_THAW_assigned16_peragentnohint 1 0.4 \
  --llm-assigned-latency-ticks 16 --llm-division-hint off &
$L b0_bridge40 fog luna_FOGR60_assigned16_peragentmsg 11-20 0.4 \
  --llm-assigned-latency-ticks 16 --messaging on &
$L b0_bridge120 fog luna_FOGR60_assigned16_peragentmsg 11-20 0.6 \
  --llm-assigned-latency-ticks 16 --messaging on --llm-context-budget 120000 &
wait
echo "$(date -u +%FT%TZ) B0 blocks done" >> b0_done.log
