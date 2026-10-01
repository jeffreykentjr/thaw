# Delta report (B6 gate)

> HISTORICAL. The B6 delta report from the August 2026 rescue. It stays at this path because `tools/rebuttal/delta_report.py` writes it here. Index of historical docs: `docs/archive/README.md`.

Regenerated instrumented scripted sweep (FIXED) vs the contaminated committed baseline (COMMITTED). Only status==ok records contribute. Primary metrics are win-rate and survival; total_reward is never averaged across outcomes (terminal survival reward leaks into non-win outcomes).

- committed records: 2760 (ok 2760)
- fixed records: 2676 (ok 2676) -- may be PARTIAL (sweep still running)

## 1. Reclassification summary

### Committed (contaminated baseline)

- Total records: 2760 (status==ok: 2760)
- Outcomes: died_unexpectedly=181, loss=1148, win=1431
- died_unexpectedly: 181 (prompt expectation: 181)
- **Wins mislabeled as deaths (near-horizon, survival >= horizon-5): 67**  by episode: route_interconnected=67
  - breakdown: exactly at horizon = 38; at or past horizon = 51 (some records overran the horizon by 1-2 ticks before finalizing).
  - The near-horizon count (67) is the faithful 'wins mislabeled as deaths' figure and reconciles with remediation_plan.md / issue #181 (67). A strict survival==horizon test undercounts (38) because it drops the past-horizon overruns and just-short socket drops; both counts are data-derived. Every reclassified cell's win-rate change is driven by the actual re-run outcome on the fixed harness, not by this count.
- Horizons used: route_interconnected=36000, route_phased=18000, route_phased_rebuttal_4scientists=18000, route_phased_rebuttal_richer_graph=18000, route_phased_rebuttal_symmetric_drains=18000

### Fixed (regenerated)

- Total records: 2676 (status==ok: 2676)
- Outcomes: loss=1262, win=1414
- died_unexpectedly: 0 (prompt expectation: ~0)
- status != ok: 0; infrastructure_error/infrastructure_failure: 0

### Planned K=0 dp_replay controls

- Records: 2 (status==ok: 2)
- Outcomes: win=2

## 2. Per-cell win-rate table (plain arm)

Join key = (agent, episode, schedule_mode, K, cv). Committed has no arm and is treated as the plain-equivalent baseline. Wilson 95% intervals are shown only for cv>0 cells; cv=0 cells are deterministic. Note that at cv=0 the committed sweep used n=30 seeds while the fixed sweep uses n=1 (deterministic), so a cv=0 delta compares 30 seeds against a single seed.

| cell | comm n | comm win_rate | comm died | fixed n | fixed win_rate | delta (fixed-comm) | fixed CI (cv>0) | status |
|---|---|---|---|---|---|---|---|---|
| dp_replay/route_interconnected/exhaustive/K=30/cv=0.0 | 30 | 0.933 | 2 | 1 | 1.000 | +0.067 | deterministic | joined |
| dp_replay/route_interconnected/exhaustive/K=30/cv=0.25 | 30 | 0.833 | 5 | 30 | 1.000 | +0.167 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/exhaustive/K=30/cv=0.5 | 30 | 0.633 | 11 | 30 | 1.000 | +0.367 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/exhaustive/K=30/cv=0.75 | 30 | 0.867 | 4 | 30 | 1.000 | +0.133 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/exhaustive/K=30/cv=1.0 | 30 | 0.867 | 4 | 30 | 1.000 | +0.133 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/exhaustive/K=40/cv=0.0 | 30 | 0.000 | 1 | 1 | 0.000 | +0.000 | deterministic | joined |
| dp_replay/route_interconnected/exhaustive/K=40/cv=0.25 | 30 | 0.067 | 16 | 30 | 0.167 | +0.100 | [0.073, 0.336] | joined |
| dp_replay/route_interconnected/exhaustive/K=40/cv=0.5 | 30 | 0.067 | 7 | 30 | 0.133 | +0.067 | [0.053, 0.297] | joined |
| dp_replay/route_interconnected/exhaustive/K=40/cv=0.75 | 30 | 0.000 | 6 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/exhaustive/K=40/cv=1.0 | 30 | 0.000 | 3 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/exhaustive/K=50/cv=0.0 | 30 | 0.000 | 14 | 1 | 0.000 | +0.000 | deterministic | joined |
| dp_replay/route_interconnected/exhaustive/K=50/cv=0.25 | 30 | 0.000 | 11 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/exhaustive/K=50/cv=0.5 | 30 | 0.000 | 9 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/exhaustive/K=50/cv=0.75 | 30 | 0.000 | 9 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/exhaustive/K=50/cv=1.0 | 30 | 0.000 | 2 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/first_feasible/K=20/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| dp_replay/route_interconnected/first_feasible/K=20/cv=0.25 | 30 | 0.933 | 2 | 30 | 1.000 | +0.067 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=20/cv=0.5 | 30 | 0.867 | 4 | 30 | 1.000 | +0.133 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=20/cv=0.75 | 30 | 0.967 | 1 | 30 | 1.000 | +0.033 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=20/cv=1.0 | 30 | 0.867 | 4 | 30 | 1.000 | +0.133 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=30/cv=0.0 | 30 | 0.833 | 5 | 1 | 1.000 | +0.167 | deterministic | joined |
| dp_replay/route_interconnected/first_feasible/K=30/cv=0.25 | 30 | 0.900 | 3 | 30 | 1.000 | +0.100 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=30/cv=0.5 | 30 | 0.700 | 9 | 30 | 1.000 | +0.300 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=30/cv=0.75 | 30 | 0.767 | 7 | 30 | 1.000 | +0.233 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=30/cv=1.0 | 30 | 0.767 | 7 | 30 | 1.000 | +0.233 | [0.886, 1.000] | joined |
| dp_replay/route_interconnected/first_feasible/K=40/cv=0.0 | 30 | 0.000 | 2 | 1 | 0.000 | +0.000 | deterministic | joined |
| dp_replay/route_interconnected/first_feasible/K=40/cv=0.25 | 30 | 0.000 | 9 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/first_feasible/K=40/cv=0.5 | 30 | 0.000 | 7 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/first_feasible/K=40/cv=0.75 | 30 | 0.000 | 6 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_interconnected/first_feasible/K=40/cv=1.0 | 30 | 0.000 | 4 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/exhaustive/K=20/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/exhaustive/K=20/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=20/cv=0.5 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=20/cv=0.75 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=20/cv=1.0 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=30/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/exhaustive/K=30/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=30/cv=0.5 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/exhaustive/K=30/cv=0.75 | 30 | 0.867 | 0 | 30 | 0.867 | +0.000 | [0.703, 0.947] | joined |
| dp_replay/route_phased/exhaustive/K=30/cv=1.0 | 30 | 0.167 | 0 | 30 | 0.167 | +0.000 | [0.073, 0.336] | joined |
| dp_replay/route_phased/exhaustive/K=40/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/exhaustive/K=40/cv=0.25 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/exhaustive/K=40/cv=0.5 | 30 | 0.000 | 1 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/exhaustive/K=40/cv=0.75 | 30 | 0.000 | 1 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/exhaustive/K=40/cv=1.0 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/first_feasible/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/first_feasible/K=10/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=10/cv=0.5 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=10/cv=0.75 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=10/cv=1.0 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=20/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/first_feasible/K=20/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=20/cv=0.5 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| dp_replay/route_phased/first_feasible/K=20/cv=0.75 | 30 | 0.800 | 0 | 30 | 0.800 | +0.000 | [0.627, 0.905] | joined |
| dp_replay/route_phased/first_feasible/K=20/cv=1.0 | 30 | 0.167 | 0 | 30 | 0.167 | +0.000 | [0.073, 0.336] | joined |
| dp_replay/route_phased/first_feasible/K=30/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| dp_replay/route_phased/first_feasible/K=30/cv=0.25 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/first_feasible/K=30/cv=0.5 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/first_feasible/K=30/cv=0.75 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| dp_replay/route_phased/first_feasible/K=30/cv=1.0 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_interconnected/none/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_interconnected/none/K=10/cv=0.25 | 30 | 0.967 | 1 | 30 | 1.000 | +0.033 | [0.886, 1.000] | joined |
| heuristic/route_interconnected/none/K=10/cv=0.5 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| heuristic/route_interconnected/none/K=10/cv=0.75 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| heuristic/route_interconnected/none/K=10/cv=1.0 | 30 | 0.967 | 1 | 30 | 1.000 | +0.033 | [0.886, 1.000] | joined |
| heuristic/route_interconnected/none/K=20/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_interconnected/none/K=20/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| heuristic/route_interconnected/none/K=20/cv=0.5 | 30 | 0.900 | 0 | 30 | 0.900 | +0.000 | [0.744, 0.965] | joined |
| heuristic/route_interconnected/none/K=20/cv=0.75 | 30 | 0.467 | 1 | 30 | 0.500 | +0.033 | [0.332, 0.668] | joined |
| heuristic/route_interconnected/none/K=20/cv=1.0 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_interconnected/none/K=30/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| heuristic/route_interconnected/none/K=30/cv=0.25 | 30 | 0.000 | 1 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_interconnected/none/K=30/cv=0.5 | 30 | 0.000 | 1 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_interconnected/none/K=30/cv=0.75 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_interconnected/none/K=30/cv=1.0 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_phased/none/K=0/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| heuristic/route_phased/none/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_phased/none/K=10/cv=0.25 | 30 | 1.000 | 0 | 30 | 1.000 | +0.000 | [0.886, 1.000] | joined |
| heuristic/route_phased/none/K=10/cv=0.5 | 30 | 1.000 | 0 | 30 | 0.967 | -0.033 | [0.833, 0.994] | joined |
| heuristic/route_phased/none/K=10/cv=0.75 | 30 | 0.900 | 0 | 30 | 0.900 | +0.000 | [0.744, 0.965] | joined |
| heuristic/route_phased/none/K=10/cv=1.0 | 30 | 0.567 | 0 | 30 | 0.600 | +0.033 | [0.423, 0.754] | joined |
| heuristic/route_phased/none/K=20/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| heuristic/route_phased/none/K=20/cv=0.25 | 30 | 0.033 | 0 | 30 | 0.033 | +0.000 | [0.006, 0.167] | joined |
| heuristic/route_phased/none/K=20/cv=0.5 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_phased/none/K=20/cv=0.75 | 30 | 0.033 | 0 | 30 | 0.033 | +0.000 | [0.006, 0.167] | joined |
| heuristic/route_phased/none/K=20/cv=1.0 | 30 | 0.000 | 0 | 30 | 0.000 | +0.000 | [0.000, 0.114] | joined |
| heuristic/route_phased_rebuttal_4scientists/none/K=0/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_phased_rebuttal_4scientists/none/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_phased_rebuttal_richer_graph/none/K=0/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| heuristic/route_phased_rebuttal_richer_graph/none/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |
| heuristic/route_phased_rebuttal_symmetric_drains/none/K=0/cv=0.0 | 30 | 0.000 | 0 | 1 | 0.000 | +0.000 | deterministic | joined |
| heuristic/route_phased_rebuttal_symmetric_drains/none/K=10/cv=0.0 | 30 | 1.000 | 0 | 1 | 1.000 | +0.000 | deterministic | joined |

## 3. Boundary breakpoint shifts

Win-rate as a function of requested K, aggregated across seeds and cv within each (agent, episode, schedule_mode, arm) group. Committed has no arm and is reported as the plain-equivalent. The breakpoint is the K at which win-rate crosses 0.5.

### dp_replay / route_interconnected / sched=exhaustive

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 30 | 0.827 (150) | 1.000 (121) |
| 40 | 0.027 (150) | 0.074 (121) |
| 50 | 0.000 (150) | 0.000 (121) |

- committed breakpoint: crosses 0.5 at K=30->40 (down)
- fixed breakpoint: crosses 0.5 at K=30->40 (down)

### dp_replay / route_interconnected / sched=first_feasible

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 20 | 0.927 (150) | 1.000 (121) |
| 30 | 0.793 (150) | 1.000 (121) |
| 40 | 0.000 (150) | 0.000 (121) |

- committed breakpoint: crosses 0.5 at K=30->40 (down)
- fixed breakpoint: crosses 0.5 at K=30->40 (down)

### dp_replay / route_phased / sched=exhaustive

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 20 | 1.000 (150) | 1.000 (121) |
| 30 | 0.807 (150) | 0.760 (121) |
| 40 | 0.000 (150) | 0.000 (121) |

- committed breakpoint: crosses 0.5 at K=30->40 (down)
- fixed breakpoint: crosses 0.5 at K=30->40 (down)

### dp_replay / route_phased / sched=first_feasible

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 10 | 1.000 (150) | 1.000 (121) |
| 20 | 0.793 (150) | 0.744 (121) |
| 30 | 0.000 (150) | 0.000 (121) |

- committed breakpoint: crosses 0.5 at K=20->30 (down)
- fixed breakpoint: crosses 0.5 at K=20->30 (down)

### heuristic / route_interconnected / sched=none

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 10 | 0.987 (150) | 1.000 (121) |
| 20 | 0.673 (150) | 0.603 (121) |
| 30 | 0.000 (150) | 0.000 (121) |

- committed breakpoint: crosses 0.5 at K=20->30 (down)
- fixed breakpoint: crosses 0.5 at K=20->30 (down)

**arm = commit_window**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 10 | - | 1.000 (121) |
| 20 | - | 0.603 (121) |
| 30 | - | 0.000 (121) |

- fixed breakpoint: crosses 0.5 at K=20->30 (down)

### heuristic / route_phased / sched=none

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | 0.000 (30) | 0.000 (1) |
| 10 | 0.893 (150) | 0.868 (121) |
| 20 | 0.013 (150) | 0.017 (121) |

- committed breakpoint: crosses 0.5 at K=0->10 (up); 10->20 (down); NON-MONOTONE inversion (loss at lower K, win at higher K)
- fixed breakpoint: crosses 0.5 at K=0->10 (up); 10->20 (down); NON-MONOTONE inversion (loss at lower K, win at higher K)

**arm = commit_window**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | - | 1.000 (1) |
| 10 | - | 0.926 (121) |
| 20 | - | 0.000 (121) |

- fixed breakpoint: crosses 0.5 at K=10->20 (down)

### heuristic / route_phased_rebuttal_4scientists / sched=none

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | 1.000 (30) | 1.000 (1) |
| 10 | 1.000 (30) | 1.000 (1) |

- committed breakpoint: no 0.5 crossing
- fixed breakpoint: no 0.5 crossing

**arm = commit_window**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | - | 1.000 (1) |
| 10 | - | 1.000 (1) |

- fixed breakpoint: no 0.5 crossing

### heuristic / route_phased_rebuttal_richer_graph / sched=none

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | 0.000 (30) | 0.000 (1) |
| 10 | 1.000 (30) | 1.000 (1) |

- committed breakpoint: crosses 0.5 at K=0->10 (up); NON-MONOTONE inversion (loss at lower K, win at higher K)
- fixed breakpoint: crosses 0.5 at K=0->10 (up); NON-MONOTONE inversion (loss at lower K, win at higher K)

**arm = commit_window**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | - | 1.000 (1) |
| 10 | - | 1.000 (1) |

- fixed breakpoint: no 0.5 crossing

### heuristic / route_phased_rebuttal_symmetric_drains / sched=none

**arm = plain**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | 0.000 (30) | 0.000 (1) |
| 10 | 1.000 (30) | 1.000 (1) |

- committed breakpoint: crosses 0.5 at K=0->10 (up); NON-MONOTONE inversion (loss at lower K, win at higher K)
- fixed breakpoint: crosses 0.5 at K=0->10 (up); NON-MONOTONE inversion (loss at lower K, win at higher K)

**arm = commit_window**

| K | committed win_rate (n) | fixed win_rate (n) |
|---|---|---|
| 0 | - | 1.000 (1) |
| 10 | - | 1.000 (1) |

- fixed breakpoint: no 0.5 crossing

## 4. Requested-vs-realized cadence (fixed)

The committed baseline had no realized-cadence instrumentation: the requested K was reported as if it were the realized inter-dispatch gap. The fixed sweep records the realized cadence from the dispatch-time gate. K=0 cells are ungated (gate inactive, realized fields null).

| arm | requested K | cv | n | mean realized_mean_gap | mean realized_cv | mean missed_boundary_redraws |
|---|---|---|---|---|---|---|
| commit_window | 0 | 0.0 | 4 | n/a (ungated) | n/a (ungated) | 0.0 |
| commit_window | 10 | 0.0 | 5 | 20.97 | 1.515 | 919.6 |
| commit_window | 10 | 0.25 | 60 | 19.45 | 1.327 | 997.8 |
| commit_window | 10 | 0.5 | 60 | 19.97 | 1.305 | 1023.8 |
| commit_window | 10 | 0.75 | 60 | 20.59 | 1.272 | 992.0 |
| commit_window | 10 | 1.0 | 60 | 21.42 | 1.272 | 919.7 |
| commit_window | 20 | 0.0 | 2 | 25.94 | 0.775 | 136.0 |
| commit_window | 20 | 0.25 | 60 | 26.16 | 0.786 | 169.7 |
| commit_window | 20 | 0.5 | 60 | 27.06 | 0.888 | 192.4 |
| commit_window | 20 | 0.75 | 60 | 28.33 | 0.932 | 192.7 |
| commit_window | 20 | 1.0 | 60 | 30.12 | 0.985 | 175.8 |
| commit_window | 30 | 0.0 | 1 | 30.16 | 0.097 | 5.0 |
| commit_window | 30 | 0.25 | 30 | 30.26 | 0.278 | 6.3 |
| commit_window | 30 | 0.5 | 30 | 30.80 | 0.502 | 15.5 |
| commit_window | 30 | 0.75 | 30 | 32.17 | 0.670 | 24.8 |
| commit_window | 30 | 1.0 | 30 | 34.21 | 0.781 | 28.2 |
| plain | 0 | 0.0 | 4 | n/a (ungated) | n/a (ungated) | 0.0 |
| plain | 10 | 0.0 | 6 | 25.34 | 1.779 | 1025.5 |
| plain | 10 | 0.25 | 90 | 28.16 | 1.783 | 1130.5 |
| plain | 10 | 0.5 | 90 | 28.57 | 1.774 | 1144.7 |
| plain | 10 | 0.75 | 90 | 28.97 | 1.727 | 1102.8 |
| plain | 10 | 1.0 | 90 | 29.55 | 1.711 | 1026.8 |
| plain | 20 | 0.0 | 5 | 33.91 | 1.394 | 386.6 |
| plain | 20 | 0.25 | 150 | 34.01 | 1.370 | 399.4 |
| plain | 20 | 0.5 | 150 | 34.49 | 1.364 | 404.9 |
| plain | 20 | 0.75 | 150 | 35.34 | 1.345 | 380.1 |
| plain | 20 | 1.0 | 150 | 36.61 | 1.320 | 333.4 |
| plain | 30 | 0.0 | 5 | 37.71 | 0.751 | 103.2 |
| plain | 30 | 0.25 | 150 | 37.96 | 0.867 | 104.7 |
| plain | 30 | 0.5 | 150 | 39.00 | 0.960 | 108.6 |
| plain | 30 | 0.75 | 150 | 40.62 | 0.997 | 102.5 |
| plain | 30 | 1.0 | 150 | 43.18 | 1.038 | 87.5 |
| plain | 40 | 0.0 | 3 | 43.28 | 0.317 | 25.3 |
| plain | 40 | 0.25 | 90 | 43.54 | 0.417 | 24.9 |
| plain | 40 | 0.5 | 90 | 44.51 | 0.588 | 30.0 |
| plain | 40 | 0.75 | 90 | 46.45 | 0.709 | 31.7 |
| plain | 40 | 1.0 | 90 | 49.38 | 0.804 | 28.7 |
| plain | 50 | 0.0 | 1 | 50.00 | 0.000 | 0.0 |
| plain | 50 | 0.25 | 30 | 50.21 | 0.252 | 0.2 |
| plain | 50 | 0.5 | 30 | 50.76 | 0.488 | 1.1 |
| plain | 50 | 0.75 | 30 | 52.74 | 0.661 | 2.6 |
| plain | 50 | 1.0 | 30 | 55.92 | 0.784 | 5.0 |

## 5. Commit-window vs plain (fixed only)

Primary metrics are win-rate and mean survival (reward is not averaged across outcomes). A cell is flagged RESCUE where commit_window survives (win_rate >= 0.5) while plain collapses (win_rate < 0.5).

| cell | plain win_rate (n) | plain mean survival | commit_window win_rate (n) | commit_window mean survival | rescue |
|---|---|---|---|---|---|
| heuristic/route_interconnected/none/K=10/cv=0.0 | 1.000 (1) | 36000 | 1.000 (1) | 36000 |  |
| heuristic/route_interconnected/none/K=10/cv=0.25 | 1.000 (30) | 36000 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=10/cv=0.5 | 1.000 (30) | 36000 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=10/cv=0.75 | 1.000 (30) | 36000 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=10/cv=1.0 | 1.000 (30) | 36000 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=20/cv=0.0 | 1.000 (1) | 36000 | 1.000 (1) | 36000 |  |
| heuristic/route_interconnected/none/K=20/cv=0.25 | 1.000 (30) | 36000 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=20/cv=0.5 | 0.900 (30) | 35977 | 1.000 (30) | 36000 |  |
| heuristic/route_interconnected/none/K=20/cv=0.75 | 0.500 (30) | 35674 | 0.400 (30) | 35546 |  |
| heuristic/route_interconnected/none/K=20/cv=1.0 | 0.000 (30) | 33771 | 0.000 (30) | 33535 |  |
| heuristic/route_interconnected/none/K=30/cv=0.0 | 0.000 (1) | 29040 | 0.000 (1) | 28690 |  |
| heuristic/route_interconnected/none/K=30/cv=0.25 | 0.000 (30) | 28295 | 0.000 (30) | 28194 |  |
| heuristic/route_interconnected/none/K=30/cv=0.5 | 0.000 (30) | 27870 | 0.000 (30) | 27714 |  |
| heuristic/route_interconnected/none/K=30/cv=0.75 | 0.000 (30) | 26929 | 0.000 (30) | 26795 |  |
| heuristic/route_interconnected/none/K=30/cv=1.0 | 0.000 (30) | 25402 | 0.000 (30) | 25502 |  |
| heuristic/route_phased/none/K=0/cv=0.0 | 0.000 (1) | 11841 | 1.000 (1) | 18000 | RESCUE (K=0) |
| heuristic/route_phased/none/K=10/cv=0.0 | 1.000 (1) | 18000 | 1.000 (1) | 18000 |  |
| heuristic/route_phased/none/K=10/cv=0.25 | 1.000 (30) | 18000 | 1.000 (30) | 18000 |  |
| heuristic/route_phased/none/K=10/cv=0.5 | 0.967 (30) | 17997 | 1.000 (30) | 18000 |  |
| heuristic/route_phased/none/K=10/cv=0.75 | 0.900 (30) | 17995 | 0.967 (30) | 17996 |  |
| heuristic/route_phased/none/K=10/cv=1.0 | 0.600 (30) | 17900 | 0.733 (30) | 17908 |  |
| heuristic/route_phased/none/K=20/cv=0.0 | 0.000 (1) | 13753 | 0.000 (1) | 13753 |  |
| heuristic/route_phased/none/K=20/cv=0.25 | 0.033 (30) | 15834 | 0.000 (30) | 15859 |  |
| heuristic/route_phased/none/K=20/cv=0.5 | 0.000 (30) | 15725 | 0.000 (30) | 15394 |  |
| heuristic/route_phased/none/K=20/cv=0.75 | 0.033 (30) | 14068 | 0.000 (30) | 14184 |  |
| heuristic/route_phased/none/K=20/cv=1.0 | 0.000 (30) | 12687 | 0.000 (30) | 12553 |  |
| heuristic/route_phased_rebuttal_4scientists/none/K=0/cv=0.0 | 1.000 (1) | 18000 | 1.000 (1) | 18000 |  |
| heuristic/route_phased_rebuttal_4scientists/none/K=10/cv=0.0 | 1.000 (1) | 18000 | 1.000 (1) | 18000 |  |
| heuristic/route_phased_rebuttal_richer_graph/none/K=0/cv=0.0 | 0.000 (1) | 11841 | 1.000 (1) | 18000 | RESCUE (K=0) |
| heuristic/route_phased_rebuttal_richer_graph/none/K=10/cv=0.0 | 1.000 (1) | 18000 | 1.000 (1) | 18000 |  |
| heuristic/route_phased_rebuttal_symmetric_drains/none/K=0/cv=0.0 | 0.000 (1) | 17663 | 1.000 (1) | 18000 | RESCUE (K=0) |
| heuristic/route_phased_rebuttal_symmetric_drains/none/K=10/cv=0.0 | 1.000 (1) | 18000 | 1.000 (1) | 18000 |  |

Highlighted rescues (commit_window survives where plain collapses): heuristic/route_phased/none/K=0/cv=0.0; heuristic/route_phased_rebuttal_richer_graph/none/K=0/cv=0.0; heuristic/route_phased_rebuttal_symmetric_drains/none/K=0/cv=0.0

## 6. Verdict table

Verdicts in {survives, changes, dies}, derived programmatically. Cells the fixed sweep has not reached are marked pending.

| claim | verdict | evidence |
|---|---|---|
| K=0 plain loses on route_phased (heuristic) | survives | fixed win_rate=0.000 (n=1), committed win_rate=0.000 |
| commit_window wins at K=0 on route_phased (heuristic) | survives | commit_window win_rate=1.000 (n=1) |
| Non-monotone K response (loss@K0, win@K10, loss@K20) route_phased plain | survives | K0=0.000, K10=1.000, K20=0.000 |
| Committed baseline mislabels full-horizon survivals as died_unexpectedly | changes | 67 committed full-horizon deaths vs 0 died_unexpectedly in fixed |
| Cell dp_replay/route_interconnected/exhaustive/K=30/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.933 (n=30), fixed=1.000 (n=1), delta=+0.067 |
| Cell dp_replay/route_interconnected/exhaustive/K=30/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.833 (n=30), fixed=1.000 (n=30), delta=+0.167 |
| Cell dp_replay/route_interconnected/exhaustive/K=30/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.633 (n=30), fixed=1.000 (n=30), delta=+0.367 |
| Cell dp_replay/route_interconnected/exhaustive/K=30/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.867 (n=30), fixed=1.000 (n=30), delta=+0.133 |
| Cell dp_replay/route_interconnected/exhaustive/K=30/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.867 (n=30), fixed=1.000 (n=30), delta=+0.133 |
| Cell dp_replay/route_interconnected/exhaustive/K=40/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=40/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.067 (n=30), fixed=0.167 (n=30), delta=+0.100 |
| Cell dp_replay/route_interconnected/exhaustive/K=40/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.067 (n=30), fixed=0.133 (n=30), delta=+0.067 |
| Cell dp_replay/route_interconnected/exhaustive/K=40/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=40/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=50/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=50/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=50/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=50/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/exhaustive/K=50/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=20/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=20/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.933 (n=30), fixed=1.000 (n=30), delta=+0.067 |
| Cell dp_replay/route_interconnected/first_feasible/K=20/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.867 (n=30), fixed=1.000 (n=30), delta=+0.133 |
| Cell dp_replay/route_interconnected/first_feasible/K=20/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.967 (n=30), fixed=1.000 (n=30), delta=+0.033 |
| Cell dp_replay/route_interconnected/first_feasible/K=20/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.867 (n=30), fixed=1.000 (n=30), delta=+0.133 |
| Cell dp_replay/route_interconnected/first_feasible/K=30/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.833 (n=30), fixed=1.000 (n=1), delta=+0.167 |
| Cell dp_replay/route_interconnected/first_feasible/K=30/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.900 (n=30), fixed=1.000 (n=30), delta=+0.100 |
| Cell dp_replay/route_interconnected/first_feasible/K=30/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.700 (n=30), fixed=1.000 (n=30), delta=+0.300 |
| Cell dp_replay/route_interconnected/first_feasible/K=30/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.767 (n=30), fixed=1.000 (n=30), delta=+0.233 |
| Cell dp_replay/route_interconnected/first_feasible/K=30/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | changes | committed=0.767 (n=30), fixed=1.000 (n=30), delta=+0.233 |
| Cell dp_replay/route_interconnected/first_feasible/K=40/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=40/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=40/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=40/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_interconnected/first_feasible/K=40/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=20/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=20/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=20/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=20/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=20/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=30/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=30/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=30/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=30/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.867 (n=30), fixed=0.867 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=30/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.167 (n=30), fixed=0.167 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=40/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=40/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=40/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=40/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/exhaustive/K=40/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=10/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=10/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=10/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=10/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=20/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=20/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=20/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=20/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.800 (n=30), fixed=0.800 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=20/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.167 (n=30), fixed=0.167 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=30/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=30/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=30/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=30/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell dp_replay/route_phased/first_feasible/K=30/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=10/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.967 (n=30), fixed=1.000 (n=30), delta=+0.033 |
| Cell heuristic/route_interconnected/none/K=10/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=10/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=10/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.967 (n=30), fixed=1.000 (n=30), delta=+0.033 |
| Cell heuristic/route_interconnected/none/K=20/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=20/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=20/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.900 (n=30), fixed=0.900 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=20/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.467 (n=30), fixed=0.500 (n=30), delta=+0.033 |
| Cell heuristic/route_interconnected/none/K=20/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=30/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=30/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=30/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=30/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_interconnected/none/K=30/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=0/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased/none/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased/none/K=10/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=10/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=0.967 (n=30), delta=-0.033 |
| Cell heuristic/route_phased/none/K=10/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.900 (n=30), fixed=0.900 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=10/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.567 (n=30), fixed=0.600 (n=30), delta=+0.033 |
| Cell heuristic/route_phased/none/K=20/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased/none/K=20/cv=0.25 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.033 (n=30), fixed=0.033 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=20/cv=0.5 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=20/cv=0.75 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.033 (n=30), fixed=0.033 (n=30), delta=+0.000 |
| Cell heuristic/route_phased/none/K=20/cv=1.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=30), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_4scientists/none/K=0/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_4scientists/none/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_richer_graph/none/K=0/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_richer_graph/none/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_symmetric_drains/none/K=0/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=0.000 (n=30), fixed=0.000 (n=1), delta=+0.000 |
| Cell heuristic/route_phased_rebuttal_symmetric_drains/none/K=10/cv=0.0 plain win-rate reproduces baseline (|delta|<=0.10) | survives | committed=1.000 (n=30), fixed=1.000 (n=1), delta=+0.000 |

Summary: changes=11, survives=85
