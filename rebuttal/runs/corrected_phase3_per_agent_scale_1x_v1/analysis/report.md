# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/corrected_phase3_per_agent_scale_1x_v1/summary.jsonl
Raw attempts: 480; latest-attempt rows: 480
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| heuristic/L0/per_agent_k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/L0/per_agent_k16 (realized gap 55.3 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_245pct |
| heuristic/L0/per_agent_k24 (realized gap 60.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_152pct |
| heuristic/L0/per_agent_k32 (realized gap 67.9 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_112pct |
| heuristic/L0/per_agent_k48 (realized gap 81.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_69pct |
| heuristic/L0/per_agent_k64 (realized gap 96.2 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_50pct |
| heuristic/L0/per_agent_k8 (realized gap 51.0 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_537pct |
| heuristic/L0/per_agent_k96 (realized gap 128.3 sim_ticks) | 30 | 0.798 | [0.748, 0.911] | 0.00 | [0.00, 0.11] | cadence_off_34pct |
| heuristic/SCALE4/per_agent_k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| heuristic/SCALE4/per_agent_k16 (realized gap 58.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_265pct |
| heuristic/SCALE4/per_agent_k24 (realized gap 63.6 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_165pct |
| heuristic/SCALE4/per_agent_k32 (realized gap 70.3 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_120pct |
| heuristic/SCALE4/per_agent_k48 (realized gap 84.5 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_76pct |
| heuristic/SCALE4/per_agent_k64 (realized gap 98.7 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_54pct |
| heuristic/SCALE4/per_agent_k8 (realized gap 54.1 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_576pct |
| heuristic/SCALE4/per_agent_k96 (realized gap 127.6 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_33pct |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Terminal losses are measurements; action/wall caps are right-censored. Attempt accounting uses every retry while final measurements use the latest attempt.

| Cell | final measurements | attempts | attempt infra | smoke | plan div | no survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| heuristic/L0/per_agent_k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/L0/per_agent_k96 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k64 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| heuristic/SCALE4/per_agent_k96 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| heuristic | L0 | above_grid | [128.3, above] |
| heuristic | SCALE4 | above_grid | [127.6, above] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-latency-replay contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | status | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---|---:|---:|---:|---:|

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### L0

Heuristic gap->median_S curve: gap 1.0->1.0, gap 51.0->1.0, gap 55.3->1.0, gap 60.4->1.0, gap 67.9->1.0, gap 81.0->1.0, gap 96.2->1.0, gap 128.3->0.798.
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): 96.2.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### L1

Heuristic gap->median_S curve: .
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

