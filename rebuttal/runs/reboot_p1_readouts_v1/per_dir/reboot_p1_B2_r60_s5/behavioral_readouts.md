# Behavioral readouts

Source: ~/code/thaw-alt/rebuttal/runs/reboot_p1_B2_r60_s5 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FOGR60_assigned16_peragentmsg | 1 | 0.531 | 0.477 | 0.402 | 3.39 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FOGR60_assigned16_peragentmsg | 60 | 1 | 0.571 | 0.857 | 1.000 | 7703 | 0.861 | 0.139 | 153 | 28 | 0.026 | 0.667 | 0.644 | 13 | 0.000 |
