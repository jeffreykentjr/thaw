#!/bin/bash
# Sol as the descriptive third model (Amendment 4 item 4): GPT-6 Luna medium
# is below 0.95 at 10 seeds only on foglev_1x silent (0.917; messaging 0.962),
# so GPT-6 Sol (solm, medium) runs that arm, seeds 1-5, one runner per seed,
# paired by seed with both Luna models.
cd "$(dirname "$0")"
L=./launch_block.sh
for s in 1 2 3 4 5; do
  $L "sol_flsil_s$s" solm medium solm_FOGLEV_assigned16_peragentnohintnocond "$s" 3.5 &
done
wait
echo "$(date -u +%FT%TZ) Sol blocks done" >> sol_done.log
