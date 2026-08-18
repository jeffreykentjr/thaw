# Frontier band v1 - preregistration (Workstream C1/C4)

Registered 2026-08-18, before the n=10 batch, on branch `rescue-experiments`.
Harness: `tools/rebuttal/run_frontier_band.py` (commit recorded in each manifest).

## Design

- Models: Terra (`openai.gpt-5.6-terra`), Luna (`openai.gpt-5.6-luna`), free /
  unguided (no DP-planner adapter), via AWS Bedrock Mantle (`bedrock`,
  us-east-2). No Tinker.
- Config: `route_phased` (horizon 18000 ticks), realtime, prompt_variant default.
- Tick rates: 16, 24, 32, 40 Hz (the informative band; 60 Hz was arithmetically
  foreordained and is excluded). 8 conditions = 2 models x 4 rates.
- Seeds: 0-9 (n=10), the SAME seed set across all conditions and both models.
- max_steps 1200 (dry cell confirmed full-horizon episodes never step-cap; frontier
  episodes lose well before the cap).

## Estimand (primary)

Per cell, the primary outcome is the **win rate over VALID runs**: fraction of
episodes whose terminal outcome is `win` (survived to horizon). A run is VALID if
it produced a terminal outcome (`win` or `loss`) with the served-model identity
gate satisfied (`served_model == api_model`).

## Provider-failure accounting (C4)

- Each request has bounded retries (`--request-retries 2`, capped backoff);
  elapsed retry time remains charged to the realtime clock (a failure that burns
  wall time is part of the latency cost, not hidden).
- An episode that cannot produce a terminal outcome after retries is recorded as
  `provider_failure` (or `infrastructure_error`), reported as an EXPLICIT
  win/loss/provider_failure column, and **excluded from the win-rate denominator**
  (not counted as a loss). Provider-failure count is reported alongside every
  win-rate so the exclusion is auditable.

## Secondary measures

- Measured request latency and the derived median call gap (median of successive
  `tick_before` deltas over dispatched steps) per cell -> the K-equivalent
  position on the scripted sweep's dispatch-gap axis (the D1 overlay).
- Survival ticks, deposits, invalid-action rate.

## Fixed knobs (held identical across all cells to avoid confounds)

- `mantle-reset-interval` = 8 (compact conversation checkpoint cadence) held
  constant; disclosed as a fixed condition.
- reasoning effort = low; max output tokens per the harness default.

## What would falsify the "latency budget" framing

If free frontier models win at low rates (16/24 Hz) and lose only at high rates
(32/40 Hz), that supports a latency budget. If they lose at ALL rates (including
where the scripted heuristic wins at the same realized cadence), the failure is
capability, not latency alone - report that honestly. (Dry cell, seed 0: both
models lost at 16 and 40 Hz; terra_16hz realized ~28-tick gap, within the scripted
winning band, yet lost.)
