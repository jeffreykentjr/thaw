# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/phase1_combined_v1/summary.jsonl
Raw attempts: 380; latest-attempt rows: 380
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay is the LATENCY-FREE roofline: it appears only at K=1 (its native cadence) and is the ceiling across the latency axis, not a point on it (design 2.1 / 6.1). The heuristic carries the full K sweep.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/L0/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L1/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k24 (realized gap 24.7 sim_ticks) | 30 | 0.267 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L0/k48 (realized gap 49.1 sim_ticks) | 30 | 0.267 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L0/k8 (realized gap 9.5 sim_ticks) | 30 | 0.849 | [0.775, 0.860] | 0.03 | [0.01, 0.17] | - |
| heuristic/L1/k1 (realized gap n/a) | 30 | 0.844 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L1/k24 (realized gap 24.9 sim_ticks) | 30 | 0.218 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L1/k48 (realized gap 49.3 sim_ticks) | 30 | 0.218 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L1/k8 (realized gap 9.7 sim_ticks) | 30 | 0.531 | [0.531, 0.617] | 0.00 | [0.00, 0.11] | cadence_off_21pct |
| luna/L0/paused (realized gap 19.2 advanced_ticks) | 10 | 0.343 | [0.331, 0.369] | 0.00 | [0.00, 0.28] | - |
| luna/L0/rt_f2 (realized gap 24.5 sim_ticks) | 10 | 0.331 | [0.318, 0.369] | 0.00 | [0.00, 0.28] | - |
| luna/L1/paused (realized gap 19.4 advanced_ticks) | 10 | 0.257 | [0.257, 0.286] | 0.00 | [0.00, 0.28] | - |
| luna/L1/rt_f2 (realized gap 25.7 sim_ticks) | 10 | 0.238 | [0.238, 0.257] | 0.00 | [0.00, 0.28] | - |
| terra/L0/paused (realized gap 16.3 advanced_ticks) | 10 | 0.483 | [0.445, 0.506] | 0.00 | [0.00, 0.28] | - |
| terra/L0/rt_f2 (realized gap 22.1 sim_ticks) | 10 | 0.343 | [0.343, 0.369] | 0.00 | [0.00, 0.28] | - |
| terra/L1/paused (realized gap 16.3 advanced_ticks) | 10 | 0.335 | [0.316, 0.345] | 0.00 | [0.00, 0.28] | - |
| terra/L1/rt_f2 (realized gap 22.0 sim_ticks) | 10 | 0.277 | [0.267, 0.277] | 0.00 | [0.00, 0.28] | - |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| dp_replay/L0/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L0/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L0/rt_f2 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L1/rt_f2 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L0/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L0/rt_f2 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/rt_f2 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | L0 | bracketed | [9.5, 24.7] |
| heuristic | L1 | bracketed | [9.7, 24.9] |
| luna | L0 | below_grid | [below, 19.2] |
| luna | L1 | below_grid | [below, 19.4] |
| terra | L0 | below_grid | [below, 16.3] |
| terra | L1 | below_grid | [below, 16.3] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-RT-high contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | n pairs | mean (paused - RT-high) | p raw | p Holm |
|---|---:|---:|---:|---:|
| luna_L0 | 10 | 0.018 | 0.199 | 0.199 |
| luna_L1 | 10 | 0.021 | 0.047 | 0.094 |
| terra_L0 | 10 | 0.124 | 0.002 | 0.008 |
| terra_L1 | 10 | 0.060 | 0.004 | 0.012 |

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap (interpolated), not at the heuristic's best cadence. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); the level is holdable only below it, and the LLM's blocking-dispatch cadence floor sits above it.

### L0

Heuristic gap->median_S curve: gap 1.0->1.0, gap 9.5->0.849, gap 24.7->0.267, gap 49.1->0.267.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 1.0.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---|
| luna/paused | 19.2 | 0.343 | 0.479 | True | True |
| luna/rt_f2 | 24.5 | 0.331 | 0.277 | False | True |
| terra/paused | 16.3 | 0.483 | 0.589 | True | True |
| terra/rt_f2 | 22.1 | 0.343 | 0.369 | True | True |

### L1

Heuristic gap->median_S curve: gap 1.0->0.844, gap 9.7->0.531, gap 24.9->0.218, gap 49.3->0.218.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---|
| luna/paused | 19.4 | 0.257 | 0.332 | True | True |
| luna/rt_f2 | 25.7 | 0.238 | 0.218 | False | True |
| terra/paused | 16.3 | 0.335 | 0.394 | True | True |
| terra/rt_f2 | 22.0 | 0.277 | 0.278 | True | True |

