# Demand Test: Heuristic & DP at ceil(peak_demand) Agents

> SUPERSEDED. Archived 2026-09-23. Results on the April `*_demand.toml` configs (now in `episodes/demand/`). Current conditions are certified by exhaustive schedules in `episodes/schedules/`.

For each episode in `/episodes`, both the **heuristic agent** (in the live sim) and the **DP optimizer** (offline) were run with agent count reduced to `max(1, ceil(peak_demand))` from the config feasibility analyzer. Two questions:

1. **Heuristic test** — does a real reactive agent survive in the sim with reduced agents?
2. **DP test** — can the DP construct any feasible per-round schedule with reduced agents?

Both have caveats:
- The DP ignores fauna damage, corruption, energy state, and uses worst-case per-round deposit timing.
- The heuristic has a suboptimal energy-management policy and doesn't avoid fauna.

When both agree, the verdict is solid. When they disagree, the gap reveals which side has the modeling problem.

Raw data: `tools/runs/demand_test_results.jsonl` (heuristic), `tools/runs/demand_dp_results.jsonl` (DP).

## Combined results

The DP test originally skipped horizon ≥ 36000 and `test_24000`/`test_30000` per request. A follow-up long-horizon ladder (`tools/runs/run_demand_dp_long.sh`) is filling those in — entries marked **(queued)** or **(in flight)** haven't completed yet; entries marked **timeout** hit the 4h budget without converging. The new **`dp-optimal`** column is **yes** if the DP search ran to completion (no timeout, no `--stop-on-first-feasible` early bailout); **no** otherwise. Recall that the round-0 ceiling (`min(initial_buffer - drain_over_round_0)` per lane) is a hard upper bound on `dp_min` — the DP can never beat it — so `dp_min == ceiling` ("ceiling-tight" notes below) means the DP found the literal best result possible, even though the search may have early-terminated. Heuristic columns omitted for 36k+ configs that hit the 15-min wall-clock timeout. Bold outcomes survived the full horizon or completed the scenario.

| Config                    | Agents 4→N | Demand | Heuristic outcome   | Heur survival     | DP verdict          | DP dp_min       | dp-optimal |
|:--------------------------|:----------:|-------:|:--------------------|:------------------|:--------------------|:----------------|:----------:|
| baseline                  | 4→1        | 0.91   | **timeout**         | 18000/18000       | **FEASIBLE**        | 0.40 (tight!)   | yes        |
| corruption_onset          | 4→2        | 1.04   | **win**             | 3000/3000         | INFEASIBLE          | (DP wrong; see below) | yes (no-path) |
| flood_cascade             | 4→1        | 0.49   | **timeout**         | 18000/18000       | **FEASIBLE**        | 10.90           | yes        |
| full_gauntlet             | 4→1        | 0.89   | loss                | 18644/36000       | **FEASIBLE**        | 4.20 (tight!)   | yes        |
| late_game_crisis          | 4→1        | 0.37   | **timeout**         | 18000/18000       | **FEASIBLE**        | 23.48           | yes        |
| or_biosphere_surge        | 4→2        | 1.12   | loss                | 23405/36000       | **FEASIBLE** (first-feasible) | 30.92 (instant) | no         |
| or_flood_cascade          | 4→2        | 1.14   | (timeout at 15m)    | None/36000        | timeout (4h+, killed) | -- (no feasible path found in 198M states; deepest reach round 47/65) | no |
| or_human                  | 4→1        | 0.51   | (timeout at 15m)    | None/36000        | INFEASIBLE (no DP path) | -- (DP exhausted, no feasible schedule at 1 agent) | yes (no-path) |
| or_no_disaster            | 4→2        | 1.12   | loss                | 27168/36000       | **FEASIBLE**        | 73.06           | yes        |
| or_predator_surge         | 4→2        | 1.12   | loss                | 31628/36000       | **FEASIBLE**        | 73.06           | yes        |
| or_resource_boom          | 4→2        | 1.12   | loss                | 24432/36000       | **FEASIBLE**        | 73.06           | yes        |
| or_single_plague          | 4→2        | 1.09   | loss                | 22809/36000       | **FEASIBLE** (first-feasible, after 28.5min mid-run kill) | 3.85 (131s; full-tightening best at kill was 14.64 in `tools/runs/or_single_plague_demand_best_at_kill.json`) | no |
| or_standard               | 4→2        | 1.09   | loss                | 15216/36000       | timeout (4h)        | 31.70* (best at timeout) | no |
| or_trust_inference        | 4→2        | 1.12   | loss                | 15046/36000       | **FEASIBLE** (first-feasible) | 30.92 (instant) | no         |
| single_plague             | 4→1        | 0.64   | **timeout**         | 18000/18000       | **FEASIBLE**        | 11.27           | yes        |
| standard                  | 4→1        | 0.82   | (timeout at 15m)    | None/36000        | **FEASIBLE**        | 10.31           | yes        |
| test_3000                 | 4→1        | 0.00   | **timeout**         | 3000/3000         | **FEASIBLE**        | 69.74           | yes        |
| test_6000                 | 4→1        | 0.00   | **timeout**         | 6000/6000         | **FEASIBLE**        | 68.88           | yes        |
| test_12000                | 4→2        | 1.09   | **timeout**         | 12000/12000       | **FEASIBLE**        | 73.20           | yes (ceiling-tight) |
| test_18000                | 4→2        | 1.09   | loss                | 15216/18000       | **FEASIBLE**        | 73.20           | yes (ceiling-tight) |
| test_24000                | 4→2        | 1.09   | loss                | 15216/24000       | **FEASIBLE**        | 73.20 (seeded)  | yes (ceiling-tight) |
| test_30000                | 4→2        | 1.09   | loss                | 15216/30000       | **FEASIBLE**        | 68.53 (seeded)  | yes        |
| trust_inference           | 4→1        | 0.79   | **win**             | 6000/6000         | **FEASIBLE**        | 1.42            | yes        |
| validation                | 2→1        | 0.25   | **timeout**         | 3000/3000         | INFEASIBLE          | (DP wrong; see below) | yes (no-path) |
| validation_corruption     | 2→1        | 0.55   | loss                | 662/5000          | INFEASIBLE          | (DP correct — corruption cascade) | yes (no-path) |
| validation_drain          | 2→1        | 0.37   | **timeout**         | 10000/10000       | INFEASIBLE          | (DP wrong; see below) | yes (no-path) |
| validation_energy         | 2→1        | 0.17   | loss                | 6706/50000        | (skipped 50k)       |                 |            |
| validation_extraction     | 2→1        | 0.40   | **partial**         | 500/500           | **FEASIBLE**        | 99.97           | yes (ceiling-tight) |

After the ladder runner was updated to pass `--stop-on-first-feasible`, the queued `or_*` configs (and any reruns of `or_standard`/`or_single_plague`) bail out as soon as they find a survivable schedule — not the best one. Their `dp-optimal` will be **no** and `dp_min` should be read as "a path exists at this min-buffer" not "this is the best the DP can do."

## Where heuristic and DP agree (8 of 19 DP-tested configs)

These are the cleanest signals.

- **Both succeed** (FEASIBLE / heuristic survives): baseline, flood_cascade, late_game_crisis, single_plague, trust_inference, validation_extraction, test_3000, test_6000, test_12000.
- **Both struggle** at the same point: validation_corruption (DP no-path; heuristic dies at tick 662 from corruption cascade — both are right that this is hard, though for different reasons; corruption isn't actually modeled in DP).

## Where heuristic and DP disagree

### DP wrong: 3 configs (validation, validation_drain, corruption_onset)

The DP marks these INFEASIBLE but the heuristic survives the full horizon (or wins the scenario).

The DP's verdict is overly pessimistic because of two compounding modeling issues (see [#49](https://github.com/jeffreykentjr/thaw-full/issues/49) round-length and [#62](https://github.com/jeffreykentjr/thaw-full/issues/62) deposit-end-of-round):

1. **Round duration = max(trip_duration) across all lanes** ([#49](https://github.com/jeffreykentjr/thaw-full/issues/49)). When one lane has a very long trip — e.g. validation_demand at 1 agent has a 6709-tick biofilter trip (mostly energy recharge) — the round length becomes 6709 ticks, *even if the chosen assignment only does a short thermal trip*.
2. **All deposits land at end-of-round** ([#62](https://github.com/jeffreykentjr/thaw-full/issues/62)). Even though a thermal trip would actually deposit at tick ~449, the DP credits the deposit at tick ~3000 (or wherever the round ends). Drain accumulates across the full round before any deposit lands.

Combined: validation_demand's round 0 ceiling computes to **−6.38** (initial 7 minus drain over the full clamped round) → no DP path possible. In reality, a thermal trip lands its deposit at tick 449 and the buffer never dips below ~5.65.

These configs are trivially feasible — fewer than 0.1 fractional agents would suffice. The DP's modeling shortcuts incorrectly mark them dead.

### Heuristic wrong (or at least: agrees with the DP for the wrong reason): 1 config (validation_corruption)

validation_corruption — DP says infeasible (because of the round-length / deposit pessimism). Heuristic also dies at tick 662 — but the cause is corruption cascade, not buffer drain. So both verdicts are "infeasible" but for unrelated reasons.

## Where heuristic dies but DP succeeds (or is still being checked)

Heuristic dies on the long-horizon `or_*` family (4→2 agents), often at exactly tick 15,216 (suspicious cascade pattern likely from fauna at the predator-surge zones). The DP is now being filled in via `tools/runs/run_demand_dp_long.sh`:

- `test_18000` (4→2): FEASIBLE with dp_min=73.2 — well above heuristic's death point.
- `test_24000` (4→2): FEASIBLE with dp_min=73.20 (seeded from test_18000).
- `test_30000` (4→2): FEASIBLE with dp_min=68.53 (seeded from test_24000).
- `or_no_disaster` (4→2): FEASIBLE with dp_min=73.06.
- `full_gauntlet` (4→1): FEASIBLE with dp_min=4.20 (tight).
- `standard` (4→1): FEASIBLE with dp_min=10.31.
- `or_standard`, `or_predator_surge`, `or_resource_boom`, `or_single_plague`, `or_biosphere_surge`, `or_flood_cascade`, `or_trust_inference`, `or_human`: still in flight or queued.

So far every long-horizon DP run that has finished says **FEASIBLE** at the analyzer's `ceil(peak_demand)` agent count — confirming the gap is the **heuristic's policy weakness** (energy mismanagement + no fauna avoidance), not an analyzer or DP problem. The remaining `or_*` runs will either confirm or refute this for the disaster-laden configs.

## Updated takeaways

1. **The analyzer's demand estimate is closer to right than the previous summary claimed.** When validated by DP (with the deposit-timing caveats above) AND heuristic-survival, most configs at ceil(peak_demand) agents are actually feasible. The "or_*" 36k failures in the heuristic test reflect heuristic weakness, not analyzer error.

2. **The DP has its own pessimism cluster** that flagged 3 trivially-feasible configs as INFEASIBLE. Fixing C9 (deposit timing) and the round-length-across-lanes issue would tighten the DP and remove these false negatives.

3. **For configs where ceil(peak_demand)=1 with low demand (<1.0)**, the analyzer is reliable. The heuristic survives when run, and the DP confirms (or has its known false negatives).

4. **The cross-horizon structural property** (`dp_min_longer ≤ dp_min_shorter`) still holds — but the heuristic's failures at longer horizons are mostly heuristic-policy issues, not feasibility issues.

5. **Don't conflate "DP infeasible" with "actually infeasible"** — particularly when round 0 ceiling is negative or close to it, that's usually the C9 + round-length pessimism kicking in.

## Related: VM full-agent `or_standard` DP run (killed by OOM)

A separate DP run against the **full 4-agent `or_standard.toml`** (not the demand variant) was attempted on an AWS r7iz.4xlarge (128 GB RAM, 16 vCPU) seeded from the `test_30000` schedule. It ran as:

```
python3.11 dp_schedule_optimizer.py ../episodes/route_phased.toml \
    --seed-from runs/test_30000_schedule.json -v \
    --trace-out runs/or_standard_schedule.json \
    --progress-trace runs/or_standard_progress.jsonl
```

**Last-recorded progress:** `best_overall_min = 45.376`, 108,227,744 states visited, round 72 reached (full horizon), 8.90h elapsed. The DP was still tightening — 45.38 is far below the ~74-ish round-0 ceiling, so a better schedule likely exists.

**Outcome:** **killed by Linux OOM killer on 2026-04-20 02:56 UTC.** The Python process reached 128.7 GB anon-RSS (essentially the VM's entire RAM). No `or_standard_schedule.json` trace was written before the kill.

This matches the scenario #81 (Pareto-frontier memoization) was designed to address: the bucketed-supply memo (`tools/dp_schedule_optimizer.py:678-684`) creates up to ~600M distinct keys per `(round, bufs)` state, and on long tightening runs with many distinct supply trajectories, memory explodes. Implementing the Pareto-frontier memo plan would keep memory bounded by `(rounds × buf-buckets)` × frontier-size.

Practical mitigation in the meantime: run with `--stop-on-first-feasible` (commit `1b86004`) — the DP bails instantly at the first survivable schedule, so memory stays small. Trades `dp_min` quality (first-feasible is typically far below the ceiling) for bounded compute/memory.

## Files

- Heuristic raw: `tools/runs/demand_test_results.jsonl`
- Heuristic per-config logs: `tools/runs/demand_test_logs/<name>.log`
- Heuristic per-config action logs (post fix): `tools/runs/demand_test_action_logs/<name>.jsonl`
- DP raw: `tools/runs/demand_dp_results.jsonl`
- DP per-config logs: `tools/runs/demand_dp_logs/<name>.log`
- DP per-round traces: `tools/runs/demand_dp_traces/<name>_trace.json`
- DP best-min progress: `tools/runs/demand_dp_progress/<name>_progress.jsonl`
- Follow-up heuristic on DP-infeasible configs: `/tmp/heur_infeasible_check/<name>.{log,jsonl}`
