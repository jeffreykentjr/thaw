# Behavioral readouts

Source: rebuttal/runs/phase2_v1 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|
| luna_L0_paused | 9 | 0.632 | 0.484 | 6.40 | 185 | 0 | 1564 |
| luna_L0_rt_f1 | 10 | 0.378 | 0.484 | 5.99 | 168 | 0 | 1335 |
| luna_L1_paused | 10 | 0.625 | 0.437 | 7.32 | 175 | 0 | 1123 |
| luna_L1_rt_f1 | 10 | 0.365 | 0.479 | 4.66 | 167 | 0 | 831 |
| terra_L0_paused | 10 | 0.722 | 0.414 | 12.33 | 96 | 57 | 3000 |
| terra_L0_rt_f1 | 10 | 0.473 | 0.487 | 9.22 | 160 | 0 | 2440 |
| terra_L1_paused | 10 | 0.719 | 0.459 | 13.70 | 182 | 0 | 2187 |
| terra_L1_rt_f1 | 10 | 0.464 | 0.487 | 9.99 | 162 | 0 | 1532 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.
