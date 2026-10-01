# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/ff_a (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FRONTFOG_assigned16_peragentmsg | 5 | 0.527 | 0.474 | 0.093 | 3.44 | 635 | 38 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FRONTFOG_assigned16_peragentmsg | 60 | 5 | 0.571 | 0.857 | 1.000 | 6407 | 0.872 | 0.128 | 137 | 6 | 0.004 | 0.667 | 0.667 | 4 | 0.026 |

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_FRONTFOG_assigned16_peragentmsg | frontfog_1x | 5 | 0.093 | 0.667 | 0.57 | 3.44 | 1.99 | 1.47 | 0.00 | 0 | 0.026 | 591 | - | - | - | -/- | 530 | 0.268 |
