# Coverage

Batches: 166; episode rows: 14857; LLM rows: 8289; scripted rows: 6568.

## Rows by era and stratum

| era | stratum | rows | with trace | with bin | with log |
|---|---|---:|---:|---:|---:|
| corrected | llm | 112 | 112 | 112 | 112 |
| corrected | scripted | 2070 | 0 | 2070 | 2070 |
| keeper | llm | 553 | 553 | 553 | 550 |
| other | llm | 6685 | 211 | 11 | 206 |
| other | scripted | 2188 | 0 | 2010 | 2010 |
| prefix | llm | 622 | 161 | 0 | 161 |
| prefix | scripted | 2260 | 0 | 0 | 760 |
| probe | llm | 317 | 69 | 69 | 66 |
| probe | scripted | 50 | 0 | 0 | 0 |

## Keeper cells versus rebuttal/runs/stats_v1/keeper_cell_cis.txt

| cell | effort | N index | mean index | N ref | mean ref | match | batches |
|---|---|---:|---:|---:|---:|---|---|
| luna_E133B50_paused | low | 4 | 0.89 | 4 | 0.89 | yes | seed-t1_luna_econ seed-w2_luna_econ |
| luna_E133B50_replay_f3 | low | 4 | 1.00 | 4 | 1.00 | yes | seed-t1_luna_econ seed-w2_luna_econ |
| luna_E160S130B50_paused | high | 6 | 1.00 | 6 | 1.00 | yes | seed-e_luna_hi |
| luna_E160S130B50_paused | low | 10 | 0.75 | 10 | 0.75 | yes | seed-e_luna_lo seed-t1_luna_econ |
| luna_E160S130B50_replay_f3 | low | 2 | 0.93 | 2 | 0.93 | yes | seed-t1_luna_econ |
| luna_FLOODR3_paused | low | 3 | 0.63 | 3 | 0.63 | yes | seed-t1_luna_env |
| luna_FLOODR3_replay_f3 | low | 2 | 0.93 | 2 | 0.93 | yes | seed-t1_luna_env |
| luna_LATSTRESS_injected | low | 25 | 0.55 |  |  | n/a | seed-p_luna_inj16 seed-p_luna_inj4 seed-p_luna_inj8 |
| luna_LATSTRESS_paused | low | 10 | 1.00 | 10 | 1.00 | yes | seed-tl_luna |
| luna_LATSTRESS_replay_f3 | low | 40 | 0.46 | 10 | 0.48 | NO | seed-p_luna_lat seed-tl_luna |
| luna_LATSTRESS_replay_f4 | low | 40 | 0.37 | 10 | 0.36 | NO | seed-p_luna_lat seed-tl_luna |
| luna_THAW_paused | low | 4 | 0.79 | 4 | 0.79 | yes | seed-t1_luna_env seed-w2_luna_env |
| luna_THAW_replay_f3 | low | 4 | 0.94 | 4 | 0.94 | yes | seed-t1_luna_env seed-w2_luna_env |
| nemotron_E133B50_paused | high | 8 | 0.52 | 8 | 0.52 | yes | seed-w1_nemo_eff seed-w2_nemo_eff |
| nemotron_E133B50_paused | low | 9 | 0.38 | 9 | 0.38 | yes | seed-e_nemo_lo seed-w2_nemo_econ |
| nemotron_E133B50_paused_fixed | high | 7 | 0.54 |  |  | n/a | nemofix-econ-hi nemofix-econ-hi2 |
| nemotron_E133B50_paused_fixed | low | 9 | 0.36 |  |  | n/a | nemofix-econ-lo nemofix-econ-lo2 |
| nemotron_E133B50_replay_f3 | low | 8 | 0.28 | 8 | 0.28 | yes | seed-t1_nemo_econ seed-w2_nemo_econ |
| nemotron_E133B50_replay_f3_fixed | low | 9 | 0.34 |  |  | n/a | nemofix-econ-lo nemofix-econ-lo2 |
| nemotron_E160S130B50_paused | low | 8 | 0.27 | 8 | 0.27 | yes | seed-t1_nemo_econ seed-w2_nemo_econ |
| nemotron_E160S130B50_paused_fixed | low | 9 | 0.26 |  |  | n/a | nemofix-econ-lo nemofix-econ-lo2 |
| nemotron_E160S130B50_replay_f3 | low | 7 | 0.24 | 7 | 0.24 | yes | seed-t1_nemo_econ |
| nemotron_E160S130B50_replay_f3_fixed | low | 9 | 0.24 |  |  | n/a | nemofix-econ-lo nemofix-econ-lo2 |
| nemotron_FLOODR3_paused | low | 4 | 0.41 | 4 | 0.41 | yes | seed-t1_nemo_env seed-w2_nemo_env |
| nemotron_FLOODR3_paused_fixed | low | 5 | 0.32 |  |  | n/a | nemofix-env |
| nemotron_FLOODR3_replay_f3 | low | 3 | 0.26 | 3 | 0.26 | yes | seed-t1_nemo_env |
| nemotron_FLOODR3_replay_f3_fixed | low | 5 | 0.30 |  |  | n/a | nemofix-env |
| nemotron_LATSTRESS_injected | low | 29 | 0.41 |  |  | n/a | seed-p_nemo_inj2 seed-p_nemo_inj2b seed-p_nemo_inj4 seed-p_nemo_inj4t seed-p_nemo_inj8 |
| nemotron_LATSTRESS_paused | low | 6 | 0.79 | 6 | 0.79 | yes | seed-tl_nemo seed-tl_nemo2 |
| nemotron_LATSTRESS_paused_fixed | low | 6 | 0.72 |  |  | n/a | nemofix-lat nemofix-lat2 |
| nemotron_LATSTRESS_replay_f3 | low | 35 | 0.31 | 7 | 0.31 | NO | seed-p_nemo_lat seed-tl_nemo seed-tl_nemo2 |
| nemotron_LATSTRESS_replay_f4 | low | 35 | 0.29 | 7 | 0.29 | NO | seed-p_nemo_lat seed-tl_nemo seed-tl_nemo2 |
| nemotron_THAW_paused | low | 5 | 0.36 | 5 | 0.36 | yes | seed-t1_nemo_env seed-w2_nemo_env |
| nemotron_THAW_paused_fixed | low | 5 | 0.40 |  |  | n/a | nemofix-env |
| nemotron_THAW_replay_f3 | low | 5 | 0.28 | 5 | 0.28 | yes | seed-t1_nemo_env seed-w2_nemo_env |
| nemotron_THAW_replay_f3_fixed | low | 5 | 0.33 |  |  | n/a | nemofix-env |
| terra_E133B50_paused | low | 8 | 1.00 |  |  | n/a | seed-p_terra_econ |
| terra_E160S130B50_paused | low | 7 | 0.97 |  |  | n/a | seed-p_terra_econ |
| terra_FLOODR3_paused | high | 4 | 0.94 | 4 | 0.94 | yes | seed-e_terra_hi |
| terra_FLOODR3_paused | low | 7 | 0.92 | 7 | 0.92 | yes | seed-e_terra_lo seed-w1_terra_fr3 |
| terra_L0_paused | low | 2 | 1.00 |  |  | n/a | seed-laf |
| terra_L0_replay_f3 | low | 2 | 0.64 |  |  | n/a | seed-laf |
| terra_L0_replay_f4 | low | 1 | 0.39 |  |  | n/a | seed-laf |
| terra_LATSHORT_paused | low | 3 | 1.00 |  |  | n/a | seed-p_lshort_p |
| terra_LATSHORT_replay_f1 | low | 13 | 0.85 |  |  | n/a | seed-p_lshort_r4 seed-p_lshort_r6 seed-p_lshort_r8 |
| terra_LATSTRESS_injected | low | 27 | 0.70 |  |  | n/a | seed-p_terra_inj16 seed-p_terra_inj16b seed-p_terra_inj2 seed-p_terra_inj4 seed-p_terra_inj8 seed-p_terra_inj8b |
| terra_LATSTRESS_paused | low | 5 | 1.00 | 5 | 1.00 | yes | seed-tl_terra_p |
| terra_LATSTRESS_replay_f2 | low | 5 | 1.00 | 5 | 1.00 | yes | seed-tl_terra_4 |
| terra_LATSTRESS_replay_f3 | low | 10 | 0.77 | 10 | 0.77 | yes | seed-tl_terra_8 seed-tl_terra_8b |
| terra_LATSTRESS_replay_f4 | low | 10 | 0.41 | 10 | 0.41 | yes | seed-tl_terra_16 |
| terra_THAW_paused | low | 7 | 0.99 | 7 | 0.99 | yes | seed-w2_terra_thawP |
| terra_THAW_replay_f3 | low | 8 | 0.94 | 4 | 0.97 | NO | seed-dose_8b seed-p_thaw_8 seed-w2_terra_thawR |
| terra_THAW_replay_f4 | low | 10 | 0.75 | 3 | 0.85 | NO | seed-dose_16 seed-p_thaw_16 |

Reference cells not reproduced: 6.
Cells present in the index but absent from the reference are newer (injected, terra economy re-baseline, powered luna/Nemotron) or not keeper-tabled.

## Keeper-era LLM reading set

Reading set (LLM units with a trace in the keeper_all selection): 629 units in 90 batches; by era: keeper 553, other 11, probe 65.

Units: 553 (keeper cells 514, seed 0 / infra / extra 39); with trace 553, with bin 553.
