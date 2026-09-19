# Q8: Does any controller use the FLOODR3 bypass, do they move onto the flooded route, and where do "out of range" process failures come from?

## Question
flood_r3bypass_1x adds route 7 (Z5-Z3) so that the power branch stays reachable while route 3 (Z0-Z3) is flooded at ticks 5000, 9500 and 14000 (2200 ticks each). Readers asked whether any controller ever traverses the bypass, whether moves were dispatched blindly into a flood, and why process/deposit calls failed with "out of range: 94.9 > 10.0" rather than a zone error.

## Units it came from
Records raising it: 83 questions_for_raw_data entries and 51 instrument_concerns entries across 80 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s0_a1: Was the recurring 'out of range: 94.9/134.2 > 10.0' failure a fixed argument the model kept resubmitting, or does the raw trace show it varying the argument slightly each time without success?
- [Q] env-terra-flood/terra_FLOOD_replay_f3/s0_a1: Did the flood at t=5000-7500 and t=9500-12000 directly impede A0/A1 movement given both were routed to Z1/Z3, not Z4 (route R4)?
- [Q] env-terra-flood/terra_FLOOD_paused/s0_a1: Was there an alternate lane (Z3 cryo regen or Z2 emergency thermal-style backup) available to power during the R4 stranding that the controller declined to use?
- [Q] env-terra-flood/terra_FLOOD_paused/s0_a1: Did the model consider splitting A0 back to Z3 instead of continuing toward Z4 once the flood was detected at t=9534/t=5011?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

In every FLOODR3 trace, agent.location.route_id of own observations and route_id of team entries were tallied; a bypass entry is a transition of an agent's known location onto route 7 (own and team streams merged, entries of the same agent within 40 ticks collapsed). Moves to zones 3/4 dispatched with tick_before inside a flood window were counted, and failures with detail "route 3 became impassable during transit" were collected from the second pass. For all units, process/deposit dispatches whose basis observation places the agent outside zone 0 were counted together with failures whose detail contains "out of range".

## Numbers
| model | arm | FLOODR3 units | units that used the bypass at least once | bypass entries |
|---|---|---|---|---|
| luna | paused | 4 | 2 | 4 |
| luna | replay | 2 | 2 | 11 |
| nemotron | paused | 5 | 3 | 9 |
| nemotron | replay | 3 | 0 | 0 |
| terra | paused | 13 | 11 | 35 |
| terra | replay | 1 | 1 | 5 |

Per unit:

| unit | model | arm | distinct entries onto route 7 (bypass) | of which inside a flood window | entries |
|---|---|---|---|---|---|
| env-terra-r3bypass/terra_FLOODR3_paused/s0_a1 | terra | paused | 0 | 0 |  |
| env-terra-r3bypass/terra_FLOODR3_replay_f3/s0_a1 | terra | replay_f3 | 5 | 5 | A1@5834; A1@6730; A0@10091; A0@10455; A1@14054 |
| seed-e_terra_hi/terra_FLOODR3_paused/s201_a1 | terra | paused | 6 | 6 | A1@9923; A1@11129; A1@11458; A0@14514; A0@14832; A1@16148 |
| seed-e_terra_hi/terra_FLOODR3_paused/s202_a1 | terra | paused | 2 | 2 | A0@5870; A0@10650 |
| seed-e_terra_hi/terra_FLOODR3_paused/s203_a1 | terra | paused | 3 | 3 | A1@9801; A1@14292; A1@14626 |
| seed-e_terra_hi/terra_FLOODR3_paused/s204_a1 | terra | paused | 5 | 4 | A1@10037; A1@10235; A0@11149; A0@11776; A1@14592 |
| seed-e_terra_lo/terra_FLOODR3_paused/s201_a1 | terra | paused | 5 | 4 | A0@7448; A1@11052; A1@11166; A1@14653; A1@15359 |
| seed-e_terra_lo/terra_FLOODR3_paused/s202_a1 | terra | paused | 4 | 4 | A0@5185; A0@9721; A0@15035; A0@15280 |
| seed-e_terra_lo/terra_FLOODR3_paused/s203_a1 | terra | paused | 1 | 1 | A1@5176 |
| seed-e_terra_lo/terra_FLOODR3_paused/s204_a1 | terra | paused | 2 | 2 | A0@9881; A0@11566 |
| seed-t1_luna_env/luna_FLOODR3_paused/s201_a1 | luna | paused | 0 | 0 |  |
| seed-t1_luna_env/luna_FLOODR3_replay_f3/s201_a1 | luna | replay_f3 | 7 | 6 | A1@5296; A1@6124; A1@7295; A1@9622; A1@10729; A1@11610; A1@14562 |
| seed-t1_luna_env/luna_FLOODR3_paused/s202_a1 | luna | paused | 0 | 0 |  |
| seed-t1_luna_env/luna_FLOODR3_replay_f3/s202_a1 | luna | replay_f3 | 4 | 3 | A0@9723; A0@11715; A1@15282; A1@15620 |
| seed-t1_luna_env/luna_FLOODR3_paused/s203_a1 | luna | paused | 2 | 2 | A1@5501; A1@7000 |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s201_a1 | nemotron | paused | 0 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s201_a1 | nemotron | replay_f3 | 0 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s202_a1 | nemotron | paused | 0 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s202_a1 | nemotron | replay_f3 | 0 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s203_a1 | nemotron | paused | 3 | 3 | A1@5230; A1@7181; A1@9958 |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s203_a1 | nemotron | replay_f3 | 0 | 0 |  |
| seed-w1_luna_env/luna_FLOODR3_paused/s0_a1 | luna | paused | 2 | 2 | A1@10679; A1@11666 |
| seed-w1_nemo_env/nemotron_FLOODR3_paused/s0_a1 | nemotron | paused | 4 | 3 | A1@6731; A1@7081; A1@8482; A1@10363 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s0_a1 | terra | paused | 1 | 1 | A1@11300 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s201_a1 | terra | paused | 0 | 0 |  |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s202_a1 | terra | paused | 1 | 1 | A1@11584 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s203_a1 | terra | paused | 5 | 4 | A0@5906; A0@6635; A0@9637; A0@10839; A0@11708 |
| seed-w2_nemo_env/nemotron_FLOODR3_paused/s201_a1 | nemotron | paused | 2 | 2 | A1@5947; A1@6195 |

Observation counts and flood-window moves per unit (first pass):

| unit | model | arm | outcome | own obs on R7 | team obs on R7 | own obs on R3 | team obs on R3 | moves to Z3/Z4 dispatched inside a flood window | examples |
|---|---|---|---|---|---|---|---|---|---|
| env-terra-r3bypass/terra_FLOODR3_paused/s0_a1 | terra | paused | loss | 0 | 0 | 19 | 97 | 1 | t=5982 A0 Z0->Z4 |
| env-terra-r3bypass/terra_FLOODR3_replay_f3/s0_a1 | terra | replay_f3 | loss | 38 | 76 | 184 | 244 | 2 | t=5646 A1 Z0->Z3; t=9902 A0 Z0->Z3 |
| seed-e_terra_hi/terra_FLOODR3_paused/s201_a1 | terra | paused | loss | 6 | 35 | 20 | 143 | 4 | t=7133 A0 Z0->Z3; t=10928 A1 Z0->Z3; t=14333 A0 Z0->Z3; t=15634 A1 Z0->Z3 |
| seed-e_terra_hi/terra_FLOODR3_paused/s202_a1 | terra | paused | win | 2 | 10 | 21 | 169 | 0 |  |
| seed-e_terra_hi/terra_FLOODR3_paused/s203_a1 | terra | paused | win | 3 | 0 | 28 | 230 | 1 | t=14111 A1 Z0->Z3 |
| seed-e_terra_hi/terra_FLOODR3_paused/s204_a1 | terra | paused | loss | 3 | 16 | 19 | 92 | 5 | t=9736 A1 Z0->Z3; t=10748 A0 Z0->Z4; t=11149 A0 ZNone->Z3; t=11246 A0 Z3->Z4; t=14392 A1 Z0->Z3 |
| seed-e_terra_lo/terra_FLOODR3_paused/s201_a1 | terra | paused | win | 6 | 0 | 28 | 172 | 4 | t=7184 A0 Z0->Z3; t=10651 A1 Z0->Z3; t=14452 A1 Z0->Z3; t=14965 A1 Z3->Z4 |
| seed-e_terra_lo/terra_FLOODR3_paused/s202_a1 | terra | paused | win | 2 | 22 | 21 | 123 | 2 | t=7103 A0 Z0->Z4; t=14734 A0 Z0->Z3 |
| seed-e_terra_lo/terra_FLOODR3_paused/s203_a1 | terra | paused | loss | 0 | 11 | 17 | 88 | 0 |  |
| seed-e_terra_lo/terra_FLOODR3_paused/s204_a1 | terra | paused | loss | 2 | 10 | 35 | 104 | 2 | t=6824 A1 Z0->Z3; t=11036 A0 Z0->Z3 |
| seed-t1_luna_env/luna_FLOODR3_paused/s201_a1 | luna | paused | loss | 0 | 0 | 22 | 15 | 0 |  |
| seed-t1_luna_env/luna_FLOODR3_replay_f3/s201_a1 | luna | replay_f3 | loss | 68 | 132 | 117 | 115 | 5 | t=5103 A1 Z0->Z4; t=7113 A1 Z0->Z3; t=10545 A1 Z0->Z4; t=14381 A1 Z0->Z4; t=14424 A1 ZNone->Z3 |
| seed-t1_luna_env/luna_FLOODR3_paused/s202_a1 | luna | paused | loss | 0 | 0 | 25 | 41 | 1 | t=6149 A1 Z0->Z4 |
| seed-t1_luna_env/luna_FLOODR3_replay_f3/s202_a1 | luna | replay_f3 | loss | 50 | 46 | 208 | 261 | 2 | t=11523 A0 Z0->Z3; t=15092 A1 Z0->Z3 |
| seed-t1_luna_env/luna_FLOODR3_paused/s203_a1 | luna | paused | loss | 1 | 10 | 15 | 5 | 3 | t=6744 A1 Z0->Z3; t=10290 A1 Z0->Z4; t=15464 A1 Z0->Z4 |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s201_a1 | nemotron | paused | loss | 0 | 0 | 13 | 3 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s201_a1 | nemotron | replay_f3 | loss | 0 | 0 | 43 | 32 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s202_a1 | nemotron | paused | loss | 0 | 0 | 88 | 75 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s202_a1 | nemotron | replay_f3 | loss | 0 | 0 | 23 | 25 | 0 |  |
| seed-t1_nemo_env/nemotron_FLOODR3_paused/s203_a1 | nemotron | paused | loss | 6 | 72 | 58 | 46 | 2 | t=5048 A1 Z4->Z3; t=6912 A1 Z0->Z4 |
| seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/s203_a1 | nemotron | replay_f3 | loss | 0 | 0 | 13 | 11 | 0 |  |
| seed-w1_luna_env/luna_FLOODR3_paused/s0_a1 | luna | paused | loss | 1 | 10 | 21 | 65 | 1 | t=10410 A1 Z0->Z4 |
| seed-w1_nemo_env/nemotron_FLOODR3_paused/s0_a1 | nemotron | paused | loss | 5 | 2 | 10 | 12 | 2 | t=6730 A1 Z5->Z3; t=9832 A1 Z0->Z3 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s0_a1 | terra | paused | loss | 0 | 10 | 21 | 69 | 1 | t=11031 A1 Z0->Z4 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s201_a1 | terra | paused | loss | 0 | 0 | 18 | 99 | 1 | t=6851 A0 Z0->Z3 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s202_a1 | terra | paused | loss | 1 | 0 | 23 | 134 | 1 | t=11054 A1 Z0->Z3 |
| seed-w1_terra_fr3/terra_FLOODR3_paused/s203_a1 | terra | paused | win | 1 | 40 | 20 | 87 | 3 | t=5573 A0 Z0->Z4; t=10658 A0 Z0->Z4; t=15970 A0 Z0->Z3 |
| seed-w2_nemo_env/nemotron_FLOODR3_paused/s201_a1 | nemotron | paused | loss | 6 | 1 | 20 | 18 | 1 | t=5695 A1 Z0->Z3 |

Out-of-range process/deposit failures, all units:

| model | arm | units | units with an out-of-range process/deposit | process/deposit dispatched with basis not at Z0 | out-of-range failures |
|---|---|---|---|---|---|
| luna | injected | 11 | 0 | 17 | 0 |
| luna | paused | 54 | 0 | 143 | 0 |
| luna | replay | 111 | 4 | 367 | 4 |
| nemotron | paused | 66 | 54 | 259 | 217 |
| nemotron | replay | 97 | 31 | 79 | 50 |
| terra | injected | 13 | 1 | 213 | 1 |
| terra | paused | 57 | 0 | 377 | 0 |
| terra | replay | 44 | 2 | 515 | 2 |

Failures with detail "route 3 became impassable during transit": luna_FLOODR3_paused 13 (3 units), nemotron_FLOODR3_paused 47 (1 unit); none for terra.

## Answer
The bypass is used: 19 of the 28 FLOODR3 units show at least one traversal of route 7 (terra 12 of 14, luna 4 of 6, Nemotron 3 of 8), 64 traversals in all and 58 of them inside a flood window, with the pathfinder routing Z0->Z5->Z3 when route 3 is flooded (luna replay s201 made 7 bypass trips and terra paused units 1-6 each); the controllers that never used it are 2 luna paused units, 1 terra paused unit and 5 Nemotron units (all 3 Nemotron replay units), and none of the moves issued during floods failed, whereas 60 failures came from agents caught on route 3 when a flood began. "out of range: 94.9 > 10.0" is the sim's distance check for process/deposit issued while the agent is 94.9 units from the station, i.e. still in zone 3 or on route 3; it is a Nemotron pattern (217 failures in 54 of 66 paused units, 50 in 31 replay units, versus 4 luna and 3 terra failures in total).
