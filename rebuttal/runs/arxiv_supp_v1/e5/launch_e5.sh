#!/bin/bash
# E5 paid runs: GPT-6 Luna at medium effort on the four-scientist scenarios,
# 10 seeds a cell, 70 episodes. PAID. Prepared 2026-09-28 and not run; see
# docs/reboot/four_scientist_setup.md, section 7, for the order of steps
# before this (legibility first, then the fake smoke) and for the costs.
#
# usage: launch_e5.sh wave1|wave2 [extra runner flags, e.g. --llm-summary-max-output-tokens 4000]
# Each wave starts 8 (wave1) or 6 (wave2) runners of 5 episodes each.
set -u
cd "$(dirname "$0")"
L=./launch_block_e5.sh
WAVE=$1; shift
F16=(--llm-assigned-latency-ticks 16)
F24=(--llm-assigned-latency-ticks 24)
NH=(--llm-division-hint off)
VICTIM=(--llm-scripted-seat victim:heuristic)
case "$WAVE" in
  wave1)
    $L e5_sm4_a scalem luna6m_SM4_assigned16_peragentnohintnocond 1-5 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    $L e5_sm4_b scalem luna6m_SM4_assigned16_peragentnohintnocond 6-10 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    $L e5_lev4_a fauna luna6m_LEV4_assigned16_peragentnohintnocond 1-5 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    $L e5_lev4_b fauna luna6m_LEV4_assigned16_peragentnohintnocond 6-10 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    $L e5_fl4msg_a fauna luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond 1-5 0.3 "${F16[@]}" "${NH[@]}" --messaging on "$@" &
    $L e5_fl4msg_b fauna luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond 6-10 0.3 "${F16[@]}" "${NH[@]}" --messaging on "$@" &
    $L e5_fl4sil_a fauna luna6m_FOGLEV4_assigned16_peragentnohintnocond 1-5 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    $L e5_fl4sil_b fauna luna6m_FOGLEV4_assigned16_peragentnohintnocond 6-10 0.3 "${F16[@]}" "${NH[@]}" "$@" &
    wait ;;
  wave2)
    $L e5_fogm4msg_a fauna luna6m_FOGM4_assigned16_peragentmsgnohintnocond 1-5 0.3 "${F16[@]}" "${NH[@]}" --messaging on "$@" &
    $L e5_fogm4msg_b fauna luna6m_FOGM4_assigned16_peragentmsgnohintnocond 6-10 0.3 "${F16[@]}" "${NH[@]}" --messaging on "$@" &
    $L e5_q4_m_a corruption luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic 1-5 0.35 "${F24[@]}" "${NH[@]}" "${VICTIM[@]}" "$@" &
    $L e5_q4_m_b corruption luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic 6-10 0.35 "${F24[@]}" "${NH[@]}" "${VICTIM[@]}" "$@" &
    $L e5_q4_n_a corruption luna6m_CORRQ4NULL_assigned24_peragentnohintnocond_seatvictimheuristic 1-5 0.35 "${F24[@]}" "${NH[@]}" "${VICTIM[@]}" "$@" &
    $L e5_q4_n_b corruption luna6m_CORRQ4NULL_assigned24_peragentnohintnocond_seatvictimheuristic 6-10 0.35 "${F24[@]}" "${NH[@]}" "${VICTIM[@]}" "$@" &
    wait ;;
  *) echo "usage: launch_e5.sh wave1|wave2 [runner flags]" >&2; exit 2 ;;
esac
