# Local serving parity: LM Studio Responses endpoint versus Bedrock

Status: filled from the first probe runs on the serving machine on
2026-09-04 (LM Studio 0.4.23, lms CLI commit 07b7252, both local Qwen
checkpoints). Every deviation between the local OpenAI-compatible Responses
endpoint and the Bedrock Mantle endpoint that the stateless instrument
depends on is recorded here, with the probe evidence and the runner flag
that absorbs it. The effort sizing and the context-length sizing that decide
the serving settings follow the table.

The instrument is tools/baselines/llm_providers.py (MantleProvider) with
endpoint openai-compatible. What is identical by construction on both
endpoints: the stateless input array (developer item, committed history,
pending tool outputs, the turn's user item), the history commit rule, the
token-budget compaction (the summary call keeps the turn's tools,
tool_choice and reasoning so it stays on the cached prefix and asks for no
tool in its text, then the compaction message with the state snapshot),
the incomplete retry, the overflow backstop, the request_meta keys, and the trace row
fields. What differs by construction: no bearer mint (static key), no
prompt_cache_options and no prompt_cache_breakpoint annotations (explicit
cache mode is refused), prompt_cache_key sent only with
--mantle-send-prompt-cache-key, and the pricing basis local (every token at
zero).

## Probe runs

Both runs used tools/experiments/probe_local_responses.py against
http://localhost:1235/v1 with the committed instrument_equivalence_v1 trace
(the real system prompt, the nine-tool schema, one 1400-token observation),
reasoning effort low, max_output_tokens 1024, and the overflow probe
enabled.

| Model | Checkpoint | Loaded context at probe time | Out-dir | b_turn latency |
|---|---|---|---|---|
| qwen3.8-27b | lmstudio-community/Qwen3.8-27B-GGUF, Q4_K_M, dense 27B | 32768 | rebuttal/runs/local_parity_probe_v1/qwen3.8-27b | 45.4 s |
| qwen3.6-35b-a3b | qwen/qwen3.6-35b-a3b, Q4_K_M, MoE 35B with 3B active | 143360 | rebuttal/runs/local_parity_probe_v1/qwen3.6-35b-a3b | 21.1 s |

Each out-dir holds local_responses_probe.json and .md (the probe) and
effort_sizing.json (the sizing run described below).

## Deviations

| Area | Bedrock behaviour | Local behaviour (probe evidence) | Absorbed by |
|---|---|---|---|
| Served model id | exact id (openai.gpt-5.6-terra) | The dense model is listed as qwen3.8-27b, the identifier it was loaded under, and responses echo it (probe a, b). The MoE is listed as qwen/qwen3.6-35b-a3b and, once loaded with --identifier qwen3.6-35b-a3b, under both ids; responses echo the identifier | --llm-local-model with the listed id; lenient publisher-prefix match |
| Reasoning items | returned with ids; replayed by id with store=true | Present on both models: one reasoning item per response with an id (rs_ prefix), status completed, the reasoning text inline, no encrypted_content. Replay by id accepted (c_replay_by_id ok on both) and replay without the items accepted too (c_replay_none ok on both) | --llm-reasoning-replay by_id |
| prompt_cache_key | accepted, routes the cache | 200 on both (probe d), but the server log says "The provided unsupported field(s) prompt_cache_key are not supported and will be ignored". The engine's prefix cache works without it: cached_tokens equals the shared prefix on every warm call | --llm-send-prompt-cache-key is harmless either way; the probe recommends it because the request is accepted |
| prompt_cache_breakpoint annotation | accepted | 200 on both, no warning, no visible effect (probe d) | explicit cache mode refused off Bedrock; cache_mode implicit |
| prompt_cache_options extra body | accepted | 200 on both, no warning, no visible effect (probe d) | not sent off Bedrock |
| usage.input_tokens_details | cached_tokens and cache_write_tokens on every call | cached_tokens on every call: 0 on a cold prefix, then the shared prefix length (5652 of 5656 dense, 5614 of 5618 MoE; 21532 of 21536 on the sizing turn). cache_write_tokens absent (probe b, c) | cache_write_tokens defaults to 0; cache band predicate SKIPs |
| usage.output_tokens_details.reasoning_tokens | present | present on both; equals output_tokens when the response is a reasoning item alone (probe b) | none needed |
| summary request call (turn-shaped, no-tool asked in text) | accepted; returns a message item with text | Dense: 200, but the output is a single reasoning item of 800 tokens (the whole SUMMARY_MAX_OUTPUT_TOKENS cap) and no message; summary_text_returned false. The probe's deviation line says "a tool call instead"; there was no tool call either, the cap ran out while thinking. MoE: 200, a 520-token reasoning item then a 954-character message; summary_text_returned true (probe e) | On the dense model every compaction would record SUMMARY_FALLBACK and compaction_summaries_ok would FAIL. Needs a code change: send the summary call with reasoning none (on the dense model that re-prefills the whole context, see the effort section: 330 s at 35k tokens and longer at the budget) or raise its cap; a cap alone is not enough because thinking-on dense turns ran to 4095 tokens in 2 of 15 samples. The MoE needs nothing |
| store=false | accepted | 200 on both (probe f) | only used by the encrypted replay mode |
| Output cap | status incomplete, incomplete_details.reason max_output_tokens | status completed and incomplete_details null at the cap on both: g_output_cap_16 returned a 16-token reasoning item and nothing else; the dense sizing run had two turns of exactly 4095 reasoning tokens with no tool call, both status completed | Provider change made after the probe: on the openai-compatible endpoint a completed response with no function call whose output_tokens is within one token of max_output_tokens (16 of 16 on g_output_cap_16; 4095 of 4096 on both capped sizing turns) is classified as incomplete at the cap, takes the same retry path (one retry at the doubled cap, then truncated_output_failure) and is recorded in the row with output_cap_inferred true. Before that change a capped turn was committed as written: a turn with no tool call, which the agent answered with "Please choose a tool to call." and logged as a thinking step. Bedrock responses are never reclassified |
| Request parameters | reasoning, parallel_tool_calls and store accepted | all three accepted on both (b_turn ok, no b_turn_without_* rows) | none needed |
| usage.input_tokens | reported on every response | reported on every response on both (5656 and 5618 on b_turn; 21536 to 21572 on the sizing turn; 33722 and 33646 on the 30k checks) | none needed |
| Context overflow policy | the request is rejected | rejected on both: a 405661-token input at n_ctx 32768 (dense) and a 405623-token input at n_ctx 143360 (MoE) came back as errors in 1.4 s and 2.6 s; no 200, nothing truncated (probe h). No per-model load defaults are saved on this machine (.lmstudio/.internal/user-concrete-model-default-config is empty), so the instance ran with LM Studio's defaults and the rejection is the engine's own context check | load with Context Overflow Policy Stop at Limit; verified behaviour is already a rejection |
| Context overflow error | 400 with a context length message | HTTP 500, not 400. Exact text (dense): Error code: 500 - {'error': {'message': 'Engine protocol predict request returned 400: {"error":{"code":400,"message":"request (405661 tokens) exceeds the available context size (32768 tokens), try increasing it","type":"exceed_context_size_error","n_prompt_tokens":405661,"n_ctx":32768}}', 'type': 'internal_error', 'param': None, 'code': 'unknown'}}. The MoE text is the same with 405623 and 143360. _is_context_overflow returned false at probe time because the status is 500 | _is_context_overflow now accepts "exceeds the available context size" and "exceed_context_size_error" (case-insensitive) on any status, so the overflow backstop (compact and retry once) fires locally. Before that change an overflow was a plain request error (two retries, then the episode is excluded as an infrastructure failure). With the 120000 budget and the model loaded at 143360 the backstop is never reached |
| Latency | provider latency over the network | Dense b_turn 45.4 s: a 5656-token cold prefill at 279 tok/s (20.3 s) plus 504 reasoning tokens at about 20 tok/s. MoE b_turn 21.1 s for 5618 tokens plus 500 reasoning tokens. Both costs grow with context length, see the sizing sections | Phase A latency is never compared to Phase B (recorded in every manifest) |

Other server behaviour seen during the runs, none of which changes a
verdict: the server replaces the developer role with the system role
(logged as a warning on every call); JIT model loading is on and no
per-model defaults are saved, so a just-in-time reload would come up at LM
Studio's default context rather than the hand-loaded 143360 (the
hand-loaded instance has no TTL, so it stays until unloaded); one of the
twenty dense sizing requests failed instantly with HTTP 500 "Engine protocol
predict request failed: fetch failed" and the next request re-prefilled
from a cold cache, which reads as an engine restart.

## Effort and output cap

LM Studio maps the request's reasoning.effort onto the model's reasoning
switch. For both GGUFs the server log says, on every call at low, medium and
high: "Reasoning setting 'low' is not supported by model '...'. Supported
settings: 'on', 'off'. Falling back to reasoning setting 'on'." Effort none
is 'off' and draws no warning. Locally the effort curve therefore has two
points, none and on; low, medium and high are the same setting, and the
differences between them below are sampling noise. The runner records
this in the manifest as llm_instrument.effort_semantics =
"lm_studio_on_off" under the local provider (null on Bedrock) and prints
a note at launch when the effort is not none, so the rows are never read
as a four-point effort curve.

The sizing run sends one reconstructed stateless mid-episode turn: the
developer item with the 12633-character system prompt from
rebuttal/runs/compaction_probe_120k_v1/terra_L1_paused/traces/terra_L1_paused_s0_a1.jsonl.gz,
the initial user message, the trace's first eleven steps as function_call,
function_call_output and "Continue" triplets (about 21500 tokens), the nine
tools, tool_choice auto, parallel_tool_calls false, store true,
max_output_tokens 4096, five requests per effort. Latency is the wall time
of the HTTP call; the first request per model paid a cold prefill. Results
are in effort_sizing.json in each out-dir.

qwen3.8-27b (dense), loaded context 32768, 21536 to 21572 input tokens:

| effort | reasoning tokens p50 (max) | output tokens p50 | tool call produced | latency p50 (max) | status incomplete |
|---|---|---|---|---|---|
| none | 0 (0) | 28 | 4 of 4 | 2.5 s (147.7 s on the cold prefill) | 0 of 4 |
| low | 1349 (4095) | 1349 | 4 of 5 | 133.3 s (438.1 s) | 0 of 5 |
| medium | 262 (2790) | 262 | 5 of 5 | 29.2 s (272.8 s) | 0 of 5 |
| high | 391 (4095) | 391 | 4 of 5 | 34.9 s (411.0 s) | 0 of 5 |

Pooled over the fifteen thinking-on requests: reasoning tokens p50 433, 5 of
15 above 1024, 2 of 15 at the 4095 cap with no tool call. The fifth effort
none request was the transient HTTP 500 noted above. Decode ran at 10.5
tok/s at this context (20 tok/s at the 5.6k-token probe turn).

qwen3.6-35b-a3b (MoE), loaded context 143360, 21490 to 21492 input tokens:

| effort | reasoning tokens p50 (max) | output tokens p50 | tool call produced | latency p50 (max) | status incomplete |
|---|---|---|---|---|---|
| none | 0 (0) | 28 | 5 of 5 | 0.7 s (17.9 s on a partly cached prefix) | 0 of 5 |
| low | 115 (195) | 115 | 5 of 5 | 3.2 s (5.4 s) | 0 of 5 |
| medium | 46 (240) | 46 | 5 of 5 | 2.0 s (7.0 s) | 0 of 5 |
| high | 48 (123) | 48 | 5 of 5 | 2.4 s (4.8 s) | 0 of 5 |

Pooled over the fifteen thinking-on requests: reasoning tokens p50 70, max
240, none above 1024. Decode ran at about 40 tok/s at this context.

Switching effort between none and on behaves differently on the two
models. On the MoE the input differs by 2 tokens and cached_tokens stayed
at the full prefix across the switch (21488 of 21490). On the dense model
the input differs by 36 tokens and the switch drops the whole prefix cache
in both directions: on the restored instance a 35.3k-token turn that had
33762 tokens cached re-prefilled from zero when sent at effort low (330 s
of prompt processing, 389 s in all with 456 reasoning tokens at 8.3 tok/s)
and again from zero when sent at effort none afterwards (337 s of prompt
processing, 342 s in all). The dense chat template evidently renders the
reasoning switch near the start of the prompt. This rules out mixing
effort settings within a dense episode, including a summary call at
effort none, unless a full re-prefill per switch is acceptable.

What this decides. With the runner's MAX_OUTPUT_TOKENS of 1024, a third of
thinking-on turns on the dense model would end at the cap with no tool call
and be committed as thinking steps, and every compaction summary on it
would be the fallback text; the MoE never came near the cap. The status
incomplete column is zero everywhere because the server reports completed
at the cap; the runner's incomplete retry is reached through the inferred
classification described in the deviation table (output_cap_inferred),
which was added after these runs and was not active during them.

## Context length and memory

Each row is one hand load (lms unload --all, then lms load with --gpu max
--parallel 1 and the context length), then GET /api/v0/models, free -g, and
one effort-none request carrying a reconstructed 19-step turn of about
33700 tokens. The machine has 125 GB of unified memory; unloaded it showed
44 to 46 GB used and 78 to 80 GB available. The free column is depressed
by the page cache of the memory-mapped GGUF files (44 to 58 GB of buff/cache
during the sweep), which the kernel reclaims under pressure; the available
column is the usable headroom, and the used column is what the loaded
instance holds.

| Model | Context | loaded_context_length | Load time | Used / free / available after load (GB) | 33.7k-token request | Free / available after the request (GB) |
|---|---|---|---|---|---|---|
| qwen3.8-27b | 40960 | 40960 | 21 s | 64 / 34 / 60 | completed, 33722 input tokens, 300.0 s | 15 / 56 |
| qwen3.8-27b | 73728 | 73728 | 10 s | 67 / 17 / 57 | completed, 323.0 s | 9 / 56 |
| qwen3.8-27b | 143360 | 143360 | 10 s | 71 / 10 / 53 | completed, 307.3 s | 5 / 51 |
| qwen3.6-35b-a3b | 40960 | 40960 | 23 s | 67 / 1 / 57 | completed, 33646 input tokens, 75.2 s | 1 / 58 |
| qwen3.6-35b-a3b | 73728 | 73728 | 7 s | 67 / 5 / 57 | completed, 85.6 s | 1 / 56 |
| qwen3.6-35b-a3b | 143360 | 143360 | 10 s | 69 / 4 / 55 | completed, 93.5 s | 3 / 55 |

Every size loaded and served the 33.7k-token request on both models. The
KV cache is small for both architectures: the dense instance grew from 64 to
71 GB used between 40960 and 143360 (about 70 KB per token of context), the
MoE from 67 to 69 GB. lms load --estimate-only is no help here: it reports
16.52 GiB (dense) and 20.55 GiB (MoE) at every context length with LOW
confidence.

Prefill cost per token rises with position on the dense model: 279 tok/s on
a 5.6k-token prompt, 267 at 12k, 148 at 21.5k, 105 to 114 at 33.7k
(296 to 319 s for the 30k check at every context size). The MoE prefilled
the same 33.6k tokens at 456 tok/s when loaded at 40960, 400 at 73728 and
365 at 143360.

Both models at 40960 concurrently: they fit. After the dense load the
machine showed 65 GB used and 59 GB available; after the MoE load on top,
86 GB used, 1 GB free and 38 GB available. GET /api/v0/models listed both
as loaded at 40960, and a 5067-token effort-none request to each returned a
tool call (dense 37.3 s on a cold prefix, MoE 11.8 s). This leaves room for
a second checkpoint in the luna role at 40960 but not at 143360 for both:
the dense instance alone at 143360 holds 71 GB.

Memory use grew with distinct long prompts on the dense instance at
143360: 69 GB used right after the load, 73 GB after one 33.7k-token
request during the sweep, 78 to 80 GB after the four restore-phase
requests of 33.7k to 35.3k tokens. The engine appears to keep the KV state
of completed prompts in memory. A long episode should be watched with
free -g, and the runbook's pre-block check should include it.

Warm-turn cost on the restored dense instance at 143360: a turn that
extended a 33762-token cached prefix by 1512 tokens (one more committed
step) took 21.6 s at effort none, 18.8 s of it prompt processing at 80
tok/s, against 292.0 s for the same prefix cold (288.3 s at 117 tok/s).

## Serving settings decision

The dense model qwen3.8-27b is restored as the loaded default at context
143360, the largest size tried and the smallest the runbook accepts
(140000 or more for the 120000-token budget). It loaded with 55 GB
available (4 GB in the free column, which counts the page cache as taken);
at the end of the session the instance held 78 GB used with 46 GB
available. On the free column alone 73728 was the largest size that kept
8 GB after a long request (9 GB against 5 GB at 143360); on the available
column every size kept more than 40 GB, and that is the figure that
matters on this unified-memory box.

Context Overflow Policy: no per-model policy is saved on this machine and
lms load has no flag for it. The loaded instance rejected the oversize
probe input at 32768 and at 143360 (an HTTP 500 wrapping the engine's 400,
never a silent 200), which is the behaviour Stop at Limit is meant to
guarantee. Set Stop at Limit and the 143360 context as the model's
defaults in My Models before relying on just-in-time reloads, because a
JIT reload ignores the hand-loaded settings.

Effort policy: the local effort curve has two levels, none and on. Run the
Phase A effort blocks as none against low; medium and high are the same
request on this server and add nothing. Effort none is the cheap setting on
both models (28 output tokens, a tool call every time, 2.5 s warm on the
dense and 0.7 s on the MoE at 21.5k tokens of context).

Output cap: for thinking-on turns on the dense model MAX_OUTPUT_TOKENS must
be at least 4096, and 2 of 15 turns still hit that; 1024 is enough for the
MoE and for effort none on either model. The summary call on the dense
model needs reasoning none or it produces no text.

Model choice for Phase A volume: the MoE is four times faster on prefill
and about four times faster on decode, thinks in 26 to 240 tokens, returns
a summary text, and never hit the cap, at 2 GB more memory than the dense
model. The dense model's per-turn cost at 33.7k tokens of context is
21.6 s for a warm effort-none turn and about a minute more per 500
reasoning tokens with thinking on (8.3 tok/s at that position); the
incremental prefill rate falls as the context grows (279 tok/s cold at
5.6k, 80 tok/s incremental at 33.7k), and any cache loss, including an
effort switch or the engine restart seen once in this session, costs a
full re-prefill (292 to 337 s at 33.7k to 35.3k tokens, longer at the
120000 budget). It is usable for a small block or with a smaller context
budget, not for Phase A volume.

## Acceptance

Phase A engineering prerequisite 1 is met when
tools/experiments/check_local_parity.py reports PASS for a fake-provider
episode and a local episode of the same config and arm (identical header
hashes and settings, identical row key sets), and every row of the table
above is filled in. The table is filled; the parity-check episode pair has
not been run yet (the simulator binary was being rebuilt during the probe
session). The overflow matcher and the capped-turn retry are in place (see
the deviation table); the summary call's reasoning setting on the dense
model is still open.
