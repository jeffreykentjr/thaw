#!/bin/bash
# B2 stage 2 (Amendment 4 item 3), GPT-6 Luna medium. The interim look on
# levm3_1x at 5 seeds (strong 1.000, weak about 0.77) fires neither the
# ceiling nor the futility rule, so the member goes to 10 seeds (6-10).
# A1: the weak model is below 0.95 on foglev_1x, so the strong model runs
# both arms, messaging and silent, seeds 1-5 for their interim look.
cd "$(dirname "$0")"
L=./launch_block.sh
H=assigned16_peragentnohintnocond
HM=assigned16_peragentmsgnohintnocond
$L b2_lev_s68 luna6m medium "luna6m_LEV_$H" 6-8 0.3 &
$L b2_lev_s910 luna6m medium "luna6m_LEV_$H" 9-10 0.3 &
$L b2_flmsg_s15 luna6m medium "luna6m_FOGLEV_$HM" 1-5 0.3 --messaging on &
$L b2_flsil_s15 luna6m medium "luna6m_FOGLEV_$H" 1-5 0.3 &
wait
echo "$(date -u +%FT%TZ) B2 stage 2 done" >> b2_s2_done.log
