# Corrected phase 1–2 canonical-timing campaign

This is the primary replacement for the historical compressed/fast phase 1–2
evidence affected by #228, #229, #232, #233, and #241. It uses canonical 1x
physics, exhaustive max–min schedules, synchronous non-blocking LLM dispatch,
and measured-inference-latency replay at three base ticks per wall second.

The repository stores compact, reviewable evidence for each immutable stratum:
manifest, raw summary rows, analysis, and the full-archive checksum index. The
large logs, traces, and binary simulator metrics are preserved at:

`s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_scripted_1x_v1/`

The paid LLM stratum remains in progress under the shared USD 1500 campaign
cap and will be added alongside `scripted/` without rewriting its artifacts.

## Completed scripted stratum

- 540/540 planned episodes completed; zero infrastructure exclusions and zero
  DP plan-divergence exclusions.
- Exhaustive DP replay: 30/30 wins on both L0 and L1, with zero round overruns.
- L0 heuristic fall point: median survival crosses 0.5 between realized gaps
  72.4 and 102.8; its last fully holdable point is gap 55.7.
- L1 heuristic fall point: median survival crosses 0.5 between realized gaps
  56.4 and 73.5; its last fully holdable point is gap 41.7.

See `scripted/analysis/report.md` for the complete per-cell table and exclusion
accounting. `scripted/SHA256SUMS` verifies the full S3/local archive; paths not
present in this compact checkout are intentionally archive-only.
