# Q1: Are the digest's STALE-basis flags real, and do they matter (especially in paused arms)?

## Question
The digest marks a dispatch STALE when the model's last own observation of that agent (the basis) is older than the estimated end of the action that basis showed in flight. Readers asked whether the flags in paused arms can be real at all (the clock does not advance during inference there), whether stale dispatches failed or changed target selection, and whether the failures attributed to staleness are latency effects or model errors.

## Units it came from
Records raising it: 218 questions_for_raw_data entries and 387 instrument_concerns entries across 328 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s202_a1: Did the STALE arrival-bet flag at t=14690 (age=415) affect the correctness of the deposit that followed at t=14721?
- [Q] econ-probe-s5-luna-high/luna_E133B50_paused/s0_a1: What is the full breakdown of the 53/452 stale-basis dispatches referenced in E.1 beyond the two that failed?
- [Q] seed-dose_8b/terra_THAW_replay_f3/s203_a1: Which specific dispatches carried the STALE flag (step list is in the sidecar), and whether the three failed stale dispatches are the same as E.5/E.7/E.35.
- [Q] seed-dose_8b/terra_THAW_replay_f3/s204_a1: Per-dispatch STALE flags in the sidecar step list: how many of the 84 stale dispatches were the observe-then-act pattern versus genuine arrival bets, and did any change the commanded target?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

The digest rule was re-run unchanged (tools/experiments/behavior_digest.py analyze_llm_trace, stale_flags) and each flagged step was annotated with three extra facts from the same trace: (a) whether the model had, before the dispatch, received any observation whose team block lists this agent at a tick >= the estimated action end (the digest basis uses only own-agent observations; the team block is in every observation); (b) whether a wait_for or advance_ticks call by the model sits between the basis observation and the dispatch; (c) whether the dispatch failed (digest is_failure) and, in the second pass, the last_action_outcome.detail behind the failure. Failure rates of STALE and non-STALE dispatches are compared per model and arm group.

## Numbers
| model | arm | units | units with STALE | dispatches | STALE flags | STALE share | kind=ended | kind=arrival_bet | team block fresher than est_end | any obs fresher than est_end | own clock call between basis and dispatch | fail rate STALE | fail rate non-STALE | median age (ticks) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 11 | 11 | 711 | 262 | 36.8% | 193 | 69 | 69.8% | 69.8% | 0.0% | 17.2% | 0.9% | 42 |
| luna | paused | 54 | 54 | 20154 | 978 | 4.9% | 490 | 488 | 100.0% | 100.0% | 99.8% | 6.0% | 0.5% | 32 |
| luna | replay | 111 | 110 | 16995 | 2809 | 16.5% | 1961 | 848 | 62.5% | 62.5% | 0.0% | 12.5% | 0.6% | 29 |
| nemotron | paused | 66 | 43 | 10108 | 143 | 1.4% | 44 | 99 | 100.0% | 100.0% | 96.5% | 10.5% | 17.4% | 91 |
| nemotron | replay | 97 | 39 | 2826 | 131 | 4.6% | 73 | 58 | 53.4% | 53.4% | 0.0% | 7.6% | 7.1% | 42 |
| terra | injected | 13 | 13 | 3388 | 1571 | 46.4% | 1160 | 411 | 84.3% | 84.3% | 0.0% | 2.9% | 1.2% | 18 |
| terra | paused | 57 | 53 | 21722 | 1458 | 6.7% | 863 | 595 | 100.0% | 100.0% | 99.3% | 3.5% | 0.1% | 30 |
| terra | replay | 44 | 44 | 10273 | 3965 | 38.6% | 3000 | 965 | 80.1% | 80.1% | 0.0% | 3.6% | 0.8% | 26 |

Per kind:

| model | arm | kind | n | fail rate | team fresher | dispatch names |
|---|---|---|---|---|---|---|
| luna | injected | ended | 193 | 22.3% | 59.6% | [('gather', 91), ('deposit', 47), ('move_to', 44)] |
| luna | injected | arrival_bet | 69 | 2.9% | 98.6% | [('gather', 52), ('process', 16), ('deposit', 1)] |
| luna | paused | ended | 490 | 11.2% | 100.0% | [('gather', 275), ('move_to', 102), ('deposit', 102)] |
| luna | paused | arrival_bet | 488 | 0.8% | 100.0% | [('gather', 351), ('process', 137)] |
| luna | replay | ended | 1961 | 17.5% | 53.6% | [('gather', 939), ('move_to', 464), ('deposit', 411)] |
| luna | replay | arrival_bet | 848 | 0.7% | 83.0% | [('gather', 550), ('process', 291), ('deposit', 7)] |
| nemotron | paused | ended | 44 | 18.2% | 100.0% | [('move_to', 28), ('deposit', 7), ('gather', 5)] |
| nemotron | paused | arrival_bet | 99 | 7.1% | 100.0% | [('gather', 67), ('process', 32)] |
| nemotron | replay | ended | 73 | 13.7% | 38.4% | [('gather', 50), ('deposit', 8), ('move_to', 8)] |
| nemotron | replay | arrival_bet | 58 | 0.0% | 72.4% | [('gather', 34), ('process', 24)] |
| terra | injected | ended | 1160 | 3.7% | 86.6% | [('gather', 500), ('deposit', 378), ('move_to', 261)] |
| terra | injected | arrival_bet | 411 | 0.7% | 78.1% | [('gather', 205), ('process', 197), ('deposit', 9)] |
| terra | paused | ended | 863 | 5.6% | 100.0% | [('gather', 441), ('move_to', 211), ('deposit', 199)] |
| terra | paused | arrival_bet | 595 | 0.5% | 100.0% | [('gather', 302), ('process', 285), ('deposit', 8)] |
| terra | replay | ended | 3000 | 4.4% | 81.1% | [('gather', 1249), ('deposit', 1155), ('move_to', 571)] |
| terra | replay | arrival_bet | 965 | 0.9% | 77.0% | [('gather', 484), ('process', 474), ('deposit', 7)] |

Failure details behind STALE versus non-STALE failures (second pass):

| model | arm | failed STALE dispatches | details | failed non-STALE dispatches | details |
|---|---|---|---|---|---|
| luna | injected | 45 | 'slot is empty'=26; 'inventory full'=15; 'target does not accept this item type'=2; 'input slot does not contain a raw resource'=1 | 4 | 'input slot does not contain a raw resource'=2; 'target does not accept this item type'=2 |
| luna | paused | 59 | 'slot is empty'=30; 'inventory full'=24; 'agent is exhausted'=2; 'target does not accept this item type'=2 | 88 | 'agent is exhausted'=50; 'action changed'=14; 'route 3 became impassable during transit'=13; 'input slot does not contain a raw resource'=5 |
| luna | replay | 350 | 'slot is empty'=223; 'inventory full'=96; 'input slot does not contain a raw resource'=20; 'target changed'=4 | 84 | 'input slot does not contain a raw resource'=16; 'agent is exhausted'=16; 'target changed'=13; 'target does not accept this item type'=10 |
| nemotron | paused | 15 | 'agent is exhausted'=8; 'slot is empty'=2; 'tool_error'=2; 'input slot does not contain a raw resource'=1 | 1735 | 'agent is exhausted'=463; 'ok'=387; 'target changed'=147; 'target does not accept this item type'=143 |
| nemotron | replay | 10 | 'input slot does not contain a raw resource'=5; 'slot is empty'=3; 'target does not accept this item type'=2 | 190 | 'target does not accept this item type'=72; 'out of range: 94.9 > 10.0'=26; 'slot is empty'=23; 'input slot does not contain a raw resource'=13 |
| terra | injected | 46 | 'slot is empty'=32; 'inventory full'=8; 'no processing station found'=3; 'target does not accept this item type'=2 | 21 | 'agent is on a route; must be in a zone to gather'=11; 'slot is empty'=3; 'agent is exhausted'=2; 'action changed'=1 |
| terra | paused | 51 | 'slot is empty'=38; 'inventory full'=10; 'agent is exhausted'=3 | 30 | 'agent is exhausted'=14; 'slot is empty'=4; 'input slot does not contain a raw resource'=3; 'action changed'=3 |
| terra | replay | 141 | 'slot is empty'=101; 'inventory full'=24; 'no processing station found'=9; 'target does not accept this item type'=6 | 52 | 'agent is on a route; must be in a zone to gather'=20; 'target changed'=11; 'slot is empty'=9; 'target does not accept this item type'=3 |

## Answer
In paused arms every STALE flag (978 luna, 1458 terra, 143 Nemotron) sits after the model's own wait_for/advance_ticks call (99.8%, 99.3%, 96.5%) and after an observation whose team block already showed the agent past the flagged action (100%), so the basis age is the model's deliberate clock advance and the flag is a bookkeeping artifact of the basis definition (own-agent observations only), not a timing hazard; the failures it collects (luna paused: 30 slot-is-empty, 24 inventory-full) are the slot and count errors of Q3 and would look identical without the flag. In latency arms the age is real (median 26-42 ticks) and only 54-84% of flags have a fresher team block, but the failure mix is the same (slot is empty, inventory full), the arrival-bet kind almost never fails (0.5-2.9%), and non-STALE failure rates stay below 1.2% for luna/terra, so STALE explains where the errors cluster in time, not why they occur.
