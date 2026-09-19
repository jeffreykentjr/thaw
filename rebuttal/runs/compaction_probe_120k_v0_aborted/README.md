# compaction_probe_120k_v0_aborted

First launch of the token-budget compaction measurement (2026-09-03, batch
id compaction-probe-120k-v1, terra and luna L1, paused and replay, seed 0,
budget 120000). Stopped by hand after the first episode settled because the
episode exposed a harness bug, not a property of the instrument:

- Every compaction summary call was rejected by the API with a 400
  ("No tool output found for function call ..."): the summary request
  carried the history, which ends with the model's last function call, but
  not the pending function_call_output for it. All seven compactions in the
  episode therefore used the "Summary unavailable." fallback text.
- The harness only logged a compaction row when the summary call had
  returned usage, so the summary row reports compaction_count 0 and
  compaction_summary_failures 0 for an episode that compacted seven times,
  and the compaction_summaries_ok preflight predicate skipped instead of
  failing.

Both are fixed in the commit that adds this directory (the summary call now
carries the pending outputs; a compaction row is written whenever a
compaction ran; the fake client rejects orphaned function calls the way the
real API does and can inject summary failures). The measurement was
relaunched as compaction_probe_120k_v1.

What the one settled episode still shows (terra_L1_paused, seed 0, 668
calls, 11.74 USD, survival 1.0, win at tick 18000): prompt size grew about
1.3k tokens per call to the 120k budget and compacted seven times (steps
92, 180, 268, 356, 444, 532, 620); cached fraction 0.979; the state
snapshot placed every node in a zone. Because the summaries were the
fallback text, this episode is a compaction-with-snapshot-only run and is
not evidence about the summary-based instrument. The replay-arm episode
that was in flight when the run was stopped was discarded (its spend is
not in the ledger; the reservation line is).
