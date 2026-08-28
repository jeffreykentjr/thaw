# P1 latency calibration (phase-1 pilot)

Run 2026-08-28 against the Mantle Bedrock gateway (openai.gpt-5.6-terra /
openai.gpt-5.6-luna, reasoning effort low, max_output_tokens 256), in-situ on
episodes/level0_6x.toml. Records the measured numbers that fix the LLM
operational constants in docs/experiments/phase1_design.md Section 4, and
verifies the realized-cadence instrumentation (S4).

## Measured

- Auth: AWS SSO profile -> aws_bedrock_token_generator bearer -> Mantle
  Responses API. Both models answer. Profile is machine-specific and passed
  via THAW_AWS_PROFILE (not committed).
- Inference latency (paused episode, per successful call): median ~4-6 s,
  p90 ~8-10 s. Higher than the 2.1 s the paper draft assumed.
- Billed prompt tokens per call: server-side conversation accumulates via
  previous_response_id at ~3k tokens/turn. At mantle-reset-interval 8 it
  reaches ~24k before a reset (~13k median). At reset-interval 2 it is capped
  at ~4k median -- 3.3x fewer prompt tokens, ~2.6x cheaper -- with no loss of
  play quality (39/41 valid dispatched actions), because the state is fully
  observed each turn and does not depend on deep conversation history.
- Completion tokens per call: median ~48, p90 ~125 (low; the model emits a
  tool call, not prose).
- Calls per episode: ~275 servicing actions to hold the base over the
  episode. This is set by the total drain to service (drain_rate x horizon)
  divided by the per-deposit yield, and is INDEPENDENT of tick compression
  (compression scales drain up and horizon down by the same factor), so the
  scale-down does not reduce it. It sets the paused-arm wall (~20-25 min) and
  cost (~$3/episode at reset-interval 2).
- Realized cadence:
  - paused: realized_mean_gap ~11 advanced_ticks (gap_unit advanced_ticks).
  - realtime tick_rate 4: realized_mean_gap ~50 sim_ticks, cv ~0.40
    (gap_unit sim_ticks). tick_rate 2 -> ~25.
  The gate dict in llm_agent RESULT_JSON populates realized_mean_gap,
  realized_cv, realized_dispatch_count, mode, tick_rate, gap_unit in both
  modes -- S4 instrumentation verified end to end.

## Consequences (folded into the design doc)

- reset-interval 2 (from 8): cost control.
- LLM realtime tick rates 2.0 / 4.0 Hz -> realized gaps ~25 / ~50 sim ticks;
  the paused arm is the latency-free anchor. Cells labeled by realized gap
  (#184), so exact Hz is not load-bearing.
- Scripted K grid {1, 8, 24, 48} to span the LLM realtime realized gaps for
  matched-cadence cross-stratum comparison.
- G0 check 5 revised: the aspirational "<= 6 min / <= 150 calls" is not
  achievable (the economy needs ~275 calls); the gate is now "paused episode
  <= 30 min, projected campaign cost <= spend cap." The run is heavy but
  feasible (concurrency + staging by seed; cost well under the $540 cap).
