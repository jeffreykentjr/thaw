# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/econ_screen_v1/summary.jsonl
Raw attempts: 1440; latest-attempt rows: 1440
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| heuristic/E120/k1 (realized gap n/a) | 10 | 0.997 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E120/k12 (realized gap 27.5 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_129pct |
| heuristic/E120/k16 (realized gap 30.0 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_87pct |
| heuristic/E120/k20 (realized gap 32.6 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_63pct |
| heuristic/E120/k24 (realized gap 34.8 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_45pct |
| heuristic/E120/k28 (realized gap 38.2 sim_ticks) | 10 | 1.000 | [1.000, 1.000] | 0.90 | [0.60, 0.98] | cadence_off_37pct |
| heuristic/E120/k32 (realized gap 41.6 sim_ticks) | 10 | 0.967 | [0.948, 1.000] | 0.40 | [0.17, 0.69] | cadence_off_30pct |
| heuristic/E120/k4 (realized gap 24.4 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_509pct |
| heuristic/E120/k40 (realized gap 48.4 sim_ticks) | 10 | 0.824 | [0.763, 0.869] | 0.00 | [0.00, 0.28] | cadence_off_21pct |
| heuristic/E120/k48 (realized gap 55.9 sim_ticks) | 10 | 0.605 | [0.524, 0.633] | 0.00 | [0.00, 0.28] | - |
| heuristic/E120/k64 (realized gap 72.5 sim_ticks) | 10 | 0.421 | [0.421, 0.436] | 0.00 | [0.00, 0.28] | - |
| heuristic/E120/k8 (realized gap 25.5 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_219pct |
| heuristic/E120B50/k1 (realized gap n/a) | 10 | 0.997 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E120B50/k12 (realized gap 27.2 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_127pct |
| heuristic/E120B50/k16 (realized gap 30.0 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_87pct |
| heuristic/E120B50/k20 (realized gap 32.6 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_63pct |
| heuristic/E120B50/k24 (realized gap 34.8 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_45pct |
| heuristic/E120B50/k28 (realized gap 38.2 sim_ticks) | 10 | 1.000 | [1.000, 1.000] | 0.90 | [0.60, 0.98] | cadence_off_37pct |
| heuristic/E120B50/k32 (realized gap 41.6 sim_ticks) | 10 | 0.967 | [0.948, 1.000] | 0.40 | [0.17, 0.69] | cadence_off_30pct |
| heuristic/E120B50/k4 (realized gap 24.4 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_510pct |
| heuristic/E120B50/k40 (realized gap 48.4 sim_ticks) | 10 | 0.824 | [0.763, 0.869] | 0.00 | [0.00, 0.28] | cadence_off_21pct |
| heuristic/E120B50/k48 (realized gap 55.9 sim_ticks) | 10 | 0.605 | [0.524, 0.633] | 0.00 | [0.00, 0.28] | - |
| heuristic/E120B50/k64 (realized gap 72.5 sim_ticks) | 10 | 0.421 | [0.421, 0.436] | 0.00 | [0.00, 0.28] | - |
| heuristic/E120B50/k8 (realized gap 25.6 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_220pct |
| heuristic/E128/k1 (realized gap n/a) | 10 | 0.792 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E128/k12 (realized gap 27.5 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_129pct |
| heuristic/E128/k16 (realized gap 29.8 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_86pct |
| heuristic/E128/k20 (realized gap 32.0 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_60pct |
| heuristic/E128/k24 (realized gap 34.9 sim_ticks) | 10 | 1.000 | [1.000, 1.000] | 0.90 | [0.60, 0.98] | cadence_off_46pct |
| heuristic/E128/k28 (realized gap 39.3 sim_ticks) | 10 | 0.908 | [0.881, 0.994] | 0.10 | [0.02, 0.40] | cadence_off_40pct |
| heuristic/E128/k32 (realized gap 40.6 sim_ticks) | 10 | 0.867 | [0.847, 0.874] | 0.00 | [0.00, 0.28] | cadence_off_27pct |
| heuristic/E128/k4 (realized gap 25.0 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_526pct |
| heuristic/E128/k40 (realized gap 48.8 sim_ticks) | 10 | 0.684 | [0.571, 0.717] | 0.00 | [0.00, 0.28] | cadence_off_22pct |
| heuristic/E128/k48 (realized gap 57.4 sim_ticks) | 10 | 0.537 | [0.448, 0.559] | 0.00 | [0.00, 0.28] | - |
| heuristic/E128/k64 (realized gap 72.3 sim_ticks) | 10 | 0.395 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E128/k8 (realized gap 25.8 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_222pct |
| heuristic/E133/k1 (realized gap n/a) | 30 | 0.787 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E133/k12 (realized gap 27.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_128pct |
| heuristic/E133/k16 (realized gap 29.5 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_85pct |
| heuristic/E133/k20 (realized gap 32.1 sim_ticks) | 30 | 1.000 | [1.000, 1.000] | 0.83 | [0.66, 0.93] | cadence_off_60pct |
| heuristic/E133/k24 (realized gap 35.5 sim_ticks) | 30 | 0.936 | [0.884, 0.996] | 0.30 | [0.17, 0.48] | cadence_off_48pct |
| heuristic/E133/k28 (realized gap 38.8 sim_ticks) | 30 | 0.846 | [0.827, 0.871] | 0.00 | [0.00, 0.11] | cadence_off_38pct |
| heuristic/E133/k32 (realized gap 41.8 sim_ticks) | 30 | 0.760 | [0.747, 0.780] | 0.00 | [0.00, 0.11] | cadence_off_31pct |
| heuristic/E133/k4 (realized gap 25.2 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_529pct |
| heuristic/E133/k40 (realized gap 50.4 sim_ticks) | 30 | 0.546 | [0.532, 0.575] | 0.00 | [0.00, 0.11] | cadence_off_26pct |
| heuristic/E133/k48 (realized gap 58.0 sim_ticks) | 30 | 0.416 | [0.406, 0.427] | 0.00 | [0.00, 0.11] | cadence_off_21pct |
| heuristic/E133/k64 (realized gap 74.0 sim_ticks) | 30 | 0.380 | [0.380, 0.380] | 0.00 | [0.00, 0.11] | - |
| heuristic/E133/k8 (realized gap 25.6 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_220pct |
| heuristic/E133B50/k1 (realized gap n/a) | 30 | 0.780 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E133B50/k12 (realized gap 27.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_128pct |
| heuristic/E133B50/k16 (realized gap 29.5 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_85pct |
| heuristic/E133B50/k20 (realized gap 32.1 sim_ticks) | 30 | 1.000 | [1.000, 1.000] | 0.83 | [0.66, 0.93] | cadence_off_60pct |
| heuristic/E133B50/k24 (realized gap 35.5 sim_ticks) | 30 | 0.936 | [0.884, 0.996] | 0.30 | [0.17, 0.48] | cadence_off_48pct |
| heuristic/E133B50/k28 (realized gap 38.8 sim_ticks) | 30 | 0.846 | [0.828, 0.871] | 0.00 | [0.00, 0.11] | cadence_off_38pct |
| heuristic/E133B50/k32 (realized gap 41.8 sim_ticks) | 30 | 0.760 | [0.747, 0.780] | 0.00 | [0.00, 0.11] | cadence_off_31pct |
| heuristic/E133B50/k4 (realized gap 25.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_525pct |
| heuristic/E133B50/k40 (realized gap 50.4 sim_ticks) | 30 | 0.546 | [0.532, 0.575] | 0.00 | [0.00, 0.11] | cadence_off_26pct |
| heuristic/E133B50/k48 (realized gap 58.0 sim_ticks) | 30 | 0.416 | [0.406, 0.427] | 0.00 | [0.00, 0.11] | cadence_off_21pct |
| heuristic/E133B50/k64 (realized gap 74.0 sim_ticks) | 30 | 0.380 | [0.380, 0.380] | 0.00 | [0.00, 0.11] | - |
| heuristic/E133B50/k8 (realized gap 25.7 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_221pct |
| heuristic/E140/k1 (realized gap n/a) | 30 | 0.743 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/E140/k12 (realized gap 27.3 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_128pct |
| heuristic/E140/k16 (realized gap 29.2 sim_ticks) | 30 | 1.000 | [1.000, 1.000] | 0.93 | [0.79, 0.98] | cadence_off_82pct |
| heuristic/E140/k20 (realized gap 32.7 sim_ticks) | 30 | 0.936 | [0.919, 0.946] | 0.20 | [0.10, 0.37] | cadence_off_64pct |
| heuristic/E140/k24 (realized gap 35.2 sim_ticks) | 30 | 0.820 | [0.809, 0.830] | 0.00 | [0.00, 0.11] | cadence_off_47pct |
| heuristic/E140/k28 (realized gap 38.1 sim_ticks) | 30 | 0.750 | [0.740, 0.766] | 0.00 | [0.00, 0.11] | cadence_off_36pct |
| heuristic/E140/k32 (realized gap 42.5 sim_ticks) | 30 | 0.670 | [0.656, 0.684] | 0.00 | [0.00, 0.11] | cadence_off_33pct |
| heuristic/E140/k4 (realized gap 24.9 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_522pct |
| heuristic/E140/k40 (realized gap 51.0 sim_ticks) | 30 | 0.497 | [0.496, 0.508] | 0.00 | [0.00, 0.11] | cadence_off_28pct |
| heuristic/E140/k48 (realized gap 57.9 sim_ticks) | 30 | 0.382 | [0.374, 0.392] | 0.00 | [0.00, 0.11] | cadence_off_21pct |
| heuristic/E140/k64 (realized gap 73.7 sim_ticks) | 30 | 0.372 | [0.363, 0.372] | 0.00 | [0.00, 0.11] | - |
| heuristic/E140/k8 (realized gap 25.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_217pct |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Terminal losses are measurements; action/wall caps are right-censored. Attempt accounting uses every retry while final measurements use the latest attempt.

| Cell | final measurements | attempts | attempt infra | smoke | plan div | no survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| heuristic/E120/k1 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k12 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k16 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k20 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k24 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k28 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k32 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k4 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k40 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k48 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k64 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120/k8 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k1 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k12 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k16 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k20 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k24 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k28 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k32 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k4 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k40 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k48 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k64 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E120B50/k8 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k1 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k12 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k16 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k20 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k24 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k28 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k32 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k4 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k40 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k48 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k64 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E128/k8 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k12 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k20 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k28 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k4 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k40 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k12 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k20 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k28 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k4 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k40 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E133B50/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k12 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k20 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k28 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k4 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k40 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/E140/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | E120 | bracketed | [55.9, 72.5] |
| heuristic | E120B50 | bracketed | [55.9, 72.5] |
| heuristic | E128 | bracketed | [57.4, 72.3] |
| heuristic | E133 | bracketed | [50.4, 58.0] |
| heuristic | E133B50 | bracketed | [50.4, 58.0] |
| heuristic | E140 | bracketed | [42.5, 51.0] |

## Latency cost and confirmatory contrasts

Preregistered roles (reset8_2hz_amendment1): the single confirmatory contrast is terra_L1 at alpha 0.05 (no multiplicity family). Equivalence cells use paired TOST; descriptive cells carry no test. latency_cost lists every model x level.

| Contrast | status | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---|---:|---:|---:|---:|

## Preregistered analysis (reset8_2hz_amendment1)

Primary contrast: not present in this run.

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### E120

Heuristic gap->median_S curve: gap 1.0->0.997, gap 24.4->1.0, gap 25.5->1.0, gap 27.5->1.0, gap 30.0->1.0, gap 32.6->1.0, gap 34.8->1.0, gap 38.2->1.0, gap 41.6->0.967, gap 48.4->0.824, gap 55.9->0.605, gap 72.5->0.421.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 41.6.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E120B50

Heuristic gap->median_S curve: gap 1.0->0.997, gap 24.4->1.0, gap 25.6->1.0, gap 27.2->1.0, gap 30.0->1.0, gap 32.6->1.0, gap 34.8->1.0, gap 38.2->1.0, gap 41.6->0.967, gap 48.4->0.824, gap 55.9->0.605, gap 72.5->0.421.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 41.6.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E128

Heuristic gap->median_S curve: gap 1.0->0.792, gap 25.0->1.0, gap 25.8->1.0, gap 27.5->1.0, gap 29.8->1.0, gap 32.0->1.0, gap 34.9->1.0, gap 39.3->0.908, gap 40.6->0.867, gap 48.8->0.684, gap 57.4->0.537, gap 72.3->0.395.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 39.3.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E133

Heuristic gap->median_S curve: gap 1.0->0.787, gap 25.2->1.0, gap 25.6->1.0, gap 27.4->1.0, gap 29.5->1.0, gap 32.1->1.0, gap 35.5->0.936, gap 38.8->0.846, gap 41.8->0.76, gap 50.4->0.546, gap 58.0->0.416, gap 74.0->0.38.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 35.5.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E133B50

Heuristic gap->median_S curve: gap 1.0->0.78, gap 25.0->1.0, gap 25.7->1.0, gap 27.4->1.0, gap 29.5->1.0, gap 32.1->1.0, gap 35.5->0.936, gap 38.8->0.846, gap 41.8->0.76, gap 50.4->0.546, gap 58.0->0.416, gap 74.0->0.38.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 35.5.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E140

Heuristic gap->median_S curve: gap 1.0->0.743, gap 24.9->1.0, gap 25.4->1.0, gap 27.3->1.0, gap 29.2->1.0, gap 32.7->0.936, gap 35.2->0.82, gap 38.1->0.75, gap 42.5->0.67, gap 51.0->0.497, gap 57.9->0.382, gap 73.7->0.372.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 32.7.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

