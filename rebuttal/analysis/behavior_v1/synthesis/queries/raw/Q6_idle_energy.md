# Q6: Is idle time at the outpost energy regeneration or controller inaction?

## Question
Digests report 30-50% idle in many units. Readers asked whether the long outpost idles were the agent recharging energy (regen only happens at Z0) or the controller simply not issuing commands, and how much of the idle is latency-imposed.

## Units it came from
Records raising it: 168 questions_for_raw_data entries and 209 instrument_concerns entries across 226 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-dose_8b/terra_THAW_replay_f3/s204_a1: Whether A0's 2369-tick Z5 idle span (t=8864-11188) included any controller attempt to recall it to a live power node, or only observes.
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s0_a1: What was A1's exact energy trajectory before t=8377 exhaustion, and could earlier energy management have avoided the terminal stall?
- [Q] seed-t1_luna_env/luna_FLOODR3_paused/s201_a1: Why were gathers x1 rather than x4 - was slot capacity or agent energy the limiter (S.1 mentions energy ~35 and 'needs regeneration')?
- [Q] seed-t1_luna_env/luna_FLOODR3_paused/s202_a1: Why did A0 receive no gather dispatch at all between t=10164 and t=11854 despite being idle at Z0?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

An idle gap is the interval between the estimated end of an agent's last outpost action (deposit tick, or process start + process_duration) and the next move_to away from Z0 for that agent. Energy at the gap start is the agent energy in the observation returned by the deposit (or the first own observation within 2 ticks of the process end); ticks-to-full = (max_energy - energy) / energy_regen_rate (config [agents], per tick at the outpost); excess = gap - ticks-to-full. First pass also records energy at departure and whether the model made a clock call inside the gap (paused arms only). Gaps below 20 ticks are ignored.

## Numbers
First pass (energy at departure):

| model | arm | departures from Z0 | idle gaps >= threshold | share | median gap | energy >=95 at departure | share | energy 60-95 | energy <60 | share | gap contains a clock call (paused) | median gap (energy>=95) | median gap (energy<60) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 54 | 47 | 87.0% | 58 | 47 | 100.0% | 0 | 0 | 0.0% | 0.0% | 58 | n/a |
| luna | paused | 1663 | 928 | 55.8% | 256 | 711 | 76.6% | 190 | 27 | 2.9% | 100.0% | 381 | 73 |
| luna | replay | 1395 | 1019 | 73.0% | 66 | 870 | 85.4% | 133 | 16 | 1.6% | 0.0% | 72 | 29 |
| nemotron | paused | 1315 | 495 | 37.6% | 160 | 232 | 46.9% | 130 | 133 | 26.9% | 100.0% | 303 | 42 |
| nemotron | replay | 303 | 302 | 99.7% | 114 | 266 | 88.1% | 31 | 5 | 1.7% | 0.0% | 114 | 140 |
| terra | injected | 290 | 81 | 27.9% | 33 | 76 | 93.8% | 1 | 4 | 4.9% | 0.0% | 36 | 22 |
| terra | paused | 1652 | 1021 | 61.8% | 250 | 656 | 64.3% | 316 | 49 | 4.8% | 100.0% | 332 | 105 |
| terra | replay | 806 | 335 | 41.6% | 41 | 290 | 86.6% | 44 | 1 | 0.3% | 0.0% | 39 | 79 |

Second pass (energy at gap start and regeneration budget):

| model | arm | idle gaps >= 20t at Z0 | with energy at gap start known | median energy at gap start | median ticks to full energy | median gap | gap <= ticks-to-full (regen wait) | share | gap exceeds ticks-to-full by > 20t | share | median excess | total excess ticks | total gap ticks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 47 | 47 | 100 | 0 | 58 | 0 | 0.0% | 44 | 93.6% | 64 | 3463.0 | 3523 |
| luna | paused | 950 | 950 | 73 | 40 | 244 | 87 | 9.2% | 797 | 83.9% | 230 | 247431.45352761904 | 312397 |
| luna | replay | 1020 | 1020 | 100 | 0 | 67 | 121 | 11.9% | 853 | 83.6% | 73 | 107435.63690476191 | 125371 |
| nemotron | paused | 528 | 528 | 50 | 37 | 126 | 121 | 22.9% | 315 | 59.7% | 183 | 74615.2208120381 | 117476 |
| nemotron | replay | 302 | 302 | 100 | 0 | 114 | 17 | 5.6% | 279 | 92.4% | 112 | 60156.66407009524 | 66192 |
| terra | injected | 81 | 81 | 100 | 0 | 33 | 2 | 2.5% | 68 | 84.0% | 38 | 3270.2006666666666 | 3624 |
| terra | paused | 1034 | 1034 | 63 | 114 | 246 | 152 | 14.7% | 802 | 77.6% | 165 | 250586.26045285715 | 360287 |
| terra | replay | 335 | 335 | 100 | 0 | 41 | 31 | 9.3% | 283 | 84.5% | 38 | 19130.62479314286 | 24464 |

## Answer
Idle at the outpost is overwhelmingly not energy regeneration: agents start their idle gaps with a median energy of 63-73 (paused luna/terra) or already 100 (latency arms, where energy recovers during transit and the process wait), the gap exceeds the time needed to reach full energy by more than 20 ticks in 78-84% of luna/terra gaps and 60% of Nemotron paused gaps, and 79% of luna's and 70% of terra's total paused idle ticks are excess beyond full charge (247k of 312k, 251k of 360k). In paused arms every one of those gaps contains the model's own wait_for/advance_ticks call, so the idle is chosen (waiting for buffers to fall or for the other agent) rather than imposed, whereas in latency arms the gaps are short (median 40-70 ticks) and are the per-turn clock cost of observe-then-act.
