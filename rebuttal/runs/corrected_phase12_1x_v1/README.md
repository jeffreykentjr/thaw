# Corrected phase 1–2 canonical-timing campaign

This is the primary replacement for the historical compressed/fast phase 1–2
evidence affected by #228, #229, #232, #233, and #241. It uses canonical 1x
physics, exhaustive max–min schedules, synchronous non-blocking LLM dispatch,
and measured-inference-latency replay at three base ticks per wall second.

The repository stores compact, reviewable evidence for each immutable stratum:
manifest, raw summary rows, analysis, and the full-archive checksum index. The
large logs, traces, and binary simulator metrics are preserved at:

`s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_scripted_1x_v1/`

The paid LLM archive is preserved separately at:

`s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_llm_1x_v1/`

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

## Completed paid LLM stratum

- 80/80 planned cells completed: Terra and Luna x L0 and L1 x paused and
  measured-latency replay x 10 matched seeds.
- The campaign cost USD 1099.02 under the preregistered USD 1500 cap. The raw
  attempt log retains 27 excluded infrastructure/provider attempts.
- Terra L0 paused won 10/10 episodes. No other LLM cell won an episode.
- Terra's seed-paired paused-minus-replay survival effect was positive at both
  levels after Holm adjustment: L0 mean +0.302 (`p_adj=0.008`) and L1 mean
  +0.163 (`p_adj=0.012`). Luna's effects were not significant and had the
  opposite point direction: L0 -0.023 (`p_adj=0.504`) and L1 -0.044
  (`p_adj=0.148`).
- Eleven valid action-budget outcomes omitted achieved survival from the old
  RESULT_JSON shape. `llm/summary.raw.jsonl` preserves those immutable rows;
  `llm/summary.jsonl` recovers the exact final tick from each archived trace.
  `llm/normalization_report.json` records every repair and source-trace SHA256.

See `llm/analysis/report.md` for the combined scripted-plus-LLM analysis.
`llm/SHA256SUMS` verifies the compact evidence files; full logs, traces, and
simulator metrics remain archive-only.
