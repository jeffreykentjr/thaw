#!/bin/bash
# B2 stage 3 (Amendment 4 item 3), GPT-6 Luna medium on A1 (foglev_1x). The
# interim look at 5 seeds (strong: messaging 0.923, silent 0.845; weak at 10:
# 0.723, 0.727) fires neither the ceiling nor the futility rule, so both arms
# go to 10 seeds (6-10), two runners per arm.
cd "$(dirname "$0")"
L=./launch_block.sh
H=assigned16_peragentnohintnocond
HM=assigned16_peragentmsgnohintnocond
$L b2_flmsg_s68 luna6m medium "luna6m_FOGLEV_$HM" 6-8 0.3 --messaging on &
$L b2_flmsg_s910 luna6m medium "luna6m_FOGLEV_$HM" 9-10 0.3 --messaging on &
$L b2_flsil_s68 luna6m medium "luna6m_FOGLEV_$H" 6-8 0.3 &
$L b2_flsil_s910 luna6m medium "luna6m_FOGLEV_$H" 9-10 0.3 &
wait
echo "$(date -u +%FT%TZ) B2 stage 3 done" >> b2_s3_done.log
