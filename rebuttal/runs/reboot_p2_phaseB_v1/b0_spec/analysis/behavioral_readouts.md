# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b0_spec (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_L0_assigned16_peragentnohint | 3 | 0.542 | 0.472 | 0.786 | 3.11 | 0 | 100 | 18000 |
| luna_SPEC_assigned16_peragentnohint | 3 | 0.539 | 0.461 | 0.680 | 3.11 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_L0_assigned16_peragentnohint | level0_1x | 3 | 0.786 | 0.608 | 0.11 | 3.11 | 1.99 | 1.30 | 0.00 | 0 | 0.065 | 2329 | - | - | - | -/- | - | - |
| luna_SPEC_assigned16_peragentnohint | spec_1x | 3 | 0.680 | 0.493 | 0.17 | 3.11 | 1.99 | 1.48 | 0.00 | 0 | 0.033 | 9384 | - | - | - | -/- | - | - |
