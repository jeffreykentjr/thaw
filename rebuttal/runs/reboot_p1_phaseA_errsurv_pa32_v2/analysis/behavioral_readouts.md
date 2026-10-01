# Behavioral readouts

Source: rebuttal/runs/reboot_p1_phaseA_errsurv_pa32_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic_comms_mis03_FOGR60_per_agent_k32 | 60 | 30 | 0.571 | 0.857 | 1.000 | 5122 | 0.789 | 0.044 | 124 | 56 | 0.037 | 0.434 | 0.427 | 0 | 0.000 |
| heuristic_comms_mis03_tick_FOGR60_per_agent_k32 | 60 | 30 | 0.571 | 0.857 | 0.857 | 4243 | 0.750 | 0.000 | 121 | 54 | 0.036 | 0.433 | 0.421 | 0 | 0.000 |
| heuristic_comms_mis_FOGR60_per_agent_k32 | 60 | 30 | 0.571 | 0.857 | 1.000 | 4228 | 0.625 | 0.000 | 121 | 32 | 0.040 | 0.368 | 0.347 | 0 | 0.000 |
| heuristic_comms_mis_tick_FOGR60_per_agent_k32 | 60 | 30 | 0.571 | 0.857 | 1.000 | 4333 | 0.563 | 0.000 | 125 | 27 | 0.038 | 0.364 | 0.356 | 0 | 0.000 |
| heuristic_mem_mis03_FOGR60_per_agent_k32 | 60 | 30 | 0.286 | 0.857 | 1.000 | 5018 | 0.789 | 0.000 | 121 | 0 | 0.000 | - | - | 0 | 0.069 |
| heuristic_mem_mis03_tick_FOGR60_per_agent_k32 | 60 | 30 | 0.429 | 0.857 | 0.929 | 3380 | 0.740 | 0.000 | 122 | 0 | 0.000 | - | - | 0 | 0.066 |
| heuristic_mem_mis_FOGR60_per_agent_k32 | 60 | 30 | 0.429 | 0.929 | 1.000 | 3378 | 0.690 | 0.000 | 126 | 0 | 0.000 | - | - | 0 | 0.062 |
| heuristic_mem_mis_tick_FOGR60_per_agent_k32 | 60 | 30 | 0.429 | 0.857 | 1.000 | 4077 | 0.655 | 0.000 | 121 | 0 | 0.000 | - | - | 0 | 0.067 |

| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | tolerance shift |
|---|---|---|---|---:|---:|---|---:|
| heuristic_comms_mis | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.029 | [-0.003, 0.068] | - |
| heuristic_comms_mis03 | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.118 | [0.069, 0.177] | - |
| heuristic_comms_mis03_tick | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.114 | [0.041, 0.186] | - |
| heuristic_comms_mis_tick | per_agent_k32 | FOGOPEN | FOGR60 | 30 | -0.034 | [-0.069, -0.000] | - |
| heuristic_mem_mis | per_agent_k32 | FOGOPEN | FOGR60 | 30 | -0.030 | [-0.058, -0.005] | - |
| heuristic_mem_mis03 | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.090 | [0.050, 0.130] | - |
| heuristic_mem_mis03_tick | per_agent_k32 | FOGOPEN | FOGR60 | 30 | 0.102 | [0.031, 0.174] | - |
| heuristic_mem_mis_tick | per_agent_k32 | FOGOPEN | FOGR60 | 30 | -0.041 | [-0.064, -0.020] | - |
