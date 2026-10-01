# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/hdr_r60_b (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsgnocond | 5 | 0.509 | 0.468 | 0.374 | 2.89 | 408 | 60 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGR60_assigned16_peragentmsgnocond | 60 | 5 | 0.429 | 0.714 | 1.000 | 8452 | 0.886 | 0.114 | 137 | 17 | 0.018 | 0.714 | 0.606 | 12 | 0.091 |

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_FOGR60_assigned16_peragentmsgnocond | fog_r60_1x | 5 | 0.374 | 0.539 | 0.53 | 2.89 | 1.99 | 1.38 | 0.00 | 0 | 0.091 | 822 | - | - | - | -/- | - | - |
