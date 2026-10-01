# Behavioral readouts

Source: ~/code/thaw-alt/rebuttal/runs/reboot_p1_B2_r60_s2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FOGR60_assigned16_peragentmsg | 1 | 0.544 | 0.460 | 0.253 | 3.17 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FOGR60_assigned16_peragentmsg | 60 | 1 | 0.429 | 0.857 | 1.000 | 5383 | 0.900 | 0.100 | 137 | 14 | 0.005 | 1.000 | 0.955 | 8 | 0.050 |
