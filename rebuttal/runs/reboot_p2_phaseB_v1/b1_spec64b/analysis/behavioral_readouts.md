# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b1_spec64b (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_SPEC_assigned64_peragentnohint | 7 | 0.529 | 0.496 | 0.500 | 2.34 | 1140 | 0 | 9233 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_SPEC_assigned64_peragentnohint | spec_1x | 7 | 0.500 | 0.624 | 0.38 | 2.34 | 2.00 | 1.08 | 0.00 | 0 | 0.125 | 11170 | - | - | - | -/- | - | - |
