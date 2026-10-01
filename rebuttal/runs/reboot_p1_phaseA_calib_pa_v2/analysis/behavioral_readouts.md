# Behavioral readouts

Source: rebuttal/runs/reboot_p1_phaseA_calib_pa_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic_mem_FOGR60_per_agent_k16 | 60 | 30 | 0.429 | 0.857 | 0.857 | - | 0.907 | 0.026 | 121 | 0 | 0.000 | - | - | 0 | 0.046 |
| heuristic_mem_FOGR60_per_agent_k24 | 60 | 30 | 0.429 | 0.857 | 0.857 | - | 0.895 | 0.060 | 121 | 0 | 0.000 | - | - | 0 | 0.053 |
| heuristic_mem_FOGR60_per_agent_k32 | 60 | 30 | 0.286 | 0.857 | 0.857 | - | 0.869 | 0.036 | 121 | 0 | 0.000 | - | - | 0 | 0.065 |
| heuristic_mem_FOGR60_per_agent_k48 | 60 | 30 | 0.286 | 0.857 | 0.857 | - | 0.800 | 0.000 | 121 | 0 | 0.000 | - | - | 0 | 0.100 |
| heuristic_shared_FOGR60_per_agent_k16 | 60 | 30 | 0.857 | 0.857 | 0.857 | - | 0.953 | 0.024 | 121 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_per_agent_k24 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.946 | 0.057 | 121 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_per_agent_k32 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.938 | 0.034 | 121 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_per_agent_k48 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.905 | 0.048 | 130 | 0 | 0.000 | - | - | 0 | 0.000 |

| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | tolerance shift |
|---|---|---|---|---:|---:|---|---:|
| heuristic_mem | per_agent_k16 | FOGOPEN | FOGR60 | 30 | 0.003 | [0.000, 0.009] | 2.7 |
| heuristic_mem | per_agent_k24 | FOGOPEN | FOGR60 | 30 | 0.030 | [0.015, 0.047] | 2.7 |
| heuristic_mem | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.114 | [0.085, 0.141] | 2.7 |
| heuristic_mem | per_agent_k48 | FOGOPEN | FOGR60 | 30 | 0.126 | [0.110, 0.142] | 2.7 |
