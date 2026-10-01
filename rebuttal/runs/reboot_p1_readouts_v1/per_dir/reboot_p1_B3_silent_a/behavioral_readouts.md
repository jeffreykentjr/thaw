# Behavioral readouts

Source: ~/code/thaw-alt/rebuttal/runs/reboot_p1_B3_silent_a (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragent | 4 | 0.548 | 0.467 | 0.175 | 2.50 | 1031 | 0 | 13377 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragent | 60 | 4 | 0.429 | 0.571 | 0.786 | - | 0.894 | 0.106 | 137 | 0 | 0.000 | - | - | 0 | 0.126 |
