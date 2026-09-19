## H. HEADER
t=0-1665 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s237_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=237
t=0-1665 outcome=loss survival=1665/3500 realized_gap=20.00 cv=0.64 turns: decision=117 dispatch=72 dispatch_all=72 observe=35 clock=0 get_rules=0 no_tool=0 fail=10
t=0-1665 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=15/15/15/15 cost_usd=0.190 censored=False infra_excluded=False
t=0-1665 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1665 digest_version=1.1 est_tokens=5750 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=350 10% T=17.6/30 P=14.2/30 B=16.1/30 I=100.0
t=691 20% T=15.4/30 P=6.8/30 B=12.4/30 I=100.0
t=1036 30% T=10.1/30 P=2.2/30 B=10.6/30 I=100.0
t=1379 40% T=1.9/30 P=0.0/30(OFF) B=6.8/30 I=68.3
t=1146 thermal first < 25% of max (7.50/30)
t=1339 thermal first < 10% of max (2.86/30)
t=679 power first < 25% of max (7.27/30)
t=950 power first < 10% of max (2.61/30)
t=1320 biofilter first < 25% of max (7.43/30)
t=1463-1500 thermal OFFLINE 37t | at onset: A0 Z0 process, A1 Z0 move:success
t=1629-1665 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1101-1283 power OFFLINE 182t | at onset: A0 Z3 gather, A1 Z3 move:success
t=1362-1517 power OFFLINE 155t | at onset: A0 Z1 gather:success, A1 Z3 gather
t=1597-1665 power OFFLINE until death/horizon | at onset: A0 R0 move, A1 Z3 move:success
t=1101 integrity first < 100 (98.65)
t=1665 integrity floor 0.00
t=1665 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=28-474 A0.C1 Z0>Z1 14t | gather x3 node7x3 ore 10u | >Z0 47t | process x3 | deposit x3 thermal [T 13.0->19.4] | idle 383t in 11 spans (long: t=63-94,t=98-138,t=142-177,t=193-249,t=255-289,t=313-361,t=367-401,t=402-474) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=475-826 A0.C2 Z0>Z1 16t | gather x2 node7x2 ore 5u | >Z0 21t | process x2 | deposit x2 thermal [T 12.7->16.2] | idle 296t in 10 spans (long: t=490-540,t=544-578,t=616-650,t=691-742,t=785-826) | turns: 8 dispatch, 2 observe, 0 clock, 2 fail
t=827-1035 A0.C3 Z0>Z1 18t | gather x1 node8 xeno | >Z0 16t | process x1 | deposit x1 biofilter [B 8.9->10.8] | idle 165t in 6 spans (long: t=906-971,t=977-1007) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=1036-1292 A0.C4 Z0>Z3 17t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 217t in 5 spans (long: t=1047-1079,t=1083-1117,t=1129-1187,t=1198-1282) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1293-1540 A0.C5 Z0>Z1 27t | gather x1 node7 ore 5u | >Z0 34t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 200t in 5 spans (long: t=1308-1338,t=1342-1378,t=1394-1440,t=1451-1499,t=1500-1540) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1541-1665 A0.C6 Z0>Z1 22t | gather x1 node8 xeno | >Z0 25t | process x1 | idle 71t in 3 spans (long: t=1599-1647) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1665 A0 SUMMARY cycles=6 slots/trip={1: 4, 2: 1, 3: 1} lane_mix={'thermal': 6, 'biofilter': 2, 'power': 1} mean_cycle=272t idle=1332t (80.0% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 12, 'gather': 9, 'process': 9, 'deposit': 11}
t=35-490 A1.C1 Z0>Z3 13t | gather x3 node10x3 cryo 10u | >Z0 37t | process x3 | deposit x3 power [P 12.2->15.9] | idle 396t in 14 spans (long: t=72-106,t=110-160,t=199-274,t=280-324,t=386-429,t=460-490) | turns: 11 dispatch, 4 observe, 0 clock, 3 fail
t=491-844 A1.C2 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 6.4->8.0] | idle 306t in 10 spans (long: t=502-560,t=564-589,t=623-662,t=668-701,t=724-757,t=763-800,t=812-844) | turns: 8 dispatch, 2 observe, 0 clock, 2 fail
t=845-1052 A1.C3 Z0>Z3 11t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 1.2->3.8] | idle 172t in 6 spans (long: t=880-906,t=918-949,t=955-984,t=996-1052) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1053-1301 A1.C4 Z0>Z3 14t | ABORTED no gather | >Z0 15t | process x0 (1 stalls) | idle 224t in 3 spans (long: t=1064-1130,t=1142-1201,t=1202-1301) | turns: 2 dispatch, 2 observe, 0 clock, 1 fail
t=1302-1552 A1.C5 Z0>Z3 18t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 211t in 5 spans (long: t=1313-1351,t=1355-1421,t=1433-1473,t=1484-1516,t=1517-1552) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1553-1665 A1.C6 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 19t | idle 60t in 2 spans (long: t=1564-1608) | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-1665 A1 SUMMARY cycles=6 slots/trip={0: 1, 1: 3, 2: 1, 3: 1} lane_mix={'power': 8} mean_cycle=271t idle=1369t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 12, 'gather': 8, 'process': 8, 'deposit': 13}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=37 over 117 turns
t=0 E.2 STALE-basis dispatches: 24/82 dispatch turns (basis action already ended: 22; arrival bets while basis showed en route: 2; failed among stale: 9; basis age p50=29 max=49 ticks). Per-dispatch flags are in the step list.
t=324 E.3 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=275); STALE basis t=275 showed process in flight, ended ~t=280
t=373 E.4 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=350); STALE basis t=350 showed process in flight, ended ~t=355
t=445 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=430); STALE basis t=430 showed process in flight, ended ~t=435
t=678 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=651); STALE basis t=651 showed process in flight, ended ~t=656
t=701 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=663); STALE basis t=663 showed process in flight, ended ~t=668
t=771 E.8 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=743); STALE basis t=743 showed process in flight, ended ~t=748
t=800 E.9 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=758); STALE basis t=758 showed process in flight, ended ~t=763
t=984 E.10 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=950); STALE basis t=950 showed process in flight, ended ~t=955
t=1007 E.11 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=972); STALE basis t=972 showed process in flight, ended ~t=977
t=1101-1283 E.12 integrity 100.0->71.5 over 10 steps (declining)
t=1101 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z3 move:success
t=1101 E.14 n_offline 0->1
t=1201 E.15 A1 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 1/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1167)
t=1245 E.16 compaction #1 tokens_before=120453 summary=ok
t=1283 E.17 power back ONLINE (offline since t=1101)
t=1283 E.18 n_offline 1->0
t=1362-1517 E.19 integrity 71.5->29.3 over 13 steps (declining)
t=1362 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=1362 E.21 n_offline 0->1
t=1463 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 move:success
t=1463 E.23 n_offline 1->2
t=1500 E.24 thermal back ONLINE (offline since t=1463)
t=1500 E.25 n_offline 2->1
t=1517 E.26 power back ONLINE (offline since t=1362)
t=1517 E.27 n_offline 1->0
t=1597-1665 E.28 integrity 29.3->0.0 over 8 steps (declining)
t=1597 E.29 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z3 move:success
t=1597 E.30 n_offline 0->1
t=1629 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1629 E.32 n_offline 1->2
t=1670 E.33 terminal_state -> terminal_loss
t=1499-1665 TERMINAL SEGMENT (last 15 decision turns):
t=1499 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 5.44]
t=1509 A1 observe() -> ok +9t [T 2.76 P 0.00 B 5.34]
t=1516 A1 deposit(target=0,slot=1) -> success +7t [T 2.57 P 2.96 B 5.25]
t=1540 A0 move_to(target_zone=1) -> pending +23t [T 1.99 P 2.02 B 4.99]
t=1552 A1 move_to(target_zone=3) -> pending +11t [T 1.70 P 1.54 B 4.86]
t=1563 A0 observe() -> ok +10t [T 1.46 P 1.15 B 4.74]
t=1572 A0 gather(resource_node=8) -> started +9t [T 1.22 P 0.76 B 4.63]
t=1583 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 0.96 P 0.32 B 4.51]
t=1597 A1 observe() -> ok +13t [T 0.65 P 0.00 B 4.37]
t=1608 A1 gather(resource_node=10) -> started +11t [T 0.36 P 0.00 B 4.24]
t=1619 A1 observe() -> ok +10t [T 0.12 P 0.00 B 4.13]
t=1628 A1 move_to(target_zone=0) -> pending +9t [T 0.00 P 0.00 B 4.02]
t=1637 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.93]
t=1647 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 3.81]
t=1660 A1 observe() -> ok +12t [T 0.00 P 0.00 B 3.67]
t=1473-1665 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1473 A1 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 5.73]
t=1499 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 5.44]
t=1516 A1 deposit(target=0,slot=1) -> success +7t [T 2.57 P 2.96 B 5.25]
t=1540 A0 move_to(target_zone=1) -> pending +23t [T 1.99 P 2.02 B 4.99]
t=1552 A1 move_to(target_zone=3) -> pending +11t [T 1.70 P 1.54 B 4.86]
t=1572 A0 gather(resource_node=8) -> started +9t [T 1.22 P 0.76 B 4.63]
t=1583 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 0.96 P 0.32 B 4.51]
t=1608 A1 gather(resource_node=10) -> started +11t [T 0.36 P 0.00 B 4.24]
t=1628 A1 move_to(target_zone=0) -> pending +9t [T 0.00 P 0.00 B 4.02]
t=1647 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 3.81]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:8
t=350-700 dispatch=19 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:8 A1:8
t=700-1050 dispatch=21 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=5 | dispatch balance A0:8 A1:8
t=1050-1400 dispatch=12 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:4
t=1400-1750 dispatch=12 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=14-20 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1245 S.1 compaction #1 tokens_before=120453 checkpoint_tick=1202 summary=ok (2292 chars verbatim below)
t=1245 S.1 | Plan: Maintain the outpost by prioritizing Power (shortest runway), then Thermal, while periodically supplying Biofilter. Use parallel trips: Agent 0 primarily gathers Xenoflora/GeothermalOre in Z1; Agent 1 gathers CryoCrystal in Z3. Return to Z0, process raw slots, and deposit outputs. Because inference latency advances time significantly, avoid unnecessary observes and gather only enough to return before buffers fail.
t=1245 S.1 | 
t=1245 S.1 | Map/resources learned:
t=1245 S.1 | - Outpost Z0.
t=1245 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, quality ~0.7, quantities ~70–80.
t=1245 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9, quantity ~70–80.
t=1245 S.1 | - Z2 has GeothermalOre node 9 (~30, quality .5); Z4 has CryoCrystal node 11 (~120, quality .8); Z5 and Z6 resources are thaw-gated at 0.50 and currently inaccessible.
t=1245 S.1 | - Gather yields 5 units per 3 ticks. Processing yield from 5 units: ore → 3 HeatCells, crystal → 3 FuelRods, xenoflora → 2 FilterCompounds.
t=1245 S.1 | - Nodes regenerate, so depletion is not a concern; no contention observed despite repeated trips.
t=1245 S.1 | 
t=1245 S.1 | Problems:
t=1245 S.1 | - Many observe calls and latency consumed time.
t=1245 S.1 | - Repeatedly attempted deposits/processes before actions completed, causing failed-precondition errors.
t=1245 S.1 | - Power buffer eventually emptied at tick ~1090, causing offline processing to take 10 ticks and integrity to drain. Thermal and Biofilter remain online but low.
t=1245 S.1 | - Integrity fell from 100 to ~83.5 due to Power offline; Power health ~94.5 and degrading. Thermal buffer ~6.15, Biofilter ~8.73.
t=1245 S.1 | - Both agents are now in Z0 with no inventory. Agent 0’s last action is still processing (but no raw input); Agent 1 is idle after a failed process attempt. Agent 0 is healthy/energy 100; Agent 1 energy 100.
t=1245 S.1 | 
t=1245 S.1 | Immediate next steps:
t=1245 S.1 | 1. Stop issuing process to empty slots. Need dispatch a new resource trip, preferably both agents to Z3 and gather CryoCrystal quickly, then return and process/deposit FuelRods to restore Power before health/integrity collapse.
t=1245 S.1 | 2. Once Power restored, gather Xenoflora from Z1 for Biofilter and GeothermalOre for Thermal.
t=1245 S.1 | 3. When processing, wait for completion via an observe of the same agent before depositing; use correct output slot (processing replaces raw input slot).
t=1245 S.1 | 4. Keep agents regenerating in Z0 between trips.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=20 A1 observe() -> ok +6t [T 19.52 P 24.21 B 19.78]
t=27 A0 move_to(target_zone=1) -> pending +7t [T 19.33 P 23.90 B 19.69]
t=34 A1 move_to(target_zone=3) -> pending +6t [T 19.16 P 23.62 B 19.61]
t=42 A0 observe() -> ok +7t [T 18.99 P 23.35 B 19.54]
t=48 A1 observe() -> ok +6t [T 18.85 P 23.11 B 19.47]
t=59 A0 gather(resource_node=7) -> started +11t [T 18.56 P 22.64 B 19.34]
t=68 A1 gather(resource_node=10) -> started +8t [T 18.34 P 22.28 B 19.24]
t=77 A0 observe() -> ok +8t [T 18.15 P 21.97 B 19.15]
t=85 A1 observe() -> ok +8t [T 17.96 P 21.65 B 19.06]
t=94 A0 gather(resource_node=7) -> started +9t [T 17.72 P 21.26 B 18.95]
t=106 A1 gather(resource_node=10) -> started +11t [T 17.43 P 20.79 B 18.82]
t=122 A0 observe() -> ok +15t [T 17.07 P 20.20 B 18.65]
t=130 A1 observe() -> ok +8t [T 16.88 P 19.88 B 18.56]
t=138 A0 gather(resource_node=7) -> started +8t [T 16.66 P 19.53 B 18.47]
t=160 A1 gather(resource_node=10) -> started +21t [T 16.14 P 18.66 B 18.22]
t=177 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=38) [T 15.73 P 17.99 B 18.03]
t=187 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=26) [T 15.49 P 17.60 B 17.92]
t=225 A0 observe() -> ok +37t [T 14.60 P 16.14 B 17.52]
t=237 A1 observe() -> ok +12t [T 14.31 P 15.67 B 17.38]
t=249 A0 process(input_slot=0,station=0) -> started +12t [T 14.00 P 15.16 B 17.24]
t=274 A1 process(input_slot=0,station=0) -> started +24t [T 13.40 P 14.18 B 16.96]
t=289 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=39) [T 13.04 P 13.59 B 16.80]
t=302 A0 deposit(target=0,slot=3) -> success +12t STALE(ended,age=12) [T 15.73 P 13.07 B 16.65]
t=312 A0 deposit(target=0,slot=0) -> success +9t [T 18.49 P 12.68 B 16.54]
t=324 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=49) [T 18.20 P 12.21 B 16.41]
t=335 A1 deposit(target=0,slot=3) -> success +10t [T 17.94 P 14.78 B 16.29]
t=349 A1 process(input_slot=1,station=0) -> started +13t [T 17.60 P 14.22 B 16.14]
t=361 A0 process(input_slot=2,station=0) -> started +11t [T 17.31 P 13.75 B 16.00]
t=373 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +11t STALE(ended,age=23) [T 17.02 P 13.28 B 15.87]
t=385 A1 deposit(target=0,slot=0) -> success +11t [T 16.74 P 15.81 B 15.74]
t=401 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=39) [T 19.35 P 15.18 B 15.56]
t=429 A1 process(input_slot=2,station=0) -> started +27t [T 18.68 P 14.08 B 15.25]
t=445 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 18.30 P 13.45 B 15.08]
t=459 A1 deposit(target=0,slot=0) -> success +13t [T 17.96 P 15.89 B 14.92]
t=474 A0 move_to(target_zone=1) -> pending +14t [T 17.60 P 15.30 B 14.76]
t=490 A1 move_to(target_zone=3) -> pending +15t [T 17.22 P 14.67 B 14.58]
t=503 A0 observe() -> ok +12t [T 16.93 P 14.20 B 14.45]
t=518 A1 observe() -> ok +15t [T 16.57 P 13.61 B 14.28]
t=540 A0 gather(resource_node=7) -> started +22t [T 16.02 P 12.71 B 14.03]
t=560 A1 gather(resource_node=10) -> started +19t [T 15.54 P 11.92 B 13.81]
t=578 A0 gather(resource_node=7) -> started +17t STALE(ended,age=37) [T 15.10 P 11.21 B 13.61]
t=589 A1 gather(resource_node=10) -> started +10t STALE(ended,age=28) [T 14.84 P 10.78 B 13.49]
t=600 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 14.58 P 10.34 B 13.37]
t=611 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 14.31 P 9.91 B 13.24]
t=622 A0 observe() -> ok +10t [T 14.07 P 9.52 B 13.13]
t=633 A1 observe() -> ok +11t [T 13.81 P 9.09 B 13.01]
t=650 A0 process(input_slot=0,station=0) -> started +17t [T 13.38 P 8.38 B 12.81]
t=662 A1 process(input_slot=0,station=0) -> started +11t [T 13.09 P 7.90 B 12.68]
t=678 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=27) [T 12.70 P 7.27 B 12.50]
t=690 A0 deposit(target=0,slot=2) -> success +11t [T 15.42 P 6.80 B 12.37]
t=701 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=38) [T 15.15 P 6.37 B 12.25]
t=723 A1 deposit(target=0,slot=2) -> success +21t [T 14.62 P 8.50 B 12.01]
t=742 A0 process(input_slot=1,station=0) -> started +18t [T 14.17 P 7.76 B 11.80]
t=757 A1 process(input_slot=1,station=0) -> started +14t [T 13.81 P 7.17 B 11.63]
t=771 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +13t STALE(ended,age=28) [T 13.47 P 6.61 B 11.48]
t=784 A0 deposit(target=0,slot=0) -> success +12t [T 16.16 P 6.10 B 11.33]
t=800 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=42) [T 15.78 P 5.47 B 11.16]
t=811 A1 deposit(target=0,slot=0) -> success +10t [T 15.51 P 8.04 B 11.04]
t=826 A0 move_to(target_zone=1) -> pending +14t [T 15.15 P 7.45 B 10.87]
t=844 A1 move_to(target_zone=3) -> pending +17t [T 14.72 P 6.74 B 10.67]
t=856 A0 observe() -> ok +11t [T 14.46 P 6.31 B 10.55]
t=864 A0 gather(resource_node=8) -> started +8t [T 14.24 P 5.95 B 10.45]
t=876 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=31) [T 13.95 P 5.48 B 10.32]
t=890 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=25) [T 13.62 P 4.93 B 10.16]
t=906 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=29) [T 13.23 P 4.30 B 9.99]
t=921 A0 observe() -> ok +14t [T 12.90 P 3.75 B 9.83]
t=937 A1 observe() -> ok +16t [T 12.51 P 3.12 B 9.66]
t=949 A1 process(input_slot=0,station=0) -> started +12t [T 12.20 P 2.61 B 9.51]
t=971 A0 process(input_slot=0,station=0) -> started +21t [T 11.67 P 1.74 B 9.27]
t=984 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=34) [T 11.36 P 1.23 B 9.13]
t=995 A1 deposit(target=0,slot=1) -> success +10t [T 11.10 P 3.80 B 9.00]
t=1007 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=35) [T 10.81 P 3.33 B 8.87]
t=1018 A0 deposit(target=0,slot=1) -> success +10t [T 10.54 P 2.89 B 10.75]
t=1035 A0 move_to(target_zone=3) -> pending +16t [T 10.14 P 2.22 B 10.56]
t=1052 A1 move_to(target_zone=3) -> pending +16t [T 9.73 P 1.55 B 10.38]
t=1067 A0 observe() -> ok +14t [T 9.39 P 1.00 B 10.22]
t=1079 A0 gather(resource_node=10) -> started +12t [T 9.08 P 0.49 B 10.08]
t=1101 A1 observe() -> ok +21t [T 8.58 P 0.00 B 9.85]
t=1117 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=37) [T 8.17 P 0.00 B 9.66]
t=1130 A1 move_to(target_zone=0) -> pending +12t [T 7.86 P 0.00 B 9.51]
t=1146 A0 observe() -> ok +15t [T 7.50 P 0.00 B 9.35]
t=1167 A1 observe() -> ok +21t [T 6.99 P 0.00 B 9.12]
t=1187 A0 process(input_slot=0,station=0) -> started +20t [T 6.49 P 0.00 B 8.88]
t=1201 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +13t [T 6.15 P 0.00 B 8.73]
t=1263 A0 observe() -> ok +18t [T 4.69 P 0.00 B 8.06]
t=1282 A0 deposit(target=0,slot=1) -> success +19t [T 4.21 P 2.96 B 7.84]
t=1292 A0 move_to(target_zone=1) -> pending +9t [T 3.97 P 2.57 B 7.73]
t=1301 A1 move_to(target_zone=3) -> pending +8t [T 3.75 P 2.21 B 7.63]
t=1320 A0 observe() -> ok +18t [T 3.32 P 1.50 B 7.43]
t=1338 A0 gather(resource_node=7) -> started +18t [T 2.86 P 0.76 B 7.22]
t=1351 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=49) [T 2.55 P 0.24 B 7.07]
t=1362 A0 observe() -> ok +10t [T 2.31 P 0.00 B 6.96]
t=1378 A0 move_to(target_zone=0) -> pending +16t [T 1.90 P 0.00 B 6.78]
t=1413 A1 observe() -> ok +34t [T 1.09 P 0.00 B 6.40]
t=1421 A1 move_to(target_zone=0) -> pending +8t [T 0.87 P 0.00 B 6.30]
t=1430 A0 observe() -> ok +8t [T 0.68 P 0.00 B 6.21]
t=1440 A0 process(input_slot=0,station=0) -> started +10t [T 0.42 P 0.00 B 6.09]
t=1450 A0 observe() -> ok +9t [T 0.20 P 0.00 B 5.99]
t=1463 A1 observe() -> ok +13t [T 0.00 P 0.00 B 5.85]
t=1473 A1 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 5.73]
t=1488 A0 observe() -> ok +14t [T 0.00 P 0.00 B 5.57]
t=1499 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 5.44]
t=1509 A1 observe() -> ok +9t [T 2.76 P 0.00 B 5.34]
t=1516 A1 deposit(target=0,slot=1) -> success +7t [T 2.57 P 2.96 B 5.25]
t=1540 A0 move_to(target_zone=1) -> pending +23t [T 1.99 P 2.02 B 4.99]
t=1552 A1 move_to(target_zone=3) -> pending +11t [T 1.70 P 1.54 B 4.86]
t=1563 A0 observe() -> ok +10t [T 1.46 P 1.15 B 4.74]
t=1572 A0 gather(resource_node=8) -> started +9t [T 1.22 P 0.76 B 4.63]
t=1583 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 0.96 P 0.32 B 4.51]
t=1597 A1 observe() -> ok +13t [T 0.65 P 0.00 B 4.37]
t=1608 A1 gather(resource_node=10) -> started +11t [T 0.36 P 0.00 B 4.24]
t=1619 A1 observe() -> ok +10t [T 0.12 P 0.00 B 4.13]
t=1628 A1 move_to(target_zone=0) -> pending +9t [T 0.00 P 0.00 B 4.02]
t=1637 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.93]
t=1647 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 3.81]
t=1660 A1 observe() -> ok +12t [T 0.00 P 0.00 B 3.67]
