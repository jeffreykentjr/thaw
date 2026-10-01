# Judge Provenance (workstream C5, issue #198)

> HISTORICAL. A rescue-era (August 2026) result. It stays at this path because the spend ledger and `rebuttal/README.md` link to it. Index of historical docs: `docs/archive/README.md`.

## Problem

The 144-run systematic trajectory audit
(`tools/rebuttal/audit_trajectories.py`) reported a blind-reliability number,
but the rater-metadata schema had no field recording which LLM judge produced
the labels or which served model version it was. The reported inter-rater
Cohen's kappa (0.962, between the two original raters `rater_a_v2` /
`rater_b_v2`) was therefore not reproducible: nothing in the committed evidence
pins the judge model.

## Fix

1. `_read_rater_metadata` now requires two additional string fields, `model`
   and `model_version`, and asserts `model` begins with `openai.gpt-5.6-`. The
   pre-C5 metadata files (`rater_a_v2_metadata.json`, `rater_b_v2_metadata.json`)
   lack these fields and no longer validate; they are the unreproducible
   records this issue is about and are not backfilled, because their true judge
   model was never recorded and inventing one would be fabrication.
2. `tools/rebuttal/judge_blind_sample.py` is the provenance-complete writer. It
   re-runs the blind labeling with a single pinned Bedrock judge served through
   `MantleProvider` and records the exact `served_model` returned by the
   endpoint as `model_version`.

## Pinned judge

| Field | Value |
|---|---|
| Requested model | `openai.gpt-5.6-terra` |
| Served model (`served_model`, recorded as `model_version`) | `openai.gpt-5.6-terra` |
| Provider | Bedrock Mantle (`MantleProvider`) |
| AWS profile | `bedrock` |
| Region | `us-east-2` |
| Reasoning effort | `low` |
| `reviewed_commit` | `ef9a259a64ffc1b88430da0c574b7364bd82a9be` |

The Mantle OpenAI-compatible endpoint returns the model alias
(`openai.gpt-5.6-terra`) as its served identifier rather than a dated snapshot;
that exact string is what the harness captures and records, verified identical
across all 35 calls.

## Sample size and selection

- Sample: the same deterministic 35-run blind sample the original audit used,
  reproduced exactly (`deterministic_blind_sample`).
- Selection rule: stratify the 144 audit rows by
  `(source_family, condition_id, terminal_outcome)`, rank each stratum by
  `sha256("thaw-audit-v1:" + run_id)`, take the top 2 per stratum, then truncate
  the lexicographically ordered union to 40. The full audit yields 35 rows under
  this rule.
- `blind_sample_sha256`:
  `02cf3132bee7adc404e558a81273962216a422eb052e7899d7a36d636afaccc7`
  (identical to the value the original raters bound to).
- Composition: 12 archived Qwen rollouts, 10 frontier runs, 13 guided runs.

## Re-run agreement

The judge is scored against the deterministic rule engine
(`_detect_flags` via `audit_run`), not against the original human/agent raters.

| Metric | Value |
|---|---|
| n | 35 |
| Raw agreement with rule engine | 0.714 (25/35) |
| Cohen's kappa vs rule engine | 0.658 |

All 10 disagreements are the same substitution: the judge assigns
`cancellation` where the rule engine assigns `productive_too_slow` (8 runs) or
`unproductive_other` (2 runs). Every affected run is an asynchronous
continuous-time trace in which blocking actions (`gather`/`process`) show a
`blocking_pending` marker and a later, different command is issued. The judge
reads that as an interrupted (cancelled) action. The rule engine does not,
because its mechanical `cancellation` detector fires only when the next command
arrives strictly before the pending action's computed end tick
(`tick + duration`); in these traces each blocking action completes before the
next command, so the mechanical rule records no cancellation. The judge agreed
with the rule engine on all synchronous runs (where no such pending window
exists) and on every `observation_loop`, `invalid_precondition_loop`,
`success`, and `provider_failure` case.

## What this number is and is not (honesty caveat)

The raters are scored against a deterministic rule engine. This kappa therefore
measures **rule legibility** -- whether an independent reader, applying the
written taxonomy to the same normalized trajectory, reproduces the mechanical
rule -- and **not** the construct validity of the taxonomy itself. A high value
would mean the rules are legible from their prose definitions; it would say
nothing about whether the categories carve the failure space correctly. The
observed 0.658 further shows that at least one category (`cancellation`) is not
legible from its definition alone: it depends on exact tick-window arithmetic
that the prose does not make operational, so a capable judge diverges
systematically. This is a limitation of the taxonomy's written form, surfaced by
pinning a reproducible judge; it should not be read as an independent validation
of the audit labels.

## Reproduce

```bash
export AWS_PROFILE=bedrock
export THAW_R7_ROOT=/path/to/post_retune_r7   # archived Qwen/RL snapshot (252 files)
.venv/bin/python tools/rebuttal/judge_blind_sample.py \
  --out-dir rebuttal/evidence
```

Outputs (committed):
- `rebuttal/evidence/rater_pinned_judge_c5.jsonl` -- 35 judge labels + rationales
- `rebuttal/evidence/rater_pinned_judge_c5_metadata.json` -- provenance-complete
  rater metadata (records `model` and `model_version` = served_model)
- `rebuttal/evidence/rater_pinned_judge_c5_agreement.json` -- agreement report
  and the per-run disagreements

The label outputs depend on the pinned judge, which is not perfectly
deterministic; the served model, sample hash, and reviewed commit are pinned so
the provenance is fixed even where individual labels may vary slightly on a
re-run.

## Bedrock spend

36 Responses API calls total (1 smoke + 35 labeled), reasoning effort `low`,
`max_output_tokens` 3000, single tool call each. Order-of-magnitude cost:
roughly 1-2 USD.
