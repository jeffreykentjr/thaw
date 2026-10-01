# Behavioral readouts

Source: rebuttal/runs/reboot_p1_phaseA_comms_pa32_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic_comms_FOGR60_per_agent_k32 | 60 | 30 | 0.571 | 0.857 | 0.857 | - | 0.871 | 0.036 | 123 | 62 | 0.031 | 0.524 | 0.505 | 0 | 0.000 |

| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | tolerance shift |
|---|---|---|---|---:|---:|---|---:|
| heuristic_comms | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.112 | [0.084, 0.140] | - |
