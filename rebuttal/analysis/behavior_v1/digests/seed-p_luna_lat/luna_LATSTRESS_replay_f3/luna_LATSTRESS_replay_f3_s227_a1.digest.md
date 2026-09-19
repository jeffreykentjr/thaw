## H. HEADER
t=0-1758 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s227_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=227
t=0-1758 outcome=loss survival=1758/3500 realized_gap=22.29 cv=0.58 turns: decision=128 dispatch=76 dispatch_all=76 observe=50 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1758 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=17/17/17/17 cost_usd=0.209 censored=False infra_excluded=False
t=0-1758 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1758 digest_version=1.1 est_tokens=5342 compressed=none warnings=0

## M. BUFFER MILESTONES
t=17 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=343 10% T=14.8/30 P=14.5/30 B=16.2/30 I=100.0
t=700 20% T=12.2/30 P=6.4/30 B=14.3/30 I=100.0
t=1046 30% T=8.9/30 P=0.0/30(OFF) B=10.5/30 I=84.1
t=1393 40% T=3.6/30 P=1.9/30 B=6.6/30 I=47.5
t=1749 50% T=0.0/30(OFF) P=0.0/30(OFF) B=4.7/30 I=4.8
t=1112 thermal first < 25% of max (7.31/30)
t=1301 thermal first < 10% of max (2.78/30)
t=604 power first < 25% of max (7.23/30)
t=869 power first < 10% of max (2.80/30)
t=1319 biofilter first < 25% of max (7.44/30)
t=1676-1758 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.80 move:pending, A1 Z0 deposit
t=948-1112 power OFFLINE 164t | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1225-1367 power OFFLINE 142t | at onset: A0 Z1 move:success, A1 Z3 move
t=1526-1651 power OFFLINE 125t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1735-1758 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z3 move
t=948 integrity first < 100 (98.80)
t=1758 integrity floor 0.00
t=1758 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=33-452 A0.C1 Z0>Z1 19t | gather x3 node7x2 node8 ore/xeno 15u | >Z0 19t | process x3 | deposit x2 thermal [T 14.4->17.2] deposit x1 biofilter [B 15.2->17.1] | idle 355t in 11 spans (long: t=66-91,t=95-121,t=125-176,t=264-366,t=381-441) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=453-811 A0.C2 Z0>Z1 29t | gather x2 node7x2 ore 10u | >Z0 21t | process x2 (1 stalls) | deposit x2 thermal [T 10.6->13.9] | idle 304t in 9 spans (long: t=468-498,t=502-531,t=535-561,t=577-603,t=609-661,t=662-699,t=705-753,t=754-785,t=786-811) | turns: 8 dispatch, 6 observe, 0 clock, 1 fail
t=812-1138 A0.C3 Z0>Z2 13t | gather x1 node9 ore 5u | >Z0 37t | process x1 | deposit x1 thermal [T 7.8->9.3] | idle 291t in 5 spans (long: t=849-894,t=904-973,t=984-1028,t=1029-1138) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1139-1434 A0.C4 Z0>Z1 25t | gather x2 node7x2 ore 5u | >Z0 20t | process x2 | deposit x2 thermal [T 1.9->6.3] | idle 237t in 8 spans (long: t=1154-1236,t=1320-1347,t=1348-1375,t=1403-1434) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1435-1664 A0.C5 Z0>Z1 25t | gather x1 node8 xeno | >Z0 14t | process x1 | deposit x1 biofilter [B 4.3->6.1] | idle 182t in 5 spans (long: t=1450-1493,t=1497-1525,t=1576-1616,t=1617-1664) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1665-1758 A0.C6 Z0>Z1 21t | gather x1 node7 ore | >Z0 14t | process x1 | idle 48t in 3 spans | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1758 A0 SUMMARY cycles=6 slots/trip={1: 3, 2: 2, 3: 1} lane_mix={'thermal': 8, 'biofilter': 2} mean_cycle=287t idle=1417t (80.6% of survival; threshold 3t of loop 50t) turns={'observe': 30, 'move_to': 12, 'gather': 10, 'process': 11, 'deposit': 9}
t=44-461 A1.C1 Z0>Z3 19t | gather x2 node10x2 cryo 10u | >Z0 19t | process x2 | deposit x2 power [P 14.3->14.4] | idle 372t in 8 spans (long: t=75-133,t=137-195,t=231-281,t=282-331,t=337-422,t=423-461) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=462-824 A1.C2 Z0>Z3 20t | gather x2 node10x2 cryo 10u | >Z0 10t | process x2 (1 stalls) | deposit x2 power [P 4.5->6.5] | idle 316t in 9 spans (long: t=473-510,t=514-540,t=544-582,t=594-628,t=634-684,t=685-729,t=735-773,t=799-824) | turns: 8 dispatch, 4 observe, 0 clock, 1 fail
t=825-1163 A1.C3 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 299t in 5 spans (long: t=836-868,t=872-947,t=959-1065,t=1076-1111,t=1112-1163) | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=1164-1442 A1.C4 Z0>Z3 20t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 0.0->3.8] | idle 228t in 8 spans (long: t=1175-1244,t=1329-1366,t=1390-1422) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1443-1724 A1.C5 Z0>Z3 17t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 242t in 5 spans (long: t=1454-1515,t=1551-1594,t=1605-1650,t=1651-1724) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1725-1758 A1.C6 Z0>Z3 10t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1758 A1 SUMMARY cycles=6 slots/trip={0: 1, 1: 2, 2: 3} lane_mix={'power': 8} mean_cycle=285t idle=1457t (82.9% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 11, 'gather': 8, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=20 max=49 over 128 turns
t=0 E.2 STALE-basis dispatches: 14/78 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 6; failed among stale: 0; basis age p50=27 max=80 ticks). Per-dispatch flags are in the step list.
t=785 E.3 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=754)
t=798 E.4 A1 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=774)
t=948-1112 E.5 integrity 100.0->74.3 over 12 steps (declining)
t=948 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=948 E.7 n_offline 0->1
t=1112 E.8 power back ONLINE (offline since t=948)
t=1112 E.9 n_offline 1->0
t=1225-1367 E.10 integrity 74.3->47.5 over 15 steps (declining)
t=1225 E.11 compaction #1 tokens_before=120305 summary=ok
t=1225 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1237 E.13 n_offline 0->1
t=1367 E.14 power back ONLINE (offline since t=1225)
t=1367 E.15 n_offline 1->0
t=1526-1651 E.16 integrity 47.5->27.7 over 10 steps (declining)
t=1526 E.17 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1526 E.18 n_offline 0->1
t=1651 E.19 power back ONLINE (offline since t=1526)
t=1651 E.20 n_offline 1->0
t=1676-1758 E.21 integrity 27.7->0.0 over 8 steps (declining)
t=1676 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.80 move:pending, A1 Z0 deposit
t=1676 E.23 n_offline 0->1
t=1735 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z3 move
t=1735 E.25 n_offline 1->2
t=1758 E.26 terminal_state -> terminal_loss
t=1565-1758 TERMINAL SEGMENT (last 15 decision turns):
t=1565 A0 process(input_slot=0,station=0) -> started +10t [T 2.42 P 0.00 B 4.71]
t=1575 A1 observe() -> ok +9t [T 2.20 P 0.00 B 4.61]
t=1594 A1 process(input_slot=0,station=0) -> started +19t [T 1.72 P 0.00 B 4.39]
t=1606 A0 observe() -> ok +11t [T 1.46 P 0.00 B 4.27]
t=1616 A0 deposit(target=0,slot=1) -> success +10t [T 1.19 P 0.00 B 6.15]
t=1626 A1 observe() -> ok +9t [T 0.98 P 0.00 B 6.05]
t=1650 A1 deposit(target=0,slot=1) -> success +24t [T 0.38 P 2.96 B 5.77]
t=1664 A0 move_to(target_zone=1) -> pending +13t [T 0.04 P 2.41 B 5.62]
t=1676 A0 observe() -> ok +11t [T 0.00 P 1.98 B 5.50]
t=1686 A0 observe() -> ok +10t [T 0.00 P 1.58 B 5.39]
t=1694 A0 gather(resource_node=7) -> started +8t [T 0.00 P 1.23 B 5.29]
t=1710 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 0.00 P 0.60 B 5.11]
t=1724 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.05 B 4.96]
t=1735 A0 observe() -> ok +10t [T 0.00 P 0.00 B 4.85]
t=1748 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 4.69]
t=1539-1758 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1539 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 3.04 P 0.00 B 5.00]
t=1565 A0 process(input_slot=0,station=0) -> started +10t [T 2.42 P 0.00 B 4.71]
t=1594 A1 process(input_slot=0,station=0) -> started +19t [T 1.72 P 0.00 B 4.39]
t=1616 A0 deposit(target=0,slot=1) -> success +10t [T 1.19 P 0.00 B 6.15]
t=1650 A1 deposit(target=0,slot=1) -> success +24t [T 0.38 P 2.96 B 5.77]
t=1664 A0 move_to(target_zone=1) -> pending +13t [T 0.04 P 2.41 B 5.62]
t=1694 A0 gather(resource_node=7) -> started +8t [T 0.00 P 1.23 B 5.29]
t=1710 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 0.00 P 0.60 B 5.11]
t=1724 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.05 B 4.96]
t=1748 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 4.69]

## C. CONTROLLER TURN USE
t=0-350 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=350-700 dispatch=17 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=700-1050 dispatch=13 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:5
t=1050-1400 dispatch=16 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:9
t=1400-1750 dispatch=17 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=1750-2100 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=985-1009 longest consecutive observe run: 3 turns, 24 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1225 S.1 compaction #1 tokens_before=120305 checkpoint_tick=1184 summary=ok (2213 chars verbatim below)
t=1225 S.1 | Plan: maintain all three subsystem buffers via parallel resource loops. Agent 0 handles thermal goods (GeothermalOre → HeatCell) and Agent 1 handles power goods (CryoCrystal → FuelRod); xenoflora/FilterCompound is handled opportunistically by Agent 0 when inventory/travel permits. Gather in batches, return to Z0, process, then deposit immediately. Prioritize Power because its buffer is shortest; do not allow multiple subsystems to empty simultaneously.
t=1225 S.1 | 
t=1225 S.1 | Map/resources learned:
t=1225 S.1 | - Outpost Z0.
t=1225 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, Xenoflora node 8, both always accessible, quality ~0.7.
t=1225 S.1 | - Z2 via R1 (80): GeothermalOre node 9, always accessible, quality ~0.5; lower quantity (~30 max), currently ~28.
t=1225 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9.
t=1225 S.1 | - Z4 has CryoCrystal node 11 but has not been used.
t=1225 S.1 | - Z5 resources are thaw-gated at thaw ≥0.5; Z6 ore similarly gated. Current thaw remains 0.
t=1225 S.1 | - No contention or leviathans encountered.
t=1225 S.1 | 
t=1225 S.1 | Current situation (around tick 1184):
t=1225 S.1 | - Agent 0 is in Z1, idle, ready to gather. Energy ~80.5. Intended next action: gather node 7 (GeothermalOre), then likely gather another ore/xenoflora if runway permits, return Z0.
t=1225 S.1 | - Agent 1 is in transit from Z0 to Z3, heading to gather CryoCrystal node 10. Energy ~86.2.
t=1225 S.1 | - Base: integrity ~74.35; Power buffer critically low ~0.127 but still online, Thermal ~5.58, Biofilter ~8.93. Power is about to empty, so Agent 1 must gather crystal and return urgently. If power empties, processing doubles to 10 ticks, but depositing FuelRod restores it and recovers health.
t=1225 S.1 | - All agents are clean and healthy.
t=1225 S.1 | 
t=1225 S.1 | Problems: latency/observe advances many ticks; nonblocking actions continue automatically, so never reissue gather/process/move while in flight. Power emptied once during the episode due to long travel/process delay, causing integrity drain (~0.15/tick) and health decay, but was recovered with FuelRod. Failed process calls occurred only when trying to process already-empty slots.
t=1225 S.1 | 
t=1225 S.1 | Next: immediately issue Agent 0 gather node 7 and Agent 1 gather node 10 once Agent 1 arrives. Fill roughly two slots each, return both to Z0, process/deposit FuelRod first, then HeatCell. Avoid extended observations.

## X. STEP LIST
t=17 A0 observe() -> ok +16t [T 19.59 P 24.33 B 19.81]
t=24 A1 observe() -> ok +7t [T 19.42 P 24.06 B 19.74]
t=32 A0 move_to(target_zone=1) -> pending +8t [T 19.21 P 23.70 B 19.64]
t=43 A1 move_to(target_zone=3) -> pending +10t [T 18.94 P 23.27 B 19.51]
t=52 A0 observe() -> ok +8t [T 18.75 P 22.95 B 19.43]
t=62 A0 gather(resource_node=7) -> started +10t [T 18.49 P 22.52 B 19.30]
t=71 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=27) [T 18.27 P 22.17 B 19.21]
t=80 A0 observe() -> ok +8t [T 18.08 P 21.85 B 19.12]
t=91 A0 gather(resource_node=7) -> started +11t [T 17.79 P 21.38 B 18.98]
t=101 A1 observe() -> ok +9t [T 17.58 P 21.02 B 18.88]
t=112 A0 observe() -> ok +11t [T 17.31 P 20.59 B 18.76]
t=121 A0 gather(resource_node=8) -> started +9t [T 17.07 P 20.20 B 18.65]
t=133 A1 gather(resource_node=10) -> started +11t [T 16.78 P 19.73 B 18.52]
t=149 A0 observe() -> ok +15t [T 16.42 P 19.14 B 18.36]
t=176 A0 move_to(target_zone=0) -> pending +27t [T 15.75 P 18.03 B 18.05]
t=187 A1 observe() -> ok +10t [T 15.51 P 17.64 B 17.94]
t=195 A1 move_to(target_zone=0) -> pending +8t [T 15.30 P 17.29 B 17.84]
t=203 A0 observe() -> ok +7t [T 15.13 P 17.01 B 17.76]
t=214 A0 process(input_slot=0,station=0) -> started +11t [T 14.84 P 16.54 B 17.63]
t=225 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=29) [T 14.58 P 16.10 B 17.51]
t=234 A0 observe() -> ok +8t [T 14.38 P 15.79 B 17.42]
t=244 A0 deposit(target=0,slot=3) -> success +10t [T 17.12 P 15.36 B 17.30]
t=258 A0 process(input_slot=1,station=0) -> started +13t [T 16.78 P 14.81 B 17.14]
t=271 A1 observe() -> ok +12t [T 16.50 P 14.33 B 17.01]
t=281 A1 deposit(target=0,slot=2) -> success +10t [T 16.23 P 16.90 B 16.89]
t=331 A1 process(input_slot=1,station=0) -> started +49t [T 15.03 P 14.93 B 16.33]
t=343 A0 observe() -> ok +11t [T 14.77 P 14.50 B 16.21]
t=366 A0 deposit(target=0,slot=0) -> success +23t [T 17.19 P 13.55 B 15.95]
t=375 A0 process(input_slot=2,station=0) -> started +8t [T 16.98 P 13.20 B 15.85]
t=401 A1 observe() -> ok +25t [T 16.38 P 12.22 B 15.57]
t=422 A1 deposit(target=0,slot=0) -> success +21t [T 15.85 P 14.35 B 15.33]
t=433 A0 observe() -> ok +10t [T 15.61 P 13.96 B 15.22]
t=441 A0 deposit(target=0,slot=0) -> success +8t [T 15.39 P 13.60 B 17.12]
t=452 A0 move_to(target_zone=1) -> pending +10t [T 15.13 P 13.17 B 17.00]
t=461 A1 move_to(target_zone=3) -> pending +8t [T 14.91 P 12.82 B 16.90]
t=482 A0 observe() -> ok +20t [T 14.43 P 12.03 B 16.68]
t=498 A0 gather(resource_node=7) -> started +16t [T 14.02 P 11.36 B 16.49]
t=510 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=48) [T 13.74 P 10.89 B 16.36]
t=521 A0 observe() -> ok +10t [T 13.50 P 10.49 B 16.25]
t=531 A0 gather(resource_node=7) -> started +10t [T 13.23 P 10.06 B 16.13]
t=540 A1 gather(resource_node=10) -> started +8t STALE(ended,age=29) [T 13.02 P 9.71 B 16.03]
t=552 A0 observe() -> ok +11t [T 12.75 P 9.27 B 15.91]
t=561 A0 move_to(target_zone=0) -> pending +9t [T 12.51 P 8.88 B 15.80]
t=572 A1 observe() -> ok +10t [T 12.27 P 8.49 B 15.69]
t=582 A1 move_to(target_zone=0) -> pending +10t [T 12.01 P 8.05 B 15.56]
t=593 A0 observe() -> ok +10t [T 11.77 P 7.66 B 15.45]
t=603 A0 process(input_slot=0,station=0) -> started +10t [T 11.50 P 7.23 B 15.33]
t=613 A1 observe() -> ok +9t [T 11.29 P 6.87 B 15.23]
t=628 A1 process(input_slot=0,station=0) -> started +15t [T 10.90 P 6.24 B 15.06]
t=641 A0 observe() -> ok +12t [T 10.62 P 5.77 B 14.92]
t=661 A0 deposit(target=0,slot=2) -> success +20t [T 13.11 P 4.94 B 14.69]
t=674 A1 observe() -> ok +12t [T 12.82 P 4.47 B 14.56]
t=684 A1 deposit(target=0,slot=2) -> success +10t [T 12.56 P 7.04 B 14.44]
t=699 A0 process(input_slot=1,station=0) -> started +14t [T 12.20 P 6.45 B 14.27]
t=729 A1 process(input_slot=1,station=0) -> started +29t [T 11.48 P 5.27 B 13.94]
t=742 A0 observe() -> ok +12t [T 11.19 P 4.79 B 13.81]
t=753 A0 deposit(target=0,slot=0) -> success +11t [T 13.90 P 4.32 B 13.68]
t=764 A1 observe() -> ok +10t [T 13.66 P 3.93 B 13.57]
t=773 A1 deposit(target=0,slot=0) -> success +9t [T 13.42 P 6.54 B 13.46]
t=785 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +11t [T 13.14 P 6.06 B 13.32]
t=798 A1 process(input_slot=1,station=0) -> failed_precondition valid=false +12t [T 12.82 P 5.55 B 13.18]
t=811 A0 move_to(target_zone=2) -> pending +12t [T 12.51 P 5.04 B 13.04]
t=824 A1 move_to(target_zone=3) -> pending +12t [T 12.20 P 4.53 B 12.89]
t=835 A0 observe() -> ok +10t [T 11.96 P 4.13 B 12.78]
t=845 A0 gather(resource_node=9) -> started +10t [T 11.70 P 3.70 B 12.66]
t=858 A1 observe() -> ok +12t [T 11.41 P 3.23 B 12.53]
t=868 A1 gather(resource_node=10) -> started +10t [T 11.14 P 2.80 B 12.41]
t=882 A0 observe() -> ok +13t [T 10.83 P 2.28 B 12.26]
t=894 A0 move_to(target_zone=0) -> pending +12t [T 10.52 P 1.77 B 12.12]
t=932 A1 observe() -> ok +37t [T 9.63 P 0.32 B 11.71]
t=947 A1 move_to(target_zone=0) -> pending +15t [T 9.25 P 0.00 B 11.53]
t=961 A0 observe() -> ok +13t [T 8.94 P 0.00 B 11.39]
t=973 A0 process(input_slot=0,station=0) -> started +12t [T 8.62 P 0.00 B 11.25]
t=985 A0 observe() -> ok +11t [T 8.36 P 0.00 B 11.13]
t=997 A1 observe() -> ok +12t [T 8.07 P 0.00 B 10.99]
t=1009 A0 observe() -> ok +12t [T 7.78 P 0.00 B 10.86]
t=1028 A0 deposit(target=0,slot=1) -> success +19t [T 9.30 P 0.00 B 10.64]
t=1046 A1 observe() -> ok +17t [T 8.90 P 0.00 B 10.45]
t=1065 A1 process(input_slot=0,station=0) -> started +19t [T 8.42 P 0.00 B 10.23]
t=1082 A1 observe() -> ok +16t [T 8.03 P 0.00 B 10.06]
t=1099 A1 observe() -> ok +17t [T 7.62 P 0.00 B 9.87]
t=1111 A1 deposit(target=0,slot=1) -> success +12t [T 7.31 P 2.96 B 9.72]
t=1138 A0 move_to(target_zone=1) -> pending +26t [T 6.66 P 1.90 B 9.43]
t=1163 A1 move_to(target_zone=3) -> pending +24t [T 6.06 P 0.91 B 9.15]
t=1184 A0 observe() -> ok +20t [T 5.58 P 0.13 B 8.93]
t=1236 A0 gather(resource_node=7) -> started +11t [T 4.31 P 0.00 B 8.34]
t=1244 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=80) [T 4.12 P 0.00 B 8.26]
t=1257 A0 gather(resource_node=7) -> started +12t STALE(ended,age=20) [T 3.81 P 0.00 B 8.11]
t=1271 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 3.47 P 0.00 B 7.96]
t=1280 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=22) [T 3.26 P 0.00 B 7.86]
t=1288 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=16) [T 3.06 P 0.00 B 7.77]
t=1301 A0 observe() -> ok +12t [T 2.78 P 0.00 B 7.64]
t=1309 A0 process(input_slot=0,station=0) -> started +8t [T 2.56 P 0.00 B 7.54]
t=1318 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=29) [T 2.34 P 0.00 B 7.44]
t=1329 A1 observe() -> ok +10t [T 2.10 P 0.00 B 7.33]
t=1338 A0 observe() -> ok +9t [T 1.89 P 0.00 B 7.23]
t=1347 A0 deposit(target=0,slot=2) -> success +9t [T 4.65 P 0.00 B 7.12]
t=1357 A1 observe() -> ok +9t [T 4.43 P 0.00 B 7.02]
t=1366 A1 deposit(target=0,slot=2) -> success +9t [T 4.19 P 2.96 B 6.91]
t=1375 A0 process(input_slot=1,station=0) -> started +8t [T 3.98 P 2.61 B 6.81]
t=1384 A1 process(input_slot=1,station=0) -> started +8t [T 3.76 P 2.25 B 6.71]
t=1393 A0 observe() -> ok +8t [T 3.57 P 1.94 B 6.62]
t=1402 A0 deposit(target=0,slot=0) -> success +9t [T 6.33 P 1.54 B 6.51]
t=1415 A1 observe() -> ok +12t [T 6.04 P 1.07 B 6.38]
t=1422 A1 deposit(target=0,slot=0) -> success +7t [T 5.85 P 3.76 B 6.29]
t=1434 A0 move_to(target_zone=1) -> pending +11t [T 5.56 P 3.28 B 6.16]
t=1442 A1 move_to(target_zone=3) -> pending +7t [T 5.37 P 2.97 B 6.07]
t=1460 A0 observe() -> ok +17t [T 4.96 P 2.30 B 5.88]
t=1493 A0 gather(resource_node=8) -> started +33t [T 4.14 P 0.96 B 5.51]
t=1515 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=72) [T 3.62 P 0.10 B 5.26]
t=1525 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=31) [T 3.38 P 0.00 B 5.15]
t=1539 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 3.04 P 0.00 B 5.00]
t=1555 A0 observe() -> ok +15t [T 2.68 P 0.00 B 4.83]
t=1565 A0 process(input_slot=0,station=0) -> started +10t [T 2.42 P 0.00 B 4.71]
t=1575 A1 observe() -> ok +9t [T 2.20 P 0.00 B 4.61]
t=1594 A1 process(input_slot=0,station=0) -> started +19t [T 1.72 P 0.00 B 4.39]
t=1606 A0 observe() -> ok +11t [T 1.46 P 0.00 B 4.27]
t=1616 A0 deposit(target=0,slot=1) -> success +10t [T 1.19 P 0.00 B 6.15]
t=1626 A1 observe() -> ok +9t [T 0.98 P 0.00 B 6.05]
t=1650 A1 deposit(target=0,slot=1) -> success +24t [T 0.38 P 2.96 B 5.77]
t=1664 A0 move_to(target_zone=1) -> pending +13t [T 0.04 P 2.41 B 5.62]
t=1676 A0 observe() -> ok +11t [T 0.00 P 1.98 B 5.50]
t=1686 A0 observe() -> ok +10t [T 0.00 P 1.58 B 5.39]
t=1694 A0 gather(resource_node=7) -> started +8t [T 0.00 P 1.23 B 5.29]
t=1710 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 0.00 P 0.60 B 5.11]
t=1724 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.05 B 4.96]
t=1735 A0 observe() -> ok +10t [T 0.00 P 0.00 B 4.85]
t=1748 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 4.69]
