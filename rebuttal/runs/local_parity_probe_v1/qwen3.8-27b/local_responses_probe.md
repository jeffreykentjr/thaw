# Local Responses parity probe

Generated 2026-09-04T12:05:09.106046+00:00. Base URL host: http://localhost:1235. Model: qwen3.8-27b.

| probe | ok | status | latency ms | function_call | reasoning items | cached tokens | note |
|---|---|---|---|---|---|---|---|
| b_turn | True | completed | 45429.0 | True | 1 | 0 |  |
| c_replay_by_id | True | completed | 33503.4 | True | 1 | 5652 |  |
| c_replay_none | True | completed | 66007.1 | False | 1 | 4251 |  |
| d_prompt_cache_key | True | completed | 35394.2 | True | 1 | 4251 |  |
| d_breakpoint_annotation | True | completed | 29635.3 | True | 1 | 5652 |  |
| d_prompt_cache_options | True | completed | 71237.3 | True | 1 | 5652 |  |
| e_summary_request | True | completed | 67130.1 | False | 1 | 5652 |  |
| f_store_false | True | completed | 95892.2 | False | 1 | 5652 |  |
| g_output_cap_16 | True | completed | 1765.8 | False | 1 | 5652 |  |
| h_context_overflow | False |  | 1392.1 |  |  |  | Error code: 500 - {'error': {'message': 'Engine protocol predict request returned 400: {"error":{"code":400,"message":"r |

## Deviations from the Bedrock endpoint

- summary request answered without text (a tool call instead); compaction summaries would fail
- output cap status is 'completed', not 'incomplete'
- context overflow error text not recognised by _is_context_overflow: Error code: 500 - {'error': {'message': 'Engine protocol predict request returned 400: {"error":{"code":400,"message":"request (405661 tokens) exceeds the available context size (32768 tokens), try in

## Recommended runner flags

```
--llm-provider local --llm-local-model qwen3.8-27b --llm-reasoning-replay by_id --llm-send-prompt-cache-key
```

Turn call latency: 45429.0 ms (this is the per-turn figure to report; the runner's request timeout must exceed the slowest turn, a full 120k-token prefill after a compaction).
