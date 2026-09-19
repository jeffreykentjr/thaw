# Phase-1 level-matrix survival analysis

Source: rebuttal/runs/econ_cert_v1/summary.jsonl
Raw attempts: 360; latest-attempt rows: 360
Bootstrap: percentile, B=10000, seed=0 (resample seeds).

Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and bootstrap intervals are shown only on stochastic cells; zero-variance cells are flagged with no interval (#190). Estimation-first: no ANOVA across cells (#191); only the four Holm-adjusted contrasts are confirmatory.

dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for the latency axis, certified under the #197 hard gate. Where the run includes dp_replay K>1 cells (--dp-k-grid, divergence-policy report), they measure how the schedule degrades when executed late and are summarized in their own section, separate from the heuristic's fall points.

## Per-cell survival

| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | P(S=1) 95% | flags |
|---|---:|---:|---|---:|---|---|
| dp_replay/E133/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/E133/k16 (realized gap 43.6 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_172pct |
| dp_replay/E133/k24 (realized gap 43.8 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_82pct |
| dp_replay/E133/k32 (realized gap 45.4 sim_ticks) | 30 | 1.000 | [1.000, 1.000] | 0.97 | [0.83, 0.99] | cadence_off_42pct |
| dp_replay/E133/k48 (realized gap 58.9 sim_ticks) | 30 | 0.550 | [0.550, 0.550] | 0.00 | [0.00, 0.11] | cadence_off_23pct |
| dp_replay/E133/k8 (realized gap 43.4 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_443pct |
| dp_replay/E133B50/k1 (realized gap n/a) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic |
| dp_replay/E133B50/k16 (realized gap 46.8 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_192pct |
| dp_replay/E133B50/k24 (realized gap 46.9 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_96pct |
| dp_replay/E133B50/k32 (realized gap 47.2 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_48pct |
| dp_replay/E133B50/k48 (realized gap 57.4 sim_ticks) | 30 | 0.686 | [0.686, 0.686] | 0.00 | [0.00, 0.11] | - |
| dp_replay/E133B50/k8 (realized gap 46.6 sim_ticks) | 30 | 1.000 | deterministic | 1.00 | deterministic (1.00) | deterministic, cadence_off_482pct |

## Exclusion accounting

infra_excluded and seed-0 (smoke) rows are excluded from denominators but tallied here; dp_replay plan_divergence episodes are excluded from the roofline estimand and flag the cell (#197). Terminal losses are measurements; action/wall caps are right-censored. Attempt accounting uses every retry while final measurements use the latest attempt.

| Cell | final measurements | attempts | attempt infra | smoke | plan div | no survival | infra frac | invalid |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| dp_replay/E133/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k1 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k16 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k24 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k32 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k48 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |
| dp_replay/E133B50/k8 | 30 | 30 | 0 | 0 | 0 | 0 | 0.00 | - |

## Fall points (median S < 0.5, realized-gap bracket)

| Controller | Level | status | bracket (realized gap) |
|---|---|---|---|

## Latency cost and confirmatory contrasts

Preregistered roles (reset8_2hz_amendment1): the single confirmatory contrast is terra_L1 at alpha 0.05 (no multiplicity family). Equivalence cells use paired TOST; descriptive cells carry no test. latency_cost lists every model x level.

| Contrast | status | n pairs | mean (paused - replay) | p raw | p Holm |
|---|---|---:|---:|---:|---:|

## Preregistered analysis (reset8_2hz_amendment1)

Primary contrast: not present in this run.

## Cross-stratum comparison at MATCHED realized cadence

Descriptive/exploratory. Each LLM cell is compared to the heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has cliffs, so the measured bracket (nearest curve points below and above the LLM's gap) is the evidence; the interpolated point is quotable only when interp_segment_width is small. holdable_gap_threshold is the largest realized gap where the heuristic still holds (median S >= 0.9); use the observed threshold rather than assuming where an LLM arm must fall.

### E133

Heuristic gap->median_S curve: .
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

### E133B50

Heuristic gap->median_S curve: .
Holdable-cadence threshold (largest gap the heuristic still holds, S>=0.9): never holds.

| LLM cell | realized gap | LLM median S | heuristic S at same gap | measured bracket (below / above) | segment width | LLM <= heuristic | gap above holdable threshold |
|---|---:|---:|---:|---|---:|---|---|

## dp_replay under a K-gate (measured cadence arm)

dp_replay executed under a K-gate runs the schedule in order, late (nothing is skipped); outcome is the sim's true win/loss (divergence-policy report), with round-overrun covariates. The K=1 roofline certification (#197 hard gate) is separate and unchanged.

### E133

| nominal K | n | realized gap | median S | wins | median overrun rounds | median max round overrun (ticks) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 30 | 43.4 | 1.000 | 30 | 2 | 20 |
| 16 | 30 | 43.6 | 1.000 | 30 | 13 | 302 |
| 24 | 30 | 43.8 | 1.000 | 30 | 16 | 1104 |
| 32 | 30 | 45.4 | 1.000 | 29 | 16 | 2742 |
| 48 | 30 | 58.9 | 0.550 | 0 | 7 | 3934 |

### E133B50

| nominal K | n | realized gap | median S | wins | median overrun rounds | median max round overrun (ticks) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 30 | 46.6 | 1.000 | 30 | 3 | 20 |
| 16 | 30 | 46.8 | 1.000 | 30 | 11 | 302 |
| 24 | 30 | 46.9 | 1.000 | 30 | 14 | 926 |
| 32 | 30 | 47.2 | 1.000 | 30 | 15 | 1817 |
| 48 | 30 | 57.4 | 0.686 | 0 | 9 | 4539 |

