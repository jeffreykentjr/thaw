# Harness fixes, 2026-09-10

Six defects in the LLM controller harness found by the raw-trace pass over the
behavior_v1 read set (rebuttal/analysis/behavior_v1/synthesis/queries/raw/,
files raw_summary.md, Q2, Q5, Q7, Q10, Q11, Q12). Each entry records what was
wrong, the evidence, the fix, the test, and which archived cells it touches.
The instrument is unchanged: system prompt text, tool schema, compaction
budget, and the observation payload of every accepted call are byte-identical
to the archived runs (the two additive observation keys below appear only on
a rejected call, or only behind a flag that defaults to off). Unaffected
cells are not re-run.

Branch: experimental-bugs (worktree thaw-compact). Files: tools/baselines/
llm_providers.py, tools/baselines/llm_agent.py, tools/baselines/
fake_responses_client.py, openreward/server.py, openreward/observation.py,
tools/experiments/episode_metrics.py, tools/experiments/run_level_matrix.py,
and their tests.

## 1. Converse compaction summaries always failed

What was wrong. ConverseProvider._summary_call resent the conversation
history (assistant toolUse blocks, user toolResult blocks) with no toolConfig,
which Bedrock Converse rejects before the model runs. Every Nemotron
compaction (355 rows in the read set: 294 paused, 61 replay) carries
summary_status=error, tokens_completion=0 and the message "An error occurred
(ValidationException) when calling the Converse operation (reached max
retries: 0): The toolConfig field must be defined when using toolUse and
toolResult content blocks" (Q2). The model continued on the harness state
snapshot with "Summary unavailable." as its summary.

Fix. The summary request keeps its prompt (SUMMARY_REQUEST), its text-only
reasoning effort and its output cap, and still sends no toolConfig; the
resent history now has every toolUse block rendered as text
("[tool call name: {input}]") and every toolResult block as
"[tool result]\n<text>" (ConverseProvider._tool_blocks_as_text). The pending
tool results are folded into the summary request's own user message instead
of a separate trailing user message, so roles keep alternating. The Mantle
summary path is unchanged on the wire. A failed summary call now logs at
warning level with the provider message (llm_providers.LOG), and llm_agent
prints "WARNING: compaction N summary error: ..." into the run log; the
"Summary unavailable." fallback is kept.

Test. tools/baselines/test_llm_providers.py::
test_converse_summary_request_is_well_formed_and_its_text_is_used (the fake
Converse client now raises the real ValidationException text whenever a
request carries tool blocks without toolConfig, so the old request fails the
test), ::test_converse_summary_failure_is_logged_at_warning_and_falls_back,
and the two pre-existing compaction tests which now run against the
rejecting fake.

Archived cells affected. Every Nemotron cell (nemotron_* conditions, paused
and replay) whose episodes reached a compaction. luna and terra cells run on
the Mantle path and are not affected (their 4 unavailable summaries were 2
provider timeouts and 2 empty outputs).

## 2. A gather with no matching node was logged as ok

What was wrong. openreward/server.py rejects gather(resource_type=X) when X
matches no node in the agent's can_gather list: text "No X node available to
agent k ...", reward -0.01, no sim command, and no metadata. llm_agent
replaces every observation-tool result with a fresh JSON observation and
derives action_result from the metadata, so the rejection text was discarded,
action.result rendered as "ok", action_valid was True, and the model never
saw the rejection: 629 rows in 49 Nemotron units (42 paused, 605 rows; 7
replay, 24 rows, 768 clock ticks), 0 of 629 tool results containing the text
(Q5). The same shape applied to move_to with an invalid target.

Fix. The server's no-match gather and invalid-move-target rejections carry
metadata {action_result: failed_precondition, action_type, acting_agent_id,
detail: <rejection text>}. render_observation_json copies detail onto the
observation's action block when present (action.detail), so the model reads
the reason inside the same structured tool result; the trace row records
action_result failed_precondition, action_valid false, reward -0.01, no
dispatch counted. Accepted calls carry no detail key and their payload is
unchanged. The observation JSON gains one key (action.detail) on rejected
calls only; a typical rejection text is about 130 characters against the
6000-character contract (the fake latstress episode's largest observation
was 3903 characters), and _fit_observation_json's drop order never touches
the action block.

Test. tools/baselines/test_llm_agent_fake_loop.py::
test_no_match_gather_is_a_failed_precondition_the_model_can_read (real sim,
scripted fake policy), openreward/test_server_rejections.py (server
metadata), openreward/test_observation_currency.py::
test_rejection_detail_rides_on_the_action_block_only_when_present.

Archived cells affected. The 49 Nemotron units listed in Q5 (all Nemotron
paused and replay conditions that issued gather by resource_type at a zone
without that resource); luna and terra have no such rows.

## 3. Provider timeouts were billed as replay latency

What was wrong. A ProviderRequestError attempt (timeout, transport error,
provider-side error) left the inference timer running, so when the retry
succeeded the whole wait was billed to the replay clock ahead of the retry's
action, and when the retry budget was exhausted the failed window was billed
on the provider_failure row. seed-p_luna_lat luna_LATSTRESS_replay_f3 s217
and replay_f4 s240 ("Request timed out.; retry 1/2") died during that
advance: +935 and +827 ticks on the terminal_state row with
inference_wall_ms null and no model output (Q7). The Nemotron Bedrock read
timeouts (seed-p_nemo_lat s220 +919, s233 +880; env-nemotron THAW f3 s0
+1440) were billed on provider_failure rows; two compaction summary
timeouts were billed +1441 and +721 ticks; the econ-probe-lrate-luna and
luna-rate-hard retry rows were billed 365 to 732 ticks each. Q7 counts 26
fault-class advances of 100+ ticks, 14,670 ticks, in the latency arms.

Fix. In llm_agent's request loop a raised attempt's wall is accumulated as
unbilled_wall_ms, the inference timer restarts before the retry, and the
provider_failure / wall_budget_exhausted rows are written with
clock_billed false and latency_advanced_ticks 0 (no apply_latency_replay).
The same rule covers a compaction summary call whose request raised
(summary_status error): its compaction_wall_ms is recorded as
unbilled_wall_ms on the compaction row and not billed. When the retry budget
is exhausted the episode ends as provider_error in RESULT_JSON, which the
runner maps to outcome provider_failure, termination_class
infrastructure_failure, infra_excluded true (unchanged mapping). The retry
gate now admits the fake provider alongside mantle so the rule is testable
offline; Converse keeps its own throttle retry inside _send and surfaces a
read timeout as a single provider_failure as before. Every model row, failure
row and compaction row now carries unbilled_wall_ms (0.0 when nothing
failed). The rule applies to any raised request, not only timeouts: a
request that raised produced no model output, so there is no inference
latency to replay. Known edge: if an output-cap retry (#276) is followed by a
raised attempt in the same step, the truncated attempt's wall is excluded
with it.

Test. tools/baselines/test_llm_agent_fake_loop.py::
test_timed_out_request_is_retried_and_not_clock_billed and
::test_exhausted_retry_budget_ends_as_unbilled_provider_failure (real sim,
fake provider with --fake-request-failures / --fake-request-failure-ms,
replay arm at 2 ticks/s).

Archived cells affected. Latency-arm cells with a fault-class row: the two
luna LATSTRESS units above (which item 6 reclassifies), the Nemotron
provider_failure units (already infra), and the luna/terra econ-probe replay
units with retry rows or compaction timeouts listed in Q7. Paused arms billed
0 ticks for API errors and are unaffected.

## 4. Stale last_action_outcome on clock-call rows

What was wrong. agent.last_action_outcome is the sim's latched record of the
agent's most recent action. On wait_for and advance_ticks rows it is a median
20 to 92 ticks older than the observation and echoes an earlier rejection
("exhausted" at energies up to 89.5, 73 rows; stale in-flight actions), and
readers and the model read it as a fresh rejection (Q11). The record already
carries outcome_tick.

Fix, behind a flag that defaults to off. render_observation_json gains
outcome_currency; when on, last_action_outcome gets one additional boolean
key, is_current, true only when outcome_tick equals the observation tick or
the action is still in flight (result started or pending). No field is
removed. llm_agent exposes it as --observation-outcome-currency and records
observation_outcome_currency=true in the trace header and RESULT_JSON only
when on, so the archived header rows stay byte-identical. It adds
',"is_current":false' (19 characters) to the agent block, which
_fit_observation_json never drops; the 6000-character budget still fits
(largest fake latstress observation 3903 characters). Judgement: the flag
stays off for the Nemotron re-run. The observation payload is the one part
of the instrument shared by every model, and the archived luna and terra
cells will not be re-run; turning the key on for Nemotron only would make its
observations differ from theirs. Readers can compute currency from
outcome_tick against the observation tick, which is what the Q11 second pass
did. A Move is re-evaluated by the sim every tick and re-stamped, so its
outcome_tick tracks the observation; the latched-rejection case the flag is
for is process/gather.

Test. openreward/test_observation_currency.py (flag off leaves the dict
untouched; stale, same-tick, in-flight, None cases; exact character cost) and
tools/baselines/test_llm_agent_fake_loop.py::
test_outcome_currency_flag_adds_is_current_to_last_action_outcome (real sim:
a process rejection latched across a 200-tick advance is flagged stale).

Archived cells affected. None (flag off).

## 5. Schema errors and the empty tool result

What was wrong. Q10 reported that advance_ticks above the 1000 cap and calls
with missing arguments returned an empty tool result. The trace rows for
tool_error, invalid_json, unknown_tool and undeclared_tool_call carried no
tool_result_content field, which the digest read as an empty string. The
model-facing path was already correct: llm_agent records the validation text
("Tool error: 1 validation error for AdvanceTicksParams ... less than or
equal to 1000 ...") through model_provider.record_tool_output on every such
row (the archived rows carry it under error_text), and the next request
carries it back as the tool output on both the Mantle and Converse paths.

Fix. Those rows now record tool_result_content and tool_result_chars with
the exact text the model received. The text itself is unchanged (it is not
part of the instrument, but it is what the archived cells saw).

Test. tools/baselines/test_llm_agent_fake_loop.py::
test_schema_error_returns_the_validation_text_as_the_tool_result (real sim;
asserts the row content and, via --mantle-dump-input, that the next request's
input carries the text back to the model for both the cap error and the
missing-argument error).

Archived cells affected. Trace field only. luna paused 2 rows, terra paused 3
rows, Nemotron 131 paused and 28 replay tool_error rows carry error_text and
no tool_result_content; the models saw the text.

## 6. Amendment note: infra exclusion for terminal latency faults

Rule. An episode whose terminal trace row (the last step row) carries
latency_advanced_ticks above 500 with inference_wall_ms null is
termination_class infrastructure_failure, censor_reason
terminal_latency_fault, infra_excluded true, censored false. The outcome
column keeps the sim's word (loss) so the sim's record is not rewritten; the
classification columns carry the exclusion, and every consumer that excludes
on infra_excluded (analyze_level_matrix, behavior_corpus, compare_instruments,
preflight_check, normalize_level_matrix_summary) excludes it. The threshold
is a new constant, episode_metrics.TERMINAL_LATENCY_FAULT_TICKS = 500; it is
above every single-turn advance a completed request produced in the archived
latency arms (terra's largest slow-but-completed advance is 491 ticks and
carries its wall) and below the two fault rows (827, 935). The preregistered
constants are not changed; this is an amendment recorded here, in the
build_summary_row comment, and in the episode_metrics docstring.

Implementation. episode_metrics.terminal_latency_fault(trace) returns the
terminal row's advance, wall and the flag; summarize_episode carries
terminal_latency_fault (not a summary-row column: SUMMARY_KEYS and the
schema-8 field set are unchanged); build_summary_row folds it into
termination_class, censor_reason and infra_excluded. An outcome already in
INFRA_EXCLUDED_OUTCOMES keeps its own classification (censor_reason None).
seed_is_settled still keys on the outcome vocabulary, so a latency-fault seed
is not retried by the runner (the fixed harness no longer produces such rows;
the rule exists for the archive). normalize_level_matrix_summary.py operates
on summary rows without traces and cannot apply the rule; archived summaries
need build_summary_row re-run against their traces.

Test. tools/experiments/test_episode_metrics.py (fault, measured advance,
small advance, threshold edge, paused row, missing trace) and
tools/experiments/test_run_level_matrix.py::
test_terminal_latency_fault_is_classed_infrastructure_failure and
::test_terminal_without_latency_fault_is_unchanged.

Archived cells affected. seed-p_luna_lat luna_LATSTRESS_replay_f3 s217_a1
(+935) and luna_LATSTRESS_replay_f4 s240_a1 (+827) move from terminal loss to
infrastructure_failure when re-summarized. The Nemotron s220/s233 and
env-nemotron f3 s0 rows are provider_failure already.

## 7. Garbled tool names poisoned the replayed Converse history

What was wrong. The model can emit a tool name that is not a Bedrock
identifier: the first re-run episode (rebuttal/runs/nemofix_lat/
nemotron_LATSTRESS_paused, seed 201, step 68) sent the name
"move_to_426s://obs-point/placeholder\" ... </think" (200+ characters), and
the same shape appears in two archived Nemotron logs. The harness rejected
the call as undeclared_tool_call and answered with an error (correct), but
ConverseProvider committed the toolUse block verbatim, so every later
request replayed it and Bedrock rejected the request with ValidationException
"Value at 'messages.136.member.content.2.member.toolUse.name' failed to
satisfy constraint" ([a-zA-Z0-9_-]+, at most 64 chars); the episode ended
as provider_failure.

Fix (tools/baselines/llm_providers.py, ConverseProvider). At history commit
each toolUse block is sanitized (_sanitize_tool_uses): a name that is not a
valid identifier becomes "invalid_tool_call"; a toolUseId that is not becomes
its character-substituted form (record_tool_output maps the original id to
it so the paired toolResult still matches); an input that is not a JSON
object becomes {}. The ToolCall handed to the agent loop keeps the original
name, id and input, so the loop still rejects it exactly as before, and the
paired toolResult content is prefixed with what was sent ("The tool call as
sent was malformed and has been recorded as tool name '...'") ahead of the
harness error text, so the model reads what it emitted. The summary request
renders the sanitized history, so it is covered by the same change. The
fake Converse client now rejects invalid toolUse name / toolUseId / input in
any replayed message with the real ValidationException text. Mantle is left
alone: no evidence that the Responses API constrains replayed function_call
names, and the Mantle cells are not being re-run.

Test. tools/baselines/test_llm_providers.py::
test_converse_garbled_tool_use_is_replayed_sanitized_and_the_error_reaches_the_model
(garbled name, garbled id with a non-object input, then a normal turn, then
a compaction; fails on the old commit path).

Affected episodes. Only episodes that would otherwise have died as
provider_failure at the first request after a garbled tool call: the
nemofix_lat seed-201 unit above and the two archived Nemotron logs. Every
other episode replays an identical history.

## Not changed, and why

- The pydantic validation text returned for schema errors: the archived
  models saw it and it is not an instrument field; only its recording changed.
- The agent_id-out-of-range rejection (metadata error agent_id_out_of_range)
  still logs through the generic path; it is rare and out of the evidence
  set. It could take the same metadata shape as item 2 in a later pass.
- last_action_outcome.is_current stays off (item 4).
- Preregistered constants, seed_is_settled, and the summary-row schema
  version (8) are unchanged; item 6 is an amendment on top of them.

## Verification

- .venv/bin/python -m pytest -q tools/baselines/: 240 passed.
- .venv/bin/python -m pytest -q tools/experiments/: 417 passed, 3 skipped.
- .venv/bin/python -m pytest -q openreward/ tools/test_*.py: 226 passed,
  6 skipped.
- One fake-provider episode through run_level_matrix.run() on latstress_1x
  (terra_LATSTRESS_replay_f1, seed 0, 60 steps, --llm-provider fake,
  --fake-latency-ms 250, stateless/explicit; the clean-HEAD gate and S3 sync
  patched as in test_episode_metrics because the worktree is dirty):
  outcome action_budget_exhausted, termination_class right_censored,
  censor_reason action_budget, infra_excluded false, survival_ticks 31,
  latency_replay_total_ticks 30 (60 calls at 250 ms and 2 ticks/s), 60
  decision turns, compactions 0, cost_usd 0.503 at list prices, schema 8.
  Every model row carries clock_billed true, latency_advanced_ticks 0 or 1,
  unbilled_wall_ms 0.0; the header has no observation_outcome_currency key.
