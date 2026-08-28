# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/phase3_r1_v1/summary.jsonl
Raw attempts: 30; latest-attempt rows: 30
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| luna/L1/paused (realized gap 8.1 advanced_ticks) | 10 | 0.422 | [0.380, 0.464] | 0.00 | [0.00, 0.28] | - |
| luna/L1/rt_f1 (realized gap 8.9 sim_ticks) | 5 | 0.401 | [0.380, 0.465] | 0.00 | [0.00, 0.43] | - |
| terra/L1/paused (realized gap 7.4 advanced_ticks) | 10 | 0.810 | [0.810, 0.839] | 0.00 | [0.00, 0.28] | - |
| terra/L1/rt_f1 (realized gap 7.6 sim_ticks) | 5 | 0.782 | [0.761, 0.789] | 0.00 | [0.00, 0.43] | - |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Capability failures (loss, action budget) are KEPT as the measurement.

| Cell | included | infra | smoke | plan_div | no_survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---|
| luna/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| luna/L1/rt_f1 | 5 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/paused | 10 | 0 | 0 | 0 | 0 | 0.00 | - |
| terra/L1/rt_f1 | 5 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|
| luna | L1 | below_grid | [below, 8.1] |
| terra | L1 | above_grid | [7.6, above] |

## Latency cost and confirmatory contrasts

Estimation-first. These four paused-vs-RT-high contrasts (2 models x 2 levels) are the only confirmatory tests; Holm-adjusted. Every other quantity here is exploratory.

| Contrast | n pairs | mean (paused - RT-high) | p raw | p Holm |
|---|---:|---:|---:|---:|
| luna_L1 | 5 | 0.013 | 0.688 | 0.688 |
| terra_L1 | 5 | 0.045 | 0.062 | 0.125 |

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small (the audit's K=12/16/20 fill keeps segments narrow near the LLM gaps). holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); the level is holdable only below it, and the LLM's blocking-dispatch cadence floor sits above it.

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
| luna/paused | 8.1 | 0.422 | - | - / - | - | None | True |
| luna/rt_f1 | 8.9 | 0.401 | - | - / - | - | None | True |
| terra/paused | 7.4 | 0.810 | - | - / - | - | None | True |
| terra/rt_f1 | 7.6 | 0.782 | - | - / - | - | None | True |

