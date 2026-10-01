# Behavioral readouts

Source: rebuttal/runs/reboot_p2_terra_v1/spec64_s6 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_SPEC_assigned64_peragentnohint | 1 | 0.649 | 0.472 | 0.562 | 2.26 | 999 | 0 | 13293 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| terra_SPEC_assigned64_peragentnohint | spec_1x | 1 | 0.562 | 0.483 | 0.45 | 2.26 | 2.00 | 1.14 | 0.00 | 0 | 0.000 | 15350 | - | - | - | -/- | - | - |
