## H. HEADER
t=0-1346 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s222_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=222
t=0-1346 outcome=loss survival=1346/3500 realized_gap=31.44 cv=0.54 turns: decision=51 dispatch=42 dispatch_all=42 observe=9 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1346 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=9/9/9/9 cost_usd=0.065 censored=False infra_excluded=False
t=0-1346 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1346 digest_version=1.1 est_tokens=2882 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=681 20% T=9.7/30 P=4.2/30 B=12.5/30 I=100.0
t=1039 30% T=4.1/30 P=0.0/30(OFF) B=8.5/30 I=73.6
t=797 thermal first < 25% of max (6.87/30)
t=964 thermal first < 10% of max (2.86/30)
t=456 power first < 25% of max (7.05/30)
t=767 power first < 10% of max (0.81/30)
t=1211-1346 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=797-894 power OFFLINE 97t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=987-1211 power OFFLINE 224t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1287-1346 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=797 integrity first < 100 (98.50)
t=1346 integrity floor 0.00
t=1346 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-581 A0.C1 Z0>Z1 29t | gather x3 node7x3 ore 10u | >Z0 19t | process x3 | deposit x2 thermal [T 11.2->16.3] | idle 464t in 10 spans (long: t=69-101,t=105-152,t=156-186,t=190-219,t=235-325,t=406-581) | turns: 10 dispatch, 2 observe, 0 clock, 0 fail
t=582-1233 A0.C2 Z0>Z1 28t | gather x3 node8x3 xeno 10u | >Z0 25t | process x3 | deposit x1 thermal [T 2.9->5.3] deposit x2 biofilter [B 8.1->11.4] | idle 572t in 11 spans (long: t=597-631,t=663-766,t=770-838,t=854-986,t=1108-1143,t=1144-1233) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=1234-1346 A0.C3 Z0>Z1 19t | gather x1 node7 ore | >Z0 ?t | idle 89t in 2 spans (long: t=1249-1286,t=1290-1342) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1346 A0 SUMMARY cycles=3 slots/trip={1: 1, 3: 2} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=430t idle=1125t (83.6% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 5}
t=67-609 A1.C1 Z0>Z3 16t | gather x3 node10x3 cryo 10u | >Z0 52t | process x3 | deposit x2 power [P 6.2->9.1] | idle 487t in 10 spans (long: t=78-118,t=122-169,t=173-201,t=205-238,t=250-439,t=483-518,t=519-556,t=557-609) | turns: 10 dispatch, 1 observe, 0 clock, 0 fail
t=610-1252 A1.C2 Z0>Z3 22t | gather x1 node10 cryo | >Z0 42t | process x1 | deposit x2 power [P 0.0->3.0] | idle 602t in 6 spans (long: t=621-704,t=708-796,t=808-893,t=894-1170,t=1181-1210,t=1211-1252) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=1253-1346 A1.C3 Z0>Z1 34t | gather x1 node7 ore | idle 44t in 1 spans (long: t=1268-1312) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1346 A1 SUMMARY cycles=3 slots/trip={1: 2, 3: 1} lane_mix={'power': 4, 'thermal': 1} mean_cycle=426t idle=1133t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 5, 'gather': 5, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=37 max=70 over 51 turns
t=0 E.2 STALE-basis dispatches: 24/42 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=34 max=106 ticks). Per-dispatch flags are in the step list.
t=797-894 E.3 integrity 100.0->84.1 over 4 steps (declining)
t=797 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=797 E.5 n_offline 0->1
t=894 E.6 power back ONLINE (offline since t=797)
t=894 E.7 n_offline 1->0
t=987-1346 E.8 integrity 84.1->0.0 over 15 steps (declining)
t=987 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=987 E.10 n_offline 0->1
t=1211 E.11 power back ONLINE (offline since t=987)
t=1211 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=1287 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1287 E.14 n_offline 1->2
t=1352 E.15 terminal_state -> terminal_loss
t=964-1346 TERMINAL SEGMENT (last 15 decision turns):
t=964 A0 observe() -> ok +70t [T 2.86 P 0.21 B 9.36]
t=986 A0 deposit(target=0,slot=1) -> success +22t [T 5.31 P 0.00 B 9.10]
t=1011 A0 process(input_slot=0,station=0) -> started +24t [T 4.71 P 0.00 B 8.83]
t=1038 A0 process(input_slot=2,station=0) -> started +26t STALE(ended,age=26) [T 4.06 P 0.00 B 8.53]
t=1073 A0 process(input_slot=3,station=0) -> started +34t STALE(ended,age=34) [T 3.22 P 0.00 B 8.14]
t=1107 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=33) [T 2.41 P 0.00 B 9.77]
t=1143 A0 deposit(target=0,slot=1) -> success +35t [T 1.54 P 0.00 B 11.37]
t=1170 A1 process(input_slot=0,station=0) -> started +26t [T 0.90 P 0.00 B 11.07]
t=1192 A1 observe() -> ok +21t [T 0.39 P 0.00 B 10.84]
t=1210 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 10.63]
t=1233 A0 move_to(target_zone=1) -> pending +22t [T 0.00 P 2.06 B 10.38]
t=1252 A1 move_to(target_zone=1) -> pending +18t [T 0.00 P 1.31 B 10.17]
t=1286 A0 gather(resource_node=7) -> started +33t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 9.79]
t=1312 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 9.50]
t=1342 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=55) [T 0.00 P 0.00 B 9.17]
t=1073-1346 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1073 A0 process(input_slot=3,station=0) -> started +34t STALE(ended,age=34) [T 3.22 P 0.00 B 8.14]
t=1107 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=33) [T 2.41 P 0.00 B 9.77]
t=1143 A0 deposit(target=0,slot=1) -> success +35t [T 1.54 P 0.00 B 11.37]
t=1170 A1 process(input_slot=0,station=0) -> started +26t [T 0.90 P 0.00 B 11.07]
t=1210 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 10.63]
t=1233 A0 move_to(target_zone=1) -> pending +22t [T 0.00 P 2.06 B 10.38]
t=1252 A1 move_to(target_zone=1) -> pending +18t [T 0.00 P 1.31 B 10.17]
t=1286 A0 gather(resource_node=7) -> started +33t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 9.79]
t=1312 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 9.50]
t=1342 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=55) [T 0.00 P 0.00 B 9.17]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=350-700 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=700-1050 dispatch=8 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=1050-1400 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=24-36 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=36 A1 observe() -> ok +12t [T 19.14 P 23.58 B 19.60]
t=53 A0 move_to(target_zone=1) -> pending +17t [T 18.70 P 22.87 B 19.40]
t=66 A1 move_to(target_zone=3) -> pending +12t [T 18.39 P 22.36 B 19.26]
t=83 A0 observe() -> ok +16t [T 18.01 P 21.73 B 19.08]
t=101 A0 gather(resource_node=7) -> started +18t [T 17.55 P 20.99 B 18.87]
t=118 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=51) [T 17.14 P 20.32 B 18.69]
t=152 A0 gather(resource_node=7) -> started +33t STALE(ended,age=50) [T 16.33 P 18.98 B 18.31]
t=169 A1 gather(resource_node=10) -> started +16t STALE(ended,age=50) [T 15.92 P 18.31 B 18.12]
t=186 A0 gather(resource_node=7) -> started +16t STALE(ended,age=33) [T 15.51 P 17.64 B 17.94]
t=201 A1 gather(resource_node=10) -> started +14t STALE(ended,age=31) [T 15.15 P 17.05 B 17.77]
t=219 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=32) [T 14.72 P 16.34 B 17.57]
t=238 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=36) [T 14.26 P 15.59 B 17.36]
t=291 A0 observe() -> ok +52t [T 13.02 P 13.55 B 16.79]
t=325 A0 process(input_slot=0,station=0) -> started +34t [T 12.18 P 12.17 B 16.40]
t=346 A0 process(input_slot=1,station=0) -> started +20t STALE(ended,age=20) [T 11.67 P 11.34 B 16.17]
t=367 A0 process(input_slot=2,station=0) -> started +20t STALE(ended,age=20) [T 11.17 P 10.52 B 15.94]
t=387 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 13.69 P 9.73 B 15.72]
t=405 A0 deposit(target=0,slot=3) -> success +17t [T 16.26 P 9.02 B 15.52]
t=422 A1 observe() -> ok +16t [T 15.87 P 8.39 B 15.34]
t=439 A1 process(input_slot=0,station=0) -> started +17t [T 15.44 P 7.68 B 15.14]
t=455 A1 process(input_slot=1,station=0) -> started +15t STALE(ended,age=15) [T 15.06 P 7.05 B 14.97]
t=477 A1 process(input_slot=2,station=0) -> started +21t STALE(ended,age=21) [T 14.53 P 6.19 B 14.72]
t=518 A1 deposit(target=0,slot=0) -> success +40t STALE(ended,age=40) [T 13.54 P 7.57 B 14.27]
t=556 A1 deposit(target=0,slot=3) -> success +37t [T 12.63 P 9.08 B 13.85]
t=581 A0 move_to(target_zone=1) -> pending +24t [T 12.03 P 8.09 B 13.57]
t=609 A1 move_to(target_zone=3) -> pending +27t [T 11.36 P 6.99 B 13.27]
t=631 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=49) [T 10.83 P 6.12 B 13.02]
t=659 A0 gather(resource_node=8) -> started +27t STALE(ended,age=27) [T 10.16 P 5.02 B 12.71]
t=681 A1 observe() -> ok +21t [T 9.66 P 4.20 B 12.48]
t=704 A1 gather(resource_node=10) -> started +23t [T 9.08 P 3.25 B 12.22]
t=766 A0 gather(resource_node=8) -> started +61t STALE(ended,age=106) [T 7.59 P 0.81 B 11.53]
t=796 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=91) [T 6.87 P 0.00 B 11.20]
t=838 A0 move_to(target_zone=0) -> pending +41t STALE(ended,age=71) [T 5.86 P 0.00 B 10.74]
t=864 A1 observe() -> ok +25t [T 5.26 P 0.00 B 10.46]
t=893 A1 deposit(target=0,slot=1) -> success +29t [T 4.54 P 2.96 B 10.13]
t=964 A0 observe() -> ok +70t [T 2.86 P 0.21 B 9.36]
t=986 A0 deposit(target=0,slot=1) -> success +22t [T 5.31 P 0.00 B 9.10]
t=1011 A0 process(input_slot=0,station=0) -> started +24t [T 4.71 P 0.00 B 8.83]
t=1038 A0 process(input_slot=2,station=0) -> started +26t STALE(ended,age=26) [T 4.06 P 0.00 B 8.53]
t=1073 A0 process(input_slot=3,station=0) -> started +34t STALE(ended,age=34) [T 3.22 P 0.00 B 8.14]
t=1107 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=33) [T 2.41 P 0.00 B 9.77]
t=1143 A0 deposit(target=0,slot=1) -> success +35t [T 1.54 P 0.00 B 11.37]
t=1170 A1 process(input_slot=0,station=0) -> started +26t [T 0.90 P 0.00 B 11.07]
t=1192 A1 observe() -> ok +21t [T 0.39 P 0.00 B 10.84]
t=1210 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 10.63]
t=1233 A0 move_to(target_zone=1) -> pending +22t [T 0.00 P 2.06 B 10.38]
t=1252 A1 move_to(target_zone=1) -> pending +18t [T 0.00 P 1.31 B 10.17]
t=1286 A0 gather(resource_node=7) -> started +33t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 9.79]
t=1312 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 9.50]
t=1342 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=55) [T 0.00 P 0.00 B 9.17]
