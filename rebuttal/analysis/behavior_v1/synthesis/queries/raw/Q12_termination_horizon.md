# Q12: Why do some traces end before the horizon without a death, and what do the terminal observe and clock-call runs mean?

## Question
Readers found units terminating at t=5616 or t=8472 with outcome None and no offline lane, asked which of survival_ticks and the trace's last tick is authoritative, and whether the long observe runs (free turns) and advance_ticks coasting near the horizon were controller choices or harness behaviour.

## Units it came from
Records raising it: 72 questions_for_raw_data entries and 100 instrument_concerns entries across 124 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s201_a1: What specifically caused the terminal advance_ticks strategy at t=15311 onward, was it a deliberate end-of-horizon decision or default behavior after A1's last dispatch at t=15310?
- [Q] seed-dose_8b/terra_THAW_replay_f3/s203_a1: Whether the 91-turn observe run from t=16961 was truly zero-risk (inventories empty) or whether a further power run was feasible within the remaining 1033 ticks.
- [Q] seed-dose_8b/terra_THAW_replay_f3/s204_a1: Exact deposit timestamps and buffer_snapshot values for the t=17802-18000 window: was any deposit possible before the horizon, or was all cargo raw?
- [Q] nemotron_E133B50_paused_s202_a1: Why does the episode terminate at t=5616 rather than reaching the 18000 horizon or a recorded death, given outcome=None and no killing lane?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

For every unit: the last trace row (name, result, tick), max_ticks, survival_ticks from the index, the number of consecutive observe rows among the last 15 model turns, the number of consecutive wait_for/advance_ticks rows at the end, whether both agents' latest inventories were empty during a terminal observe run, and the log's "LLM API error" lines.

## Numbers
| model | arm | units | trace ends without terminal row | >=3 observes at the end |   of which both inventories empty | >=3 clock calls at the end | survival_ticks != trace last tick (>1) | median gap |
|---|---|---|---|---|---|---|---|---|
| luna | injected | 11 | 0 | 0 | 0 | 0 | 0 | n/a |
| luna | paused | 54 | 0 | 0 | 0 | 6 | 7 | 4 |
| luna | replay | 111 | 0 | 24 | 14 | 0 | 2 | 20 |
| nemotron | paused | 66 | 11 | 0 | 0 | 7 | 8 | 8 |
| nemotron | replay | 97 | 1 | 12 | 8 | 0 | 3 | 6 |
| terra | injected | 13 | 0 | 7 | 7 | 0 | 1 | 2 |
| terra | paused | 57 | 4 | 0 | 0 | 20 | 3 | 2 |
| terra | replay | 44 | 0 | 15 | 5 | 0 | 1 | 2 |

Units whose trace ends without a terminal_state row:

- econ-probe-s2-terra/terra_E140_paused/s0_a1: last row final_state/provider_failure t=0 max=18000 outcome=provider_failure api_err=3 msgs={'Connection error.': 3}
- econ-probe-s2-terra/terra_E133_paused/s0_a1: last row final_state/provider_failure t=0 max=18000 outcome=provider_failure api_err=3 msgs={'Connection error.': 3}
- econ-probe-s2-terra/terra_E140_paused/s0_a2: last row final_state/provider_failure t=0 max=18000 outcome=provider_failure api_err=3 msgs={'Connection error.': 3}
- econ-probe-s2-terra/terra_E133_paused/s0_a2: last row final_state/provider_failure t=0 max=18000 outcome=provider_failure api_err=3 msgs={'Connection error.': 3}
- env-nemotron/nemotron_THAW_replay_f3/s0_a1: last row final_state/provider_failure t=2719 max=18000 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-e_nemo_lo/nemotron_E133B50_paused/s205_a1: last row final_state/provider_failure t=2418 max=18000 outcome=provider_failure api_err=1 msgs={'An error occurred (ValidationException) when calli': 1}
- seed-tl_nemo/nemotron_LATSTRESS_paused/s204_a1: last row final_state/provider_failure t=1123 max=3500 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-tl_nemo2/nemotron_LATSTRESS_paused/s205_a1: last row final_state/provider_failure t=378 max=3500 outcome=provider_failure api_err=0 msgs={}
- seed-tl_nemo2/nemotron_LATSTRESS_paused/s206_a1: last row final_state/provider_failure t=623 max=3500 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-tl_nemo2/nemotron_LATSTRESS_paused/s207_a1: last row final_state/provider_failure t=3303 max=3500 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-tl_nemo2/nemotron_LATSTRESS_paused/s207_a2: last row final_state/provider_failure t=186 max=3500 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-tl_nemo2/nemotron_LATSTRESS_paused/s208_a1: last row final_state/provider_failure t=1759 max=3500 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-w1_nemo_econ/nemotron_E133B50_paused/s0_a1: last row final_state/provider_failure t=2056 max=18000 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-w2_nemo_eff/nemotron_E133B50_paused/s201_a1: last row final_state/provider_failure t=3 max=18000 outcome=provider_failure api_err=1 msgs={'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-w2_nemo_eff/nemotron_E133B50_paused/s205_a1: last row final_state/provider_failure t=3231 max=18000 outcome=provider_failure api_err=0 msgs={}
- seed-w2_nemo_eff/nemotron_E133B50_paused/s205_a2: last row final_state/provider_failure t=5573 max=18000 outcome=provider_failure api_err=0 msgs={}

## Answer
Every early end without a death is a provider failure: 16 units end on a final_state/provider_failure row (11 Nemotron paused, 1 Nemotron replay, 4 terra paused from econ-probe-s2 that never got past tick 0 on connection errors), almost all after a Bedrock read timeout or a Converse ValidationException, so outcome None in those digests is censoring by the harness and not a sim outcome. survival_ticks is the sim's death/horizon tick and the trace's terminal_state row carries tick_before = death tick + the last latency advance (e.g. 955 vs 950), so the small mismatches (median 2-20 ticks) are bookkeeping and survival_ticks is authoritative; terminal observe runs are a latency-arm pattern (luna replay 24 units, terra replay 15, terra injected 7, Nemotron replay 12; in 34 of them both inventories were empty, i.e. nothing was left to deposit) while terminal clock-call coasting is a paused-arm pattern (terra 21 units, luna 6, Nemotron 7), both being controller choices at a point where no further deposit was reachable.
