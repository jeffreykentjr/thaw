# Q7: Which giant single-turn clock advances are provider faults, and what happened in the two luna LATSTRESS units that never dispatched?

## Question
Readers flagged single-turn advances of 300-1000+ ticks (a 919-tick turn, the two luna 8/16 Hz units seed-p_luna_lat s217 and s240 with 0-4 dispatches) and asked whether they are harness/provider faults or model behaviour, and whether API errors in paused arms cost anything.

## Units it came from
Records raising it: 26 questions_for_raw_data entries and 36 instrument_concerns entries across 45 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] env-terra-flood/terra_FLOOD_replay_f3/s0_a1: What exactly triggered the +491t and +571t latency spikes (t=5777, t=3440) and were they correlated with specific tool calls?
- [Q] seed-w2_terra_thawP/terra_THAW_paused/s202_a1: Was the t=9195 Z5 dispatch rejected as inaccessible on arrival, or did A1 arrive and find node quantities too low to gather? The cycle line says ABORTED no gather but does not give the failure reason.
- [Q] seed-p_luna_lat/luna_LATSTRESS_replay_f4/s240_a1: What caused the 827-tick latency spike at t=953 - was it an inference stall, a tool timeout, or a harness artifact?
- [Q] seed-p_luna_lat/luna_LATSTRESS_replay_f3/s216_a1: What caused the 34-67 tick basis ages on STALE dispatches (e.g. t=504 age=67) - was this an inference latency spike or a queuing artifact?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

In latency arms every row with latency_advanced_ticks >= 100 was collected with inference_wall_ms, request_retries, output_status and the row kind (terminal_state, provider_request/provider_failure). A row is fault-class when wall >= 100 s (the client timeouts are 120 s and 180 s), request_retries > 0, the row is a provider_failure, or it is the death row (terminal_state carrying the advance). Logs were grepped for "LLM API error" lines. The clock rule is that of the harness: inference wall time x replay rate is billed to the sim before the action lands, retries included.

## Numbers
| model | arm | latency-arm units | units with a >=100-tick advance | advances >=100 | of which terminal_state rows | with request_retries>0 | units with API errors in log | API-error units that also have >=100 advances | units whose death row is a >=100 advance | median big advance | max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 11 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | n/a | 0 |
| luna | replay | 111 | 24 | 28 | 4 | 7 | 12 | 12 | 4 | 242 | 1441 |
| nemotron | replay | 97 | 12 | 13 | 1 | 0 | 4 | 4 | 1 | 210 | 1440 |
| terra | injected | 13 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | n/a | 0 |
| terra | replay | 44 | 10 | 71 | 0 | 0 | 1 | 1 | 0 | 130 | 721 |

Fault versus slow-but-completed (second pass):

| model | arm | latency units | advances >=100t | fault-class (wall>=100s, retry, provider_failure, or death row) | ticks billed to faults | units with a fault-class advance | slow-but-completed advances | their median wall ms | their median advance |
|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 11 | 0 | 0 | 0 | 0 | 0 | n/a | n/a |
| luna | replay | 111 | 28 | 19 | 10069 | 16 | 9 | 6720 | 108 |
| nemotron | replay | 97 | 13 | 5 | 3640 | 5 | 8 | 24632 | 197 |
| terra | injected | 13 | 0 | 0 | 0 | 0 | 0 | n/a | n/a |
| terra | replay | 44 | 71 | 2 | 961 | 2 | 69 | 13658 | 130 |

Every unit with an advance of 300 ticks or more:

- econ-probe-lrate-luna/luna_E133B50_replay_f2/s0_a1: step 2375 t=15499 deposit/success +732t wall=182903.7 retries=1 status=completed | log API errors: {"Error code: 500 - {'error': {'code': 'internal_ser": 1, 'Request timed out.': 1}
- econ-probe-lrate-luna/luna_E133B50_replay_f1/s0_a1: step 2376 t=7784 observe/ok +365t wall=182398.2 retries=1 status=completed; step 2659 t=8976 observe/ok +242t wall=120644.3 retries=0 status=completed | log API errors: {'Request timed out.': 1}
- econ-probe-lrate-luna/luna_E133B50_replay_f3/s201_a1: step 1152 t=17101 compaction/compaction +1441t wall=180172.3 retries=0 status=None | log API errors: {}
- econ-probe-lrate-luna/luna_E133B50_replay_f2/s201_a1: step 1154 t=8659 observe/ok +730t wall=182621.1 retries=1 status=completed | log API errors: {'Request timed out.': 1}
- econ-probe-lrate-luna/luna_E133B50_replay_f1/s201_a1: step 1142 t=4341 observe/ok +366t wall=183038.3 retries=1 status=completed | log API errors: {'Request timed out.': 1, "Error code: 500 - {'error': {'code': 'internal_ser": 1}
- econ-probe-lrate-luna/luna_E133B50_replay_f2/s202_a1: step 330 t=2721 move_to/pending +485t wall=121288.7 retries=0 status=completed; step 333 t=2897 gather/started +150t wall=37379.8 retries=1 status=completed | log API errors: {"Error code: 500 - {'error': {'code': 'internal_ser": 1}
- econ-probe-luna-rate-hard/luna_E160S130B50_replay_f1/s0_a1: step 2868 t=10484 observe/ok +366t wall=183009.8 retries=1 status=completed | log API errors: {'Request timed out.': 1}
- econ-probe-s3-terra/terra_E133B50_replay_f2/s0_a1: step 2219 t=15516 compaction/compaction +721t wall=180252.4 retries=0 status=None | log API errors: {}
- env-luna/luna_THAW_replay_f3/s0_a1: step 68 t=1781 observe/ok +969t wall=121016.1 retries=0 status=completed | log API errors: {}
- env-nemotron/nemotron_THAW_replay_f3/s0_a1: step 61 t=2719 provider_request/provider_failure +1440t wall=180109.9 retries=0 status=None | log API errors: {'Read timeout on endpoint URL: "https://bedrock-run': 1}
- env-terra-flood/terra_FLOOD_replay_f3/s0_a1: step 44 t=932 process/started +114t wall=14213.3 retries=0 status=completed; step 45 t=1246 process/started +313t wall=39117.6 retries=0 status=completed; step 47 t=1671 deposit/success +359t wall=44911.2 retries=0 status=completed; step 48 t=1877 process/started +205t wall=25635.2 retries=0 status=completed; step 82 t=2746 observe/ok +114t wall=14272.4 retries=0 status=completed; step 85 t=2982 compaction/compaction +113t wall=14135.8 retries=0 status=None; step 85 t=3131 observe/ok +149t wall=18514.5 retries=0 status=completed; step 86 t=3250 deposit/success +119t wall=14996.5 retries=0 status=completed; step 87 t=3370 process/started +119t wall=14776.6 retries=0 status=completed; step 90 t=3645 deposit/success +146t wall=18238.1 retries=0 status=completed; step 91 t=3855 process/started +209t wall=26117.7 retries=0 status=completed; step 92 t=4055 process/started +199t wall=24935.0 retries=0 status=completed; step 153 t=5777 process/started +491t wall=61401.5 retries=0 status=completed; step 154 t=5882 process/started +104t wall=13060.3 retries=0 status=completed; step 155 t=6019 deposit/success +136t wall=17012.6 retries=0 status=completed; step 157 t=6208 process/started +131t wall=16405.5 retries=0 status=completed; step 217 t=7600 observe/ok +277t wall=34614.9 retries=0 status=completed; step 219 t=7865 process/started +197t wall=24562.7 retries=0 status=completed; step 220 t=8004 observe/ok +138t wall=17256.7 retries=0 status=completed; step 221 t=8194 deposit/success +190t wall=23740.6 retries=0 status=completed; step 279 t=9804 process/started +165t wall=20625.8 retries=0 status=completed; step 281 t=9980 deposit/success +126t wall=15692.3 retries=0 status=completed; step 282 t=10093 observe/ok +112t wall=14070.8 retries=0 status=completed; step 284 t=10272 move_to/pending +116t wall=14521.0 retries=0 status=completed | log API errors: {}
- env-terra-thaw/terra_THAW_replay_f3/s0_a1: step 14 t=596 gather/started +303t wall=37940.6 retries=0 status=completed; step 15 t=830 gather/started +233t wall=29129.2 retries=0 status=completed; step 17 t=1024 move_to/pending +172t wall=21480.1 retries=0 status=completed; step 18 t=1163 move_to/pending +138t wall=17259.5 retries=0 status=completed; step 78 t=2768 gather/started +166t wall=20679.5 retries=0 status=completed; step 80 t=2930 gather/started +119t wall=14875.9 retries=0 status=completed; step 82 t=3124 move_to/pending +113t wall=14138.5 retries=0 status=completed; step 83 t=3226 observe/ok +101t wall=12675.1 retries=0 status=completed; step 85 t=3372 compaction/compaction +104t wall=12941.5 retries=0 status=None; step 146 t=5051 move_to/pending +262t wall=32792.5 retries=0 status=completed; step 200 t=6687 deposit/success +123t wall=15321.0 retries=0 status=completed; step 202 t=6874 gather/started +109t wall=13657.9 retries=0 status=completed; step 203 t=7111 observe/ok +236t wall=29415.4 retries=0 status=completed | log API errors: {}
- seed-p_luna_lat/luna_LATSTRESS_replay_f3/s217_a1: step 2 t=955 terminal_state/terminal_loss +935t wall=None retries=0 status=None | log API errors: {'Request timed out.': 1}
- seed-p_luna_lat/luna_LATSTRESS_replay_f4/s240_a1: step 7 t=953 terminal_state/terminal_loss +827t wall=None retries=0 status=None | log API errors: {'Request timed out.': 1}
- seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/s220_a1: step 4 t=958 provider_request/provider_failure +919t wall=180029.8 retries=0 status=None | log API errors: {'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-p_nemo_lat/nemotron_LATSTRESS_replay_f4/s233_a1: step 3 t=956 provider_request/provider_failure +880t wall=180102.2 retries=0 status=None | log API errors: {'Read timeout on endpoint URL: "https://bedrock-run': 1}
- seed-t1_luna_econ/luna_E133B50_replay_f3/s202_a1: step 111 t=2203 observe/ok +966t wall=120763.7 retries=0 status=completed | log API errors: {}

Paused arms:

| model | arm | paused units | units with API errors in log | API error lines |
|---|---|---|---|---|
| luna | paused | 54 | 3 | 3 |
| nemotron | paused | 66 | 8 | 8 |
| terra | paused | 57 | 8 | 18 |

## Answer
seed-p_luna_lat/luna_LATSTRESS_replay_f3/s217 (8 Hz) and luna_LATSTRESS_replay_f4/s240 (16 Hz) both died during a single provider timeout: the log shows "LLM API error: Request timed out.; retry 1/2", the whole wait (about 117 s and 52 s of wall) was billed as 935 and 827 replay ticks on the terminal_state row (inference_wall_ms is null there, no model output exists), and the outpost reached integrity 0 at tick 950 before the retry returned, so these are harness/provider faults with no model decision involved; the same pattern explains the 919- and 880-tick Nemotron rows (Bedrock read timeout at 180 s, recorded as provider_failure) and the 1,440-tick compaction rows. Across latency arms 26 of the 112 advances of 100+ ticks are fault-class (19 luna in 16 units, 5 Nemotron, 2 terra; 14,670 ticks billed), while terra's 69 remaining big advances are genuine slow inference (median 13.7 s per turn at high reasoning effort in the env-terra probe units); in paused arms API errors occurred in 19 units but were billed 0 ticks.
