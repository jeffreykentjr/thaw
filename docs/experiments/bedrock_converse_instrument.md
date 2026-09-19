# Bedrock Converse instrument (open-weights models)

The commercial GPT-5.6 controllers (terra, luna) reach Bedrock through the
Mantle Responses gateway (`MantleProvider`, an OpenAI-compatible
`/openai/v1/responses` endpoint). Open-weights models such as
`nvidia.nemotron-super-3-120b` are not served on that gateway: a Responses
request there returns 400 "does not support the /openai/v1/responses API".
They answer only on the native `bedrock-runtime` Converse API. `ConverseProvider`
(`tools/baselines/llm_providers.py`) is the open-model instrument.

It runs the SAME stateless-window experiment terra and luna run: a system
prompt, a per-turn user message carrying the previous tool result, the 9-tool
schema, token-budget compaction at `context_budget_tokens`, and the shared
`ProviderResponse` / `Usage` / `ToolCall` surface the agent loop consumes. Only
the client construction, the request/response shape, and the two handling rules
below differ from the Responses path.

## Instrument shape

- Client: `boto3.Session(profile_name=..., region_name=...).client("bedrock-runtime")`,
  the same AWS profile the Mantle bearer is minted from.
- Call: `rt.converse(modelId=..., system=[{"text": system_prompt}], messages=...,
  inferenceConfig={"maxTokens": N, "temperature": 0.1}, toolConfig={"tools":[...],
  "toolChoice": {"auto": {}}}, additionalModelRequestFields={"reasoning_effort": ...})`.
- Tools: the OpenAI `{"type":"function","function":{name,description,parameters}}`
  tools convert to Converse `{"toolSpec":{"name","description"(<=1024 chars),
  "inputSchema":{"json": parameters}}}` (`converse_tools`).
- Response: `r["output"]["message"]["content"]` is a list of blocks keyed
  `reasoningContent` | `text` | `toolUse`; `stopReason` in {end_turn, tool_use,
  max_tokens}; `usage` has `inputTokens`, `outputTokens`, and, with a cachePoint,
  `cacheReadInputTokenCount` / `cacheWriteInputTokenCount`.
- A tool result returns as a user message:
  `{"role":"user","content":[{"toolResult":{"toolUseId":..., "content":[{"text": obs}]}}]}`.

## Effort semantics

Recorded as `effort_semantics = "bedrock_converse_reasoning"` in the manifest and
every row. Nemotron on Converse serves `reasoning_effort` low as text-only and
high as reasoningContent (a real reasoning trace). The effort axis must be read
with this in mind: it is NOT the four-point none/low/medium/high curve of the
GPT Responses instrument. `none` maps onto the text-only low setting (Converse
has no "none"); the compaction summary call is always issued at the text-only
setting so reasoning never consumes the summary cap.

## Two mandatory handling rules (surfaced by the live probe)

1. Reasoning strip on resend. Converse rejects reasoningContent echoed back in
   the message history ("messages cannot contain reasoning content"). When an
   assistant turn is kept in the stateless window, its reasoningContent blocks
   are stripped before it is resent (`_strip_reasoning`). Reasoning is never
   replayed; it is surfaced to the trace row (`ProviderResponse.reasoning`) but
   not to the model.

2. Output-cap incomplete. A reasoning-heavy turn can hit `maxTokens` with
   `stopReason=max_tokens` and no toolUse, leaving an assistant message that is
   empty once reasoning is stripped, which Converse then rejects ("content
   field is empty"). Such a turn is classified OUTPUT-CAP-INCOMPLETE
   (`output_status="incomplete"`, `incomplete_reason="max_output_tokens"`): it is
   not committed to the history and consumes no tool output. The agent loop
   retries it once at a doubled `maxTokens` (the shared `output_cap_retries`
   path) and, if it caps again, fails the episode as `truncated_output_failure`,
   exactly like the local openai-compatible output-cap inference. A capped turn
   that DID produce a toolUse is a valid turn and is committed. Unlike the local
   path, the Converse max_tokens signal is served-reported, not inferred, so
   `output_cap_inferred` is False for it; it is set True only for the safety net
   where an assistant message is empty for a reason other than an explicit cap.

## Equivalence vs the Mantle Responses instrument (caveats)

- This is a calibration probe path, NOT the preregistered GPT instrument. The
  prereg gate records the new-provider and new-model divergences in the manifest
  without refusing the launch (mirroring the local provider); the enforcing
  prereg gate is reserved for the mantle instrument. Converse calls ARE billed
  (bedrock_list pricing), but cheap.
- Prompt caching is OFF by default (no cachePoint), like the local path. The
  Responses instrument's explicit prompt-cache breakpoints have no Converse
  equivalent here; a cachePoint on the static prefix is available behind
  `--converse-cache-point` but its price relationship is unverified and the
  summary call, which drops toolConfig and lowers effort, would cache-miss.
- Served-model check: Bedrock Converse does not echo `modelId` in the response,
  so `served_model` is None and the served-model check is a tolerant no-op
  (no false mismatch). The check is exercised in the offline tests with a fake
  that does echo a (publisher-prefixed) id.
- Nemotron price is a PLACEHOLDER in `tools/baselines/llm_pricing.py` (AWS does
  not expose it via get-foundation-model and pricing:GetProducts is denied to
  the run profile). Reconcile against the AWS pricing page or a real invoice
  before any billed campaign; the ledger figures are modeled spend, not billed.

## Running a probe

    python tools/experiments/run_level_matrix.py \
      --out-dir <dir> --batch-id <id> --family econ \
      --conditions nemotron_E133B50_paused --seeds 0 --include-smoke-seed \
      --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b \
      --llm-local-labels terra=nemotron --llm-reasoning-effort high \
      --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000 \
      --llm-max-steps 25 --allow-unpushed --allow-prereg-divergence

`--llm-local-labels terra=nemotron` renames the terra controller so rows are
labelled by model, not by the GPT role. `--plan-only` prints the resolved
endpoint, modelId, effort and caps before launch.
