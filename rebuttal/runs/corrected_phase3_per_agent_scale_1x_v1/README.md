# Per-agent cadence scale diagnostic

This free diagnostic reruns the canonical 1x L0 and SCALE4 heuristic matrix
with an independent latency gate for each agent. It complements—but does not
replace—the original global-gate scale campaign. A global K permits one team
dispatch per interval; a per-agent K permits one dispatch per agent per
interval, so total available command throughput grows with team size.

## Design

- Provenance commit: `2acbc57993927b7ecfedf8a74ad07217a49992ba`
- Configs: `level0_1x` and `scale4_1x`
- Nominal per-agent K: 1, 8, 16, 24, 32, 48, 64, 96
- Seeds: 1–30 in every cell
- Measurements: 480/480 complete, zero infrastructure exclusions
- Gate RNG: deterministic independent stream per agent, derived from the
  episode seed; the historical global-gate implementation and RNG are frozen
- Full archive: `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/phase3/corrected-phase3-per-agent-scale-1x-v1/corrected_phase3_per_agent_scale_1x_v1/`

## Results

| Level | Per-agent K | Realized within-agent gap | Wins | Median S |
|---|---:|---:|---:|---:|
| L0 | 64 | 96.2 | 30/30 | 1.000 |
| L0 | 96 | 128.3 | 0/30 | 0.798 `[0.748, 0.911]` |
| SCALE4 | 64 | 98.7 | 30/30 | 1.000 |
| SCALE4 | 96 | 127.6 | 30/30 | 1.000 |

Every SCALE4 cell won 30/30, including per-agent K96. L0 won every episode
through K64 and lost all 30 at K96, although its median survival remained
0.798. The tested grid therefore does not bracket a SCALE4 per-agent fall
point; it lies above realized within-agent gap 127.6.

## Interpretation

The original global-gate SCALE4 campaign fell between realized team-dispatch
gaps 49.4 and 65.0. This diagnostic shows that result cannot be interpreted as
a pure intrinsic four-agent coordination penalty: a single shared gate also
throttled the four-agent team to the same aggregate command rate as the
two-agent reference. When every agent receives its own cadence budget, SCALE4
uses parallelism effectively and survives the entire tested grid.

The two realized-gap axes are not directly interchangeable. Global-gate gaps
measure time between any two team dispatches; per-agent gaps pool time between
successive dispatches by the same agent. The correct operational conclusion is:

- If an interface or controller has one serialized team-wide action channel,
  SCALE4 shows a real failure curve under that constraint.
- If agents can be dispatched independently at the same per-agent cadence,
  no SCALE4 failure boundary was observed through per-agent K96.

See `analysis/report.md` for all cells and exclusion accounting. `SHA256SUMS`
covers the compact evidence and full local/archive artifact inventory.
