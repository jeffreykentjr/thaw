# Phase-1 level-matrix survival analysis

Source: ['rebuttal/runs/corrected_phase12_1x_v1/scripted/summary.jsonl', 'rebuttal/runs/corrected_phase12_1x_v1/llm/summary.jsonl']
Raw attempts: 647; latest-attempt rows: 620
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/L0/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/L1/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/k16 (realized gap 29.8 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_86pct |
| heuristic/L0/k24 (realized gap 36.2 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_51pct |
| heuristic/L0/k32 (realized gap 42.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_31pct |
| heuristic/L0/k48 (realized gap 55.7 sim_ticks) | 30 | 1.000 | [1.000, 1.000] | 0.83 | [0.66, 0.93] | - |
| heuristic/L0/k64 (realized gap 72.4 sim_ticks) | 30 | 0.668 | [0.559, 0.696] | 0.00 | [0.00, 0.11] | - |
| heuristic/L0/k8 (realized gap 25.5 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_219pct |
| heuristic/L0/k96 (realized gap 102.8 sim_ticks) | 30 | 0.498 | [0.498, 0.498] | 0.00 | [0.00, 0.11] | - |
| heuristic/L1/k1 (realized gap n/a) | 30 | 0.927 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic/L1/k16 (realized gap 29.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_84pct |
| heuristic/L1/k24 (realized gap 35.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_48pct |
| heuristic/L1/k32 (realized gap 41.7 sim_ticks) | 30 | 0.987 | [0.973, 1.000] | 0.43 | [0.27, 0.61] | cadence_off_30pct |
| heuristic/L1/k48 (realized gap 56.4 sim_ticks) | 30 | 0.688 | [0.688, 0.688] | 0.00 | [0.00, 0.11] | - |
| heuristic/L1/k64 (realized gap 73.5 sim_ticks) | 30 | 0.396 | [0.396, 0.396] | 0.00 | [0.00, 0.11] | - |
| heuristic/L1/k8 (realized gap 25.9 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_223pct |
| heuristic/L1/k96 (realized gap 101.8 sim_ticks) | 30 | 0.229 | [0.229, 0.229] | 0.00 | [0.00, 0.11] | - |
| luna/L0/paused (realized gap 69.6 advanced_ticks) | 10 | 0.390 | [0.363, 0.444] | 0.00 | [0.00, 0.28] | - |
| luna/L0/replay_f1 (realized gap 62.4 base_ticks) | 10 | 0.430 | no interval (n=10) | unidentified [0.00, 0.10] | no interval (n=10) | infra_invalid |
| luna/L1/paused (realized gap 72.4 advanced_ticks) | 10 | 0.302 | [0.271, 0.334] | 0.00 | [0.00, 0.28] | - |
| luna/L1/replay_f1 (realized gap 61.6 base_ticks) | 10 | 0.334 | [0.292, 0.396] | 0.00 | [0.00, 0.28] | infra_invalid |
| terra/L0/paused (realized gap 48.5 advanced_ticks) | 10 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| terra/L0/replay_f1 (realized gap 46.3 base_ticks) | 10 | unidentified [0.693, 1.000] | no interval (n=10) | unidentified [0.00, 1.00] | no interval (n=10) | - |
| terra/L1/paused (realized gap 48.0 advanced_ticks) | 10 | 0.709 | [0.657, 0.750] | 0.00 | [0.00, 0.28] | - |
| terra/L1/replay_f1 (realized gap 46.2 base_ticks) | 10 | 0.532 | [0.500, 0.584] | 0.00 | [0.00, 0.28] | - |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Terminal losses are measurements; action/wall caps are right-censored. Attempt accounting uses every retry while final measurements use the latest attempt.

| Cell | final measurements | attempts | attempt infra | smoke | plan div | no survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| dp_replay/L0/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k96 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k96 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L0/paused | 10 | 12 | 2 | 0 | 0 | 0 | 0.17 | - |
| luna/L0/replay_f1 | 10 | 23 | 13 | 0 | 0 | 0 | 0.57 | YES |
| luna/L1/paused | 10 | 12 | 2 | 0 | 0 | 0 | 0.17 | - |
| luna/L1/replay_f1 | 10 | 20 | 10 | 0 | 0 | 0 | 0.50 | YES |
| terra/L0/paused | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L0/replay_f1 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/paused | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/replay_f1 | 10 | 10 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | L0 | bracketed | [72.4, 102.8] |
| heuristic | L1 | bracketed | [56.4, 73.5] |
| luna | L0 | below_grid | [below, 62.4] |
| luna | L1 | below_grid | [below, 61.6] |
| terra | L0 | above_grid | [48.5, above] |
| terra | L1 | above_grid | [48.0, above] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-latency-replay contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | status | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---|---:|---:|---:|---:|
| luna_L0 | not_estimable_censoring | 0 | - | - | 1.000 |
| luna_L1 | estimable | 10 | -0.044 | 0.074 | 0.223 |
| terra_L0 | not_estimable_censoring | 0 | - | - | 1.000 |
| terra_L1 | estimable | 10 | 0.163 | 0.004 | 0.016 |

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### L0

Heuristic gap->median_S curve: gap 1.0->1.0, gap 25.5->1.0, gap 29.8->1.0, gap 36.2->1.0, gap 42.0->1.0, gap 55.7->1.0, gap 72.4->0.668, gap 102.8->0.498.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 55.7.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|
| luna/replay_f1 | 62.4 | 0.430 | 0.866 | gap 55.7->1.0 / gap 72.4->0.668 | 16.7 | True | True |
| luna/paused | 69.6 | 0.390 | 0.723 | gap 55.7->1.0 / gap 72.4->0.668 | 16.7 | True | True |
| terra/paused | 48.5 | 1.000 | 1.000 | gap 42.0->1.0 / gap 55.7->1.0 | 13.7 | True | False |

### L1

Heuristic gap->median_S curve: gap 1.0->0.927, gap 25.9->1.0, gap 29.4->1.0, gap 35.4->1.0, gap 41.7->0.987, gap 56.4->0.688, gap 73.5->0.396, gap 101.8->0.229.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 41.7.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|
| luna/replay_f1 | 61.6 | 0.334 | 0.600 | gap 56.4->0.688 / gap 73.5->0.396 | 17.1 | True | True |
| luna/paused | 72.4 | 0.302 | 0.416 | gap 56.4->0.688 / gap 73.5->0.396 | 17.1 | True | True |
| terra/replay_f1 | 46.2 | 0.532 | 0.896 | gap 41.7->0.987 / gap 56.4->0.688 | 14.7 | True | True |
| terra/paused | 48.0 | 0.709 | 0.858 | gap 41.7->0.987 / gap 56.4->0.688 | 14.7 | True | True |

