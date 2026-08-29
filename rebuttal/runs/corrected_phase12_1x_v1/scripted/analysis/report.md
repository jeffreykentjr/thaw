# Phase-1 level-matrix survival analysis

Source: ~/code/thaw-corrected-evidence/phase12_scripted_1x_v1/summary.jsonl
Raw attempts: 540; latest-attempt rows: 540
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

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| dp_replay/L0/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/L1/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k16 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k32 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k64 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/k96 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k16 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k32 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k64 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L1/k96 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | L0 | bracketed | [72.4, 102.8] |
| heuristic | L1 | bracketed | [56.4, 73.5] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-latency-replay contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---:|---:|---:|---:|

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### L0

Heuristic gap->median_S curve: gap 1.0->1.0, gap 25.5->1.0, gap 29.8->1.0, gap 36.2->1.0, gap 42.0->1.0, gap 55.7->1.0, gap 72.4->0.668, gap 102.8->0.498.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 55.7.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### L1

Heuristic gap->median_S curve: gap 1.0->0.927, gap 25.9->1.0, gap 29.4->1.0, gap 35.4->1.0, gap 41.7->0.987, gap 56.4->0.688, gap 73.5->0.396, gap 101.8->0.229.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 41.7.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

