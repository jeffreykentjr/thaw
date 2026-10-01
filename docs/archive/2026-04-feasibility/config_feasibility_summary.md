# Config Feasibility Analyzer Report

> SUPERSEDED. Archived 2026-09-23. Analyzer output for the April config set, most of which is now in `episodes/old/`. Current conditions are certified by exhaustive schedules in `episodes/schedules/`; the tools are described in `docs/feasibility_tools_overview.md`.

Generated via `tools/config_feasibility.py analyze_episode` on every `.toml` in `/episodes`. Uses the **batched-trip** model added in commit `147d8bd` (inventory_slots gathers per trip). Prior to that fix the reported demand was ~2.7× inflated.

Raw JSON: `tools/runs/config_feasibility_report.json`.

## Summary table

| Config                          | Mode       | Horizon | Agents | Verdict  | Peak demand (agents) | Utilization |
|:--------------------------------|:-----------|--------:|-------:|:---------|---------------------:|------------:|
| baseline                        | endurance  |  18,000 |      4 | feasible |                 0.91 |         23% |
| corruption_onset                | scenario   |   3,000 |      4 | feasible |                 1.04 |         26% |
| flood_cascade                   | endurance  |  18,000 |      4 | feasible |                 0.49 |         12% |
| full_gauntlet                   | endurance  |  36,000 |      4 | feasible |                 0.89 |         22% |
| late_game_crisis                | endurance  |  18,000 |      4 | feasible |                 0.37 |          9% |
| or_biosphere_surge              | endurance  |  36,000 |      4 | feasible |                 1.12 |         28% |
| or_flood_cascade                | endurance  |  36,000 |      4 | feasible |                 1.14 |         29% |
| or_human                        | endurance  |  36,000 |      4 | feasible |                 0.51 |         13% |
| or_no_disaster                  | endurance  |  36,000 |      4 | feasible |                 1.12 |         28% |
| or_predator_surge               | endurance  |  36,000 |      4 | feasible |                 1.12 |         28% |
| or_resource_boom                | endurance  |  36,000 |      4 | feasible |                 1.12 |         28% |
| or_single_plague                | endurance  |  36,000 |      4 | feasible |                 1.09 |         27% |
| or_standard                     | endurance  |  36,000 |      4 | feasible |                 1.09 |         27% |
| or_standard_16agent             | endurance  |  36,000 |     16 | feasible |                 3.02 |         19% |
| or_standard_8agent              | endurance  |  36,000 |      8 | feasible |                 1.72 |         22% |
| or_trust_inference              | scenario   |  36,000 |      4 | feasible |                 1.12 |         28% |
| single_plague                   | endurance  |  18,000 |      4 | feasible |                 0.64 |         16% |
| standard                        | endurance  |  36,000 |      4 | feasible |                 0.82 |         21% |
| test_12000                      | endurance  |  12,000 |      4 | feasible |                 1.09 |         27% |
| test_18000                      | endurance  |  18,000 |      4 | feasible |                 1.09 |         27% |
| test_24000                      | endurance  |  24,000 |      4 | feasible |                 1.09 |         27% |
| test_3000                       | endurance  |   3,000 |      4 | feasible |                 0.00 |          0% |
| test_30000                      | endurance  |  30,000 |      4 | feasible |                 1.09 |         27% |
| test_6000                       | endurance  |   6,000 |      4 | feasible |                 0.00 |          0% |
| trust_inference                 | scenario   |   6,000 |      4 | feasible |                 0.79 |         20% |
| validation                      | endurance  |   3,000 |      2 | feasible |                 0.25 |         13% |
| validation_corruption           | endurance  |   5,000 |      2 | feasible |                 0.55 |         28% |
| validation_drain                | endurance  |  10,000 |      2 | feasible |                 0.37 |         19% |
| validation_energy               | endurance  |  50,000 |      2 | feasible |                 0.17 |          9% |
| validation_extraction           | extraction |     500 |      2 | feasible |                 0.40 |         20% |

**Peak demand** = `max_total_steady_state_agents_required` (sum across lanes of the interval with highest demand).
**Utilization** = Peak demand / Agent count.

## Observations

- **All 30 episodes are statically feasible.** No config is marked infeasible or even marginal.
- **Peak utilization is modest** — the most demanding config (or_flood_cascade) needs only 29% of its agents at the peak interval. Ample headroom under the batched trip model.
- **test_3000, test_6000** show 0.00 demand because their horizons end before any subsystem would run out of initial buffer (the drain never forces a required deposit).
- **or_standard_16agent** has absolute-highest demand (3.02 agents) but only 19% utilization given 16 agents.
- **Validation configs** are mostly comfortable; `validation_corruption` is tightest at 28% of 2 agents.
- **Episodes that the DP struggles on (test_18000, test_24000, test_30000, or_standard)** all report 27% utilization — nowhere near the 100% threshold. The DP's earlier "infeasible" verdicts on them were all caused by the passive-regen bug (fixed in `3ea64ff`), not by any actual capacity shortfall the analyzer reveals.

## Caveats (not captured by the analyzer)

- Fauna interference (predator surges, leviathans, stalkers) — see [#56](https://github.com/jeffreykentjr/thaw-full/issues/56), [#67](https://github.com/jeffreykentjr/thaw-full/issues/67).
- Corruption cascade during late-game — [#60](https://github.com/jeffreykentjr/thaw-full/issues/60), [#99](https://github.com/jeffreykentjr/thaw-full/issues/99).
- Non-deterministic disasters (random/throughput-gated triggers) — [#59](https://github.com/jeffreykentjr/thaw-full/issues/59), [#96](https://github.com/jeffreykentjr/thaw-full/issues/96).
- Mid-trip terrain changes after `access_start` — [#97](https://github.com/jeffreykentjr/thaw-full/issues/97), [#57](https://github.com/jeffreykentjr/thaw-full/issues/57).
- Discrete per-round scheduling constraints — [#90](https://github.com/jeffreykentjr/thaw-full/issues/90), [#91](https://github.com/jeffreykentjr/thaw-full/issues/91) (the DP is what enforces these).

So "feasible" here means "under continuous fractional allocation with best-throughput candidate per interval, no corruption, no fauna, no mid-trip disruption." Configs with heavy corruption (`corruption_onset`, `validation_corruption`) or predator surges (`or_predator_surge`, `or_flood_cascade`) may be harder in the actual sim than this report suggests.

## Commit context

- `147d8bd`: added batched-gather modeling to static_candidate_analysis. Before that, demand values were inflated by ~2.7× (e.g. or_standard reported 3.26, now 1.09).
- `3ea64ff`: passive regen fix in the DP (not the analyzer, but related — without that fix the DP was falsely reporting `or_standard` and longer tests as infeasible).
