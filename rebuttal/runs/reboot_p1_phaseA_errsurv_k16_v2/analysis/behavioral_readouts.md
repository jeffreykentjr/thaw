# Behavioral readouts

Source: rebuttal/runs/reboot_p1_phaseA_errsurv_k16_v2 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.

## Fog readouts

Fogged conditions only (perception range below the map extent); medians over episodes. Definitions: docs/reboot/p1_design.md section 6.

| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | wakes | dup_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic_comms_mis03_FOGR60_k16 | 60 | 30 | 0.571 | 0.857 | 1.000 | 4820 | 0.833 | 0.032 | 135 | 68 | 0.036 | 0.468 | 0.469 | 0 | 0.000 |
| heuristic_comms_mis03_tick_FOGR60_k16 | 60 | 30 | 0.571 | 0.857 | 1.000 | 4160 | 0.790 | 0.000 | 138 | 64 | 0.039 | 0.430 | 0.425 | 0 | 0.000 |
| heuristic_comms_mis_FOGR60_k16 | 60 | 30 | 0.571 | 0.857 | 1.000 | 3051 | 0.645 | 0.000 | 134 | 35 | 0.043 | 0.359 | 0.363 | 0 | 0.000 |
| heuristic_comms_mis_tick_FOGR60_k16 | 60 | 30 | 0.571 | 0.929 | 1.000 | 2924 | 0.615 | 0.000 | 139 | 30 | 0.044 | 0.347 | 0.347 | 0 | 0.000 |
| heuristic_mem_mis03_FOGR60_k16 | 60 | 30 | 0.429 | 0.857 | 1.000 | 4818 | 0.828 | 0.032 | 134 | 0 | 0.000 | - | - | 0 | 0.056 |
| heuristic_mem_mis03_tick_FOGR60_k16 | 60 | 30 | 0.429 | 0.857 | 1.000 | 4280 | 0.806 | 0.000 | 133 | 0 | 0.000 | - | - | 0 | 0.053 |
| heuristic_mem_mis_FOGR60_k16 | 60 | 30 | 0.571 | 0.929 | 1.000 | 3100 | 0.714 | 0.000 | 133 | 0 | 0.000 | - | - | 0 | 0.059 |
| heuristic_mem_mis_tick_FOGR60_k16 | 60 | 30 | 0.571 | 0.857 | 1.000 | 4060 | 0.652 | 0.000 | 140 | 0 | 0.000 | - | - | 0 | 0.057 |

| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | tolerance shift |
|---|---|---|---|---:|---:|---|---:|
| heuristic_comms_mis | k16 | FOGOPEN | FOGR60 | 30 | 0.035 | [-0.001, 0.076] | - |
| heuristic_comms_mis03 | k16 | FOGOPEN | FOGR60 | 30 | 0.070 | [0.036, 0.106] | - |
| heuristic_comms_mis03_tick | k16 | FOGOPEN | FOGR60 | 30 | 0.074 | [0.017, 0.129] | - |
| heuristic_comms_mis_tick | k16 | FOGOPEN | FOGR60 | 30 | -0.040 | [-0.077, -0.007] | - |
| heuristic_mem_mis | k16 | FOGOPEN | FOGR60 | 30 | -0.020 | [-0.057, 0.015] | - |
| heuristic_mem_mis03 | k16 | FOGOPEN | FOGR60 | 30 | 0.063 | [0.036, 0.094] | - |
| heuristic_mem_mis03_tick | k16 | FOGOPEN | FOGR60 | 30 | 0.091 | [0.005, 0.172] | - |
| heuristic_mem_mis_tick | k16 | FOGOPEN | FOGR60 | 30 | -0.049 | [-0.083, -0.014] | - |
