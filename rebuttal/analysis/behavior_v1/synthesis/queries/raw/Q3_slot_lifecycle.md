# Q3: Do deposits target the slot the model processed (empty after processing) because the output moved to another slot?

## Question
Readers saw deposit failures with "slot is empty" right after a process on the same slot index and asked whether the process output lands in a different slot than its input, whether the model tracked the input slot, and whether some failures were only timing (process still running).

## Units it came from
Records raising it: 82 questions_for_raw_data entries and 44 instrument_concerns entries across 102 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-t1_luna_env/luna_THAW_paused/s201_a1: Were the failed deposits at t=11580 and t=11642 aimed at raw cryo slots because the process had not finished, or did the controller believe FuelRods were in slot 0? The step list would show the pre-deposit inventory basis.
- [Q] seed-t1_luna_env/luna_THAW_replay_f3/s203_a1: A1.C17 shows gather x8 / process x12 (4 stalls) in the final 855 ticks; how many units were actually deposited versus wasted on the stale slot walk?
- [Q] seed-w2_terra_thawP/terra_THAW_paused/s201_a1: At t=16423 A1 had four Z4 cryo slots; how many process/deposit turns remained available before integrity hit zero, i.e. was recovery still arithmetically possible after the second outage began?
- [Q] seed-w2_terra_thawP/terra_THAW_paused/s203_a1: Were the two failed slot-2 deposits (t=483, t=13529) caused by the output landing in slot 0 rather than the input slot, as S.1 warns ('outputs may appear in slot 0 if spare slots exist')? The trace inventory before each process would settle it.

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

For every process dispatch that started, the inventory in the basis observation was recorded (input slot, empty slots). The first later own observation at or after the process end (process_duration from the episode config) was searched for the newly produced good (a HeatCell/FuelRod/FilterCompound in the input slot or in a previously empty slot); its slot is the output slot. For every failed deposit the argument slot was compared with the last process input slot, with the slots holding processed goods in the observation returned by the failed deposit, and with whether that process was still running (tick_before < estimated end). last_action_outcome.detail gives the failure reason.

## Numbers
First pass (basis-side view):

| model | arm | process outputs located | output in input slot | same slot when a spare slot existed | same slot when inventory full | deposits | failed deposits | deposit fail rate | fail: slot == last process input slot |   of which output went elsewhere | fail: process still in flight | fail: basis showed slot empty | fail: basis showed raw in slot | failure details |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 136 | 12.5% | 0/119 | 17/17 | 185 | 30 | 16.2% | 29 | 1 | 2 | 0 | 30 | 'slot is empty'=26; 'target does not accept this item type'=4 |
| luna | paused | 5369 | 19.3% | 0/4328 | 1038/1041 | 5476 | 32 | 0.6% | 30 | 0 | 0 | 2 | 30 | 'slot is empty'=30; 'target does not accept this item type'=2 |
| luna | replay | 3776 | 16.3% | 0/3153 | 617/623 | 4211 | 246 | 5.8% | 217 | 1 | 6 | 26 | 220 | 'slot is empty'=231; 'target does not accept this item type'=13; 'agent is on a route; must be in a zone t'=2 |
| nemotron | paused | 1641 | 6.8% | 0/1529 | 111/112 | 1848 | 202 | 10.9% | 112 | 104 | 26 | 54 | 144 | 'target does not accept this item type'=141; 'slot is empty'=49; ''=6 |
| nemotron | replay | 415 | 7.0% | 0/386 | 29/29 | 517 | 109 | 21.1% | 81 | 3 | 60 | 26 | 80 | 'target does not accept this item type'=74; 'slot is empty'=26; ''=4 |
| terra | injected | 539 | 27.5% | 0/387 | 148/152 | 925 | 40 | 4.3% | 38 | 0 | 2 | 2 | 37 | 'slot is empty'=35; 'target does not accept this item type'=3; 'agent is on a route; must be in a zone t'=2 |
| terra | paused | 5849 | 25.0% | 0/4384 | 1460/1465 | 6039 | 44 | 0.7% | 39 | 0 | 5 | 5 | 38 | 'slot is empty'=42; 'agent is on a route; must be in a zone t'=1; 'target does not accept this item type'=1 |
| terra | replay | 1661 | 20.3% | 0/1319 | 338/342 | 2818 | 123 | 4.4% | 112 | 0 | 6 | 9 | 111 | 'slot is empty'=110; 'target does not accept this item type'=9; 'agent is on a route; must be in a zone t'=4 |

Second pass (output location and state at failure):

| model | arm | process outputs located | output in lowest empty slot (spare existed) | output in input slot (spare existed) | other | output in input slot (no spare) | failed deposits | 'slot is empty' |   arg == last process input slot |   a processed good sat in another slot |   both |   process still running |   no good anywhere and no process running | 'does not accept this item type' |   arg slot held raw |   process still running |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 134 | 116/117 | 0/117 | 1 | 17/17 | 30 | 26 | 26 | 26 | 26 | 0 | 0 | 4 | 4 | 2 |
| luna | paused | 5367 | 4326/4327 | 0/4327 | 1 | 1040/1040 | 32 | 30 | 28 | 30 | 28 | 0 | 0 | 2 | 2 | 0 |
| luna | replay | 3739 | 3108/3118 | 0/3118 | 10 | 621/621 | 246 | 231 | 206 | 227 | 205 | 0 | 4 | 13 | 13 | 6 |
| nemotron | paused | 1640 | 1529/1529 | 0/1529 | 0 | 111/111 | 202 | 49 | 18 | 15 | 15 | 0 | 34 | 141 | 141 | 26 |
| nemotron | replay | 415 | 386/386 | 0/386 | 0 | 29/29 | 109 | 26 | 4 | 3 | 3 | 21 | 2 | 74 | 74 | 39 |
| terra | injected | 537 | 384/385 | 0/385 | 1 | 152/152 | 40 | 35 | 33 | 33 | 33 | 1 | 1 | 3 | 1 | 1 |
| terra | paused | 5848 | 4383/4383 | 0/4383 | 0 | 1465/1465 | 44 | 42 | 37 | 38 | 37 | 4 | 0 | 1 | 1 | 1 |
| terra | replay | 1658 | 1317/1317 | 0/1317 | 0 | 341/341 | 123 | 110 | 102 | 104 | 101 | 3 | 3 | 9 | 7 | 3 |

## Answer
The sim writes process output to the lowest-index empty slot whenever a spare slot exists (luna paused 4326/4327, terra paused 4383/4383, Nemotron 1529/1529) and only replaces the input slot when the inventory is full (100% of about 3,850 such cases), so an agent that processed slot 0 with slot 3 empty finds the good in slot 3. Of the luna/terra "slot is empty" deposit failures, 90-95% target exactly the last process input slot while the good sits in another slot (luna paused 28/30, luna replay 205/231, terra paused 37/42, terra replay 101/110, terra injected 33/35) and almost none are timing (process still running: 0-4 per arm), which confirms the readers' hypothesis that the model tracked the input slot; Nemotron's deposit failures are a different error (141 paused / 74 replay deposits of raw material, "target does not accept this item type", 26 and 39 of them while a process was still running).
