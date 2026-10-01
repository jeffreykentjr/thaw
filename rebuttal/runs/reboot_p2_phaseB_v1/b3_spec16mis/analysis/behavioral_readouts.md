# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/b3_spec16mis (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_SPEC_assigned16_peragentnohint_seat1heuristicmemmis03tick | 6 | 0.111 | 0.400 | 0.933 | 2.67 | 549 | 0 | 15330 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_SPEC_assigned16_peragentnohint_seat1heuristicmemmis03tick | spec_1x | 6 | 0.933 | 0.571 | 0.21 | 2.67 | 1.92 | 1.60 | 0.00 | 0 | 0.000 | 6327 | - | - | - | -/- | - | - |
