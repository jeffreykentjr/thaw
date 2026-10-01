# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b0_bridge120 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg | 10 | 0.520 | 0.471 | 0.290 | 2.70 | 672 | 34 | 17609 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsg | 60 | 10 | 0.571 | 0.714 | 0.857 | 7801 | 0.902 | 0.098 | 137 | 12 | 0.018 | 0.500 | 0.500 | 9 | 0.064 |

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_FOGR60_assigned16_peragentmsg | fog_r60_1x | 10 | 0.290 | 0.597 | 0.53 | 2.70 | 1.99 | 1.37 | 0.00 | 0 | 0.064 | 476 | - | - | - | -/- | - | - |
