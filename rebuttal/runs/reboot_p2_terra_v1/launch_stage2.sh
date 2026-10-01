#!/bin/bash
# Amendment 4, stage 2: seeds 3-6 on both arms. Stage 1 measured 7.9 USD
# per frontfog_1x episode and 2.4 per spec_1x assigned64 episode; the
# 8 episodes project to about 41 USD (52 with a 25 percent margin), inside
# the 137 USD left under the 300 cap, so no seeds are cut.
cd "$(dirname "$0")"
L=./launch_block.sh
S=(--llm-assigned-latency-ticks 64 --llm-division-hint off)
F=(--llm-assigned-latency-ticks 16 --messaging on)
for s in 3 4 5 6; do
  $L spec64_s$s spec terra_SPEC_assigned64_peragentnohint $s 1.5 "${S[@]}" &
  $L ff_s$s thawfront terra_FRONTFOG_assigned16_peragentmsg $s 5 "${F[@]}" &
done
wait
echo "$(date -u +%FT%TZ) stage 2 done" >> stage2_done.log
