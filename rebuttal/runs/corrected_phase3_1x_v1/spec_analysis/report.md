# Phase-1 level-matrix survival analysis

Source: ['~/code/thaw-corrected-evidence/phase3_spec_scripted_1x_v1/summary.jsonl', '~/code/thaw-corrected-evidence/phase3_spec_v2_scripted_1x_v1/summary.jsonl']
Raw attempts: 510; latest-attempt rows: 510
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/SPEC/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SPEC/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SPEC/k16 (realized gap 35.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_121pct |
| heuristic/SPEC/k24 (realized gap 41.7 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_74pct |
| heuristic/SPEC/k32 (realized gap 49.2 sim_ticks) | 30 | 0.889 | [0.889, 0.901] | 0.07 | [0.02, 0.21] | cadence_off_54pct |
| heuristic/SPEC/k48 (realized gap 63.6 sim_ticks) | 30 | 0.352 | [0.345, 0.357] | 0.00 | [0.00, 0.11] | cadence_off_33pct |
| heuristic/SPEC/k64 (realized gap 83.8 sim_ticks) | 30 | 0.212 | [0.212, 0.271] | 0.00 | [0.00, 0.11] | cadence_off_31pct |
| heuristic/SPEC/k8 (realized gap 31.1 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_288pct |
| heuristic/SPEC/k96 (realized gap 111.4 sim_ticks) | 30 | 0.212 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic_v2/SPEC/k1 (realized gap n/a) | 30 | 0.995 | deterministic | 0.00 | deterministic (0.00) | deterministic |
| heuristic_v2/SPEC/k16 (realized gap 34.5 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_116pct |
| heuristic_v2/SPEC/k24 (realized gap 39.3 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_64pct |
| heuristic_v2/SPEC/k32 (realized gap 46.5 sim_ticks) | 30 | 0.977 | [0.970, 0.980] | 0.30 | [0.17, 0.48] | cadence_off_45pct |
| heuristic_v2/SPEC/k48 (realized gap 60.9 sim_ticks) | 30 | 0.663 | [0.588, 0.663] | 0.00 | [0.00, 0.11] | cadence_off_27pct |
| heuristic_v2/SPEC/k64 (realized gap 76.4 sim_ticks) | 30 | 0.427 | [0.427, 0.429] | 0.00 | [0.00, 0.11] | - |
| heuristic_v2/SPEC/k8 (realized gap 30.8 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_285pct |
| heuristic_v2/SPEC/k96 (realized gap 110.0 sim_ticks) | 30 | 0.270 | [0.270, 0.284] | 0.00 | [0.00, 0.11] | - |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| dp_replay/SPEC/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k16 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k32 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k64 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SPEC/k96 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k16 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k32 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k64 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic_v2/SPEC/k96 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | SPEC | bracketed | [49.2, 63.6] |
| heuristic_v2 | SPEC | bracketed | [60.9, 76.4] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-latency-replay contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---:|---:|---:|---:|

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### L0

Heuristic gap->median_S curve: .
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### L1

Heuristic gap->median_S curve: .
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

