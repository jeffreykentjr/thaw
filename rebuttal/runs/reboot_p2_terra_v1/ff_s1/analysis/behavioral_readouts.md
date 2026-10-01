# Behavioral readouts

Source: rebuttal/runs/reboot_p2_terra_v1/ff_s1 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | 1 | 0.504 | 0.494 | 0.344 | 3.28 | 41 | 94 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | 60 | 1 | 0.571 | 0.714 | 0.857 | - | 0.818 | 0.182 | 146 | 42 | 0.030 | 0.778 | 0.783 | 19 | 0.023 |

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | frontfog_1x | 1 | 0.344 | 0.481 | 0.83 | 3.28 | 2.00 | 1.49 | 0.00 | 0 | 0.023 | 769 | - | - | - | -/- | 410 | 0.250 |
