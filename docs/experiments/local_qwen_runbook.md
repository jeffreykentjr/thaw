# Runbook: Phase A soundness pass on a local model (LM Studio)

This is the operating procedure for the machine that serves the local model.
It implements section 3 of docs/experiments/campaign_plan_of_record.md. The
goal of Phase A is that every runner path, predicate, analyzer branch, table
and figure executes end to end on real episodes at zero provider cost before
any commercial spend. Phase A produces no paper numbers.

Everything below runs from a checkout of the thaw repository on the serving
machine (or any machine that can reach the LM Studio server over the LAN).

## 1. Prerequisites

Software on the machine running the harness:

- Rust stable and cmake; `cargo build --release` produces
  target/release/thaw-sim. Export `THAW_SIM_BINARY=$PWD/target/release/thaw-sim`.
- Python 3.14 in a virtualenv with the repository's dependencies:
  `python3.14 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt`
  (requirements-dev.txt is the file the other machines' .venv was built
  from). No AWS credentials are needed for Phase A.
- Before the first run, the full test sweep must pass: every
  tools/**/test_*.py and openreward/test_*.py file, one file per process,
  with `-p no:cacheprovider`.

LM Studio:

- The server is on and the model is loaded. Export
  `THAW_LM_STUDIO_BASE_URL=http://<host>:1235/v1` (use the LAN host name when
  the harness runs on another machine). LM Studio 0.4.23 serves on port
  1235; the code's fallback is still the older 1234, so the variable is
  required, not optional. Every tool below reads it: the two probes,
  llm_agent.py (`--mantle-base-url`), and the runner (`--llm-base-url`).
- The loaded instance's context length must be at least 140000 tokens. The
  compaction budget is 120000 tokens and the provider needs one turn of
  growth plus the summary request above it (8000 tokens of slack), so a
  smaller context makes the server reject requests before the harness
  compacts. Set this in the model's load settings. An instance loaded at
  32768 tokens (the state of the server on 2026-09-04) can only run with the
  compaction budget below the context, for example
  `--llm-context-budget 24000` (the same 8000 tokens of slack); the prereg
  gate records that budget as a compaction divergence in the manifest, and
  such episodes are shakedown only, never a Phase A block.
- Context Overflow Policy: Stop at Limit (in the same load settings). The
  other policies (truncate middle, rolling window) return 200 on an
  oversize prompt and silently drop the start of it, which is the developer
  prompt; the harness's overflow backstop only works when the server
  rejects the request.
- Just-in-time loading reloads the model with its saved per-model defaults,
  not with the settings of the instance you loaded by hand. Either set the
  context length (140000 or more) and the overflow policy as the model's
  defaults in My Models, or turn JIT auto-unload off so the hand-loaded
  instance stays. Verify before every block:

  ```
  curl -s "${THAW_LM_STUDIO_BASE_URL%/v1}/api/v0/models" | .venv/bin/python -c \
    'import json,sys; [print(m["id"], m.get("state"), m.get("loaded_context_length")) for m in json.load(sys.stdin)["data"]]'
  ```

  The served id must show state loaded and loaded_context_length at least
  140000. The runner does not check this itself.
- Note the model id exactly as LM Studio lists it (GET /v1/models). The
  runner accepts either that id or a publisher-prefixed form of it
  (org/model); the served-model check matches leniently across the prefix.

## 2. Run the probe first

The probe sends the request shapes the instrument uses and reports which
ones the server accepts. Run it once per model before any episode:

```
.venv/bin/python tools/experiments/probe_local_responses.py \
  --model <served model id> \
  --reasoning-effort high --max-output-tokens 4096 --summary-max-output-tokens 2000 \
  --out-dir rebuttal/runs/local_parity_probe_v1
```

`--base-url` defaults to `THAW_LM_STUDIO_BASE_URL`. Add `--skip-overflow` to
skip the context overflow probe (it sends a very long input on purpose and
takes a while on a slow server). The probe prints one line per request and
ends with a table, a deviation list and a recommended flag set. It never
aborts on a rejected request: a failed probe is a finding, not an error.

Thinking models. Qwen3.8-27b (dense) and Qwen3.6-35B-A3B (MoE) return
reasoning items and honour `reasoning.effort`. Run the probe at the effort
the block will use (`--reasoning-effort`, default low, sent on every request
that carries reasoning, exactly as the provider sends it). At high effort a
turn can emit hundreds to thousands of reasoning tokens, and they count
against `max_output_tokens`: at the runner's default of 1024 the turn is cut
off before the tool call and the harness logs a truncated_output retry
(doubling the cap once) and then a truncated_output_failure. So raise both
caps for the probe and for the run: `--max-output-tokens` is the turn cap
and `--summary-max-output-tokens` the cap of the compaction summary call,
which has to fit the reasoning plus a 400-word summary. The probe records
the effort and both caps in its JSON and adds the matching runner flags
(`--llm-reasoning-effort`, `--llm-max-output-tokens`,
`--llm-summary-max-output-tokens`) to its recommendation whenever they differ
from the defaults.

How to read the output:

- `b_turn` must be ok with a function call that carries a call_id. If it is
  not, the model or the tool schema handling on the server is unusable for
  this harness; stop and report.
- `c_replay_by_id` ok means reasoning items can be replayed by id
  (`--llm-reasoning-replay by_id`, the Bedrock instrument). If it fails but
  `c_replay_none` is ok, use `--llm-reasoning-replay none`. If the turn
  returned no reasoning items at all, use none as well.
- `d_prompt_cache_key` ok means the server accepts prompt_cache_key; add
  `--llm-send-prompt-cache-key`. The two other d probes (a breakpoint
  annotation and prompt_cache_options) are expected to be rejected or
  ignored; the local provider never sends them.
- `e_summary_request` must be ok and must report summary_text_returned true.
  The summary call is shaped exactly like a turn call (same tools, tool
  choice, and reasoning, so it stays on the cached prefix) and asks for no
  tool in text. If the model answers with a tool call instead of text,
  compaction summaries will fail on every compaction; report it before
  running anything.
- `g_output_cap_16` should return status incomplete. Any other status is a
  deviation to record.
- `b_turn` must be ok and its usage must report input_tokens (the
  recommendation section says input_usage_reported). Without input usage the
  provider refuses every response, because the compaction trigger is that
  number. If `b_turn` fails, the `b_turn_without_<parameter>` rows say which
  parameter the server rejects; the provider sends every one of them on every
  call, so that is a code change ("needs a provider change") to make before
  any episode, not a flag.
- The `b_turn` latency is the per-turn figure for this GPU. Report it in the
  run record. The runner's request timeout defaults to 600 s under the local
  provider (`--llm-request-timeout` to change it); it must exceed the
  slowest turn, which is a full 120000-token prefill right after a
  compaction. A timed-out request is retried twice and each retry re-sends
  the whole prefix; when the retries are exhausted the episode is excluded
  as an infrastructure failure, as it is when the per-episode wall cap is
  hit.
- `h_context_overflow` records the exact error text; if the row says the
  text was not recognised, paste it into the deviations document so the
  matcher in tools/baselines/llm_providers.py can be extended.

Copy the deviation list into docs/experiments/local_serving_parity.md and
commit the probe out-dir.

The effort sizing probe has the same local mode. It replays one real
mid-episode turn N times per effort level and reports reasoning tokens,
output tokens, latency and the tool-call rate per level, which sizes the
caps and the wall cap before the effort curve runs:

```
.venv/bin/python tools/experiments/probe_effort.py \
  --trace rebuttal/runs/instrument_equivalence_v1/C/terra_L1_paused/traces/terra_L1_paused_s101_a1.jsonl \
  --base-url "$THAW_LM_STUDIO_BASE_URL" --models <served model id> \
  --efforts none,low,medium,high --calls 5 --max-output-tokens 4096 \
  --out-dir rebuttal/runs/local_effort_probe_v1
```

`--base-url` (or `THAW_LM_STUDIO_BASE_URL` when `--aws-profile` is absent)
selects the local endpoint: the probe builds the provider's own
OpenAI-compatible client with a static key and touches nothing AWS, and
every cost column reads 0 under the local pricing basis. The Bedrock path
(`--aws-profile`) is unchanged. `prompt_cache_key` is sent locally only with
`--send-prompt-cache-key` (after the parity probe's d row accepts it). The
table adds a reasoning-characters column for servers that report no
`reasoning_tokens` in usage. Latency figures are this GPU's and are never
compared to the Bedrock probe (rebuttal/runs/effort_probe_v1).

## 3. Turn the recommendation into runner flags

The probe's last block is the flag set for run_level_matrix.py, for example:

```
--llm-provider local --llm-local-model <served id> --llm-reasoning-replay none
```

Rules the runner applies on its own with `--llm-provider local`: the agent
is launched with `--provider mantle --mantle-endpoint openai-compatible`
against `--llm-base-url` (default THAW_LM_STUDIO_BASE_URL), no AWS profile
is required or passed, the pricing basis is local (every cost column reads
0.0), explicit cache mode becomes implicit, the spend cap is ignored, and the
preregistration gate runs and writes its divergences into the manifest but
does not refuse the launch. The luna role uses the same model as terra
unless `--llm-local-model-luna` names a second served model.

Four more settings apply under the local provider, and every one of them
is recorded in the manifest's llm_instrument block and (the caps) in every
summary row:

- Output caps. `--llm-max-output-tokens` (default 1024, the preregistered
  value, passed to the agent as `--max-output-tokens`) and
  `--llm-summary-max-output-tokens` (default 800, the provider's
  SUMMARY_MAX_OUTPUT_TOKENS, passed as `--mantle-summary-max-output-tokens`
  and used by the compaction summary call). Take both from the probe's
  recommendation. A non-default value shows up in the manifest's
  prereg_divergences as `args.max_output_tokens` or
  `args.summary_max_output_tokens`; the rows carry the values in
  `max_output_tokens` and `summary_max_output_tokens`.
- Wall cap. `--llm-wall-cap-seconds` defaults to 43200 (12 h) under the
  local provider instead of the Bedrock 14400, because a high-effort turn on
  a local GPU can take tens of seconds and a replay episode surviving to the
  horizon bills 9000 s of that latency on top of decode time. Pass the flag
  to override; the resolved value is in the manifest (`llm_wall_cap_seconds`
  and `llm_instrument.wall_cap_seconds`) and the Bedrock difference is a
  recorded `args.wall_cap_seconds` divergence.
- Model-class labels. `--llm-local-labels terra=qwen38,luna=qwen36` renames
  the controllers in condition ids (`qwen38_L1_paused`), in the `controller`
  field of every summary row, and in the manifest (`controllers.llm` maps
  each label to its served model; `llm_instrument.controller_labels` keeps
  the role-to-label map). The model assignment still follows the role:
  `--llm-local-model` plays terra and `--llm-local-model-luna` plays luna.
  `--conditions` accepts either form, so the runbook commands below keep
  working. Labels are one id segment: letters, digits, `.` and `-`, no
  underscore. A label is not a registered prereg role (roles_for answers
  None), so the analyzer's confirmatory family is empty on a labelled run
  and the cells, fall points and readouts still render; the prereg blocks
  are exercised with the unlabelled role names.
- Effort semantics. LM Studio maps reasoning effort low, medium and high
  onto the model's reasoning switch and serves all three as reasoning on
  (the server log says "Reasoning setting 'low' is not supported ...
  Supported settings: 'on', 'off'"); only none differs. The manifest
  records `llm_instrument.effort_semantics = "lm_studio_on_off"` under
  the local provider (null on Bedrock) so the rows are never read as a
  four-point effort curve, and the runner prints a note at launch whenever
  the effort is not none. Run local effort blocks as none against low;
  medium and high are the same request. Every row still carries the
  requested `reasoning_effort` as sent.

Two provider behaviours are specific to the openai-compatible endpoint
and absorb deviations recorded in local_serving_parity.md. A context
overflow comes back from LM Studio as an HTTP 500 wrapping the engine's
400 ("exceeds the available context size", type
exceed_context_size_error); the agent recognises that text on any status,
so the overflow backstop (compact and retry once) fires locally as it does
on Bedrock. An output cap comes back as status completed with
incomplete_details null; a completed response with no function call whose
output_tokens is within one token of max_output_tokens (LM Studio reported
16 of 16 at cap 16 and 4095 of 4096 at cap 4096) is classified as
incomplete at the cap and takes the same retry path as a server-reported
cap: one retry at the doubled cap, then truncated_output_failure. Such
rows carry output_status incomplete, incomplete_reason max_output_tokens
and output_cap_inferred true; every other model row carries
output_cap_inferred false, Bedrock rows always.

## 4. Acceptance check: fake episode versus local episode

The local instrument must produce the same trace row schema and the same
system-prompt and tool-schema hashes as the fake provider for the same
config and arm. Run one short episode of each and compare:

```
# fake provider, paused arm, 20 steps
.venv/bin/python tools/baselines/llm_agent.py --provider fake \
  --model openai.gpt-5.6-terra --config level1_1x --seed 1 \
  --synchronous --no-realtime --sync-tool-mode nonblocking \
  --mantle-conversation-mode stateless --mantle-cache-mode implicit \
  --mantle-compaction-mode tokens --mantle-context-budget 120000 \
  --reasoning-effort low --max-output-tokens 1024 --max-steps 20 \
  --step-log /tmp/parity_fake.jsonl

# local server, same config and arm
.venv/bin/python tools/baselines/llm_agent.py --provider mantle \
  --mantle-endpoint openai-compatible --mantle-base-url "$THAW_LM_STUDIO_BASE_URL" \
  --model <served id> --config level1_1x --seed 1 \
  --synchronous --no-realtime --sync-tool-mode nonblocking \
  --mantle-conversation-mode stateless --mantle-cache-mode implicit \
  --mantle-compaction-mode tokens --mantle-context-budget 120000 \
  --mantle-reasoning-replay <by_id or none, from the probe> \
  --reasoning-effort low --max-output-tokens 1024 --max-steps 20 \
  --step-log /tmp/parity_local.jsonl

.venv/bin/python tools/experiments/check_local_parity.py \
  --fake /tmp/parity_fake.jsonl --local /tmp/parity_local.jsonl \
  --json rebuttal/runs/local_parity_probe_v1/parity_check.json
```

The check prints PASS or FAIL with every differing header field and every
row key present on one side only. Model ids, endpoint, host, run id, token
counts and latencies are allowed to differ; hashes and the settings that
define the instrument are not. Commit the JSON report next to the probe.

For a thinking model at high effort pass the same `--reasoning-effort high`,
`--max-output-tokens 4096` and `--mantle-summary-max-output-tokens 2000` (or
whatever the probe recommended) to both commands: the effort and both caps
are header fields the check compares. On a 32768-token instance use
`--mantle-context-budget 24000` on both sides as well (section 1).

If the local episode fails with a served-model mismatch (the agent stops
with "served model mismatch"), the id the server returns in responses is
not the id it lists or the one you passed, beyond a publisher prefix or a
different last path segment. Rerun with `--api-model` set to the id shown
in the message: it is sent as the request model and only warned about if
the listing does not contain it. If it fails with a context overflow before
the first compaction, the loaded instance's context length is below 140000
tokens: reload the model with a larger context (and fix the per-model
default, section 1). If it stops with "the server reported no
usage.input_tokens", the server does not report input usage and the
instrument cannot run on it.

## 5. Phase A blocks

All blocks use the local provider, family 1x unless stated, one worker
unless the server has headroom, and the out-dir under rebuttal/runs/ with a
batch id that starts with `phaseA-`. Every manifest records the latency
semantics statement (section 6). Replace `<flags>` with the probe's
recommended flag set. Condition ids as the runner names them (the `_f1`,
`_f2`, `_f3` suffixes index the replay rate list in order).

| Block | Command |
|---|---|
| Preflight (all eight base cells, seed 0) | `run_level_matrix.py --out-dir rebuttal/runs/phaseA_preflight_v1 --batch-id phaseA-preflight-v1 --family 1x --conditions terra_L0_paused,terra_L0_replay_f1,luna_L0_paused,luna_L0_replay_f1,terra_L1_paused,terra_L1_replay_f1,luna_L1_paused,luna_L1_replay_f1 --seeds 0 --include-smoke-seed --llm-workers 1 --preflight-report <flags>` |
| Primary and manipulation check | `... --batch-id phaseA-primary-v1 --conditions terra_L1_paused,terra_L1_replay_f1 --seeds 1-12 <flags>` and `... --conditions terra_L0_paused,terra_L0_replay_f1 --seeds 1-6 <flags>` |
| Equivalence stand-in (luna role) | `... --batch-id phaseA-luna-v1 --conditions luna_L1_paused,luna_L1_replay_f1,luna_L0_paused,luna_L0_replay_f1 --seeds 1-12 <flags>` (add `--llm-local-model-luna <second id>` if a second checkpoint is served) |
| Injected latency | first build the pool: `.venv/bin/python tools/experiments/build_injected_latency.py rebuttal/runs/phaseA_primary_v1 --condition terra_L1_replay_f1 --seeds 1-8 --out rebuttal/runs/phaseA_injected_v1/injected_latency_pool.json`, then `... --batch-id phaseA-injected-v1 --llm-injected-latency-file rebuttal/runs/phaseA_injected_v1/injected_latency_pool.json --conditions <the injected condition id, which --plan-only lists only when --llm-injected-latency-file is passed> --seeds 1-8 <flags>` |
| Reset ablation | for N in 2 4 8: `... --batch-id phaseA-reset$N-v1 --conditions terra_L1_paused --seeds 1-3 --llm-compaction-mode turns --llm-reset-interval $N <flags>` |
| Rate curve | `... --batch-id phaseA-rates-v1 --llm-replay-rates 2,4,8 --conditions terra_L1_replay_f2,terra_L1_replay_f3 --seeds 1-10 <flags>` |
| Effort curve | for E in medium high: `... --batch-id phaseA-effort-$E-v1 --llm-reasoning-effort $E --conditions terra_L1_paused,luna_L1_paused --seeds 1-10 <flags>`; plus `... --llm-reasoning-effort medium --conditions terra_L1_replay_f1 --seeds 1-6 <flags>` |
| Task axes | `... --family spec --conditions terra_SPEC_paused,terra_SPEC_replay_f1,luna_SPEC_paused,luna_SPEC_replay_f1 --seeds 1-10 <flags>`, then the same with `--family nonstat` and `terra_NONSTAT_...`, and `--family scale` and `terra_SCALE4_...` |

Always dry-run a block first with `--plan-only` and check the printed
`local endpoint:` and `llm instrument:` lines, then launch with nohup so a
lost terminal does not kill the run. The runner writes summary.jsonl,
manifest.json, SHA256SUMS, per-condition logs, traces and metrics into the
out-dir; `--preflight-report` adds preflight_report.md and .json.

Under the local provider two preflight predicates SKIP by design
(cost_within_projection and stateless_cache_band); every other predicate
must PASS. Compaction summaries must succeed (compaction_summaries_ok):
a FAIL there means the summary call does not work on this server and the
probe's e row must be re-examined.

## 6. Latency semantics (state this in every Phase A run record)

In the replay arm the dose is the local GPU's measured latency. That is
correct for a soundness pass and is written into every manifest by the
runner (llm_instrument.latency_semantics). Phase A latency numbers are never
compared to Phase B (Bedrock) numbers, and no Phase A number enters the
paper.

## 7. What to commit

For each block: the out-dir (traces gzipped, as the existing run
directories do), and a README.md in it stating the model id, the LM Studio
version, the context length, the probe recommendation used, and the
latency semantics statement. Update docs/experiments/local_serving_parity.md
whenever a new deviation shows up.

## 8. Analysis paths to exercise

Phase A is complete when the analyzer and readouts have run on the Phase A
out-dirs without error: tools/experiments/analyze_level_matrix.py with
`--prereg amendment1`, tools/experiments/behavioral_readouts.py,
tools/experiments/compare_instruments.py across the local blocks, and
tools/experiments/reconcile_spend.py (which must report zero spend under
the local basis). Any crash or missing branch is a Phase A finding to fix
before Phase B.
