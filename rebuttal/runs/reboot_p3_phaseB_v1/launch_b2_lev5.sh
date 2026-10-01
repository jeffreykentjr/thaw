#!/bin/bash
# B2 stage 1 (Amendment 4 item 3): the strong model, GPT-6 Luna medium, on
# the B3b member levm3_1x, seeds 4-5 (seeds 1-3 are the roster check's
# r_luna6m, and its control is B0's), for the interim look at 5 seeds.
cd "$(dirname "$0")"
./launch_block.sh b2_lev_s45 luna6m medium luna6m_LEV_assigned16_peragentnohintnocond 4-5 0.3
echo "$(date -u +%FT%TZ) B2 LEV stage 1 done" >> b2_lev5_done.log
