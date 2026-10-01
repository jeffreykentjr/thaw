# Feasibility & Optimization Tools: Overview

This doc explains what each Python tool in `tools/` does, how they relate, and which to use when. Known approximations, gaps, and TODOs are tracked as GitHub issues; see the "Issues catalog" links per tool below.

Current use: the DP's exhaustive schedules for the current conditions are committed as `episodes/schedules/schedule_<condition>_exhaustive.json`. `tools/baselines/dp_replay_agent.py` replays a schedule in the real sim, and the determinism witness (`tools/engine/witness.py`) replays all of them to check that the sim did not change. The config names in the examples below (`route_phased` and its siblings) are from April 2026.

## The four tools, ordered from coarsest to most detailed

```
config_feasibility.analyze_episode()                     [coarse continuous check ~ms]
        │ (provides Episode loader + helpers)
        ▼
feasibility_functions.py                                        [interval-aware fractional + trip lib]
        │ provides compute_trip_params_at_tick, etc.
        ▼
dp_schedule_optimizer.solve()                               [discrete per-round DP]
        │ produces a schedule
        ▼
dp_schedule_optimizer.verify_schedule()                     [tick-by-tick simulator of a schedule]
        │
        │ (separately) the real Bevy sim                 [the actual game; not invoked by these tools]
```

### 1. `config_feasibility.py`: the **static analyzer** (~ms per config)

**Question:** "Given infinitely fine fractional agents, can the lane-throughput math sustain drain over the horizon?"

- Treats agents as a real number (e.g. "you need 1.09 agents on power").
- Per-lane: `steady_state_agents_required = required_drain_rate × cycle_ticks / yield_per_cycle` for each event-bounded interval.
- Joint check: sums per-lane fractional demand vs `agent_count`.
- Output: `feasible / marginal / infeasible` verdict + per-lane `steady_state_agents_required_max` + `horizon_agents_required`.
- Used as a **seed prior** for the DP (see `compute_seed_candidates` in `dp_schedule_optimizer.py`).

**Strengths:** instant. Good ballpark ranking of how loaded a config is.

**Weaknesses:** continuous-fractional, no buffer trajectory, no fauna/corruption, peak-only-not-average.

**Issues catalog:** [#112: config_feasibility.py static-analyzer gaps](https://github.com/jeffreykentjr/thaw-full/issues/112) (parent + 15 sub-issues).

### 2. `feasibility_functions.py`: multi-lane DP-based feasibility analyzer (~seconds per config)

**Question:** "Given multi-agent allocation across lanes (still continuous), is the buffer trajectory survivable?"

- Three layers:
  - **L1**: tick-level trip simulation per resource candidate (`compute_trip_params_at_tick`, `simulate_trip_at_tick`)
  - **L2**: interval-based agent allocation across lanes (still fractional but interval-aware)
  - **L3**: buffer trajectory verification with worst-case deposit phasing
- Used as a **library** by `dp_schedule_optimizer.py` (imports `compute_trip_params_at_tick`, `simulate_trip_at_tick`, `worst_case_terrain_cost`, etc.)
- Used as a **standalone CLI**: `python tools/feasibility_functions.py analyze episodes/route_phased.toml`

**Strengths:** considers buffer trajectory, supply across intervals, energy. Layer 1 (`compute_trip_params_at_tick` / `simulate_trip_at_tick`) is the focused per-trip inspection unit.

**Weaknesses:** still fractional agents, no fauna/corruption, no per-round discretization, no actual schedule output.

**Issues catalog:** [#107: feasibility_functions.py library gaps](https://github.com/jeffreykentjr/thaw-full/issues/107) (parent + 7 sub-issues). Cross-cutting items (fauna, non-deterministic disasters, corruption) live under [#106](https://github.com/jeffreykentjr/thaw-full/issues/106) with `dp-feasibility-lib` and `dp-optimizer` cross-labels.

### 3. `dp_schedule_optimizer.solve()`: full discrete DP (~ms to hours)

**Question:** "What's the best per-round assignment of integer agents to lanes that maximizes `min(buffer)` across the entire horizon?"

- DP over `(round, buffers, supply)` state. Buffers bucketed at 5.0 unit resolution for memo.
- Action = integer per-round assignment (e.g. `{thermal:2, power:1, biofilter:1}`).
- Computes optimal schedule + dp_min (best achievable minimum buffer).
- Borrows trip math from `feasibility_functions.py`.
- Optimizations (alpha-beta, dynamic ordering, cross-horizon seeding via `--seed-from`, progress checkpointing via `--progress-trace`).

**Strengths:** the actual question: "is there a real per-round schedule that works?"

**Weaknesses:** see [#106: Open gaps in DP modeling](https://github.com/jeffreykentjr/thaw-full/issues/106) (energy state, fauna, deposit-end-of-round pessimism, etc.).

**Issues catalog:**
- [#105: DP modeling assumptions (design-choice approximations)](https://github.com/jeffreykentjr/thaw-full/issues/105), 7 sub-issues
- [#106: Open gaps in DP modeling](https://github.com/jeffreykentjr/thaw-full/issues/106), 15 sub-issues
- [#108: `verify_schedule` gaps](https://github.com/jeffreykentjr/thaw-full/issues/108), 4 sub-issues
- [#109: Solver performance / algorithmic work](https://github.com/jeffreykentjr/thaw-full/issues/109), 4 sub-issues
- [#110: Parameter generality / config support](https://github.com/jeffreykentjr/thaw-full/issues/110), 5 sub-issues
- [#111: Secondary objectives](https://github.com/jeffreykentjr/thaw-full/issues/111), 1 sub-issue

### 4. `verify_schedule()` (in dp_schedule_optimizer.py): schedule simulator

**Question:** "Given a specific schedule (any source: DP output, manual, or external), does it survive the horizon under the DP's modeling assumptions?"

- Takes a list of `(RoundInfo, RoundAction)` tuples.
- Simulates tick-by-tick with supply tracking and per-round drain (with passive regen since commit `3ea64ff`).
- Returns per-round trace + final buffers + min_buffer + depleted flag + final supply.
- Used by `solve()` to verify DP output, and by `--verify-only` to check externally-provided schedules.

**Strengths:** ground-truth simulator within the DP's modeling assumptions. Same drain math, supply math, deposit timing as the DP.

**Weaknesses:** inherits all of the DP's modeling shortcuts (deposit at round end, no fauna, etc.). NOT the real Bevy sim. **Crucially, when the input schedule is empty (DP returned no path), it returns `min(initial_buffers)` and "no depletion": this used to mislabel as FEASIBLE; fixed in commit `e7d3799`.**

## When to use which tool

| Use case | Tool |
|---|---|
| "Is config X plausible at all?" (sub-second answer) | `config_feasibility.analyze_episode()` |
| "Per-lane: how many fractional agents needed?" | `config_feasibility.analyze_episode()` (`steady_state_agents_required_max`) |
| "Verify continuous-fractional feasibility with buffer trajectory" | `feasibility_functions.py analyze` |
| "Inspect a single trip's energy/yield in detail" | `feasibility_functions.py` (Layer 1: `compute_trip_params_at_tick` / `simulate_trip_at_tick`) |
| "Find the optimal integer per-round schedule (max min-buffer)" | `dp_schedule_optimizer.py` (the DP) |
| "Run an externally-provided schedule and inspect what happens" | `dp_schedule_optimizer.py --verify-only schedule.json` |
| "Validate a schedule actually works in the real Bevy sim" | `tools/baselines/dp_replay_agent.py`, which dispatches a schedule in the sim over ZMQ |

## Common confusions

- **"The analyzer"** = `config_feasibility.analyze_episode()`. Not `verify_schedule`.
- **"The DP"** = `dp_schedule_optimizer.solve()`. Not the inner `analyze_episode_dp` in `feasibility_functions.py` (that's a continuous-fractional analyzer despite the `_dp` suffix).
- **`verify_schedule` is not the DP.** It just simulates a given schedule.
- **`feasibility_functions.py` is mostly a library** for `dp_schedule_optimizer.py`. Its standalone CLI exists but `dp_schedule_optimizer.py` is what produces actual schedules.
- A "FEASIBLE" verdict from `verify_schedule` doesn't mean the config is feasible, only that the *given schedule* doesn't deplete buffers. If the DP returned no path, verify_schedule on an empty list trivially returns "no depletion." Pre-fix B5 this misled users; now labeled `INFEASIBLE (no DP path)`.
- A "FEASIBLE" verdict from `config_feasibility` means *continuous-fractional* feasibility; it doesn't guarantee the discrete-agent DP can construct a schedule (see [#62](https://github.com/jeffreykentjr/thaw-full/issues/62): deposits-end-of-round + round-length pessimism: for cases where DP says infeasible despite analyzer saying feasible).

## Issues catalog (per tool)

| Tool | Parent issue |
|---|---|
| `config_feasibility.py` | [#112](https://github.com/jeffreykentjr/thaw-full/issues/112): static-analyzer gaps (15 sub-issues) |
| `feasibility_functions.py` | [#107](https://github.com/jeffreykentjr/thaw-full/issues/107): library gaps (7 sub-issues) |
| `dp_schedule_optimizer.py` (DP) | [#105](https://github.com/jeffreykentjr/thaw-full/issues/105) modeling assumptions, [#106](https://github.com/jeffreykentjr/thaw-full/issues/106) open gaps, [#109](https://github.com/jeffreykentjr/thaw-full/issues/109) solver perf, [#110](https://github.com/jeffreykentjr/thaw-full/issues/110) parameter generality, [#111](https://github.com/jeffreykentjr/thaw-full/issues/111) secondary objectives |
| `verify_schedule()` | [#108](https://github.com/jeffreykentjr/thaw-full/issues/108) (4 sub-issues) |

Implementation plans for deferred work are inlined into the relevant sub-issues:
- Flood-event mid-trip terrain handling: see [#57](https://github.com/jeffreykentjr/thaw-full/issues/57) (Plan A + Plan B)
- Per-assignment variable round length: see [#82](https://github.com/jeffreykentjr/thaw-full/issues/82)
- Pareto-frontier memoization: see [#81](https://github.com/jeffreykentjr/thaw-full/issues/81)

Cross-horizon DP seeding (`--seed-from`) is implemented; no tracking issue needed.

Other relevant docs:
- `docs/archive/2026-04-feasibility/config_feasibility_summary.md` (archived): analyzer report on every episode
- `docs/archive/2026-04-feasibility/demand_test_summary.md` (archived): heuristic + DP results on `*_demand.toml` configs (ceil(peak_demand) agents)
