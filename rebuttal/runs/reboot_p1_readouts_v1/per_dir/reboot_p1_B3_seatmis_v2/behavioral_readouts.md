# Behavioral readouts

Source: ~/code/thaw-integrate/rebuttal/runs/reboot_p1_B3_seatmis_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg_seat1heuristiccommsmis03tick | 6 | 0.118 | 0.436 | 0.523 | 2.94 | 1033 | 0 | 15878 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg_seat1heuristiccommsmis03tick | 60 | 6 | 0.571 | 0.857 | 1.000 | 10437 | 0.790 | 0.210 | 137 | 52 | 0.029 | 0.395 | 0.378 | 40 | 0.041 |
