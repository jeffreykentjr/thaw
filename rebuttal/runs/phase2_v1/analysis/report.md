# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/phase2_v1/summary.jsonl
Raw attempts: 401; latest-attempt rows: 400
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/L0/k1 (realized gap n/a) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L0/k10 (realized gap 10.4 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L0/k12 (realized gap 12.0 sim_ticks) | 10 | 0.470 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| dp_replay/L0/k16 (realized gap 16.0 sim_ticks) | 10 | 0.451 | [0.451, 0.451] | 0.00 | [0.00, 0.28] | - |
| dp_replay/L0/k24 (realized gap 23.7 sim_ticks) | 10 | 0.267 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| dp_replay/L0/k4 (realized gap 7.2 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_80pct |
| dp_replay/L0/k6 (realized gap 7.2 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_21pct |
| dp_replay/L0/k8 (realized gap 8.6 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L1/k1 (realized gap n/a) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L1/k10 (realized gap 10.1 sim_ticks) | 10 | 0.375 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| dp_replay/L1/k12 (realized gap 12.0 sim_ticks) | 10 | 0.375 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| dp_replay/L1/k16 (realized gap 16.0 sim_ticks) | 10 | 0.218 | [0.218, 0.375] | 0.00 | [0.00, 0.28] | - |
| dp_replay/L1/k24 (realized gap 23.1 sim_ticks) | 10 | 0.218 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| dp_replay/L1/k4 (realized gap 7.2 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_80pct |
| dp_replay/L1/k6 (realized gap 7.2 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_21pct |
| dp_replay/L1/k8 (realized gap 8.6 sim_ticks) | 10 | 0.843 | [0.700, 0.844] | 0.00 | [0.00, 0.28] | - |
| heuristic/L0/k1 (realized gap n/a) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k10 (realized gap 10.6 sim_ticks) | 10 | 0.640 | [0.470, 0.784] | 0.00 | [0.00, 0.28] | - |
| heuristic/L0/k12 (realized gap 12.1 sim_ticks) | 10 | 0.520 | [0.499, 0.525] | 0.00 | [0.00, 0.28] | - |
| heuristic/L0/k16 (realized gap 16.1 sim_ticks) | 10 | 0.470 | [0.470, 0.470] | 0.00 | [0.00, 0.28] | - |
| heuristic/L0/k24 (realized gap 23.7 sim_ticks) | 10 | 0.267 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L0/k4 (realized gap 4.9 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_23pct |
| heuristic/L0/k6 (realized gap 6.6 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k8 (realized gap 8.6 sim_ticks) | 10 | 1.000 | [0.995, 1.000] | 0.70 | [0.40, 0.89] | - |
| heuristic/L1/k1 (realized gap n/a) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L1/k10 (realized gap 10.4 sim_ticks) | 10 | 0.530 | [0.375, 0.531] | 0.00 | [0.00, 0.28] | - |
| heuristic/L1/k12 (realized gap 12.0 sim_ticks) | 10 | 0.375 | [0.375, 0.414] | 0.00 | [0.00, 0.28] | - |
| heuristic/L1/k16 (realized gap 15.8 sim_ticks) | 10 | 0.218 | [0.218, 0.296] | 0.00 | [0.00, 0.28] | - |
| heuristic/L1/k24 (realized gap 23.1 sim_ticks) | 10 | 0.218 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L1/k4 (realized gap 4.9 sim_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_23pct |
| heuristic/L1/k6 (realized gap 6.6 sim_ticks) | 10 | 0.897 | [0.859, 0.936] | 0.00 | [0.00, 0.28] | - |
| heuristic/L1/k8 (realized gap 8.6 sim_ticks) | 10 | 0.668 | [0.645, 0.719] | 0.00 | [0.00, 0.28] | - |
| luna/L0/paused (realized gap 7.7 advanced_ticks) | 9 | 0.521 | [0.470, 0.623] | 0.00 | [0.00, 0.30] | - |
| luna/L0/rt_f1 (realized gap 12.2 sim_ticks) | 10 | 0.445 | [0.343, 0.496] | 0.00 | [0.00, 0.28] | - |
| luna/L1/paused (realized gap 7.9 advanced_ticks) | 10 | 0.374 | [0.326, 0.394] | 0.00 | [0.00, 0.28] | - |
| luna/L1/rt_f1 (realized gap 11.8 sim_ticks) | 10 | 0.277 | [0.267, 0.335] | 0.00 | [0.00, 0.28] | - |
| terra/L0/paused (realized gap 7.2 advanced_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| terra/L0/rt_f1 (realized gap 9.9 sim_ticks) | 10 | 0.813 | [0.750, 0.877] | 0.00 | [0.00, 0.28] | - |
| terra/L1/paused (realized gap 7.3 advanced_ticks) | 10 | 0.729 | [0.723, 0.739] | 0.00 | [0.00, 0.28] | - |
| terra/L1/rt_f1 (realized gap 10.0 sim_ticks) | 10 | 0.510 | [0.481, 0.530] | 0.00 | [0.00, 0.28] | - |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| dp_replay/L0/k1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k12 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k16 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k24 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k4 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k6 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L0/k8 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k12 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k16 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k24 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k4 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k6 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k8 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k12 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k16 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k24 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k4 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k6 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k8 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k12 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k16 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k24 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k4 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k6 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k8 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L0/paused | 9 | 1 | 0 | 0 | 0 | 0.10 | - |
| luna/L0/rt_f1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L1/rt_f1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L0/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L0/rt_f1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/rt_f1 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | L0 | bracketed | [12.1, 16.1] |
| heuristic | L1 | bracketed | [10.4, 12.0] |
| luna | L0 | bracketed | [7.7, 12.2] |
| luna | L1 | below_grid | [below, 7.9] |
| terra | L0 | above_grid | [9.9, above] |
| terra | L1 | above_grid | [10.0, above] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-RT-high contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | n pairs | mean (paused - RT-high) | p raw | p Holm |
|---|---:|---:|---:|---:|
| luna_L0 | 9 | 0.135 | 0.016 | 0.020 |
| luna_L1 | 10 | 0.066 | 0.010 | 0.020 |
| terra_L0 | 10 | 0.183 | 0.002 | 0.008 |
| terra_L1 | 10 | 0.230 | 0.002 | 0.008 |

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small (the audit's K=12/16/20 fill keeps segments narrow near the LLM gaps). holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); the level is holdable only below it, and the LLM's blocking-dispatch cadence floor sits above it.

### L0

Heuristic gap->median_S curve: gap 1.0->1.0, gap 4.9->1.0, gap 6.6->1.0, gap 8.6->1.0, gap 10.6->0.64, gap 12.1->0.52, gap 16.1->0.47, gap 23.7->0.267.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 8.6.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|
| luna/paused | 7.7 | 0.521 | 1.000 | gap 6.6->1.0 / gap 8.6->1.0 | 2.0 | True | False |
| luna/rt_f1 | 12.2 | 0.445 | 0.520 | gap 12.1->0.52 / gap 16.1->0.47 | 3.9 | True | True |
| terra/paused | 7.2 | 1.000 | 1.000 | gap 6.6->1.0 / gap 8.6->1.0 | 2.0 | True | False |
| terra/rt_f1 | 9.9 | 0.813 | 0.766 | gap 8.6->1.0 / gap 10.6->0.64 | 2.0 | False | True |

### L1

Heuristic gap->median_S curve: gap 1.0->1.0, gap 4.9->1.0, gap 6.6->0.897, gap 8.6->0.668, gap 10.4->0.53, gap 12.0->0.375, gap 15.8->0.218, gap 23.1->0.218.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 4.9.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|
| luna/paused | 7.9 | 0.374 | 0.756 | gap 6.6->0.897 / gap 8.6->0.668 | 2.0 | True | True |
| luna/rt_f1 | 11.8 | 0.277 | 0.400 | gap 10.4->0.53 / gap 12.0->0.375 | 1.6 | True | True |
| terra/paused | 7.3 | 0.729 | 0.815 | gap 6.6->0.897 / gap 8.6->0.668 | 2.0 | True | True |
| terra/rt_f1 | 10.0 | 0.510 | 0.562 | gap 8.6->0.668 / gap 10.4->0.53 | 1.8 | True | True |

## dp_replay under a K-gate (measured cadence arm)

dp_replay executed under a K-gate runs the schedule in order, late (nothing is skipped); outcome is the sim's true win/loss (divergence-policy report), with round-overrun covariates. The K=1 roofline certification (#197 hard gate) is separate and unchanged.

### L0

| nominal K | n | realized gap | median S | wins | median overrun rounds | median max round overrun (ticks) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 10 | 7.2 | 1.000 | 10 | 17 | 376 |
| 6 | 10 | 7.2 | 1.000 | 10 | 19 | 904 |
| 8 | 10 | 8.6 | 1.000 | 10 | 17 | 1456 |
| 10 | 10 | 10.4 | 1.000 | 10 | 12 | 1947 |
| 12 | 10 | 12.0 | 0.470 | 0 | 5 | 1008 |
| 16 | 10 | 16.0 | 0.451 | 0 | 4 | 1066 |
| 24 | 10 | 23.7 | 0.267 | 0 | 2 | 626 |

### L1

| nominal K | n | realized gap | median S | wins | median overrun rounds | median max round overrun (ticks) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 10 | 7.2 | 1.000 | 10 | 17 | 376 |
| 6 | 10 | 7.2 | 1.000 | 10 | 19 | 904 |
| 8 | 10 | 8.6 | 0.843 | 0 | 12 | 1359 |
| 10 | 10 | 10.1 | 0.375 | 0 | 4 | 769 |
| 12 | 10 | 12.0 | 0.375 | 0 | 4 | 780 |
| 16 | 10 | 16.0 | 0.218 | 0 | 2 | 483 |
| 24 | 10 | 23.1 | 0.218 | 0 | 2 | 536 |

