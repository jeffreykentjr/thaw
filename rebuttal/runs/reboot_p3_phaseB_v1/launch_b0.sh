#!/bin/bash
# B0 (Amendment 4): the scalem3_1x control, header off, seeds 1-3 for the
# weak (GPT-5.6 Luna, low) and strong (GPT-6 Luna, medium) models, one seed
# per runner; then the channel and threat legibility sets for both.
cd "$(dirname "$0")"
L=./launch_block.sh
C=S3_assigned16_peragentnohintnocond
for s in 1 2 3; do
  $L "b0_ctl_luna_s$s" luna low "luna_$C" "$s" 0.4 &
  $L "b0_ctl_luna6m_s$s" luna6m medium "luna6m_$C" "$s" 0.3 &
done
./run_legibility.sh luna openai.gpt-5.6-luna us-east-2 low 0.3 channel threat > b0_legibility_luna.out 2>&1 &
./run_legibility.sh luna6m openai.gpt-6-luna us-east-1 medium 0.3 channel threat > b0_legibility_luna6m.out 2>&1 &
wait
echo "$(date -u +%FT%TZ) B0 blocks done" >> b0_done.log
