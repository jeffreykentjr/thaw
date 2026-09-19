# H9: terra's FLOODR3 losses come from waiting out the flood while power is bound to a depleted near node, not from flood blindness

## Test as run

- Units: all FLOODR3 keeper cells (terra paused low n=7 and high n=4 = the 11 terra units; luna paused 3, luna 8 Hz 2, Nemotron paused 4, Nemotron 8 Hz 3) and the local scripted references (heuristic, heuristic_cw at K in 1,8,16,32).
- Node depletion (trace observations): per resource node the quantity series from every observation the model received; a depletion event is a transition to quantity < 10 percent of quantity_max; power_near_min_frac is the minimum fraction seen at the power node nearest the outpost (graph distance), power_far_min_frac at the farthest; power_all_depleted_obs_share is the share of observation ticks where every power node visible was depleted; power_gather_far_share is the share of power gathers taken from a node farther than the nearest.
- Flood waiting (bin): population idle share (both agents noop) and per-agent gather share during disasters_active ticks vs outside; flood_tick_share.
- Lane supply (features): supply_demand_power_trace, supply_demand_min_trace, min_buffer_power_trace, offline_ticks_power_trace, runway_at_departure_min_trace, far_node_share_bin, zone5_visit_share_bin (the bypass zone).
- Contrast: terra wins (survival 1.0) vs terra losses; bootstrap CIs (2000); scripted constants.

## terra FLOODR3: wins (n=5) vs losses (n=6)

| metric | wins mean [ci] | losses mean [ci] | losses minus wins [ci] |
|---|---|---|---|
| surv | 1.000 [1.000,1.000] (n5) | 0.872 [0.851,0.897] (n6) | -0.128 [-0.149,-0.102]* |
| power_near_min_frac | 0.994 [0.994,0.994] (n5) | 0.993 [0.993,0.994] (n6) | -0.000 [-0.001,0.000] |
| power_far_min_frac | 0.371 [0.251,0.475] (n5) | 0.613 [0.502,0.723] (n6) | 0.242 [0.088,0.395]* |
| power_depletion_events | 4.000 [3.000,5.600] (n5) | 3.833 [2.333,5.333] (n6) | -0.167 [-2.133,1.833] |
| power_all_depleted_obs_share | 0.000 [0.000,0.000] (n5) | 0.000 [0.000,0.000] (n6) | 0.000 [0.000,0.000] |
| power_gather_far_share | 0.463 [0.409,0.518] (n5) | 0.341 [0.256,0.439] (n6) | -0.122 [-0.226,-0.008]* |
| power_gather_share | 0.457 [0.444,0.474] (n5) | 0.424 [0.409,0.438] (n6) | -0.034 [-0.054,-0.014]* |
| thermal_depletion_events | 3.800 [2.200,5.200] (n5) | 2.000 [1.500,2.500] (n6) | -1.800 [-3.133,-0.200]* |
| pop_idle_in_flood | 0.269 [0.181,0.356] (n5) | 0.390 [0.252,0.535] (n6) | 0.121 [-0.047,0.291] |
| pop_idle_out_flood | 0.103 [0.044,0.162] (n5) | 0.068 [0.036,0.103] (n6) | -0.035 [-0.107,0.035] |
| agent_noop_in_flood | 0.521 [0.454,0.585] (n5) | 0.644 [0.561,0.730] (n6) | 0.123 [0.011,0.231]* |
| gather_in_flood | 0.028 [0.024,0.032] (n5) | 0.024 [0.019,0.030] (n6) | -0.004 [-0.011,0.003] |
| gather_out_flood | 0.057 [0.053,0.061] (n5) | 0.055 [0.051,0.057] (n6) | -0.003 [-0.008,0.002] |
| move_in_flood | 0.385 [0.333,0.444] (n5) | 0.284 [0.214,0.358] (n6) | -0.100 [-0.195,-0.001]* |
| flood_tick_share | 0.367 [0.367,0.367] (n5) | 0.382 [0.374,0.391] (n6) | 0.016 [0.006,0.024]* |
| supply_demand_power | 0.850 [0.835,0.864] (n5) | 0.751 [0.739,0.764] (n6) | -0.099 [-0.118,-0.079]* |
| supply_demand_min | 0.850 [0.835,0.864] (n5) | 0.751 [0.739,0.764] (n6) | -0.099 [-0.118,-0.079]* |
| min_buffer_power | 0.681 [0.079,1.630] (n5) | 0.000 [0.000,0.000] (n6) | -0.681 [-1.630,-0.079]* |
| offline_ticks_power | 282.200 [0.000,607.000] (n5) | 1073.500 [1039.996,1106.167] (n6) | 791.300 [478.077,1088.833]* |
| offline_events | 0.400 [0.000,0.800] (n5) | 1.500 [1.167,1.833] (n6) | 1.100 [0.533,1.667]* |
| runway_dep_min | 1084.077 [390.184,2050.920] (n5) | 352.923 [76.026,670.657] (n6) | -731.154 [-1694.818,50.926] |
| far_node_share | 0.213 [0.182,0.244] (n5) | 0.146 [0.106,0.192] (n6) | -0.067 [-0.119,-0.008]* |
| zone5_share | 0.000 [0.000,0.000] (n5) | 0.000 [0.000,0.001] (n6) | -0.000 [-0.000,0.000] |
| wasted_return_share | 0.006 [0.000,0.019] (n5) | 0.006 [0.000,0.018] (n6) | -0.000 [-0.019,0.012] |
| gathers_per_trip | 3.776 [3.655,3.897] (n5) | 3.583 [3.485,3.676] (n6) | -0.193 [-0.344,-0.037]* |
| deposits_per_ktick | 6.156 [5.989,6.322] (n5) | 5.669 [5.563,5.758] (n6) | -0.487 [-0.688,-0.303]* |
| integrity_dips | 0.400 [0.000,0.800] (n5) | 1.500 [1.167,1.833] (n6) | 1.100 [0.533,1.667]* |
| gather_power_per_ktick | 2.844 [2.756,2.933] (n5) | 2.438 [2.325,2.553] (n6) | -0.406 [-0.569,-0.247]* |
| energy_min | 5.051 [0.000,14.689] (n5) | 11.475 [3.665,20.734] (n6) | 6.424 [-6.407,18.323] |
| exhausted_ticks | 325.400 [30.200,744.400] (n5) | 0.000 [0.000,0.000] (n6) | -325.400 [-744.400,-30.200]* |

(* = difference CI excludes 0)

## Correlation with survival within the 11 terra units

| metric | r | ci95 | n |
|---|---:|---|---:|
| power_near_min_frac | 0.33 | [-0.51, 0.73] | 11 |
| power_far_min_frac | -0.75 | [-0.93, -0.34] | 11 |
| power_depletion_events | 0.23 | [-0.32, 0.64] | 11 |
| power_gather_far_share | 0.61 | [-0.05, 0.93] | 11 |
| power_gather_share | 0.80 | [0.53, 0.94] | 11 |
| thermal_depletion_events | 0.61 | [0.01, 0.94] | 11 |
| pop_idle_in_flood | -0.39 | [-0.83, 0.27] | 11 |
| pop_idle_out_flood | 0.22 | [-0.55, 0.72] | 11 |
| agent_noop_in_flood | -0.59 | [-0.90, -0.09] | 11 |
| gather_in_flood | 0.33 | [-0.37, 0.85] | 11 |
| gather_out_flood | 0.30 | [-0.86, 0.74] | 11 |
| move_in_flood | 0.57 | [0.02, 0.90] | 11 |
| flood_tick_share | -0.46 | [-0.92, 0.01] | 11 |
| supply_demand_power | 0.96 | [0.93, 0.99] | 11 |
| supply_demand_min | 0.96 | [0.93, 0.99] | 11 |
| min_buffer_power | 0.44 | [0.29, 0.90] | 11 |
| offline_ticks_power | -0.80 | [-0.96, -0.64] | 11 |
| offline_events | -0.82 | [-0.96, -0.54] | 11 |
| runway_dep_min | 0.42 | [-0.22, 0.74] | 11 |
| far_node_share | 0.65 | [0.04, 0.93] | 11 |
| zone5_share | 0.35 | [-0.15, 0.80] | 11 |
| wasted_return_share | 0.23 | [-0.16, 0.67] | 11 |
| gathers_per_trip | 0.60 | [0.02, 0.88] | 11 |
| deposits_per_ktick | 0.84 | [0.71, 0.95] | 11 |
| integrity_dips | -0.82 | [-0.96, -0.54] | 11 |
| gather_power_per_ktick | 0.90 | [0.78, 0.98] | 11 |
| energy_min | -0.36 | [-0.88, 0.31] | 11 |
| exhausted_ticks | 0.47 | [0.30, 0.85] | 11 |

## All FLOODR3 LLM cells

| cell | n | surv | near power min frac | power depletion events | all-power-depleted obs share | power gather far share | pop idle in flood | pop idle out flood | gather in flood | supply/demand power | min buffer power | offline ticks power | zone5 share | far node share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna|FLOODR3|paused|low | 3 | 0.63 | 0.99 | 0.7 | 0.00 | 0.21 | 0.28 | 0.02 | 0.018 | 0.59 | 0.0 | 1224 | 0.000 | 0.09 |
| luna|FLOODR3|replay_8Hz|low | 2 | 0.93 | 0.99 | 4.5 | 0.00 | 0.28 | 0.09 | 0.10 | 0.031 | 0.76 | 0.0 | 1009 | 0.001 | 0.12 |
| nemotron|FLOODR3|paused|low | 4 | 0.41 | 0.99 | 0.0 | 0.00 | 0.10 | 0.04 | 0.02 | 0.016 | 0.45 | 0.0 | 1001 | 0.000 | 0.13 |
| nemotron|FLOODR3|replay_8Hz|low | 3 | 0.26 | 0.99 | 0.0 | 0.00 | 0.33 | 1.00 | 0.41 | 0.000 | 0.15 | 0.0 | 917 | 0.000 | 0.17 |
| terra|FLOODR3|paused|high | 4 | 0.94 | 0.99 | 4.2 | 0.00 | 0.37 | 0.30 | 0.11 | 0.030 | 0.81 | 0.8 | 528 | 0.000 | 0.17 |
| terra|FLOODR3|paused|low | 7 | 0.92 | 0.99 | 3.7 | 0.00 | 0.41 | 0.35 | 0.07 | 0.024 | 0.79 | 0.1 | 820 | 0.000 | 0.18 |

## Scripted FLOODR3 references (bin-derived flood idle; constants)

| controller | K | surv | pop idle in flood | pop idle out flood | gather in flood | flood tick share | far node share | zone5 share | min buffer power (OBS) | deposits/ktick |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heuristic | 1 | 0.69 | 0.504 | 0.020 | 0.012 | 0.353 | 0.000 | 0.001 | 0.0 | 5.14 |
| heuristic | 8 | 0.71 | 0.013 | 0.011 | 0.019 | 0.343 | 0.000 | 0.001 | 0.0 | 5.23 |
| heuristic | 16 | 0.70 | 0.508 | 0.020 | 0.019 | 0.350 | 0.000 | 0.000 | 0.0 | 5.09 |
| heuristic | 32 | 0.39 | 0.214 | 0.278 | 0.030 | 0.283 | 0.000 | 0.001 | 0.0 | 4.59 |
| heuristic_cw | 1 | 1.00 | 0.358 | 0.046 | 0.036 | 0.367 | 0.000 | 0.001 | 0.0 | 7.11 |
| heuristic_cw | 8 | 0.71 | 0.013 | 0.011 | 0.019 | 0.343 | 0.000 | 0.001 | 0.0 | 5.23 |
| heuristic_cw | 16 | 0.70 | 0.508 | 0.020 | 0.019 | 0.350 | 0.000 | 0.000 | 0.0 | 5.09 |
| heuristic_cw | 32 | 0.39 | 0.214 | 0.278 | 0.030 | 0.283 | 0.000 | 0.001 | 0.0 | 4.59 |

## Per-unit terra FLOODR3

| unit | effort | surv | near power zone | near min frac | far min frac | power depl events | all-depleted share | far gather share | idle in flood | idle out flood | gather in flood | supply/demand power | offline ticks power | zone5 | energy min |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terra_FLOODR3_paused_s202_a1 (seed-e_terra_hi) | high | 1.00 | 5 | 0.99 | 0.17 | 3 | 0.00 | 0.54 | 0.38 | 0.18 | 0.032 | 0.87 | 0 | 0.000 | 0 |
| terra_FLOODR3_paused_s203_a1 (seed-e_terra_hi) | high | 1.00 | 5 | 0.99 | 0.45 | 4 | 0.00 | 0.38 | 0.37 | 0.06 | 0.025 | 0.85 | 0 | 0.000 | 24 |
| terra_FLOODR3_paused_s201_a1 (seed-e_terra_lo) | low | 1.00 | 5 | 0.99 | 0.53 | 7 | 0.00 | 0.44 | 0.15 | 0.03 | 0.034 | 0.83 | 812 | 0.000 | 0 |
| terra_FLOODR3_paused_s202_a1 (seed-e_terra_lo) | low | 1.00 | 5 | 0.99 | 0.29 | 3 | 0.00 | 0.54 | 0.28 | 0.05 | 0.022 | 0.87 | 599 | 0.000 | 0 |
| terra_FLOODR3_paused_s203_a1 (seed-w1_terra_fr3) | low | 1.00 | 5 | 0.99 | 0.41 | 3 | 0.00 | 0.42 | 0.17 | 0.20 | 0.029 | 0.83 | 0 | 0.000 | 1 |
| terra_FLOODR3_paused_s201_a1 (seed-e_terra_hi) | high | 0.93 | 5 | 0.99 | 0.51 | 7 | 0.00 | 0.36 | 0.29 | 0.07 | 0.030 | 0.78 | 1102 | 0.001 | 2 |
| terra_FLOODR3_paused_s204_a1 (seed-e_terra_lo) | low | 0.88 | 5 | 0.99 | 0.52 | 5 | 0.00 | 0.39 | 0.23 | 0.02 | 0.029 | 0.75 | 1092 | 0.000 | 22 |
| terra_FLOODR3_paused_s203_a1 (seed-e_terra_lo) | low | 0.87 | 5 | 0.99 | 0.41 | 1 | 0.00 | 0.55 | 0.54 | 0.03 | 0.020 | 0.76 | 1017 | 0.000 | 5 |
| terra_FLOODR3_paused_s201_a1 (seed-w1_terra_fr3) | low | 0.86 | 5 | 0.99 | 0.69 | 3 | 0.00 | 0.31 | 0.69 | 0.09 | 0.013 | 0.74 | 1111 | 0.000 | 8 |
| terra_FLOODR3_paused_s202_a1 (seed-w1_terra_fr3) | low | 0.85 | 5 | 0.99 | 0.79 | 4 | 0.00 | 0.23 | 0.41 | 0.05 | 0.020 | 0.74 | 1110 | 0.000 | 29 |
| terra_FLOODR3_paused_s204_a1 (seed-e_terra_hi) | high | 0.84 | 5 | 0.99 | 0.75 | 3 | 0.00 | 0.20 | 0.17 | 0.14 | 0.035 | 0.73 | 1009 | 0.000 | 3 |

## Reading

The mechanism named is only partly there. Waiting during floods is associated with losing: per-agent noop share during flood ticks is 0.64 in the six terra losses vs 0.52 in the five wins (+0.12 [0.01, 0.23]), moving is lower (0.28 vs 0.39, -0.10 [-0.20, -0.00]), and population idle in flood is higher (0.39 vs 0.27, CI includes 0); but the 1.00 witness heuristic_cw also idles 0.36 of flood ticks, so waiting per se is not fatal. The proximate cause of loss is power under-supply: supply/demand on power 0.75 vs 0.85 (r with survival 0.96 [0.93, 0.99]), offline ticks on power 1074 vs 282, offline events 1.5 vs 0.4, power gathers per ktick 2.44 vs 2.84, gathers per trip 3.58 vs 3.78. Node depletion is refuted: no terra unit ever sees every power node depleted (share 0.00), the nearest power node (zone 5, the bypass zone) is never touched by any controller (min fraction 0.99), and the losses drain the far power nodes less than the wins do (far-node min fraction 0.61 vs 0.37, +0.24 [0.09, 0.40]); the losses gather less power, they are not blocked by empty nodes. Flood blindness cannot be separated from flood waiting with these features: zone 5 (the certified bypass) is used by nobody, including the 1.00 witness, so the flood is survived by waiting it out with a fuller power buffer, not by detouring.

## Verdict

Mixed. Losses are power under-supply with more waiting during floods (supported in direction), but the depleted-near-node clause is refuted (no depletion; the near node is unused; losses deplete less), and blindness vs waiting needs the reading codes. The bypass is unused by every controller, so ADAPT.flood_detour should be near zero everywhere.

## Episode keys for the reading pass (all 11 terra FLOODR3 units, losses first)

- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s204_a1 (surv=0.84, loss)
- misc/seed-w1_terra_fr3/seed_w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (surv=0.85, loss)
- misc/seed-w1_terra_fr3/seed_w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1 (surv=0.86, loss)
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1 (surv=0.87, loss)
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s204_a1 (surv=0.88, loss)
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1 (surv=0.93, loss)
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (surv=1.00, win)
- misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1 (surv=1.00, win)
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1 (surv=1.00, win)
- misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1 (surv=1.00, win)
- misc/seed-w1_terra_fr3/seed_w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1 (surv=1.00, win)

## Correction (2026-09-10, after the raw-trace pass)

The zone-5 visit share used here as the detour metric reads bypass transit as absence. Raw-trace route ids (synthesis/queries/raw, Q8) show route-7 traversals in 19 of 28 FLOODR3 units (terra 12 of 14, luna 4 of 6, Nemotron 3 of 8; 64 traversals, 58 inside flood windows). The supply-versus-demand and flood-onset findings above stand; the "no bypass" clause is withdrawn.
