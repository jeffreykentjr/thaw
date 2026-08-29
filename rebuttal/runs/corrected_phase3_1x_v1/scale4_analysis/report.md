# Phase-1 level-matrix survival analysis

Source: ~/code/thaw-corrected-evidence/phase3_scale4_scripted_1x_v1/summary.jsonl
Raw attempts: 270; latest-attempt rows: 270
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/SCALE4/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/k16 (realized gap 19.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/k24 (realized gap 25.8 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/k32 (realized gap 33.1 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/k48 (realized gap 49.4 sim_ticks) | 30 | 0.715 | [0.715, 0.967] | 0.07 | [0.02, 0.21] | - |
| heuristic/SCALE4/k64 (realized gap 65.0 sim_ticks) | 30 | 0.281 | [0.281, 0.281] | 0.00 | [0.00, 0.11] | - |
| heuristic/SCALE4/k8 (realized gap 14.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_75pct |
| heuristic/SCALE4/k96 (realized gap 98.6 sim_ticks) | 30 | 0.281 | deterministic | 0.00 | deterministic (0.00) | deterministic |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| dp_replay/SCALE4/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k1 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k16 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k24 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k32 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k48 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k64 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k8 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/k96 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | SCALE4 | bracketed | [49.4, 65.0] |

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

