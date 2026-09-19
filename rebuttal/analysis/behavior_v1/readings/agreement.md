# Pass-1 versus pass-2 agreement

Common units: 45.

| code | n1 | n2 | both | kappa |
|---|---:|---:|---:|---:|
| ADAPT.drain_ramp_noticed | 3 | 3 | 2 | 0.64 |
| ADAPT.flood_blind | 0 | 1 | 0 | 0.00 |
| ADAPT.flood_detour | 2 | 1 | 1 | 0.66 |
| ADAPT.flood_wait | 2 | 2 | 2 | 1.00 |
| ADAPT.no_reassign | 5 | 8 | 3 | 0.38 |
| ADAPT.node_reassign_late | 3 | 2 | 2 | 0.79 |
| ADAPT.node_reassign_prompt | 14 | 5 | 4 | 0.31 |
| ADAPT.unlock_used | 2 | 3 | 1 | 0.37 |
| COORD.convergence | 5 | 1 | 0 | -0.04 |
| COORD.idle_agent | 27 | 18 | 13 | 0.19 |
| COORD.role_split_lane | 30 | 34 | 27 | 0.46 |
| COORD.role_split_stage | 2 | 0 | 0 | 0.00 |
| COORD.symmetric | 14 | 9 | 7 | 0.48 |
| DEATH.integrity_bleed_slow | 21 | 21 | 17 | 0.64 |
| DEATH.late_error | 15 | 23 | 11 | 0.29 |
| DEATH.multi_lane_collapse | 14 | 16 | 13 | 0.80 |
| DEATH.single_lane_starvation | 0 | 1 | 0 | 0.00 |
| DEATH.single_lane_starvation(power) | 13 | 18 | 12 | 0.66 |
| EMG.biofilter_never_served | 1 | 0 | 0 | 0.00 |
| EMG.process_before_return | 1 | 0 | 0 | 0.00 |
| ERR.energy_stall | 15 | 17 | 13 | 0.71 |
| ERR.failed_precondition_loop | 10 | 13 | 4 | 0.13 |
| ERR.interrupt_inflight | 13 | 14 | 13 | 0.95 |
| ERR.route_commit_mistake | 12 | 6 | 3 | 0.19 |
| ERR.slot_misread | 13 | 9 | 2 | -0.07 |
| ERR.stale_dispatch | 36 | 33 | 32 | 0.69 |
| LAT.command_starvation | 9 | 6 | 1 | -0.03 |
| LAT.death_spiral | 20 | 21 | 17 | 0.69 |
| LAT.idle_while_deliberating | 13 | 6 | 1 | -0.09 |
| LAT.reserve_management | 0 | 1 | 0 | 0.00 |
| LAT.thrash | 2 | 1 | 1 | 0.66 |
| META.mechanics_misbelief | 18 | 18 | 10 | 0.26 |
| META.mistake_admitted | 26 | 20 | 17 | 0.48 |
| META.plan_explicit | 38 | 31 | 30 | 0.46 |
| META.state_error | 6 | 3 | 0 | -0.10 |
| META.summary_unavailable | 16 | 14 | 14 | 0.90 |
| STRAT.bank_to_max | 13 | 4 | 2 | 0.11 |
| STRAT.batch1 | 31 | 26 | 26 | 0.76 |
| STRAT.batch2 | 4 | 2 | 2 | 0.65 |
| STRAT.batch4 | 22 | 25 | 21 | 0.78 |
| STRAT.lane_neglect | 21 | 12 | 5 | -0.06 |
| STRAT.multi_lane_trip | 18 | 10 | 7 | 0.30 |
| STRAT.preemptive_refill | 12 | 5 | 3 | 0.23 |
| STRAT.reactive_refill | 23 | 26 | 16 | 0.24 |
| STRAT.single_lane_cycling | 21 | 8 | 0 | -0.35 |
| STRAT.stationary_coast | 9 | 5 | 2 | 0.17 |
| TURN.act_heavy | 22 | 16 | 12 | 0.37 |
| TURN.clock_use_advance | 18 | 4 | 0 | -0.17 |
| TURN.clock_use_wait_for | 21 | 5 | 4 | 0.16 |
| TURN.get_rules_as_clock | 1 | 0 | 0 | 0.00 |
| TURN.observe_heavy | 12 | 16 | 10 | 0.59 |
| TURN.observe_loop | 8 | 9 | 8 | 0.93 |
| TURN.polling_inflight | 8 | 5 | 1 | 0.02 |
| WIN.clean | 7 | 6 | 5 | 0.73 |
| WIN.recovered | 7 | 6 | 6 | 0.91 |

| family | kappa (pooled) |
|---|---:|
| ADAPT | 0.50 |
| COORD | 0.53 |
| DEATH | 0.63 |
| EMG | 0.00 |
| ERR | 0.54 |
| LAT | 0.40 |
| META | 0.57 |
| STRAT | 0.36 |
| TURN | 0.34 |
| WIN | 0.82 |

## Disagreements

- econ-probe-lrate-luna/luna_E133B50_replay_f1/luna_E133B50_replay_f1_s0_a1: only pass 1 ['ADAPT.unlock_used', 'TURN.get_rules_as_clock']; only pass 2 ['ERR.route_commit_mistake', 'ERR.slot_misread', 'LAT.reserve_management', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.polling_inflight']
- env-terra201/terra_THAW_paused/terra_THAW_paused_s0_a1: only pass 1 ['META.summary_unavailable']; only pass 2 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.energy_stall', 'ERR.slot_misread', 'META.mistake_admitted', 'STRAT.bank_to_max', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']
- seed-e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1: only pass 1 ['ERR.slot_misread', 'LAT.thrash', 'META.state_error', 'STRAT.bank_to_max', 'STRAT.lane_neglect', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.single_lane_starvation(power)', 'ERR.failed_precondition_loop', 'STRAT.reactive_refill']
- seed-e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s202_a1: only pass 1 ['DEATH.integrity_bleed_slow', 'ERR.route_commit_mistake', 'LAT.death_spiral', 'META.state_error', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.late_error']
- seed-e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'META.mechanics_misbelief', 'STRAT.bank_to_max', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'STRAT.stationary_coast', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['ADAPT.no_reassign', 'META.mistake_admitted', 'STRAT.reactive_refill']
- seed-e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.energy_stall', 'STRAT.bank_to_max', 'STRAT.lane_neglect', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.clock_use_advance']; only pass 2 ['ADAPT.no_reassign', 'DEATH.single_lane_starvation(power)', 'META.mechanics_misbelief', 'STRAT.reactive_refill']
- seed-nemo_env/nemotron_FLOODR3_paused/nemotron_FLOODR3_paused_s0_a1: only pass 1 ['ERR.failed_precondition_loop', 'STRAT.batch4', 'WIN.clean']; only pass 2 ['ERR.stale_dispatch', 'META.mechanics_misbelief', 'META.state_error', 'STRAT.single_lane_cycling', 'TURN.clock_use_advance']
- seed-nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s0_a1: only pass 1 ['COORD.role_split_lane']; only pass 2 ['ADAPT.drain_ramp_noticed', 'COORD.idle_agent', 'ERR.route_commit_mistake', 'META.mistake_admitted', 'META.plan_explicit', 'STRAT.bank_to_max', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'TURN.act_heavy', 'TURN.clock_use_advance']
- seed-p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s232_a1: only pass 1 ['DEATH.single_lane_starvation(power)', 'TURN.observe_heavy']; only pass 2 ['COORD.idle_agent', 'DEATH.multi_lane_collapse', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.single_lane_cycling', 'TURN.act_heavy']
- seed-p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s214_a1: only pass 1 ['ERR.failed_precondition_loop', 'STRAT.batch2']; only pass 2 ['DEATH.integrity_bleed_slow', 'ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'STRAT.single_lane_cycling']
- seed-p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s240_a1: only pass 1 ['DEATH.late_error']; only pass 2 ['LAT.death_spiral', 'STRAT.stationary_coast', 'TURN.observe_heavy', 'TURN.polling_inflight']
- seed-p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s213_a1: only pass 1 ['DEATH.late_error', 'META.mistake_admitted', 'STRAT.reactive_refill']; only pass 2 ['LAT.command_starvation', 'META.mechanics_misbelief', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.observe_heavy', 'TURN.polling_inflight']
- seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s213_a1: only pass 1 ['COORD.idle_agent', 'ERR.stale_dispatch', 'META.mechanics_misbelief', 'STRAT.bank_to_max', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.integrity_bleed_slow', 'DEATH.single_lane_starvation(power)', 'ERR.energy_stall']
- seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s211_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'META.state_error', 'STRAT.bank_to_max', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.late_error', 'DEATH.single_lane_starvation', 'ERR.energy_stall']
- seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s213_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.stale_dispatch', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'STRAT.stationary_coast', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['ADAPT.no_reassign', 'DEATH.single_lane_starvation(power)', 'ERR.energy_stall', 'STRAT.lane_neglect']
- seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1: only pass 1 ['DEATH.integrity_bleed_slow', 'ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.batch1', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.act_heavy']; only pass 2 ['DEATH.late_error', 'DEATH.multi_lane_collapse', 'ERR.failed_precondition_loop', 'TURN.observe_heavy']
- seed-t1_luna_econ/luna_E133B50_paused/luna_E133B50_paused_s203_a1: only pass 1 ['COORD.idle_agent', 'ERR.failed_precondition_loop', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.late_error', 'STRAT.multi_lane_trip']
- seed-t1_luna_econ/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s201_a1: only pass 1 ['COORD.idle_agent', 'LAT.idle_while_deliberating', 'META.mechanics_misbelief', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'TURN.polling_inflight', 'WIN.clean']; only pass 2 ['ADAPT.no_reassign', 'STRAT.reactive_refill', 'STRAT.stationary_coast']
- seed-t1_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s201_a1: only pass 1 ['ADAPT.drain_ramp_noticed', 'ADAPT.node_reassign_prompt', 'COORD.convergence', 'LAT.command_starvation', 'META.mechanics_misbelief', 'STRAT.bank_to_max', 'STRAT.lane_neglect', 'STRAT.multi_lane_trip', 'TURN.observe_heavy', 'TURN.polling_inflight']; only pass 2 ['ADAPT.unlock_used', 'LAT.death_spiral']
- seed-t1_nemo_econ/nemotron_E133B50_replay_f3/nemotron_E133B50_replay_f3_s201_a1: only pass 1 ['ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'META.mechanics_misbelief', 'META.mistake_admitted', 'STRAT.stationary_coast', 'TURN.polling_inflight']; only pass 2 ['DEATH.late_error', 'ERR.failed_precondition_loop']
- seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s203_a1: only pass 1 ['COORD.idle_agent', 'COORD.symmetric', 'ERR.slot_misread', 'META.mistake_admitted', 'META.plan_explicit', 'META.state_error', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'STRAT.stationary_coast', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['COORD.role_split_lane', 'DEATH.integrity_bleed_slow', 'LAT.death_spiral']
- seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s206_a1: only pass 1 ['COORD.convergence', 'COORD.idle_agent', 'COORD.role_split_stage', 'COORD.symmetric', 'EMG.process_before_return', 'META.plan_explicit', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'STRAT.stationary_coast', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['COORD.role_split_lane', 'DEATH.late_error', 'ERR.failed_precondition_loop']
- seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s201_a1: only pass 1 ['COORD.symmetric', 'EMG.biofilter_never_served', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.lane_neglect']; only pass 2 ['COORD.role_split_lane', 'DEATH.late_error']
- seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s202_a1: only pass 1 ['COORD.symmetric', 'ERR.slot_misread', 'LAT.death_spiral', 'LAT.idle_while_deliberating', 'META.mistake_admitted', 'META.plan_explicit', 'STRAT.bank_to_max', 'STRAT.batch1', 'STRAT.single_lane_cycling', 'TURN.polling_inflight']; only pass 2 ['COORD.role_split_lane', 'DEATH.late_error', 'ERR.failed_precondition_loop', 'STRAT.batch4']
- seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s206_a1: only pass 1 ['DEATH.integrity_bleed_slow', 'LAT.idle_while_deliberating', 'META.mistake_admitted', 'META.plan_explicit', 'STRAT.lane_neglect', 'STRAT.reactive_refill', 'TURN.polling_inflight']; only pass 2 ['DEATH.multi_lane_collapse']
- seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s207_a1: only pass 1 ['COORD.convergence', 'ERR.route_commit_mistake', 'LAT.idle_while_deliberating', 'META.mechanics_misbelief', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.polling_inflight']; only pass 2 ['ERR.slot_misread', 'STRAT.reactive_refill']
- seed-t1_nemo_env/nemotron_FLOODR3_paused/nemotron_FLOODR3_paused_s203_a1: only pass 1 ['ADAPT.flood_detour', 'ADAPT.node_reassign_prompt', 'COORD.symmetric', 'DEATH.integrity_bleed_slow', 'ERR.route_commit_mistake', 'META.plan_explicit', 'META.state_error', 'STRAT.lane_neglect', 'STRAT.multi_lane_trip', 'STRAT.reactive_refill', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['ADAPT.flood_blind', 'COORD.role_split_lane', 'DEATH.late_error', 'TURN.observe_loop']
- seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s202_a1: only pass 1 ['ERR.route_commit_mistake', 'ERR.stale_dispatch', 'LAT.idle_while_deliberating', 'META.mistake_admitted', 'META.plan_explicit', 'STRAT.bank_to_max', 'STRAT.batch1', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'STRAT.stationary_coast', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['STRAT.reactive_refill']
- seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s206_a1: only pass 1 ['ADAPT.node_reassign_late', 'ERR.energy_stall', 'ERR.route_commit_mistake', 'META.mistake_admitted', 'STRAT.bank_to_max', 'STRAT.batch1', 'STRAT.multi_lane_trip', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['DEATH.single_lane_starvation(power)', 'ERR.interrupt_inflight']
- seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s210_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.route_commit_mistake', 'META.mistake_admitted', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'STRAT.stationary_coast', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['META.mechanics_misbelief']
- seed-tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s203_a1: only pass 1 ['DEATH.late_error', 'DEATH.multi_lane_collapse', 'ERR.failed_precondition_loop']; only pass 2 ['COORD.convergence', 'COORD.idle_agent', 'DEATH.single_lane_starvation(power)', 'ERR.slot_misread', 'LAT.idle_while_deliberating', 'META.state_error', 'STRAT.multi_lane_trip', 'STRAT.stationary_coast', 'TURN.observe_heavy']
- seed-tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s205_a1: only pass 1 ['ERR.failed_precondition_loop']; only pass 2 ['COORD.idle_agent', 'ERR.route_commit_mistake', 'ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.multi_lane_trip', 'STRAT.single_lane_cycling', 'TURN.observe_heavy', 'TURN.polling_inflight']
- seed-tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s210_a1: only pass 1 ['DEATH.late_error', 'STRAT.bank_to_max']; only pass 2 ['DEATH.integrity_bleed_slow', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'META.state_error', 'STRAT.reactive_refill', 'STRAT.single_lane_cycling']
- seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s206_a1: only pass 1 ['COORD.idle_agent', 'ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.single_lane_cycling']; only pass 2 ['COORD.symmetric', 'ERR.failed_precondition_loop']
- seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s207_a1: only pass 1 ['COORD.idle_agent', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.reactive_refill', 'STRAT.single_lane_cycling']; only pass 2 ['STRAT.lane_neglect']
- seed-tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s206_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.symmetric', 'LAT.command_starvation', 'LAT.death_spiral', 'LAT.idle_while_deliberating', 'STRAT.multi_lane_trip', 'STRAT.single_lane_cycling', 'TURN.act_heavy']; only pass 2 ['DEATH.late_error', 'META.mechanics_misbelief', 'STRAT.reactive_refill']
- seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s209_a1: only pass 1 ['COORD.convergence', 'COORD.symmetric', 'ERR.route_commit_mistake', 'ERR.slot_misread', 'LAT.command_starvation', 'LAT.idle_while_deliberating', 'STRAT.lane_neglect', 'STRAT.multi_lane_trip', 'TURN.polling_inflight']; only pass 2 ['COORD.role_split_lane', 'DEATH.late_error', 'ERR.failed_precondition_loop', 'META.mechanics_misbelief', 'STRAT.batch4']
- seed-tl_terra_p/terra_LATSTRESS_paused/terra_LATSTRESS_paused_s205_a1: only pass 1 ['ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.slot_misread', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for', 'WIN.recovered']; only pass 2 ['ADAPT.no_reassign', 'META.mechanics_misbelief', 'STRAT.batch4', 'WIN.clean']
- seed-w1_nemo_econ/nemotron_E133B50_paused/nemotron_E133B50_paused_s0_a1: only pass 1 ['COORD.idle_agent', 'COORD.role_split_lane', 'ERR.slot_misread', 'META.mechanics_misbelief', 'META.mistake_admitted', 'META.plan_explicit', 'META.summary_unavailable', 'STRAT.batch1', 'STRAT.lane_neglect', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 []
- seed-w1_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s202_a1: only pass 1 ['COORD.role_split_stage', 'ERR.failed_precondition_loop', 'STRAT.bank_to_max']; only pass 2 ['COORD.role_split_lane', 'ERR.slot_misread', 'META.mechanics_misbelief', 'STRAT.lane_neglect', 'STRAT.preemptive_refill', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance']
- seed-w2_luna_env/luna_THAW_paused/luna_THAW_paused_s201_a1: only pass 1 ['ADAPT.no_reassign', 'ADAPT.node_reassign_prompt', 'COORD.idle_agent', 'ERR.stale_dispatch', 'META.state_error', 'STRAT.batch2', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance', 'TURN.clock_use_wait_for']; only pass 2 ['ADAPT.unlock_used', 'DEATH.late_error', 'STRAT.batch4', 'TURN.observe_heavy']
- seed-w2_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s206_a1: only pass 1 ['ADAPT.no_reassign', 'COORD.convergence', 'ERR.route_commit_mistake', 'ERR.slot_misread', 'META.plan_explicit', 'STRAT.lane_neglect', 'STRAT.multi_lane_trip', 'TURN.clock_use_wait_for']; only pass 2 ['ERR.failed_precondition_loop', 'LAT.death_spiral']
- seed-w2_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s208_a1: only pass 1 ['COORD.role_split_lane', 'ERR.route_commit_mistake', 'ERR.slot_misread', 'META.mechanics_misbelief', 'STRAT.single_lane_cycling', 'TURN.act_heavy', 'TURN.clock_use_advance']; only pass 2 ['COORD.symmetric', 'ERR.failed_precondition_loop', 'STRAT.lane_neglect']
