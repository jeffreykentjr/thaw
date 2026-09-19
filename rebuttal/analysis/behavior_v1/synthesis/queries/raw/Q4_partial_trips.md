# Q4: Why do controllers (luna in particular) return with fewer than four slots, and why is the fourth slot skipped?

## Question
Digest trip tables show many 1-3 slot trips. Readers asked whether the short trips were stock-limited (node depleted), energy-limited, runway-limited (a buffer about to empty), or discretionary, and specifically why luna leaves after three slots.

## Units it came from
Records raising it: 178 questions_for_raw_data entries and 45 instrument_concerns entries across 169 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-t1_luna_env/luna_FLOODR3_paused/s203_a1: Why did A1 target Z4 at t=10291 and t=13059 when node 11 in Z3 had regenerated (t=10951 regeneration for node 10; t=14354 node 11 to 5.9) - was node 11 shown as too depleted to fill four slots?
- [Q] seed-t1_luna_env/luna_THAW_paused/s202_a1: Was slot capacity actually available on every trip, or did agent energy (summaries mention energy ~21 to 56) cap gathers at 2 slots?
- [Q] seed-t1_luna_env/luna_THAW_paused/s202_a1: Did node 10 at Z3 actually run out (S.4 says quantity ~4), and could a 4-slot trip there have been served earlier before depletion?
- [Q] seed-t1_luna_env/luna_FLOODR3_replay_f3/s202_a1: Did node 11/node 12 supply actually permit four-slot trips after t=14330, or were the one-slot trips forced by depletion (E.56 node 8 depleted to 0.0 at t=16602)?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

A departure is a move_to(target_zone=0) dispatched while the agent's basis observation places it in a non-outpost zone. At each departure: filled slots in the basis inventory; agent energy; the quantity of the node last gathered (world block of the basis observation) and the can_gather list; each lane's buffer fraction from the row's buffer_snapshot; whether the basis still showed a gather in flight. Second pass: runway per lane = buffer / empirical drain per tick (median buffer decrease per tick between consecutive rows without a deposit; it matches the config drain_rate), need = travel ticks home (config geometry) + process_duration x slots; a departure is runway-forced when the minimum lane runway is below need + gather_duration + 10 ticks, i.e. one more gather would have cost an outage.

## Numbers
| model | arm | departures home | slots at departure 0..4 | partial (1-3) | node <5 units | can_gather empty (other) | energy <30 | a lane offline or <25% | gather still pending at basis | no visible constraint | share unconstrained | 3-slot departures | 3-slot unconstrained | median energy (partial) | median min lane % (partial) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 73 | 0:17 1:17 2:5 3:14 4:20 | 36 | 0 | 0 | 0 | 16 | 25 | 20 | 55.6% | 14 | 10 | 80 | 28 |
| luna | paused | 1765 | 0:14 1:211 2:284 3:269 4:987 | 764 | 301 | 0 | 29 | 219 | 71 | 297 | 38.9% | 269 | 136 | 79 | 40 |
| luna | replay | 1565 | 0:132 1:369 2:254 3:250 4:560 | 873 | 135 | 0 | 7 | 396 | 263 | 384 | 44.0% | 250 | 126 | 86 | 30 |
| nemotron | paused | 1393 | 0:118 1:961 2:90 3:111 4:113 | 1162 | 2 | 93 | 276 | 607 | 1 | 409 | 35.2% | 111 | 42 | 62 | 23 |
| nemotron | replay | 422 | 0:3 1:369 2:10 3:7 4:33 | 386 | 0 | 0 | 2 | 165 | 1 | 221 | 57.3% | 7 | 6 | 86 | 28 |
| terra | injected | 309 | 0:21 1:23 2:12 3:206 4:47 | 241 | 4 | 0 | 2 | 44 | 234 | 191 | 79.3% | 206 | 174 | 80 | 55 |
| terra | paused | 1747 | 0:9 1:66 2:132 3:275 4:1265 | 473 | 248 | 0 | 14 | 105 | 183 | 174 | 36.8% | 275 | 155 | 79 | 45 |
| terra | replay | 874 | 0:71 1:106 2:75 3:384 4:238 | 565 | 87 | 0 | 1 | 218 | 453 | 296 | 52.4% | 384 | 272 | 80 | 34 |

luna by condition family:

| model | family | arm | departures | slots 0..4 | partial | unconstrained | share |
|---|---|---|---|---|---|---|---|
| luna | LATSTRESS | injected | 73 | 0:17 1:17 2:5 3:14 4:20 | 36 | 20 | 55.6% |
| luna | LATSTRESS | paused | 511 | 0:3 1:105 2:143 3:94 4:166 | 342 | 148 | 43.3% |
| luna | LATSTRESS | replay | 572 | 0:110 1:237 2:111 3:63 4:51 | 411 | 195 | 47.4% |
| luna | econ | paused | 970 | 0:10 1:62 2:85 3:126 4:687 | 273 | 89 | 32.6% |
| luna | econ | replay | 721 | 0:16 1:97 2:113 3:133 4:362 | 343 | 150 | 43.7% |
| luna | env | paused | 284 | 0:1 1:44 2:56 3:49 4:134 | 149 | 60 | 40.3% |
| luna | env | replay | 272 | 0:6 1:35 2:30 3:54 4:147 | 119 | 39 | 32.8% |

Runway test (second pass):

| model | arm | departures | partial | runway-forced (min lane runway < return+process+gather+10) | share | cargo-lane forced | median min runway (partial) | median return+process need | median min runway (unforced) | median energy (unforced) | 3-slot | 3-slot forced | share | median min runway (3-slot unforced) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 73 | 36 | 11 | 30.6% | 3 | 217 | 23 | 285 | 80 | 14 | 1 | 7.1% | 240 |
| luna | paused | 1765 | 764 | 56 | 7.3% | 39 | 732 | 220 | 741 | 79 | 269 | 13 | 4.8% | 1225 |
| luna | replay | 1565 | 873 | 221 | 25.3% | 134 | 454 | 220 | 1050 | 86 | 250 | 35 | 14.0% | 1565 |
| nemotron | paused | 1393 | 1162 | 143 | 12.3% | 97 | 661 | 220 | 749 | 61 | 111 | 16 | 14.4% | 1672 |
| nemotron | replay | 422 | 386 | 91 | 23.6% | 80 | 373 | 26 | 483 | 86 | 7 | 1 | 14.3% | 379 |
| terra | injected | 309 | 241 | 14 | 5.8% | 5 | 516 | 30 | 521 | 79 | 206 | 5 | 2.4% | 529 |
| terra | paused | 1747 | 473 | 18 | 3.8% | 16 | 2205 | 280 | 2350 | 79 | 275 | 6 | 2.2% | 2624 |
| terra | replay | 874 | 565 | 90 | 15.9% | 47 | 542 | 30 | 625 | 80 | 384 | 30 | 7.8% | 594 |

luna by family, runway test:

| model | family | arm | departures | partial | runway-forced | share | 3-slot | 3-slot forced | median min runway (3-slot unforced) | median need | median energy (3-slot unforced) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | LATSTRESS | injected | 73 | 36 | 11 | 30.6% | 14 | 1 | 240 | 30 | 79 |
| luna | LATSTRESS | paused | 511 | 342 | 3 | 0.9% | 94 | 0 | 662 | 30 | 79 |
| luna | LATSTRESS | replay | 572 | 411 | 164 | 39.9% | 63 | 13 | 341 | 30 | 79 |
| luna | econ | paused | 970 | 273 | 30 | 11.0% | 126 | 8 | 2331 | 359 | 79 |
| luna | econ | replay | 721 | 343 | 35 | 10.2% | 133 | 18 | 2247 | 359 | 98 |
| luna | env | paused | 284 | 149 | 23 | 15.4% | 49 | 5 | 2143 | 359 | 79 |
| luna | env | replay | 272 | 119 | 22 | 18.5% | 54 | 4 | 1575 | 359 | 79 |

## Answer
Short trips are mostly not forced by the observable state: at luna's partial departures the median energy is 79-86, the node last gathered still holds 5 or more units in 60-85% of cases, and only 7% (paused) to 25% (replay) of them fail the runway test, while for 3-slot departures specifically the fourth slot is skipped with a median minimum-lane runway of 1,225 ticks (paused) against a need of about 220-360 ticks, energy about 79 and node stock intact (luna paused: 13 of 269 three-slot departures runway-forced, LATSTRESS paused 0 of 94). The visible constraints that do apply are node depletion (luna paused 301 of 764 partial departures, terra paused 248 of 473; Nemotron's 961 one-slot trips are its habit of one gather per visit, not depletion: 2 of 1,162) and, in latency arms, departures dispatched while the basis still showed a gather in flight (luna replay 263, terra replay 453), so the fourth-slot skip is a controller choice or count error rather than a resource, energy or runway constraint.
