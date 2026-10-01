# Latency-ablation sweep

> HISTORICAL. A May 2026 sweep on `route_phased` and `route_interconnected`, before the Level 0 reset and the timing correction. It stays at this path because `tools/run_latency_sweep.py` writes here by default. Index of historical docs: `docs/archive/README.md`.

Sweep characterizing the K-tick action-interval ablation on the scripted
baselines `tools/baselines/heuristic_agent.py` and
`tools/baselines/dp_replay_agent.py`. The goal is to bracket the sustainable
LLM tick rate by measuring how the schedule outcome and reward degrade as
the agent's dispatch cadence is throttled.

Linked: PR [#175](https://github.com/jeffreykentjr/thaw-full/pull/175) (this
sweep + agent migration), PR [#174](https://github.com/jeffreykentjr/thaw-full/pull/174)
(dispatch-time reward emission), issue
[#173](https://github.com/jeffreykentjr/thaw-full/issues/173) (the underlying
reward bookkeeping bug, fixed by #174 + this PR's agent migration).

## TL;DR for picking a real-time tick rate

```
K = response_time_seconds × tick_rate_Hz
```

K is the maximum gap (in ticks) between two consecutive dispatches.
Find the largest K at which a scripted baseline still wins, then divide by
the LLM's per-turn response time to get the largest sustainable tick rate.

The bottom-line table at a 4-second mean LLM response and **cv = 1.0**
(i.e. a heavy-tailed LLM where std equals the mean response time) is

| Agent quality | route_phased | route_interconnected |
|---|---:|---:|
| heuristic-quality | 2.5 Hz | 2.5 Hz |
| dp_replay first_feasible | 2.5 Hz | 7.5 Hz |
| dp_replay exhaustive | 5.0 Hz | 7.5 Hz |

For a well-behaved LLM (cv ≈ 0.5), all rows shift up by ~1 K-bin (Hz tier).
Picking exhaustive DP plans buys ~1 K-bin of headroom on `route_phased`.

## Sweep configuration

- **Agents** (2): `heuristic_agent`, `dp_replay_agent`.
- **Episodes** (2): `route_phased` (18000-tick horizon, ~5 min at 60 Hz),
  `route_interconnected` (36000-tick horizon, ~10 min at 60 Hz).
- **DP schedule modes** for `dp_replay` (2): `first_feasible` (fast,
  --stop-on-first-feasible) and `exhaustive` (full DP, smaller `dp_min`).
- **K** (8): 0, 10, 20, 30, 40, 50, 60, 90 ticks. K = 0 disables the gate
  entirely (interval_K = None in the agent loops); cv has nothing to
  randomize there so K = 0 only runs with cv = 0.
- **cv** (5): 0.0, 0.25, 0.5, 0.75, 1.0 (cv = std / mean K). Per-slot draws
  from N(K, (cv·K)²), clamped to ≥ 1.
- **Seeds**: {0, 1, 2, 3, 4} for cv > 0, {0} for cv = 0 (deterministic).
- **Tick rate**: 60 Hz, `--no-realtime --synchronous` (advance-on-demand).
- **Concurrency**: 6 runs at a time on a 10-core dev box (each sim
  subprocess gets its own dynamically-allocated ZMQ ports via
  `openreward.sim_manager._find_free_port`).

Total runs: **888** (296 heuristic + 592 dp_replay), wall-clock ~75 min
(would have been ~12 min but a single sim subprocess hung at K=60 cv=0.25
seed=4 and blocked the ThreadPoolExecutor join until killed; that run plus
one transient heuristic failure at K=30 cv=0.75 seed=3 were re-run cleanly
and merged back into `summary.jsonl`).

## How to read the plots

All five figures share the same 2 × 3 facet layout:

```
Row 1: route_phased            (18000-tick horizon)
Row 2: route_interconnected    (36000-tick horizon)

Col 1: heuristic
Col 2: dp_replay / first_feasible
Col 3: dp_replay / exhaustive
```

Per-row shared y-axis so cliffs after K_max are directly comparable across
the three agent columns within an episode. Linear x-axis with explicit ticks
at every sampled K (0, 10, 20, ..., 90) so the K = 10..90 region reads at
uniform spacing. cv is encoded by a viridis colormap (dark purple at cv=0,
yellow at cv=1.0). Lines are seed means; shaded bands are ±1 std across
seeds. Red `x` marks K cells where ANY seed lost in the sweep.

| File | What it shows |
| --- | --- |
| [`reward_vs_K.png`](reward_vs_K.png) | Mean `total_reward` vs K. Reward sums per-event values emitted by `openreward.reward.emit_dispatch_reward` / `emit_deposit_reward` post-PR #174. K-invariant in the win regime. |
| [`throughput_vs_K.png`](throughput_vs_K.png) | Mean deposits per tick (sim-authoritative). Roughly tracks `total_reward / horizon`. |
| [`survival_vs_K.png`](survival_vs_K.png) | Ticks the agent stayed alive. Episode horizon (18000 / 36000) drawn as a dashed reference line per row. Drop below the line = loss. |
| [`outcome_heatmap.png`](outcome_heatmap.png) | Discrete win/loss/incomplete per (K, cv) cell. Cell labels show `mean(total_reward)`; partial-win cells (some seeds win, some lose) carry an extra `wins/N` annotation and are colored orange. |
| [`cv_effect.png`](cv_effect.png) | Reward vs cv at fixed K, one subplot per K, errorbar bands = ±1 std across seeds. Tells you how strongly jitter pushes a borderline cell over the cliff. |

## How to read the tables

- [`summary.csv`](summary.csv) -- one row per individual run (888 rows).
  Easy `pandas.read_csv` ingest; columns include `agent`, `episode`,
  `mode`, `K`, `cv`, `seed`, `outcome`, `survival_ticks`, `total_reward`,
  `mean_throughput`, `peak_throughput`, `throughput_stability`,
  `rate_limit_skips`, plus the standard sim metrics. Use this for any
  custom aggregation.
- [`summary_aggregated.md`](summary_aggregated.md) -- one row per (agent,
  episode, mode, K, cv) cell with mean ± std across the 5 seeds and
  `wins/N` for partial-win cells. Quicker to scan than the CSV.

## K_max breakpoints

K_max = the largest K at which **all 5 seeds won**. Cells where some seeds
won and others lost are shown with `(N/5w)` to flag the boundary.

| (agent, episode, mode) | cv = 0 | cv = 0.25 | cv = 0.5 | cv = 0.75 | cv = 1.0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| heuristic / route_phased | 10 | 10 | 10 | 10 (4/5) | 10 (4/5) |
| heuristic / route_interconnected | 20 | 20 | 20 | 20 (2/5) | 10 |
| dp_replay / route_phased / first_feasible | 20 | 20 | 20 | 20 (4/5) | 20 (2/5) |
| dp_replay / route_phased / exhaustive | 30 | 30 | 30 | 30 | 30 (2/5) |
| dp_replay / route_interconnected / first_feasible | 30 | 30 | 30 | 30 | 30 |
| dp_replay / route_interconnected / exhaustive | 40 | 40 | 40 (1/5) | 30 | 30 |

Mapping back to LLM tick rate at a 4-second mean response:

```
sustainable_tick_rate_Hz = K_max / 4
```

Pick the row matching the agent's expected plan quality and the column
matching its expected response-time variance.

## Headline findings

1. **`route_interconnected` is markedly more robust** than `route_phased`.
   Both dp_replay modes hold K = 30 wins even at cv = 1.0 on
   route_interconnected; on route_phased the same modes lose K=30 at
   cv = 1.0 (exhaustive 2/5 wins, first_feasible flat loss). The connected-
   route schedule has more slack to absorb both K and jitter.
2. **Exhaustive DP plans buy ~1 K-bin of headroom** over first_feasible
   on both episodes at cv ≤ 0.5. K_max goes 20 → 30 on route_phased and
   30 → 40 on route_interconnected. The gap shrinks at cv = 1.0 but
   exhaustive still leads on route_phased.
3. **Jitter at cv ≤ 0.5 mostly does not move K_max**. dp_replay panels are
   nearly flat across the cv = 0/0.25/0.5 columns. cv = 0.75 starts
   nibbling at the borderline cell (e.g., dp_replay/first_feasible/route_
   phased K=20 drops from 5/5 wins to 4/5). cv = 1.0 drops K_max by one
   bin in 3 of 6 (agent, episode, mode) cells.
4. **The heuristic agent loses on route_phased at K = 0** (no gate, reward
   34.9 vs 81.5 at K = 10). K = 10 is a stability sweet spot. The priority
   tree thrashes without rate limiting; small forced spacing damps the
   thrash. This is genuine, not a measurement artifact.
5. **Reward and throughput are now K-invariant in the win regime** (post
   the dispatch-time reward migration in this PR). At dp_replay/route_
   phased/exhaustive, total_reward stays at 58.8 ± 0.0 across K = 0/10/20
   cv = 0; previously the legacy diff path made low-K rewards look 4×
   smaller than high-K ones. See PR #175 commit
   `baselines: dispatch-time reward emission` for the migration.

## Caveats and limitations

- **Plan quality is orthogonal to K_max.** This sweep measures the
  schedule's tolerance to dispatch latency, assuming the agent picks the
  right action at each slot. An LLM that picks wrong actions loses for
  reasons unrelated to K. Treat K_max as an upper bound on what an LLM of
  the matching quality could achieve.
- **Observation freshness is not modeled.** The agent sees the freshest
  obs at dispatch time. A real LLM at K = 20 sees the obs from when it
  started thinking 4 sec ago, so its policy is operating on staler data.
  This sweep is best-case for an LLM at a given K.
- **Symmetric Gaussian jitter understates LLM tail latency.** Real LLM
  response-time distributions are heavier-tailed than Gaussian. Lognormal
  / fat-tail jitter is a natural follow-up sweep; see issue #173 for
  context on tail behavior.
- **The DP optimizer is K-agnostic.** Schedules are computed without
  knowledge of K and then replayed under K-tick latency. A K-aware DP
  could trade off plan optimality for robustness; not explored here.
- **Two specific runs hung in the original sweep** (K=60 cv=0.25 seed=4
  exhaustive route_phased, and heuristic K=30 cv=0.75 seed=3 route_
  interconnected) and were killed and re-run. Their results are
  representative of the cell -- no other transient failures observed.

## Reproducing

```
cargo build --release
.venv/bin/python tools/run_latency_sweep.py \
    --ks 0 10 20 30 40 50 60 90 \
    --cvs 0 0.25 0.5 0.75 1.0 \
    --seeds 0 1 2 3 4 \
    --max-parallel 6
.venv/bin/python tools/plot_latency_sweep.py tools/runs/latency_sweep_<ts>/
```

Run logs and per-step action JSONLs land under
`tools/runs/latency_sweep_<ts>/` and are gitignored. The summary.jsonl
plus the rendered figures are intentionally checked in here so the PR
review can see the data without re-running.
