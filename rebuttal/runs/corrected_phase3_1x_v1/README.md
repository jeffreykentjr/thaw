# Corrected phase 3 canonical-timing campaign

This directory contains compact, reviewable evidence for the phase 3 axes
rerun with canonical 1x physics and exhaustive DP schedules after #228, #229,
#232, #233, and #241. Large logs and binary simulator metrics are preserved in
the corresponding immutable S3 archives under:

`s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/`

Each completed stratum stores its manifest, raw summary rows, analysis, and
the checksum index for the full archive. Paths named by a `SHA256SUMS` file but
absent from this compact checkout are intentionally archive-only.

## Specialization axis

- `spec_v1`: 270/270 planned episodes, including 30/30 exhaustive DP replay
  wins; zero infrastructure or plan-divergence exclusions.
- `spec_v2`: 240/240 planned episodes for the explicit lane-assignment
  controller; zero exclusions.
- The v1 heuristic median-survival fall point is bracketed by realized gaps
  49.2 and 63.6 ticks.
- The v2 specialization controller shifts that bracket to realized gaps 60.9
  and 76.4 ticks. This is a separately labeled controller comparison, not a
  rewrite of the v1 series.

See `spec_analysis/report.md` for the complete per-cell table and exclusion
accounting.

## Non-stationarity axis

- `nonstat`: 270/270 planned episodes, including 30/30 exhaustive DP replay
  wins; zero infrastructure or plan-divergence exclusions.
- The heuristic median-survival fall point is bracketed by realized gaps 72.4
  and 102.8 ticks.

See `nonstat_analysis/report.md` for the complete per-cell table and exclusion
accounting.

## Four-agent scale axis

- `scale4`: 270/270 planned episodes, including 30/30 exhaustive DP replay
  wins; zero infrastructure or plan-divergence exclusions.
- The heuristic median-survival fall point is bracketed by realized gaps 49.4
  and 65.0 ticks under one serialized team-wide dispatch gate.
- A follow-up with independent per-agent gates won 240/240 SCALE4 episodes
  through per-agent K96. The global result therefore mixes coordination load
  with a shared-throughput bottleneck; it is not a pure intrinsic scale
  penalty. Global and per-agent realized gaps are different cadence axes.

See `scale4_analysis/report.md` for the complete per-cell table and exclusion
accounting, and `../corrected_phase3_per_agent_scale_1x_v1/README.md` for the
gate-scope diagnostic.
