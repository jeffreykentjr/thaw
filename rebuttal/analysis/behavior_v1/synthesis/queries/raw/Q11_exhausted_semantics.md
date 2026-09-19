# Q11: Why does the sim return "exhausted" at positive energy, and is the exhausted flag latched?

## Question
Readers saw process/gather rejected as "exhausted" while the reported energy was 7-33 and asked what the threshold is, whether the state is latched until full recovery, and whether the same result appeared at high energy.

## Units it came from
Records raising it: 71 questions_for_raw_data entries and 16 instrument_concerns entries across 67 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s0_a1: What was A1's exact energy trajectory before t=8377 exhaustion, and could earlier energy management have avoided the terminal stall?
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s201_a1: What was the exact energy threshold and regen behavior that made process return 'exhausted' at energy 6.85 through 33.4 (E.8-E.15) - was the agent's 'exhausted' flag latched until full recovery?
- [Q] env-terra-flood/terra_FLOOD_paused/s0_a1: What was the exact energy state of A0 during the stranding, and did energy exhaustion contribute to the delayed retarget at t=12147?
- [Q] seed-t1_luna_env/luna_THAW_paused/s201_a1: What was A1's energy trajectory around t=9565-10166 - how much of the A1.C9/C10 slowdown (495t and 605t legs) was exhaustion versus route length?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

Every row with action_result == exhausted was paired with agent.energy in the observation it returned, the action name, and the age of last_action_outcome (observation tick minus outcome_tick). Sim rule: thaw-sim/src/systems/simulation.rs sets exhausted when energy <= 0 and clears it only when energy > 20% of max_energy (the check runs after that tick's regeneration), and available_actions omits can_gather/can_process while exhausted.

## Numbers
| model | arm | units | exhausted results | energy <= 0 | 0 < energy <= 10 | 10 < energy <= 20 | energy > 20 | max energy at an exhausted result | actions |
|---|---|---|---|---|---|---|---|---|---|
| luna | paused | 18 | 80 | 2 | 39 | 27 | 12 | 89.5 | [('process', 50), ('advance_ticks', 28), ('gather', 2)] |
| luna | replay | 5 | 17 | 0 | 7 | 10 | 0 | 17.8 | [('process', 17)] |
| nemotron | paused | 46 | 745 | 16 | 452 | 210 | 67 | 77.0 | [('process', 443), ('wait_for', 144), ('advance_ticks', 142)] |
| nemotron | replay | 1 | 1 | 0 | 0 | 1 | 0 | 13.3 | [('process', 1)] |
| terra | injected | 1 | 2 | 0 | 0 | 2 | 0 | 15.8 | [('process', 2)] |
| terra | paused | 6 | 32 | 0 | 15 | 13 | 4 | 20.4 | [('process', 17), ('advance_ticks', 15)] |

Second pass, the high-energy cases:

| model | arm | exhausted results | with energy > 20 in the returned observation | actions |   of which LAO outcome_tick older than the observation by > 2t |   median age | actions for energy <= 20 |
|---|---|---|---|---|---|---|---|
| luna | paused | 80 | 12 | [('advance_ticks', 12)] | 12 | 92 | [('process', 50), ('advance_ticks', 16), ('gather', 2)] |
| luna | replay | 17 | 0 | [] | 0 | n/a | [('process', 17)] |
| nemotron | paused | 745 | 67 | [('advance_ticks', 55), ('process', 10), ('wait_for', 2)] | 56 | 20 | [('process', 433), ('wait_for', 142), ('advance_ticks', 87)] |
| nemotron | replay | 1 | 0 | [] | 0 | n/a | [('process', 1)] |
| terra | injected | 2 | 0 | [] | 0 | n/a | [('process', 2)] |
| terra | paused | 32 | 4 | [('advance_ticks', 4)] | 4 | 48 | [('process', 17), ('advance_ticks', 11)] |

## Answer
Exhaustion is a latch: it is set at energy <= 0 and cleared only above 20% of max energy, so a process or gather at any energy between 0 and 20 is rejected with "exhausted" even though the agent is not at zero, which matches the 794 genuine rows at energy <= 20 plus ten Nemotron process rows at exactly 20.125 (evaluated one regeneration tick before the observation, i.e. at 19.25). The 73 remaining rows with energy above 20 (up to 89.5) are all wait_for/advance_ticks calls whose action_result echoes the agent's stale last_action_outcome (median 20-92 ticks older than the observation), so "exhausted at energy 89.5" is an echo of an earlier rejection carried on a clock row, not a new rejection.
