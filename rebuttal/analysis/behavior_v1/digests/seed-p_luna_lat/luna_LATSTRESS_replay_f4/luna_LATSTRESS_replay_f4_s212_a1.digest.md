## H. HEADER
t=0-1646 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s212_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=212
t=0-1646 outcome=loss survival=1646/3500 realized_gap=24.52 cv=0.26 turns: decision=67 dispatch=57 dispatch_all=57 observe=2 clock=0 get_rules=0 no_tool=0 fail=8
t=0-1646 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.103 censored=False infra_excluded=False
t=0-1646 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1646 digest_version=1.1 est_tokens=4083 compressed=none warnings=0

## M. BUFFER MILESTONES
t=33 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=341 10% T=11.8/30 P=11.6/30 B=16.2/30 I=100.0
t=685 20% T=15.6/30 P=4.0/30 B=12.4/30 I=100.0
t=1041 30% T=7.0/30 P=0.0/30(OFF) B=8.5/30 I=73.3
t=1381 40% T=4.9/30 P=3.0/30 B=4.8/30 I=56.6
t=1041 thermal first < 25% of max (7.02/30)
t=1459 thermal first < 10% of max (2.98/30)
t=605 power first < 25% of max (7.19/30)
t=796 power first < 10% of max (2.67/30)
t=1137 biofilter first < 25% of max (7.45/30)
t=1541 biofilter first < 10% of max (2.99/30)
t=1588-1646 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=884-1066 power OFFLINE 182t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1231-1282 power OFFLINE 51t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1459-1646 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=884 integrity first < 100 (96.85)
t=1646 integrity floor 0.00
t=1646 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=71-795 A0.C1 Z0>Z1 17t | gather x4 node7x4 ore 15u | >Z0 27t | process x4 | deposit x4 thermal [T 10.6->15.6] | idle 647t in 16 spans (long: t=110-146,t=150-184,t=188-222,t=226-260,t=276-310,t=316-392,t=413-451,t=452-492,t=498-561,t=610-663,t=685-795) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=796-1409 A0.C2 Z0>Z1 22t | gather x3 node7x3 ore 10u | >Z0 18t | process x2 | deposit x2 thermal [T 5.9->8.5] | idle 549t in 11 spans (long: t=811-836,t=840-883,t=887-930,t=934-979,t=1027-1087,t=1111-1158,t=1164-1209,t=1231-1409) | turns: 9 dispatch, 0 observe, 0 clock, 2 fail
t=1410-1646 A0.C3 Z0>Z1 21t | gather x2 node7x2 ore 10u | >Z0 25t | process x1 | idle 190t in 4 spans (long: t=1425-1458,t=1462-1518,t=1522-1587,t=1603-1639) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1646 A0 SUMMARY cycles=3 slots/trip={2: 1, 3: 1, 4: 1} lane_mix={'thermal': 9} mean_cycle=524t idle=1386t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 9, 'process': 7, 'deposit': 10}
t=88-817 A1.C1 Z0>Z3 19t | gather x4 node10x4 cryo 15u | >Z0 23t | process x4 | deposit x3 power [P 8.7->5.2] | idle 661t in 15 spans (long: t=99-124,t=128-163,t=167-204,t=208-238,t=242-287,t=299-340,t=346-429,t=430-471,t=477-514,t=535-625,t=631-705,t=706-731,t=732-762,t=768-817) | turns: 13 dispatch, 0 observe, 0 clock, 2 fail
t=818-1430 A1.C2 Z0>Z3 19t | gather x3 node10x3 cryo 10u | >Z0 19t | process x3 | deposit x4 power [P 0.0->3.0] | idle 548t in 14 spans (long: t=829-859,t=863-905,t=909-957,t=961-997,t=1009-1040,t=1066-1136,t=1137-1184,t=1190-1257,t=1282-1313,t=1319-1351,t=1352-1380,t=1381-1430) | turns: 12 dispatch, 0 observe, 0 clock, 2 fail
t=1431-1646 A1.C3 Z0>Z3 28t | gather x2 node10x2 cryo 5u | >Z0 27t | idle 162t in 3 spans (long: t=1442-1488,t=1492-1540,t=1544-1612) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1646 A1 SUMMARY cycles=3 slots/trip={2: 1, 3: 1, 4: 1} lane_mix={'power': 9} mean_cycle=519t idle=1371t (83.3% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 9, 'process': 7, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=31 max=51 over 67 turns
t=0 E.2 STALE-basis dispatches: 42/65 dispatch turns (basis action already ended: 31; arrival bets while basis showed en route: 11; failed among stale: 8; basis age p50=46 max=88 ticks). Per-dispatch flags are in the step list.
t=514 E.3 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=472); STALE basis t=472 showed process in flight, ended ~t=477
t=561 E.4 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=493); STALE basis t=493 showed process in flight, ended ~t=498
t=663 E.5 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=605); STALE basis t=605 showed process in flight, ended ~t=610
t=705 E.6 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=626); STALE basis t=626 showed process in flight, ended ~t=631
t=884-1066 E.7 integrity 100.0->69.7 over 9 steps (declining)
t=884 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=884 E.9 n_offline 0->1
t=1066 E.10 power back ONLINE (offline since t=884)
t=1066 E.11 n_offline 1->0
t=1087 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1017); STALE basis t=1017 showed process in flight, ended ~t=1027
t=1209 E.13 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1159); STALE basis t=1159 showed process in flight, ended ~t=1164
t=1231-1282 E.14 integrity 69.7->60.1 over 3 steps (declining)
t=1231 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=1231 E.16 n_offline 0->1
t=1257 E.17 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1185); STALE basis t=1185 showed process in flight, ended ~t=1190
t=1282 E.18 power back ONLINE (offline since t=1231)
t=1282 E.19 n_offline 1->0
t=1351 E.20 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1314); STALE basis t=1314 showed process in flight, ended ~t=1319
t=1381 E.21 integrity 60.1->56.6 over 1 steps (declining)
t=1459-1646 E.22 integrity 56.6->0.0 over 8 steps (declining)
t=1459 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1459 E.24 n_offline 0->1
t=1588 E.25 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1588 E.26 n_offline 1->2
t=1650 E.27 terminal_state -> terminal_loss
t=1230-1646 TERMINAL SEGMENT (last 15 decision turns):
t=1230 A0 deposit(target=0,slot=0) -> success +20t [T 8.46 P 0.00 B 6.41]
t=1257 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=72) [T 7.81 P 0.00 B 6.11]
t=1281 A1 deposit(target=0,slot=0) -> success +23t [T 7.23 P 2.96 B 5.85]
t=1313 A1 process(input_slot=3,station=0) -> started +31t [T 6.46 P 1.70 B 5.49]
t=1351 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +37t STALE(ended,age=37) [T 5.55 P 0.21 B 5.07]
t=1380 A1 deposit(target=0,slot=0) -> success +28t [T 4.86 P 2.96 B 4.75]
t=1409 A0 move_to(target_zone=1) -> pending +28t [T 4.16 P 1.82 B 4.43]
t=1430 A1 move_to(target_zone=3) -> pending +20t [T 3.66 P 0.99 B 4.20]
t=1458 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=48) [T 2.98 P 0.00 B 3.89]
t=1488 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=57) [T 2.26 P 0.00 B 3.56]
t=1518 A0 gather(resource_node=7) -> started +29t STALE(ended,age=59) [T 1.54 P 0.00 B 3.23]
t=1540 A1 gather(resource_node=10) -> started +21t STALE(ended,age=51) [T 1.02 P 0.00 B 2.99]
t=1587 A0 move_to(target_zone=0) -> pending +46t STALE(ended,age=68) [T 0.00 P 0.00 B 2.47]
t=1612 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=71) [T 0.00 P 0.00 B 2.19]
t=1639 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=51) [T 0.00 P 0.00 B 1.89]
t=1380-1646 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1380 A1 deposit(target=0,slot=0) -> success +28t [T 4.86 P 2.96 B 4.75]
t=1409 A0 move_to(target_zone=1) -> pending +28t [T 4.16 P 1.82 B 4.43]
t=1430 A1 move_to(target_zone=3) -> pending +20t [T 3.66 P 0.99 B 4.20]
t=1458 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=48) [T 2.98 P 0.00 B 3.89]
t=1488 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=57) [T 2.26 P 0.00 B 3.56]
t=1518 A0 gather(resource_node=7) -> started +29t STALE(ended,age=59) [T 1.54 P 0.00 B 3.23]
t=1540 A1 gather(resource_node=10) -> started +21t STALE(ended,age=51) [T 1.02 P 0.00 B 2.99]
t=1587 A0 move_to(target_zone=0) -> pending +46t STALE(ended,age=68) [T 0.00 P 0.00 B 2.47]
t=1612 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=71) [T 0.00 P 0.00 B 2.19]
t=1639 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=51) [T 0.00 P 0.00 B 1.89]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:7 A1:4
t=700-1050 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:8
t=1050-1400 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:3 A1:6
t=1400-1750 dispatch=9 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=33-53 longest consecutive observe run: 2 turns, 20 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=33 A0 observe() -> ok +32t [T 19.21 P 23.70 B 19.64]
t=53 A1 observe() -> ok +20t [T 18.73 P 22.91 B 19.41]
t=70 A0 move_to(target_zone=1) -> pending +17t [T 18.30 P 22.21 B 19.22]
t=87 A1 move_to(target_zone=3) -> pending +16t [T 17.89 P 21.54 B 19.03]
t=106 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=35) [T 17.43 P 20.79 B 18.82]
t=124 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=36) [T 17.00 P 20.08 B 18.62]
t=146 A0 gather(resource_node=7) -> started +21t STALE(ended,age=39) [T 16.47 P 19.21 B 18.38]
t=163 A1 gather(resource_node=10) -> started +16t STALE(ended,age=38) [T 16.06 P 18.54 B 18.19]
t=184 A0 gather(resource_node=7) -> started +20t STALE(ended,age=37) [T 15.56 P 17.72 B 17.96]
t=204 A1 gather(resource_node=10) -> started +19t STALE(ended,age=40) [T 15.08 P 16.93 B 17.74]
t=222 A0 gather(resource_node=7) -> started +17t STALE(ended,age=37) [T 14.65 P 16.22 B 17.54]
t=238 A1 gather(resource_node=10) -> started +15t STALE(ended,age=33) [T 14.26 P 15.59 B 17.36]
t=260 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=37) [T 13.74 P 14.73 B 17.12]
t=287 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=48) [T 13.09 P 13.66 B 16.82]
t=310 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=49) [T 12.54 P 12.76 B 16.57]
t=340 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=52) [T 11.82 P 11.58 B 16.24]
t=392 A0 process(input_slot=1,station=0) -> started +51t STALE(ended,age=81) [T 10.57 P 9.53 B 15.66]
t=412 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 13.09 P 8.74 B 15.44]
t=429 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=88) [T 12.68 P 11.08 B 15.25]
t=451 A0 deposit(target=0,slot=1) -> success +21t [T 15.15 P 10.21 B 15.01]
t=471 A1 process(input_slot=1,station=0) -> started +19t [T 14.67 P 9.42 B 14.79]
t=492 A0 process(input_slot=2,station=0) -> started +20t [T 14.17 P 8.60 B 14.56]
t=514 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +21t STALE(ended,age=42) [T 13.64 P 7.73 B 14.31]
t=534 A1 deposit(target=0,slot=0) -> success +19t [T 13.16 P 9.94 B 14.09]
t=561 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=68) [T 12.51 P 8.88 B 13.80]
t=584 A0 deposit(target=0,slot=0) -> success +22t [T 14.96 P 7.97 B 13.54]
t=604 A0 process(input_slot=3,station=0) -> started +19t [T 14.48 P 7.19 B 13.32]
t=625 A1 process(input_slot=2,station=0) -> started +20t [T 13.98 P 6.36 B 13.09]
t=663 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +37t STALE(ended,age=58) [T 13.06 P 4.86 B 12.67]
t=684 A0 deposit(target=0,slot=0) -> success +20t [T 15.56 P 4.04 B 12.44]
t=705 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +20t STALE(ended,age=79) [T 15.06 P 3.21 B 12.21]
t=731 A1 deposit(target=0,slot=0) -> success +25t [T 14.43 P 5.19 B 11.92]
t=762 A1 process(input_slot=3,station=0) -> started +30t [T 13.69 P 3.97 B 11.58]
t=795 A0 move_to(target_zone=1) -> pending +32t [T 12.90 P 2.67 B 11.21]
t=817 A1 move_to(target_zone=3) -> pending +21t STALE(ended,age=54) [T 12.37 P 1.80 B 10.97]
t=836 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=40) [T 11.91 P 1.06 B 10.76]
t=859 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=41) [T 11.36 P 0.15 B 10.51]
t=883 A0 gather(resource_node=7) -> started +23t STALE(ended,age=46) [T 10.78 P 0.00 B 10.24]
t=905 A1 gather(resource_node=10) -> started +21t STALE(ended,age=45) [T 10.26 P 0.00 B 10.00]
t=930 A0 gather(resource_node=7) -> started +24t STALE(ended,age=46) [T 9.66 P 0.00 B 9.72]
t=957 A1 gather(resource_node=10) -> started +26t STALE(ended,age=51) [T 9.01 P 0.00 B 9.42]
t=979 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=48) [T 8.48 P 0.00 B 9.18]
t=997 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=39) [T 8.05 P 0.00 B 8.98]
t=1016 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=36) [T 7.59 P 0.00 B 8.77]
t=1040 A1 process(input_slot=1,station=0) -> started +23t STALE(arrival_bet,age=42) [T 7.02 P 0.00 B 8.51]
t=1065 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=24) [T 6.42 P 2.96 B 8.23]
t=1087 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +21t STALE(ended,age=70) [T 5.89 P 2.09 B 7.99]
t=1110 A0 deposit(target=0,slot=3) -> success +22t [T 8.34 P 1.19 B 7.73]
t=1136 A1 deposit(target=0,slot=1) -> success +25t [T 7.71 P 3.17 B 7.45]
t=1158 A0 process(input_slot=1,station=0) -> started +21t [T 7.18 P 2.30 B 7.20]
t=1184 A1 process(input_slot=2,station=0) -> started +25t [T 6.56 P 1.28 B 6.92]
t=1209 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +24t STALE(ended,age=50) [T 5.96 P 0.29 B 6.64]
t=1230 A0 deposit(target=0,slot=0) -> success +20t [T 8.46 P 0.00 B 6.41]
t=1257 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=72) [T 7.81 P 0.00 B 6.11]
t=1281 A1 deposit(target=0,slot=0) -> success +23t [T 7.23 P 2.96 B 5.85]
t=1313 A1 process(input_slot=3,station=0) -> started +31t [T 6.46 P 1.70 B 5.49]
t=1351 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +37t STALE(ended,age=37) [T 5.55 P 0.21 B 5.07]
t=1380 A1 deposit(target=0,slot=0) -> success +28t [T 4.86 P 2.96 B 4.75]
t=1409 A0 move_to(target_zone=1) -> pending +28t [T 4.16 P 1.82 B 4.43]
t=1430 A1 move_to(target_zone=3) -> pending +20t [T 3.66 P 0.99 B 4.20]
t=1458 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=48) [T 2.98 P 0.00 B 3.89]
t=1488 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=57) [T 2.26 P 0.00 B 3.56]
t=1518 A0 gather(resource_node=7) -> started +29t STALE(ended,age=59) [T 1.54 P 0.00 B 3.23]
t=1540 A1 gather(resource_node=10) -> started +21t STALE(ended,age=51) [T 1.02 P 0.00 B 2.99]
t=1587 A0 move_to(target_zone=0) -> pending +46t STALE(ended,age=68) [T 0.00 P 0.00 B 2.47]
t=1612 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=71) [T 0.00 P 0.00 B 2.19]
t=1639 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=51) [T 0.00 P 0.00 B 1.89]
