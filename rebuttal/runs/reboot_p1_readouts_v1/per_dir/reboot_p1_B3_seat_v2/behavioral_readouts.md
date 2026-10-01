# Behavioral readouts

Source: ~/code/thaw-integrate/rebuttal/runs/reboot_p1_B3_seat_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg_seat1heuristiccomms | 6 | 0.149 | 0.458 | 0.773 | 3.33 | 1080 | 0 | 16120 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg_seat1heuristiccomms | 60 | 6 | 0.571 | 0.857 | 0.857 | 13226 | 0.920 | 0.080 | 137 | 39 | 0.020 | 0.588 | 0.563 | 29 | 0.027 |
