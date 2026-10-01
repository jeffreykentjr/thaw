# Behavioral readouts

Source: rebuttal/runs/reboot_p2_terra_v1/ff_s6 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | 1 | 0.486 | 0.455 | 0.243 | 3.22 | 1080 | 0 | 16787 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | 60 | 1 | 0.429 | 0.714 | 1.000 | 9607 | 0.821 | 0.179 | 137 | 38 | 0.048 | 0.875 | 0.833 | 25 | 0.047 |

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| terra_FRONTFOG_assigned16_peragentmsg | frontfog_1x | 1 | 0.243 | 0.639 | 0.80 | 3.22 | 1.98 | 1.58 | 0.00 | 0 | 0.047 | 705 | - | - | - | -/- | 5659 | 0.029 |
