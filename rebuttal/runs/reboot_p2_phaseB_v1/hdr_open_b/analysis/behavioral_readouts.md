# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/hdr_open_b (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_FOGOPEN_assigned16_peragentmsgnocond | 5 | 0.526 | 0.440 | 0.933 | 3.33 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_FOGOPEN_assigned16_peragentmsgnocond | fog_open_1x | 5 | 0.933 | 0.518 | 0.06 | 3.33 | 1.97 | 1.20 | 0.00 | 0 | 0.000 | 207 | - | - | - | -/- | - | - |
