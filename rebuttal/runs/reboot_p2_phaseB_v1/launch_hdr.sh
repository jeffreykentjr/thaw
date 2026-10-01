#!/bin/bash
# Header bridge (Amendment 3): Luna, 40k, assigned16, seeds 1-10, header off.
# Fog pair with the P1 instrument (messaging on, hint on); thaw-front pair
# with the P2 gate arm (messaging off, hint off).
cd "$(dirname "$0")"
L=./launch_block.sh
F=(--llm-assigned-latency-ticks 16 --messaging on --llm-condition-header off)
T=(--llm-assigned-latency-ticks 16 --llm-division-hint off --llm-condition-header off)
$L hdr_r60_a fog luna_FOGR60_assigned16_peragentmsgnocond 1-5 0.4 "${F[@]}" &
$L hdr_r60_b fog luna_FOGR60_assigned16_peragentmsgnocond 6-10 0.4 "${F[@]}" &
$L hdr_open_a fog luna_FOGOPEN_assigned16_peragentmsgnocond 1-5 0.4 "${F[@]}" &
$L hdr_open_b fog luna_FOGOPEN_assigned16_peragentmsgnocond 6-10 0.4 "${F[@]}" &
$L hdr_thaw_a thawfront luna_THAW_assigned16_peragentnohintnocond 1-5 0.4 "${T[@]}" &
$L hdr_thaw_b thawfront luna_THAW_assigned16_peragentnohintnocond 6-10 0.4 "${T[@]}" &
$L hdr_ctl_a thawfront luna_E133B50_assigned16_peragentnohintnocond 1-5 0.4 "${T[@]}" &
$L hdr_ctl_b thawfront luna_E133B50_assigned16_peragentnohintnocond 6-10 0.4 "${T[@]}" &
wait
echo "$(date -u +%FT%TZ) header bridge done" >> hdr_done.log
