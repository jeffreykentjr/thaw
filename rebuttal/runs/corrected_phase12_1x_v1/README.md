# Corrected phase 1–2 canonical-timing campaign

This is the primary replacement for the historical compressed/fast phase 1–2
evidence affected by #228, #229, #232, #233, and #241. It uses canonical 1x
physics, exhaustive max–min schedules, synchronous non-blocking LLM dispatch,
and measured-inference-latency replay at three base ticks per wall second.

Pricing note (2026-09-02): USD figures in this record are the old flat model
(2.5/10.0 USD per Mtok) charged against the cap at the time; the
invoice-reconciled figures are in docs/experiments/cost_floor_readout.md
Section 5.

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

## Completed paid LLM stratum (reanalysed for censoring)

- 80/80 planned episodes completed: Terra and Luna x L0 and L1 x paused and
  measured-latency replay x 10 matched seeds.
- The campaign cost USD 1099.02 under the preregistered USD 1500 cap. The raw
  attempt log retains 27 excluded infrastructure/provider attempts.
- Terra L0 paused had 10/10 terminal wins. No other LLM cell had an observed
  terminal win. Terra L0 replay's true win probability is only identified as
  `[0, 1]`, however, because all ten episodes reached the action cap alive.
- The L0 paired contrasts are not point-estimable under right censoring. Of the
  two estimable L1 contrasts, Terra's paused-minus-replay effect is +0.163
  (`p_Holm=0.016`) and Luna's is -0.044 (`p_Holm=0.223`).
- Eleven valid action-budget outcomes omitted achieved survival from the old
  RESULT_JSON shape. `llm/summary.raw.jsonl` preserves those immutable rows;
  `llm/summary.jsonl` recovers the exact final tick from each archived trace.
  They are now treated as right-censored lower bounds, not environmental deaths.
  `llm/normalization_report.json` records every repair and source-trace SHA256.
- The Luna replay cells exceeded the preregistered 20% attempt-infrastructure
  threshold (57% on L0 and 50% on L1) and are flagged invalid for confirmatory
  interpretation even though all ten seeds eventually produced measurements.

See `llm/analysis/report.md` for the combined scripted-plus-LLM analysis.
`llm/SHA256SUMS` verifies the compact evidence files; full logs, traces, and
simulator metrics remain archive-only.
