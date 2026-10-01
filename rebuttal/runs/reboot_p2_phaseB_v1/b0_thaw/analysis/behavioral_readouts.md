# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b0_thaw (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_THAW_assigned16_peragentnohint | 1 | 0.549 | 0.469 | 0.281 | 3.50 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_THAW_assigned16_peragentnohint | thaw_econ133_1x | 1 | 0.281 | 0.437 | 0.31 | 3.50 | 1.99 | 1.35 | 0.00 | 0 | 0.121 | 1190 | - | - | - | -/- | 2510 | 0.372 |
