# Behavioral readouts

Source: ~/code/thaw-integrate/rebuttal/runs/reboot_p1_B3_central_v2b (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned8 | 4 | 0.563 | 0.475 | 0.816 | 2.03 | 1362 | 0 | 12828 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned8 | 60 | 4 | 0.571 | 0.571 | 0.643 | - | 0.937 | 0.063 | 152 | 0 | 0.000 | - | - | 0 | 0.000 |
