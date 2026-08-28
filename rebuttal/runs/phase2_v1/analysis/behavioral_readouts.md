# Behavioral readouts

Source: rebuttal/runs/phase2_v1 (trace-derived; latest attempt per seed).

| condition | n | decision_eff | agent_balance | division_score | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_L0_paused | 9 | 0.632 | 0.484 | 0.350 | 6.40 | 185 | 0 | 1564 |
| luna_L0_rt_f1 | 10 | 0.378 | 0.484 | 0.545 | 5.99 | 168 | 0 | 1335 |
| luna_L1_paused | 10 | 0.625 | 0.437 | 0.297 | 7.32 | 175 | 0 | 1123 |
| luna_L1_rt_f1 | 10 | 0.365 | 0.479 | 0.690 | 4.66 | 167 | 0 | 831 |
| terra_L0_paused | 10 | 0.722 | 0.414 | 0.508 | 12.33 | 96 | 57 | 3000 |
| terra_L0_rt_f1 | 10 | 0.473 | 0.487 | 0.447 | 9.22 | 160 | 0 | 2440 |
| terra_L1_paused | 10 | 0.719 | 0.459 | 0.614 | 13.70 | 182 | 0 | 2187 |
| terra_L1_rt_f1 | 10 | 0.464 | 0.487 | 0.520 | 9.99 | 162 | 0 | 1532 |

power_gather_rate = successful CryoCrystal (power raw) gathers per 1000 ticks; the per-lane servicing supply for the binding lane.
