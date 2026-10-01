# Behavioral readouts

Source: rebuttal/runs/reboot_p2_phaseB_v1/hdr_thaw_a (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_THAW_assigned16_peragentnohintnocond | 5 | 0.545 | 0.444 | 0.444 | 3.37 | 0 | 100 | 18000 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## P2 readouts

Medians over episodes. Definitions: tools/experiments/p2_readouts.py and docs/reboot/p2_design.md section 4.

| condition | config | n | division | lane_err | crossings/kt | power/kt | eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | late_unlocked |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| luna_THAW_assigned16_peragentnohintnocond | thaw_econ133_1x | 5 | 0.444 | 0.550 | 0.28 | 3.37 | 1.98 | 1.29 | 0.00 | 0 | 0.094 | 1408 | - | - | - | -/- | 1098 | 0.528 |
