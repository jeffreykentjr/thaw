# Q10: How often do tool-surface rejections occur (no tool call, extra tool call, tool_error, output truncation, advance_ticks cap), and what do they cost?

## Question
Readers noted turns rejected as no_tool_call (prose reply), extra_tool_call (second call in one turn, logged with agent -1), tool_error (schema/argument errors, including advance_ticks with more than 1000 ticks), and truncated_output_retry rows, and asked whether these are model or tool-surface effects and whether they advanced the clock.

## Units it came from
Records raising it: 103 questions_for_raw_data entries and 201 instrument_concerns entries across 183 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s202_a1: Was the tool_error at t=14786 (advance_ticks ticks=3000) a hard cap or a validity check on max allowed ticks, and did it cause the controller to abandon further gather dispatches for the remainder of the episode?
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s201_a1: Did the three truncated_output_retry events (t=4675, 4708, 6226) lose a planned tool call, and did they coincide with the retarget at t=4708?
- [Q] econ-probe-s1-luna/luna_E133_paused/s0_a1: What were the exact arguments of the two no_tool_call turns at t=578 and t=642 - did they indicate the model forgot to act, or was this a benign pass-through?
- [Q] seed-e_terra_lo/terra_FLOODR3_paused/s204_a1: Did the controller ever observe the disaster schedule or route forecast, i.e. was the periodicity of the R3 floods (t=5000/9500/14000) knowable from the tool surface, or only inferable from history?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

Rows with action_result in (no_tool_call, extra_tool_call, tool_error) and provider_response rows were counted per model and arm group with their latency_advanced_ticks; for tool_error rows the action name, the tool_result_content sent back and the rejected argument were recorded. The advance_ticks schema (openreward/server.py AdvanceTicksParams) bounds ticks to 1-1000.

## Numbers
| model | arm | units | units affected | counts | ticks billed | top tool_error messages | advance_ticks args rejected |
|---|---|---|---|---|---|---|---|
| luna | paused | 54 | 14 | {'no_tool_call': 9, 'provider_response:truncated_output_retry': 7, 'tool_error': 2} | {'no_tool_call': 0, 'provider_response:truncated_output_retry': 0, 'tool_error': 0} | advance_ticks:''=2 | [1364, 3000] |
| luna | replay | 111 | 13 | {'no_tool_call': 74} | {'no_tool_call': 350} |  | [] |
| nemotron | paused | 66 | 60 | {'extra_tool_call': 232, 'provider_response:truncated_output_retry': 50, 'no_tool_call': 742, 'tool_error': 131, 'provider_response:truncated_output_failure': 3} | {'extra_tool_call': 0, 'provider_response:truncated_output_retry': 0, 'no_tool_call': 0, 'tool_error': 0, 'provider_response:truncated_output_failure': 0} | wait_for:''=47; advance_ticks:''=18; gather:''=15 | [None] |
| nemotron | replay | 97 | 32 | {'no_tool_call': 144, 'tool_error': 28, 'extra_tool_call': 53, 'provider_response:truncated_output_retry': 1} | {'no_tool_call': 4111, 'tool_error': 1183, 'extra_tool_call': 0, 'provider_response:truncated_output_retry': 0} | observe:''=11; deposit:''=6; move_to:''=6 | [] |
| terra | injected | 13 | 3 | {'no_tool_call': 5} | {'no_tool_call': 23} |  | [] |
| terra | paused | 57 | 29 | {'no_tool_call': 49, 'tool_error': 3, 'provider_response:truncated_output_retry': 3} | {'no_tool_call': 0, 'tool_error': 0, 'provider_response:truncated_output_retry': 0} | advance_ticks:''=3 | [1158, 1600, 1704] |
| terra | replay | 44 | 12 | {'no_tool_call': 33} | {'no_tool_call': 355} |  | [] |

## Answer
Tool-surface rejections are a Nemotron phenomenon: 742 no_tool_call, 232 extra_tool_call and 131 tool_error turns in 60 of 66 paused units (0 ticks billed) and 144 + 53 + 28 in 32 of 97 replay units where they consumed 5,294 clock ticks; luna/terra show 5-74 no_tool_call turns per arm group (luna replay 74 turns, 350 ticks) and a handful of truncated_output_retry rows. The luna/terra tool_error rows are all advance_ticks calls above the schema cap of 1000 ticks (arguments 1158, 1364, 1400, 1600, 1704, 3000), and the tool result returned for them is an empty string, so the model gets no explanation of the rejection (an instrument gap; the controllers nonetheless retried with 1000 or less).
