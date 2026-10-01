#!/bin/bash
# Roster check (p3_design.md Amendment 3): 3 seeds each on levm3_1x at the
# gate arm of GPT-6 Sol (solm, medium), GPT-6 Luna (luna6m, medium) and
# GPT-5.6 Luna (luna, low). Sol is split by seed to keep wall time down.
cd "$(dirname "$0")"
L=./launch_block.sh
C=LEV_assigned16_peragentnohintnocond
$L r_solm_a solm medium "solm_$C" 1 4.5 &
$L r_solm_b solm medium "solm_$C" 2 4.5 &
$L r_solm_c solm medium "solm_$C" 3 4.5 &
$L r_luna6m luna6m medium "luna6m_$C" 1-3 0.4 &
$L r_luna luna low "luna_$C" 1-3 0.5 &
wait
echo "$(date -u +%FT%TZ) roster blocks done" >> roster_done.log
