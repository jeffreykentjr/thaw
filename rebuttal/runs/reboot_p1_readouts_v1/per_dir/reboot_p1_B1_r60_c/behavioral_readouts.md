# Behavioral readouts

Source: ~/code/thaw-alt/rebuttal/runs/reboot_p1_B1_r60_c (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg | 5 | 0.510 | 0.442 | 0.201 | 2.16 | 1141 | 0 | 13072 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg | 60 | 5 | 0.571 | 0.857 | 0.857 | 7996 | 0.875 | 0.125 | 137 | 8 | 0.015 | 0.500 | 0.500 | 7 | 0.062 |
