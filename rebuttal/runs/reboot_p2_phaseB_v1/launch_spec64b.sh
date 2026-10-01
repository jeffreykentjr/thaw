#!/bin/bash
# B2a sparser arm, second stage: seeds 1-3 at assigned64 averaged 0.550
# (above the 0.3 floor rule), so the arm stays at assigned64.
cd "$(dirname "$0")"
L=./launch_block.sh
A=(--llm-assigned-latency-ticks 64)
S=(--llm-scripted-seat 1:heuristic-mem)
$L b1_spec64b spec luna_SPEC_assigned64_peragentnohint 4-10 0.4 "${A[@]}" --llm-division-hint off &
$L b3_spec64 spec luna_SPEC_assigned64_peragent 1-8 0.4 "${A[@]}" --llm-division-hint on &
$L b3_spec64seat spec luna_SPEC_assigned64_peragentnohint_seat1heuristicmem 1-6 0.4 "${A[@]}" --llm-division-hint off "${S[@]}" &
$L b3_spec64mis spec luna_SPEC_assigned64_peragentnohint_seat1heuristicmemmis03tick 1-6 0.4 "${A[@]}" --llm-division-hint off "${S[@]}" --llm-scripted-seat-mistake-rate 0.03 --llm-scripted-seat-mistake-schedule tick &
wait
echo "$(date -u +%FT%TZ) spec64 stage 2 done" >> spec64b_done.log
