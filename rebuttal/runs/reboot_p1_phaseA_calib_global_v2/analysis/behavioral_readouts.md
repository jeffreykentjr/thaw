# Behavioral readouts

Source: rebuttal/runs/reboot_p1_phaseA_calib_global_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic_mem_FOGR60_k12 | 60 | 30 | 0.429 | 0.857 | 0.857 | - | 0.909 | 0.025 | 130 | 0 | 0.000 | - | - | 0 | 0.044 |
| heuristic_mem_FOGR60_k16 | 60 | 30 | 0.429 | 0.857 | 0.857 | - | 0.900 | 0.030 | 132 | 0 | 0.000 | - | - | 0 | 0.050 |
| heuristic_mem_FOGR60_k20 | 60 | 30 | 0.286 | 0.857 | 0.857 | - | 0.881 | 0.031 | 135 | 0 | 0.000 | - | - | 0 | 0.060 |
| heuristic_mem_FOGR60_k24 | 60 | 30 | 0.286 | 0.857 | 0.857 | - | 0.833 | 0.019 | 140 | 0 | 0.000 | - | - | 0 | 0.082 |
| heuristic_mem_FOGR60_k32 | 60 | 30 | 0.286 | 0.714 | 0.857 | - | 0.778 | 0.000 | 140 | 0 | 0.000 | - | - | 0 | 0.111 |
| heuristic_mem_FOGR60_k8 | 60 | 30 | 0.571 | 0.857 | 0.857 | - | 0.917 | 0.023 | 127 | 0 | 0.000 | - | - | 0 | 0.041 |
| heuristic_shared_FOGR60_k12 | 60 | 30 | 0.857 | 0.857 | 0.857 | - | 0.955 | 0.024 | 130 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_k16 | 60 | 30 | 0.857 | 0.857 | 0.857 | - | 0.950 | 0.026 | 133 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_k20 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.944 | 0.057 | 134 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_k24 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.933 | 0.051 | 140 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_k32 | 60 | 30 | 0.714 | 0.857 | 0.857 | - | 0.905 | 0.048 | 141 | 0 | 0.000 | - | - | 0 | 0.000 |
| heuristic_shared_FOGR60_k8 | 60 | 30 | 0.857 | 0.857 | 0.857 | - | 0.958 | 0.022 | 125 | 0 | 0.000 | - | - | 0 | 0.000 |

| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | tolerance shift |
|---|---|---|---|---:|---:|---|---:|
| heuristic_mem | k12 | FOGOPEN | FOGR60 | 30 | 0.000 | [0.000, 0.000] | 1.8 |
| heuristic_mem | k16 | FOGOPEN | FOGR60 | 30 | 0.031 | [0.015, 0.048] | 1.8 |
| heuristic_mem | k20 | FOGOPEN | FOGR60 | 30 | 0.101 | [0.076, 0.126] | 1.8 |
| heuristic_mem | k24 | FOGOPEN | FOGR60 | 30 | 0.180 | [0.148, 0.210] | 1.8 |
| heuristic_mem | k32 | FOGOPEN | FOGR60 | 30 | 0.139 | [0.125, 0.154] | 1.8 |
| heuristic_mem | k8 | FOGOPEN | FOGR60 | 30 | 0.000 | [0.000, 0.000] | 1.8 |
