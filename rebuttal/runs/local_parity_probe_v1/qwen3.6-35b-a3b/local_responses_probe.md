# Local Responses parity probe

Generated 2026-09-04T13:07:23.549326+00:00. Base URL host: http://localhost:1235. Model: qwen3.6-35b-a3b.

| probe | ok | status | latency ms | function_call | reasoning items | cached tokens | note |
|---|---|---|---|---|---|---|---|
| b_turn | True | completed | 21069.1 | True | 1 | 0 |  |
| c_replay_by_id | True | completed | 21532.2 | True | 1 | 5614 |  |
| c_replay_none | True | completed | 16286.3 | True | 1 | 7068 |  |
| d_prompt_cache_key | True | completed | 20203.7 | True | 1 | 4213 |  |
| d_breakpoint_annotation | True | completed | 25165.1 | False | 1 | 5614 |  |
| d_prompt_cache_options | True | completed | 16081.1 | True | 1 | 5614 |  |
| e_summary_request | True | completed | 21724.1 | False | 1 | 5614 |  |
| f_store_false | True | completed | 15506.1 | True | 1 | 5614 |  |
| g_output_cap_16 | True | completed | 663.3 | False | 1 | 5614 |  |
| h_context_overflow | False |  | 2646.2 |  |  |  | Error code: 500 - {'error': {'message': 'Engine protocol predict request returned 400: {"error":{"code":400,"message":"r |

## Deviations from the Bedrock endpoint

- output cap status is 'completed', not 'incomplete'
- context overflow error text not recognised by _is_context_overflow: Error code: 500 - {'error': {'message': 'Engine protocol predict request returned 400: {"error":{"code":400,"message":"request (405623 tokens) exceeds the available context size (143360 tokens), try i

## Recommended runner flags

```
--llm-provider local --llm-local-model qwen3.6-35b-a3b --llm-reasoning-replay by_id --llm-send-prompt-cache-key
```

Turn call latency: 21069.1 ms (this is the per-turn figure to report; the runner's request timeout must exceed the slowest turn, a full 120k-token prefill after a compaction).
