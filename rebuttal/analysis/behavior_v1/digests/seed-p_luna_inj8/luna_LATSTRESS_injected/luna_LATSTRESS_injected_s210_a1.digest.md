## H. HEADER
t=0-1657 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s210_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=210
t=0-1657 outcome=loss survival=1657/3500 realized_gap=20.59 cv=0.41 turns: decision=123 dispatch=79 dispatch_all=79 observe=44 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1657 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=15/15/15/15 cost_usd=0.200 censored=False infra_excluded=False
t=0-1657 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1657 digest_version=1.1 est_tokens=5518 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=347 10% T=17.7/30 P=17.3/30 B=16.2/30 I=100.0
t=699 20% T=9.2/30 P=3.5/30 B=16.3/30 I=100.0
t=1050 30% T=6.8/30 P=0.0/30(OFF) B=12.4/30 I=83.3
t=1393 40% T=1.6/30 P=0.0/30(OFF) B=8.6/30 I=54.7
t=908 thermal first < 25% of max (7.21/30)
t=1222 thermal first < 10% of max (2.67/30)
t=606 power first < 25% of max (7.15/30)
t=791 power first < 10% of max (2.87/30)
t=1499 biofilter first < 25% of max (7.45/30)
t=1459-1511 thermal OFFLINE 52t | at onset: A0 Z0 process:started, A1 Z0 process
t=1641-1657 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 process
t=870-932 power OFFLINE 62t | at onset: A0 Z1 gather, A1 Z0 process:started
t=1012-1126 power OFFLINE 114t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1222-1291 power OFFLINE 69t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1374-1490 power OFFLINE 116t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1570-1657 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 gather
t=870 integrity first < 100 (98.95)
t=1657 integrity floor 0.00
t=1657 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=35-333 A0.C1 Z0>Z1 19t | gather x2 node7x2 ore 5u | >Z0 30t | process x2 | deposit x2 thermal [T 14.6->18.7] | idle 245t in 8 spans (long: t=69-96,t=100-144,t=190-234,t=254-303,t=304-333) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=334-540 A0.C2 Z0>Z1 31t | gather x1 node8 xeno | >Z0 19t | process x1 | deposit x1 biofilter [B 14.9->16.7] | idle 164t in 5 spans (long: t=376-402,t=435-481,t=482-540) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=541-779 A0.C3 Z0>Z1 22t | gather x1 node7 ore | >Z0 20t | process x1 | deposit x1 thermal [T 8.2->10.7] | idle 196t in 5 spans (long: t=556-605,t=609-643,t=659-698,t=704-760) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=780-1158 A0.C4 Z0>Z1 39t | gather x1 node7 ore 5u | >Z0 14t | process x1 | deposit x1 thermal [T 5.7->8.3] | idle 336t in 5 spans (long: t=795-846,t=850-893,t=909-963,t=986-1158) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1159-1347 A0.C5 Z0>Z1 16t | gather x1 node7 ore | >Z0 14t | process x1 | deposit x1 thermal [T 0.7->3.5] | idle 141t in 5 spans (long: t=1194-1236,t=1281-1311,t=1312-1347) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1348-1543 A0.C6 Z0>Z1 16t | gather x1 node7 ore | >Z0 18t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 148t in 5 spans (long: t=1377-1423,t=1469-1510,t=1511-1543) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1544-1657 A0.C7 Z0>Z1 16t | gather x1 node7 ore | >Z0 15t | process x1 | idle 61t in 3 spans (long: t=1573-1611) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1657 A0 SUMMARY cycles=7 slots/trip={1: 6, 2: 1} lane_mix={'thermal': 7, 'biofilter': 1} mean_cycle=231t idle=1291t (77.9% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 14, 'gather': 8, 'process': 8, 'deposit': 7}
t=46-346 A1.C1 Z0>Z3 20t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x2 power [P 14.9->18.2] | idle 255t in 8 spans (long: t=81-127,t=166-210,t=216-266,t=284-324) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=347-527 A1.C2 Z0>Z1 18t | gather x1 node8 xeno | >Z0 15t | process x1 | deposit x1 biofilter [B 16.4->18.3] | idle 138t in 5 spans (long: t=362-390,t=458-516) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=528-770 A1.C3 Z0>Z3 13t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 3.0->5.1] | idle 208t in 5 spans (long: t=539-573,t=577-628,t=640-673,t=679-733,t=734-770) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=771-1011 A1.C4 Z0>Z3 20t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 201t in 5 spans (long: t=782-818,t=840-869,t=880-931,t=932-1011) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1012-1146 A1.C5 Z0>Z3 16t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 95t in 5 spans (long: t=1023-1049) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1147-1324 A1.C6 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 138t in 5 spans (long: t=1178-1221,t=1256-1290,t=1291-1324) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1325-1522 A1.C7 Z0>Z3 23t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 158t in 5 spans (long: t=1336-1363,t=1367-1412,t=1452-1489,t=1490-1522) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1523-1657 A1.C8 Z0>Z3 21t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | idle 76t in 3 spans (long: t=1534-1559,t=1563-1598) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1657 A1 SUMMARY cycles=8 slots/trip={1: 7, 2: 1} lane_mix={'power': 8, 'biofilter': 1} mean_cycle=200t idle=1269t (76.6% of survival; threshold 3t of loop 50t) turns={'observe': 26, 'move_to': 16, 'gather': 9, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=20 max=27 over 123 turns
t=0 E.2 STALE-basis dispatches: 24/79 dispatch turns (basis action already ended: 10; arrival bets while basis showed en route: 14; failed among stale: 0; basis age p50=29 max=49 ticks). Per-dispatch flags are in the step list.
t=870-932 E.3 integrity 100.0->89.8 over 5 steps (declining)
t=870 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 process:started
t=870 E.5 n_offline 0->1
t=932 E.6 power back ONLINE (offline since t=870)
t=932 E.7 n_offline 1->0
t=1012-1126 E.8 integrity 89.8->72.1 over 10 steps (declining)
t=1012 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1012 E.10 n_offline 0->1
t=1126 E.11 power back ONLINE (offline since t=1012)
t=1126 E.12 n_offline 1->0
t=1136 E.13 compaction #1 tokens_before=121042 summary=ok
t=1222-1291 E.14 integrity 72.1->58.7 over 7 steps (declining)
t=1222 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1222 E.16 n_offline 0->1
t=1291 E.17 power back ONLINE (offline since t=1222)
t=1291 E.18 n_offline 1->0
t=1374-1511 E.19 integrity 58.7->23.1 over 10 steps (declining)
t=1374 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1374 E.21 n_offline 0->1
t=1459 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=1459 E.23 n_offline 1->2
t=1490 E.24 power back ONLINE (offline since t=1374)
t=1490 E.25 n_offline 2->1
t=1511 E.26 thermal back ONLINE (offline since t=1459)
t=1511 E.27 n_offline 1->0
t=1570-1657 E.28 integrity 23.1->0.0 over 8 steps (declining)
t=1570 E.29 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1570 E.30 n_offline 0->1
t=1641 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=1641 E.32 n_offline 1->2
t=1659 E.33 terminal_state -> terminal_loss
t=1458-1657 TERMINAL SEGMENT (last 15 decision turns):
t=1458 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 7.89]
t=1474 A1 observe() -> ok +15t [T 0.00 P 0.00 B 7.73]
t=1489 A1 deposit(target=0,slot=1) -> success +15t [T 0.00 P 2.96 B 7.55]
t=1499 A0 observe() -> ok +9t [T 0.00 P 2.61 B 7.45]
t=1510 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 2.13 B 7.32]
t=1522 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 1.66 B 7.19]
t=1543 A0 move_to(target_zone=1) -> pending +20t [T 2.18 P 0.84 B 6.95]
t=1559 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=36) [T 1.80 P 0.21 B 6.78]
t=1569 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=25) [T 1.56 P 0.00 B 6.67]
t=1583 A1 observe() -> ok +13t [T 1.25 P 0.00 B 6.52]
t=1598 A1 move_to(target_zone=0) -> pending +15t [T 0.86 P 0.00 B 6.35]
t=1611 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=41) [T 0.55 P 0.00 B 6.20]
t=1626 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.19 P 0.00 B 6.04]
t=1640 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 5.88]
t=1652 A1 observe() -> ok +11t [T 0.00 P 0.00 B 5.76]
t=1489-1657 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1489 A1 deposit(target=0,slot=1) -> success +15t [T 0.00 P 2.96 B 7.55]
t=1510 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 2.13 B 7.32]
t=1522 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 1.66 B 7.19]
t=1543 A0 move_to(target_zone=1) -> pending +20t [T 2.18 P 0.84 B 6.95]
t=1559 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=36) [T 1.80 P 0.21 B 6.78]
t=1569 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=25) [T 1.56 P 0.00 B 6.67]
t=1598 A1 move_to(target_zone=0) -> pending +15t [T 0.86 P 0.00 B 6.35]
t=1611 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=41) [T 0.55 P 0.00 B 6.20]
t=1626 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.19 P 0.00 B 6.04]
t=1640 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 5.88]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=350-700 dispatch=16 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:8
t=700-1050 dispatch=14 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=1050-1400 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:10
t=1400-1750 dispatch=14 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=14-21 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1136 S.1 compaction #1 tokens_before=121042 checkpoint_tick=1126 summary=ok (2208 chars verbatim below)
t=1136 S.1 | Plan: maintain all three outpost buffers through repeated gather → return → process → deposit loops. Power is the shortest runway and has already gone offline once; prioritize CryoCrystal/FuelRod recovery, then thermal HeatCells, then biofilter FilterCompound. Keep agents parallelized and return with one or two full slots due to travel distance.
t=1136 S.1 | 
t=1136 S.1 | Map/resources learned:
t=1136 S.1 | - Outpost Z0 has no resources or gather targets.
t=1136 S.1 | - Z1 (R0, 134.2 units from Z0): GeothermalOre node 7, XenofloraSample node 8, both always accessible, roughly 70–80 units and quality ~0.7, ample regeneration.
t=1136 S.1 | - Z3 (R3, 94.9 units from Z0): CryoCrystal node 10, always accessible, roughly 75–80 units and quality ~0.9.
t=1136 S.1 | - Z2 node 9 is lower-quality ore (~0.5); Z4 node 11 is crystal (~0.8); Z5 nodes 12/13 and Z6 node 14 are thaw-gated at 0.5 and currently inaccessible.
t=1136 S.1 | - Routes are all traversable frozen terrain. Movement is long but reliable; agents cannot gather/process while on route.
t=1136 S.1 | 
t=1136 S.1 | Agent roles:
t=1136 S.1 | - Agent 0 has generally handled Z1 ore for HeatCells and xenoflora for FilterCompound. Current inventory empty, in Z0, idle after depositing; last action was deposit.
t=1136 S.1 | - Agent 1 has generally handled Z3 crystals for FuelRods. Current inventory empty, in Z0, idle after depositing; last action was deposit.
t=1136 S.1 | Both agents are clean, energy near 100, and can be dispatched immediately.
t=1136 S.1 | 
t=1136 S.1 | Recent subsystem state at tick 1126:
t=1136 S.1 | - Integrity 72.10, still okay but lost ~28 integrity during the power-offline period.
t=1136 S.1 | - Thermal buffer 4.98/30, online but critical.
t=1136 S.1 | - Power buffer 2.96/30, online again but critical; health ~90.7.
t=1136 S.1 | - Biofilter buffer 11.57/30, online but low.
t=1136 S.1 | Power previously hit zero, causing ~260 ticks of offline cascade and integrity drain; processing doubled to 10 ticks while offline. Deposit of 3 FuelRods restored power online. Thermal and biofilter have not reached zero.
t=1136 S.1 | 
t=1136 S.1 | Next action: dispatch Agent 1 to Z3 for another CryoCrystal load (power priority), and Agent 0 to Z1 for ore (thermal). Gather one or two slots, return, process (expect normal 5 ticks while power remains online), and deposit immediately. Avoid idle observes except to confirm route completion; use the other agent while one is moving or processing.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=21 A1 observe() -> ok +7t [T 19.50 P 24.17 B 19.77]
t=34 A0 move_to(target_zone=1) -> pending +13t [T 19.16 P 23.62 B 19.61]
t=45 A1 move_to(target_zone=3) -> pending +10t [T 18.90 P 23.19 B 19.49]
t=54 A0 observe() -> ok +8t [T 18.70 P 22.87 B 19.40]
t=65 A0 gather(resource_node=7) -> started +11t [T 18.42 P 22.40 B 19.27]
t=77 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=31) [T 18.13 P 21.93 B 19.14]
t=86 A0 observe() -> ok +8t [T 17.94 P 21.62 B 19.05]
t=96 A0 gather(resource_node=7) -> started +10t [T 17.67 P 21.18 B 18.93]
t=106 A1 observe() -> ok +9t [T 17.46 P 20.83 B 18.83]
t=127 A1 gather(resource_node=10) -> started +21t [T 16.93 P 19.96 B 18.59]
t=144 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=47) [T 16.52 P 19.29 B 18.40]
t=154 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=26) [T 16.28 P 18.90 B 18.29]
t=175 A0 observe() -> ok +20t [T 15.80 P 18.11 B 18.07]
t=184 A0 process(input_slot=0,station=0) -> started +9t [T 15.56 P 17.72 B 17.96]
t=200 A1 observe() -> ok +15t [T 15.20 P 17.13 B 17.79]
t=210 A1 process(input_slot=0,station=0) -> started +10t [T 14.94 P 16.70 B 17.67]
t=225 A0 observe() -> ok +14t [T 14.60 P 16.14 B 17.52]
t=234 A0 deposit(target=0,slot=2) -> success +9t [T 17.36 P 15.75 B 17.41]
t=248 A0 process(input_slot=1,station=0) -> started +13t [T 17.02 P 15.20 B 17.25]
t=257 A1 observe() -> ok +8t [T 16.83 P 14.88 B 17.16]
t=266 A1 deposit(target=0,slot=2) -> success +9t [T 16.59 P 17.49 B 17.05]
t=278 A1 process(input_slot=1,station=0) -> started +11t [T 16.30 P 17.02 B 16.92]
t=290 A0 observe() -> ok +11t [T 16.04 P 16.59 B 16.80]
t=303 A0 deposit(target=0,slot=0) -> success +13t [T 18.70 P 16.03 B 16.64]
t=312 A1 observe() -> ok +8t [T 18.51 P 15.72 B 16.56]
t=324 A1 deposit(target=0,slot=0) -> success +12t [T 18.20 P 18.21 B 16.41]
t=333 A0 move_to(target_zone=1) -> pending +8t [T 17.98 P 17.85 B 16.31]
t=346 A1 move_to(target_zone=1) -> pending +12t [T 17.67 P 17.34 B 16.17]
t=365 A0 observe() -> ok +18t [T 17.24 P 16.63 B 15.97]
t=372 A0 gather(resource_node=8) -> started +7t [T 17.05 P 16.32 B 15.88]
t=390 A1 gather(resource_node=8) -> started +17t STALE(arrival_bet,age=43) [T 16.62 P 15.61 B 15.68]
t=402 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=29) [T 16.33 P 15.14 B 15.55]
t=414 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 16.04 P 14.67 B 15.42]
t=422 A0 observe() -> ok +7t [T 15.87 P 14.39 B 15.34]
t=429 A0 process(input_slot=0,station=0) -> started +7t [T 15.68 P 14.08 B 15.25]
t=441 A1 observe() -> ok +11t [T 15.42 P 13.64 B 15.13]
t=452 A1 process(input_slot=0,station=0) -> started +11t [T 15.13 P 13.17 B 15.00]
t=464 A0 observe() -> ok +11t [T 14.86 P 12.74 B 14.88]
t=481 A0 deposit(target=0,slot=1) -> success +17t [T 14.43 P 12.03 B 16.68]
t=503 A1 observe() -> ok +21t [T 13.93 P 11.20 B 16.45]
t=516 A1 deposit(target=0,slot=1) -> success +13t [T 13.59 P 10.65 B 18.29]
t=527 A1 move_to(target_zone=3) -> pending +10t [T 13.33 P 10.22 B 18.17]
t=540 A0 move_to(target_zone=1) -> pending +12t [T 13.02 P 9.71 B 18.03]
t=563 A1 observe() -> ok +22t [T 12.49 P 8.84 B 17.78]
t=573 A1 gather(resource_node=10) -> started +10t [T 12.22 P 8.41 B 17.66]
t=583 A0 observe() -> ok +9t [T 12.01 P 8.05 B 17.56]
t=605 A0 gather(resource_node=7) -> started +22t [T 11.46 P 7.15 B 17.31]
t=615 A1 observe() -> ok +9t [T 11.24 P 6.79 B 17.21]
t=628 A1 move_to(target_zone=0) -> pending +13t [T 10.90 P 6.24 B 17.06]
t=643 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=37) [T 10.54 P 5.65 B 16.89]
t=664 A1 observe() -> ok +20t [T 10.06 P 4.86 B 16.67]
t=673 A1 process(input_slot=0,station=0) -> started +9t [T 9.82 P 4.47 B 16.56]
t=688 A0 observe() -> ok +14t [T 9.49 P 3.92 B 16.40]
t=698 A0 process(input_slot=0,station=0) -> started +10t [T 9.22 P 3.49 B 16.28]
t=711 A1 observe() -> ok +12t [T 8.94 P 3.02 B 16.15]
t=733 A1 deposit(target=0,slot=1) -> success +22t [T 8.38 P 5.11 B 15.90]
t=743 A0 observe() -> ok +9t [T 8.17 P 4.76 B 15.80]
t=760 A0 deposit(target=0,slot=1) -> success +17t [T 10.74 P 4.05 B 15.60]
t=770 A1 move_to(target_zone=3) -> pending +9t [T 10.50 P 3.65 B 15.49]
t=779 A0 move_to(target_zone=1) -> pending +8t [T 10.28 P 3.30 B 15.39]
t=791 A1 observe() -> ok +11t [T 10.02 P 2.87 B 15.27]
t=818 A1 gather(resource_node=10) -> started +27t [T 9.34 P 1.76 B 14.96]
t=828 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 9.10 P 1.37 B 14.85]
t=838 A0 observe() -> ok +9t [T 8.89 P 1.02 B 14.75]
t=846 A0 gather(resource_node=7) -> started +8t [T 8.67 P 0.66 B 14.65]
t=860 A1 observe() -> ok +13t [T 8.36 P 0.15 B 14.51]
t=869 A1 process(input_slot=0,station=0) -> started +9t [T 8.12 P 0.00 B 14.40]
t=882 A0 observe() -> ok +12t [T 7.83 P 0.00 B 14.26]
t=893 A0 move_to(target_zone=0) -> pending +11t [T 7.54 P 0.00 B 14.13]
t=908 A1 observe() -> ok +14t [T 7.21 P 0.00 B 13.98]
t=931 A1 deposit(target=0,slot=1) -> success +23t [T 6.63 P 2.96 B 13.71]
t=946 A0 observe() -> ok +14t [T 6.30 P 2.41 B 13.56]
t=963 A0 process(input_slot=0,station=0) -> started +17t [T 5.86 P 1.70 B 13.36]
t=971 A0 observe() -> ok +7t [T 5.70 P 1.43 B 13.28]
t=985 A0 deposit(target=0,slot=1) -> success +14t [T 8.34 P 0.84 B 13.11]
t=1011 A1 move_to(target_zone=3) -> pending +25t [T 7.71 P 0.00 B 12.83]
t=1020 A1 observe() -> ok +8t [T 7.52 P 0.00 B 12.74]
t=1028 A1 observe() -> ok +8t [T 7.33 P 0.00 B 12.65]
t=1049 A1 gather(resource_node=10) -> started +21t [T 6.80 P 0.00 B 12.41]
t=1064 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 6.44 P 0.00 B 12.24]
t=1076 A1 observe() -> ok +11t [T 6.18 P 0.00 B 12.12]
t=1098 A1 process(input_slot=0,station=0) -> started +22t [T 5.62 P 0.00 B 11.87]
t=1109 A1 observe() -> ok +10t [T 5.38 P 0.00 B 11.76]
t=1118 A1 observe() -> ok +9t [T 5.17 P 0.00 B 11.66]
t=1125 A1 deposit(target=0,slot=1) -> success +7t [T 4.98 P 2.96 B 11.57]
t=1146 A1 move_to(target_zone=3) -> pending +10t [T 4.47 P 2.13 B 11.34]
t=1158 A0 move_to(target_zone=1) -> pending +11t [T 4.18 P 1.66 B 11.20]
t=1174 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=27) [T 3.80 P 1.03 B 11.03]
t=1190 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=31) [T 3.42 P 0.40 B 10.85]
t=1200 A1 observe() -> ok +9t [T 3.20 P 0.05 B 10.75]
t=1221 A1 move_to(target_zone=0) -> pending +21t [T 2.67 P 0.00 B 10.51]
t=1236 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=45) [T 2.31 P 0.00 B 10.34]
t=1245 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=23) [T 2.10 P 0.00 B 10.24]
t=1251 A1 observe() -> ok +5t [T 1.98 P 0.00 B 10.19]
t=1270 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=33) [T 1.50 P 0.00 B 9.97]
t=1278 A1 observe() -> ok +7t [T 1.33 P 0.00 B 9.89]
t=1290 A1 deposit(target=0,slot=1) -> success +12t [T 1.02 P 2.96 B 9.75]
t=1303 A0 observe() -> ok +12t [T 0.73 P 2.49 B 9.62]
t=1311 A0 deposit(target=0,slot=1) -> success +8t [T 3.51 P 2.13 B 9.52]
t=1324 A1 move_to(target_zone=3) -> pending +12t [T 3.20 P 1.62 B 9.37]
t=1347 A0 move_to(target_zone=1) -> pending +22t [T 2.65 P 0.72 B 9.12]
t=1363 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=38) [T 2.26 P 0.09 B 8.94]
t=1373 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=25) [T 2.02 P 0.00 B 8.83]
t=1393 A1 observe() -> ok +19t [T 1.57 P 0.00 B 8.62]
t=1412 A1 move_to(target_zone=0) -> pending +19t [T 1.09 P 0.00 B 8.40]
t=1423 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=49) [T 0.82 P 0.00 B 8.28]
t=1441 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=28) [T 0.39 P 0.00 B 8.08]
t=1458 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 7.89]
t=1474 A1 observe() -> ok +15t [T 0.00 P 0.00 B 7.73]
t=1489 A1 deposit(target=0,slot=1) -> success +15t [T 0.00 P 2.96 B 7.55]
t=1499 A0 observe() -> ok +9t [T 0.00 P 2.61 B 7.45]
t=1510 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 2.13 B 7.32]
t=1522 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 1.66 B 7.19]
t=1543 A0 move_to(target_zone=1) -> pending +20t [T 2.18 P 0.84 B 6.95]
t=1559 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=36) [T 1.80 P 0.21 B 6.78]
t=1569 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=25) [T 1.56 P 0.00 B 6.67]
t=1583 A1 observe() -> ok +13t [T 1.25 P 0.00 B 6.52]
t=1598 A1 move_to(target_zone=0) -> pending +15t [T 0.86 P 0.00 B 6.35]
t=1611 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=41) [T 0.55 P 0.00 B 6.20]
t=1626 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.19 P 0.00 B 6.04]
t=1640 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 5.88]
t=1652 A1 observe() -> ok +11t [T 0.00 P 0.00 B 5.76]
