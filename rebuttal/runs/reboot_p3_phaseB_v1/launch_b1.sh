#!/bin/bash
# B1 (Amendment 4): the weak model, GPT-5.6 Luna at effort low.
# levm3_1x seeds 4-10 (seeds 1-3 are the roster check's r_luna), the twin
# scalem3_1x seeds 4-10 (seeds 1-3 are B0's), and foglev_1x with messaging
# (wake on message on) and silent, seeds 1-10 each. Six runners (the machine is shared).
cd "$(dirname "$0")"
L=./launch_block.sh
H=assigned16_peragentnohintnocond
HM=assigned16_peragentmsgnohintnocond
$L b1_lev luna low "luna_LEV_$H" 4-10 0.4 &
$L b1_s3 luna low "luna_S3_$H" 4-10 0.4 &
$L b1_flmsg_a luna low "luna_FOGLEV_$HM" 1-5 0.4 --messaging on &
$L b1_flmsg_b luna low "luna_FOGLEV_$HM" 6-10 0.4 --messaging on &
$L b1_flsil_a luna low "luna_FOGLEV_$H" 1-5 0.4 &
$L b1_flsil_b luna low "luna_FOGLEV_$H" 6-10 0.4 &
wait
echo "$(date -u +%FT%TZ) B1 blocks done" >> b1_done.log
