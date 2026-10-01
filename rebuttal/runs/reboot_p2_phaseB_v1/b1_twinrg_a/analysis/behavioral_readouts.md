# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b1_twinrg_a (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_E133B50_assigned16_peragentnohintregrow | 5 | 0.542 | 0.448 | 0.640 | 3.11 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_E133B50_assigned16_peragentnohintregrow | econ_m133_b50_1x | 5 | 0.640 | 0.513 | 0.25 | 3.11 | 1.98 | 1.29 | 0.00 | 0 | 0.091 | 0 | - | - | - | -/- | - | - |
