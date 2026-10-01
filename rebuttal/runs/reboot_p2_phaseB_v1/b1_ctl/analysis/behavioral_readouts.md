# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b1_ctl (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_E133B50_assigned16_peragentnohint | 7 | 0.545 | 0.455 | 0.711 | 3.28 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_E133B50_assigned16_peragentnohint | econ_m133_b50_1x | 7 | 0.711 | 0.528 | 0.19 | 3.28 | 1.98 | 1.29 | 0.00 | 0 | 0.062 | 0 | - | - | - | -/- | - | - |
