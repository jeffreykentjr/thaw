# Q2: Why are compaction summaries unavailable or capped, and do the model's summaries disagree with the state snapshot?

## Question
Many digests show "Summary unavailable." at every compaction (all Nemotron units) or capped summaries (luna/terra). Readers asked whether that is a provider error, an output cap, or a harness bug, and whether the buffers, energies and inventories the model states in its summary agree with the harness state snapshot written at the same tick.

## Units it came from
Records raising it: 119 questions_for_raw_data entries and 254 instrument_concerns entries across 260 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s201_a1: Was the compaction #9 truncation at t=14378 (643 chars kept) responsible for the sparse remaining dispatches (only 13 dispatches in t=14400-16200, then 0 in t=16200-18000)?
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s0_a1: What were the exact contents of the 4 capped compaction summaries (S.2, S.4, S.5, S.9) beyond the truncated text shown?
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s0_a1: Did the paused arm's clock ticks (turns: clock=136) reflect genuine deliberation time or fixed per-turn overhead, and how did that interact with the 4 unavailable compactions?
- [Q] nemotron_E133B50_paused_s202_a1: What was the full content of the two unavailable compaction summaries, and did the model's plan (lane assignments) actually persist across them despite the missing text?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

Every compaction row (action_name == compaction) was classified with the digest's compaction_state (ok / capped / unavailable) and its summary_status and summary_error fields were tabulated. For each usable summary the buffer numbers stated in summary_text were parsed with a strict pattern (lane name, optional "buffer", separator, then a number with a decimal point or a number followed by "/max") and compared with base.<lane>.buffer in the "Current state snapshot" JSON that the harness appends to the next turn's checkpoint_input (the snapshot is produced by the harness from the sim, the summary by the model, both at the compaction tick). Agent energy statements ("Agent k ... energy ~x") were compared the same way. Harness code: tools/baselines/llm_providers.py (summary call; SUMMARY_FALLBACK = "Summary unavailable.").

## Numbers
| model | arm | compactions | ok | capped | unavailable | summary_status of non-ok | summary_error of non-ok |
|---|---|---|---|---|---|---|---|
| luna | injected | 5 | 5 | 0 | 0 |  |  |
| luna | paused | 402 | 372 | 28 | 2 | incomplete=30 | ''=28; 'empty summary output'=2 |
| luna | replay | 775 | 774 | 0 | 1 | error=1 | 'Request timed out.'=1 |
| nemotron | paused | 294 | 0 | 0 | 294 | error=294 | 'An error occurred (ValidationException) when '=294 |
| nemotron | replay | 61 | 0 | 0 | 61 | error=61 | 'An error occurred (ValidationException) when '=61 |
| terra | injected | 58 | 57 | 1 | 0 | incomplete=1 | ''=1 |
| terra | paused | 437 | 405 | 32 | 0 | incomplete=32 | ''=32 |
| terra | replay | 283 | 270 | 12 | 1 | incomplete=12; error=1 | ''=12; 'Request timed out.'=1 |

Summary versus snapshot, usable (ok or capped) summaries only:

| model | arm | usable summaries | with parseable buffer numbers | lane values compared | off by >1.0 | off by >5.0 | off by >20% and >1.0 | summaries with any lane off >1.0 | agent energy statements | energy off >2.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 5 | 5 | 15 | 0 | 0 | 0 | 0.0% | 4 | 1 |
| luna | paused | 400 | 383 | 1134 | 1 | 1 | 1 | 0.3% | 515 | 22 |
| luna | replay | 774 | 744 | 2175 | 0 | 0 | 0 | 0.0% | 579 | 14 |
| terra | injected | 58 | 56 | 164 | 3 | 2 | 3 | 3.6% | 61 | 2 |
| terra | paused | 437 | 433 | 1290 | 2 | 2 | 2 | 0.2% | 576 | 13 |
| terra | replay | 282 | 279 | 818 | 1 | 0 | 0 | 0.4% | 345 | 7 |

Every lane value off by more than 5.0:

- seed-p_terra_inj8/terra_LATSTRESS_injected/s201_a1 compaction 1 t=1165 thermal: summary says 0.024, snapshot 10.28
- seed-p_terra_inj8/terra_LATSTRESS_injected/s201_a1 compaction 2 t=2271 thermal: summary says 0.024, snapshot 7.83
- seed-tl_luna/luna_LATSTRESS_paused/s203_a1 compaction 8 t=2474 thermal: summary says 26.5, snapshot 13.76
- seed-tl_terra_p/terra_LATSTRESS_paused/s201_a1 compaction 1 t=179 thermal: summary says 0.024, snapshot 27.7
- seed-tl_terra_p/terra_LATSTRESS_paused/s201_a1 compaction 1 t=179 biofilter: summary says 0.011, snapshot 26.02

The luna s203 compaction 8 case is a parser false positive: the summary reads "Thermal buffer is critically low at ~13.76/30" (matches the snapshot) and the 26.5 comes from a later sentence ("thermal 26.5->14.5"). The 0.024 / 0.011 cases are per-tick drain rates quoted in the summary, not buffer levels. No real buffer disagreement above 5.0 was found.

Nemotron: all 355 compactions (294 paused, 61 replay) carry summary_status = error with the same message: "An error occurred (ValidationException) when calling the Converse operation (reached max retries: 0): The toolConfig field must be defined when using toolUse and toolResult content blocks." The Converse summary request omits toolConfig while the history contains tool blocks, so the summary call is rejected by Bedrock before the model runs; tokens_completion = 0 on every such row. The model then continues with the harness state snapshot only.

## Answer
Every Nemotron compaction summary is unavailable because of a harness request bug (Converse summary call without toolConfig), not model output, so post-compaction plan loss in Nemotron units cannot be attributed to the model's summarisation; luna/terra summaries fail rarely (4 unavailable: 2 provider timeouts, 2 empty outputs) and are capped at the 800-token summary budget in about 7% of paused-arm compactions. Where a summary exists, its stated buffers match the harness snapshot to within 1.0 unit in 99.8% of about 5,600 lane statements and no genuine disagreement above 5.0 exists; stated agent energies are off by more than 2 in 2-4% of statements, so the summaries are an accurate carrier of state and the compaction mechanism itself does not corrupt the model's buffer picture.
