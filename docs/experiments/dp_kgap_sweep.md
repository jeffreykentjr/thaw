# dp_replay under cadence stress: the K>1 sweep

Status: exploratory evidence, 2026-08-31. This is not campaign evidence (10
seeds per cell against the campaign's 30) and changes no primary claim. It
measures the estimand the corrected campaign deliberately left open:
`rebuttal/corrected_campaign_summary.md` certifies DP as a latency-free K=1
ceiling and notes "K>1 replay would be a different estimand." This sweep runs
that estimand.

## Question

The exhaustive max-min schedules (#241 correction) win 30/30 at K=1 with a
certified minimum buffer of 17.32 on both L0 and L1. How does that optimized
plan degrade when its dispatches are forced through the same global K-tick
latency gate the heuristic's cadence-tolerance curves use?

## Method

- Controller: `tools/baselines/dp_replay_agent.py` with the exhaustive
  schedules (`episodes/schedules/schedule_level{0,1}_1x_exhaustive.json`),
  `--divergence-policy report` so late execution is measured rather than
  gated (the #197 hard gate stays K=1-only, matching
  `run_level_matrix.build_command`).
- Gate: the shared global K-tick gate (`tools/baselines/_latency_gate.py`),
  jitter cv 0.5, seeded from `--seed`, identical to the heuristic cells.
- Cells: `level0_1x` and `level1_1x`, K in {8, 16, 24, 32, 48, 64, 96},
  seeds 1-10, `--overrun-tolerance-ticks 0`, `--max-steps 40000`.
- Commands were built via `tools/experiments/run_level_matrix.build_command`
  at commit fa272d4, so every flag matches what a campaign `--dp-k-grid` run
  would have used.

All 140 episodes completed with zero unresolved schedule nodes and zero
gather/deposit failures: the schedule always executes, it just executes late.

## Results

Median normalized survival S over 10 seeds, with wins, next to the campaign
heuristic (30 seeds, from
`rebuttal/runs/corrected_phase12_1x_v1/scripted/analysis/report.md`):

| K | dp_replay L0 | heuristic L0 | dp_replay L1 | heuristic L1 |
|---:|---:|---:|---:|---:|
| 8 | 1.000 (10/10) | 1.000 | 1.000 (10/10) | 1.000 |
| 16 | 1.000 (10/10) | 1.000 | 1.000 (10/10) | 1.000 |
| 24 | 1.000 (10/10) | 1.000 | 1.000 (10/10) | 1.000 |
| 32 | 1.000 (10/10) | 1.000 | 1.000 (10/10) | 0.987 |
| 48 | 1.000 (10/10) | 1.000 (25/30 wins) | 0.869 (3/10) | 0.688 (0 wins) |
| 64 | 0.607 (3/10) | 0.668 (0 wins) | 0.563 (0/10) | 0.396 |
| 96 | 0.390 (0/10) | 0.498 | 0.313 (0/10) | 0.229 |

Round overruns (last dispatch past the planned round end) grow monotonically
with K: maximum observed overrun is 52 ticks at K=8, ~1.7k at K=32, and
~5k ticks at K=64-96 on both levels.

## Findings

1. The optimal plan's advantage does not survive latency. Executed late, the
   exhaustive schedule falls off the same cliff at the same grid step as the
   greedy reactive heuristic: L0 between K=48 and K=64, L1 between K=32/48
   and K=64.
2. Open-loop planning can end up below the reactive baseline. At L0 K=96 the
   schedule's median S is 0.390 against the heuristic's 0.498. The heuristic
   re-decides from current buffers every dispatch; the schedule keeps
   servicing a timeline that is thousands of ticks stale.
3. On L1 the schedule is modestly more tolerant through the fall (0.869 vs
   0.688 at K=48, with three wins where the heuristic has none), consistent
   with the max-min objective carrying deliberate buffer slack that absorbs
   some lateness.
4. At K=96 the outcome is jitter-insensitive: all ten seeds die at the same
   tick (7017 on L0, 5628 on L1). K=64 is the chaotic band where the seeded
   gap sequence decides the outcome (L0 range 7017-18000).
5. The failure mode is pure lateness, not plan breakage: divergence counters
   show no skipped nodes and no action failures at any K.

## Caveats

- 10 seeds per cell; treat brackets as coarse.
- Comparisons are on nominal K. The dp_replay `realized_mean_gap` metric is
  not comparable to the heuristic's because the schedule idles between
  rounds and those passed boundaries inflate the realized statistic.
- The schedule was optimized for on-time execution. A planner aware of the
  cadence would re-time its rounds, so these numbers are a lower bound on
  planned control at each K, exactly as the campaign summary's caveat
  anticipated.

## Reproduction and archive

Compact evidence in git: `rebuttal/runs/dp_kgap_sweep_v1/` (per-episode
RESULT_JSON rows plus manifest). Full logs and per-tick metrics:

- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/exploratory/dp_kgap_sweep_v1/`

One episode reproduces with:

```
THAW_SIM_BINARY=target/release/thaw-sim \
.venv/bin/python tools/baselines/dp_replay_agent.py \
  --config level0_1x --synchronous --no-realtime --seed 1 \
  --schedule episodes/schedules/schedule_level0_1x_exhaustive.json \
  --overrun-tolerance-ticks 0 --action-interval-ticks 64 \
  --action-interval-jitter-cv 0.5 --max-steps 40000 \
  --divergence-policy report
```
