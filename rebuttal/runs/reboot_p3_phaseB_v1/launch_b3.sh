#!/bin/bash
# B3 (p3_design.md section 10, Amendment 4 item 5): the weak model's
# descriptive arms on levm3_1x, seeds 1-6 each: messaging on; a Luna seat 0
# with two scripted rally seats, competent and with seat 2 mistaken at 0.03
# on the tick schedule (one model seat per episode); wake on threat off.
# One runner per arm (the machine is shared).
cd "$(dirname "$0")"
L=./launch_block.sh
H=assigned16_peragentnohintnocond
SEAT=1:heuristic-rally+2:heuristic-rally
MIS=1:heuristic-rally+2:heuristic-rally-mis
$L b3_msg luna low "luna_LEV_assigned16_peragentmsgnohintnocond" 1-6 0.4 --messaging on &
$L b3_seat luna low "luna_LEV_${H}_seat1heuristicrally_seat2heuristicrally" 1-6 0.4 \
  --llm-scripted-seat "$SEAT" &
$L b3_seatmis luna low "luna_LEV_${H}_seat1heuristicrally_seat2heuristicrallymis03tick" 1-6 0.4 \
  --llm-scripted-seat "$MIS" --llm-scripted-seat-mistake-rate 0.03 \
  --llm-scripted-seat-mistake-schedule tick &
$L b3_nowake luna low "luna_LEV_${H}nothreatwake" 1-6 0.4 --llm-wake-on-threat off &
wait
echo "$(date -u +%FT%TZ) B3 blocks done" >> b3_done.log
