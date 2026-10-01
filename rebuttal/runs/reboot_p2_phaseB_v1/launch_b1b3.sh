#!/bin/bash
# B1 (Luna, gate arm) and B3 (the B2a interventions at assigned16). Luna runs
# no B1a or B2b cells: it failed those legibility sets (Amendment 1 addendum).
# B3 runs beside B1: it does not depend on B1's results, and the budget
# covers both.
cd "$(dirname "$0")"
L=./launch_block.sh
A16=(--llm-assigned-latency-ticks 16)
$L b1_ctl thawfront luna_E133B50_assigned16_peragentnohint 4-10 0.4 "${A16[@]}" --llm-division-hint off &
$L b1_thaw thawfront luna_THAW_assigned16_peragentnohint 2-10 0.4 "${A16[@]}" --llm-division-hint off &
$L b1_spec spec luna_SPEC_assigned16_peragentnohint 4-10 0.4 "${A16[@]}" --llm-division-hint off &
$L b3_spec16 spec luna_SPEC_assigned16_peragent 1-8 0.4 "${A16[@]}" --llm-division-hint on &
$L b3_spec16seat spec luna_SPEC_assigned16_peragentnohint_seat1heuristicmem 1-6 0.4 "${A16[@]}" \
  --llm-division-hint off --llm-scripted-seat 1:heuristic-mem &
$L b3_spec16mis spec luna_SPEC_assigned16_peragentnohint_seat1heuristicmemmis03tick 1-6 0.4 "${A16[@]}" \
  --llm-division-hint off --llm-scripted-seat 1:heuristic-mem \
  --llm-scripted-seat-mistake-rate 0.03 --llm-scripted-seat-mistake-schedule tick &
wait
echo "$(date -u +%FT%TZ) B1 and B3 blocks done" >> b1b3_done.log
