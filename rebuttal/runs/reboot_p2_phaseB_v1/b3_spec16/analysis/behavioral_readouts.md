# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b3_spec16 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_SPEC_assigned16_peragent | 8 | 0.548 | 0.476 | 0.734 | 3.00 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_SPEC_assigned16_peragent | spec_1x | 8 | 0.734 | 0.566 | 0.22 | 3.00 | 2.00 | 1.32 | 0.00 | 0 | 0.100 | 6828 | - | - | - | -/- | - | - |
