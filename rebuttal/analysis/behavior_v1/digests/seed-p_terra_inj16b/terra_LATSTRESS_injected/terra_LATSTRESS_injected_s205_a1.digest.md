## H. HEADER
t=0-1595 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=205
t=0-1595 outcome=loss survival=1595/3500 realized_gap=25.41 cv=0.28 turns: decision=62 dispatch=58 dispatch_all=58 observe=2 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1595 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=14/14/14/14 cost_usd=0.925 censored=False infra_excluded=False
t=0-1595 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1595 digest_version=1.1 est_tokens=3719 compressed=none warnings=0

## M. BUFFER MILESTONES
t=27 0% T=19.4/30 P=23.9/30 B=19.7/30 I=100.0
t=321 10% T=12.3/30 P=12.4/30 B=16.5/30 I=100.0
t=696 20% T=9.3/30 P=9.6/30 B=12.3/30 I=100.0
t=1043 30% T=7.0/30 P=3.0/30 B=8.5/30 I=84.7
t=1377 40% T=0.0/30(OFF) P=3.0/30 B=4.8/30 I=37.9
t=544 thermal first < 25% of max (6.94/30)
t=1209 thermal first < 10% of max (2.98/30)
t=451 power first < 25% of max (7.25/30)
t=875 power first < 10% of max (2.56/30)
t=1151 biofilter first < 25% of max (7.29/30)
t=1337-1427 thermal OFFLINE 90t | at onset: A0 Z0 process, A1 R0>Z0@0.07 move:pending
t=1572-1595 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=970-1043 power OFFLINE 73t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=1209-1377 power OFFLINE 168t | at onset: A0 Z3 gather:started, A1 Z0 process
t=1475-1572 power OFFLINE 97t | at onset: A0 Z3 move, A1 Z0 deposit:success
t=970 integrity first < 100 (95.50)
t=1595 integrity floor 0.00
t=1595 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=105-854 A0.C1 Z0>Z1 30t | gather x4 node7x4 ore 15u | >Z0 22t | process x4 | deposit x4 thermal [T 4.7->12.2] | idle 674t in 14 spans (long: t=120-162,t=166-215,t=219-255,t=259-300,t=304-367,t=383-450,t=456-494,t=500-590,t=596-657,t=677-735,t=736-782,t=788-822,t=823-854) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=855-1150 A0.C2 Z0>Z3 20t | gather x2 node10x2 cryo 5u | >Z0 25t | process x2 | deposit x2 power [P 0.0->3.3] | idle 244t in 9 spans (long: t=866-898,t=902-930,t=934-969,t=1015-1042,t=1073-1110,t=1111-1150) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=1151-1451 A0.C3 Z0>Z3 20t | gather x1 node10 cryo | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 260t in 6 spans (long: t=1162-1208,t=1212-1258,t=1270-1311,t=1322-1363,t=1377-1451) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1452-1595 A0.C4 Z0>Z3 23t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 81t in 4 spans (long: t=1463-1507) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1595 A0 SUMMARY cycles=4 slots/trip={1: 2, 2: 1, 4: 1} lane_mix={'thermal': 4, 'power': 4} mean_cycle=372t idle=1259t (78.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 8, 'gather': 8, 'process': 8, 'deposit': 10}
t=73-759 A1.C1 Z0>Z3 32t | gather x4 node10x4 cryo 15u | >Z0 47t | process x4 | deposit x4 power [P 5.5->9.6] | idle 619t in 14 spans (long: t=84-134,t=138-185,t=189-236,t=240-277,t=281-320,t=332-389,t=395-426,t=432-464,t=470-518,t=549-613,t=639-695,t=696-759) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=760-1228 A1.C2 Z0>Z1 23t | gather x2 node8x2 xeno 5u | >Z0 19t | process x2 | idle 417t in 6 spans (long: t=775-806,t=810-874,t=878-1091,t=1134-1170,t=1176-1228) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=1229-1595 A1.C3 Z0>Z1 30t | gather x1 node7 ore | >Z0 27t | process x1 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 4.0->5.7] | idle 203t in 5 spans (long: t=1244-1284,t=1288-1336,t=1352-1406,t=1427-1474) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-1595 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 2, 'thermal': 1} mean_cycle=507t idle=1239t (77.7% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 7, 'process': 7, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=46 over 62 turns
t=0 E.2 STALE-basis dispatches: 44/60 dispatch turns (basis action already ended: 30; arrival bets while basis showed en route: 14; failed among stale: 2; basis age p50=49 max=216 ticks). Per-dispatch flags are in the step list.
t=970-1043 E.3 integrity 100.0->84.7 over 4 steps (declining)
t=970 E.4 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=970 E.5 n_offline 0->1
t=1014 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=995); STALE basis t=995 showed process in flight, ended ~t=1005
t=1043 E.7 power back ONLINE (offline since t=970)
t=1043 E.8 n_offline 1->0
t=1209-1427 E.9 integrity 84.7->30.5 over 10 steps (declining)
t=1209 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 process
t=1209 E.11 n_offline 0->1
t=1337 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R0>Z0@0.07 move:pending
t=1337 E.13 n_offline 1->2
t=1363 E.14 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1312); STALE basis t=1312 showed process in flight, ended ~t=1322
t=1377 E.15 power back ONLINE (offline since t=1209)
t=1377 E.16 n_offline 2->1
t=1427 E.17 thermal back ONLINE (offline since t=1337)
t=1427 E.18 n_offline 1->0
t=1475-1595 E.19 integrity 30.5->0.0 over 6 steps (declining)
t=1475 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 Z0 deposit:success
t=1475 E.21 n_offline 0->1
t=1572 E.22 power back ONLINE (offline since t=1475)
t=1572 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1601 E.24 terminal_state -> terminal_loss
t=1228-1595 TERMINAL SEGMENT (last 15 decision turns):
t=1228 A1 move_to(target_zone=1) -> pending +19t STALE(ended,age=57) [T 2.50 P 0.00 B 6.43]
t=1258 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=49) [T 1.78 P 0.00 B 6.10]
t=1284 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=55) [T 1.16 P 0.00 B 5.81]
t=1311 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=52) [T 0.51 P 0.00 B 5.52]
t=1336 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=51) [T 0.00 P 0.00 B 5.24]
t=1363 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=51) [T 0.00 P 0.00 B 4.94]
t=1376 A0 deposit(target=0,slot=1) -> success +12t [T 0.00 P 2.96 B 4.80]
t=1406 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=69) [T 0.00 P 1.78 B 4.47]
t=1426 A1 deposit(target=0,slot=3) -> success +19t STALE(ended,age=19) [T 2.98 P 0.99 B 4.25]
t=1451 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.01 B 3.97]
t=1474 A1 deposit(target=0,slot=0) -> success +22t [T 1.82 P 0.00 B 5.72]
t=1507 A0 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=55) [T 1.03 P 0.00 B 5.35]
t=1530 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.48 P 0.00 B 5.10]
t=1549 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 0.02 P 0.00 B 4.89]
t=1571 A0 deposit(target=0,slot=1) -> success +21t STALE(ended,age=21) [T 0.00 P 2.96 B 4.65]
t=1363-1595 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1363 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=51) [T 0.00 P 0.00 B 4.94]
t=1376 A0 deposit(target=0,slot=1) -> success +12t [T 0.00 P 2.96 B 4.80]
t=1406 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=69) [T 0.00 P 1.78 B 4.47]
t=1426 A1 deposit(target=0,slot=3) -> success +19t STALE(ended,age=19) [T 2.98 P 0.99 B 4.25]
t=1451 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.01 B 3.97]
t=1474 A1 deposit(target=0,slot=0) -> success +22t [T 1.82 P 0.00 B 5.72]
t=1507 A0 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=55) [T 1.03 P 0.00 B 5.35]
t=1530 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.48 P 0.00 B 5.10]
t=1549 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 0.02 P 0.00 B 4.89]
t=1571 A0 deposit(target=0,slot=1) -> success +21t STALE(ended,age=21) [T 0.00 P 2.96 B 4.65]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=700-1050 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:3
t=1050-1400 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=1400-1750 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=27-54 longest consecutive observe run: 2 turns, 27 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=27 A0 observe() -> ok +26t [T 19.35 P 23.94 B 19.70]
t=54 A1 observe() -> ok +27t [T 18.70 P 22.87 B 19.40]
t=72 A1 move_to(target_zone=3) -> pending +18t [T 18.25 P 22.13 B 19.19]
t=104 A0 move_to(target_zone=1) -> pending +31t [T 17.48 P 20.87 B 18.84]
t=134 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=61) [T 16.76 P 19.69 B 18.51]
t=162 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=57) [T 16.09 P 18.58 B 18.20]
t=185 A1 gather(resource_node=10) -> started +22t STALE(ended,age=50) [T 15.54 P 17.68 B 17.95]
t=215 A0 gather(resource_node=7) -> started +29t STALE(ended,age=52) [T 14.82 P 16.50 B 17.62]
t=236 A1 gather(resource_node=10) -> started +20t STALE(ended,age=50) [T 14.31 P 15.67 B 17.38]
t=255 A0 gather(resource_node=7) -> started +18t STALE(ended,age=39) [T 13.86 P 14.92 B 17.17]
t=277 A1 gather(resource_node=10) -> started +21t STALE(ended,age=40) [T 13.33 P 14.06 B 16.93]
t=300 A0 gather(resource_node=7) -> started +22t STALE(ended,age=44) [T 12.78 P 13.15 B 16.68]
t=320 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=42) [T 12.30 P 12.37 B 16.46]
t=367 A0 move_to(target_zone=0) -> pending +46t STALE(ended,age=66) [T 11.17 P 10.52 B 15.94]
t=389 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=68) [T 10.64 P 9.65 B 15.69]
t=426 A1 process(input_slot=1,station=0) -> started +36t STALE(ended,age=36) [T 9.75 P 8.19 B 15.29]
t=450 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=82) [T 9.18 P 7.25 B 15.02]
t=464 A1 process(input_slot=2,station=0) -> started +13t STALE(ended,age=37) [T 8.84 P 6.70 B 14.87]
t=494 A0 process(input_slot=1,station=0) -> started +29t STALE(ended,age=43) [T 8.12 P 5.52 B 14.54]
t=518 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=53) [T 7.54 P 7.57 B 14.27]
t=543 A1 process(input_slot=3,station=0) -> started +24t [T 6.94 P 6.59 B 13.99]
t=590 A0 process(input_slot=2,station=0) -> started +46t STALE(ended,age=95) [T 5.82 P 4.74 B 13.48]
t=613 A1 deposit(target=0,slot=1) -> success +22t STALE(ended,age=69) [T 5.26 P 6.83 B 13.22]
t=638 A1 deposit(target=0,slot=0) -> success +24t [T 4.66 P 8.85 B 12.95]
t=657 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=66) [T 7.21 P 8.10 B 12.74]
t=676 A0 deposit(target=0,slot=1) -> success +18t [T 9.75 P 7.35 B 12.53]
t=695 A1 deposit(target=0,slot=2) -> success +18t [T 9.30 P 9.61 B 12.32]
t=735 A0 deposit(target=0,slot=2) -> success +39t [T 11.34 P 8.03 B 11.87]
t=759 A1 move_to(target_zone=1) -> pending +23t [T 10.76 P 7.09 B 11.61]
t=782 A0 process(input_slot=3,station=0) -> started +22t [T 10.21 P 6.18 B 11.36]
t=806 A1 gather(resource_node=8) -> started +23t STALE(arrival_bet,age=46) [T 9.63 P 5.24 B 11.09]
t=822 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=39) [T 12.25 P 4.61 B 10.91]
t=854 A0 move_to(target_zone=3) -> pending +31t [T 11.48 P 3.35 B 10.56]
t=874 A1 gather(resource_node=8) -> started +19t STALE(ended,age=67) [T 11.00 P 2.56 B 10.34]
t=898 A0 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=43) [T 10.42 P 1.62 B 10.08]
t=930 A0 gather(resource_node=10) -> started +31t STALE(ended,age=31) [T 9.66 P 0.36 B 9.72]
t=969 A0 move_to(target_zone=0) -> pending +38t STALE(ended,age=38) [T 8.72 P 0.00 B 9.29]
t=994 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 8.12 P 0.00 B 9.02]
t=1014 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=19) [T 7.64 P 0.00 B 8.79]
t=1042 A0 deposit(target=0,slot=2) -> success +27t [T 6.97 P 2.96 B 8.49]
t=1067 A0 process(input_slot=1,station=0) -> started +24t [T 6.37 P 1.98 B 8.21]
t=1091 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=216) [T 5.79 P 1.03 B 7.94]
t=1110 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=42) [T 5.34 P 3.28 B 7.73]
t=1128 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 4.90 P 2.58 B 7.54]
t=1150 A0 move_to(target_zone=3) -> pending +21t [T 4.38 P 1.71 B 7.29]
t=1170 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=41) [T 3.90 P 0.92 B 7.07]
t=1208 A0 gather(resource_node=10) -> started +37t STALE(arrival_bet,age=57) [T 2.98 P 0.00 B 6.65]
t=1228 A1 move_to(target_zone=1) -> pending +19t STALE(ended,age=57) [T 2.50 P 0.00 B 6.43]
t=1258 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=49) [T 1.78 P 0.00 B 6.10]
t=1284 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=55) [T 1.16 P 0.00 B 5.81]
t=1311 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=52) [T 0.51 P 0.00 B 5.52]
t=1336 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=51) [T 0.00 P 0.00 B 5.24]
t=1363 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +26t STALE(ended,age=51) [T 0.00 P 0.00 B 4.94]
t=1376 A0 deposit(target=0,slot=1) -> success +12t [T 0.00 P 2.96 B 4.80]
t=1406 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=69) [T 0.00 P 1.78 B 4.47]
t=1426 A1 deposit(target=0,slot=3) -> success +19t STALE(ended,age=19) [T 2.98 P 0.99 B 4.25]
t=1451 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.01 B 3.97]
t=1474 A1 deposit(target=0,slot=0) -> success +22t [T 1.82 P 0.00 B 5.72]
t=1507 A0 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=55) [T 1.03 P 0.00 B 5.35]
t=1530 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.48 P 0.00 B 5.10]
t=1549 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 0.02 P 0.00 B 4.89]
t=1571 A0 deposit(target=0,slot=1) -> success +21t STALE(ended,age=21) [T 0.00 P 2.96 B 4.65]
