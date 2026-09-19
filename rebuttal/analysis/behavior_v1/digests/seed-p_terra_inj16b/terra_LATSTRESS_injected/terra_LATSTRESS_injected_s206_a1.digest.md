## H. HEADER
t=0-1327 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s206_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=206
t=0-1327 outcome=loss survival=1327/3500 realized_gap=27.22 cv=0.55 turns: decision=54 dispatch=43 dispatch_all=43 observe=7 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1327 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=9/9/9/9 cost_usd=0.736 censored=False infra_excluded=False
t=0-1327 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1327 digest_version=1.1 est_tokens=3362 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=337 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=691 20% T=9.4/30 P=6.8/30 B=12.4/30 I=100.0
t=1041 30% T=4.0/30 P=0.9/30 B=8.5/30 I=81.2
t=648 thermal first < 25% of max (7.45/30)
t=989 thermal first < 10% of max (2.26/30)
t=544 power first < 25% of max (6.59/30)
t=812 power first < 10% of max (2.04/30)
t=1139 biofilter first < 25% of max (7.43/30)
t=1212-1327 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 R1>Z2@0.11 move:pending
t=881-989 power OFFLINE 108t | at onset: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1077-1095 power OFFLINE 18t | at onset: A0 Z0 process, A1 Z0 process:started
t=1191-1327 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 deposit
t=881 integrity first < 100 (97.30)
t=1327 integrity floor 0.00
t=1327 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=57-716 A0.C1 Z0>Z3 22t | gather x3 node10x3 cryo 10u | >Z0 20t | process x3 (1 stalls) | deposit x3 power [P 10.9->6.8] | idle 601t in 13 spans (long: t=68-98,t=102-144,t=148-190,t=194-244,t=256-294,t=322-382,t=383-409,t=415-570,t=590-623,t=629-690,t=691-716) | turns: 11 dispatch, 1 observe, 0 clock, 2 fail
t=717-1114 A0.C2 Z0>Z3 24t | gather x2 node10x2 cryo 5u | >Z0 19t | process x2 | deposit x2 power [P 0.0->3.0] | idle 347t in 8 spans (long: t=728-760,t=764-811,t=815-861,t=907-988,t=989-1058,t=1064-1094) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1115-1327 A0.C3 Z0>Z1 24t | gather x1 node7 ore | >Z0 20t | process x1 | idle 147t in 4 spans (long: t=1130-1190,t=1194-1232,t=1283-1308) | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-1327 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 3: 1} lane_mix={'power': 5, 'thermal': 1} mean_cycle=423t idle=1095t (82.5% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 6, 'process': 7, 'deposit': 7}
t=79-740 A1.C1 Z0>Z1 20t | gather x3 node7x3 ore 10u | >Z0 30t | process x2 | deposit x2 thermal [T 8.2->10.0] | idle 603t in 10 spans (long: t=94-121,t=125-165,t=169-213,t=217-264,t=280-336,t=342-514,t=515-543,t=549-647,t=666-740) | turns: 9 dispatch, 1 observe, 0 clock, 1 fail
t=741-1211 A1.C2 Z0>Z1 20t | gather x2 node8x2 xeno 10u | >Z0 16t | process x2 | deposit x1 thermal [T 1.8->4.0] deposit x1 biofilter [B 7.4->9.1] | idle 407t in 8 spans (long: t=756-782,t=786-840,t=844-880,t=896-924,t=935-1040,t=1041-1076,t=1087-1164,t=1165-1211) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1212-1327 A1.C3 Z0>Z2 21t | gather x1 node9 ore 5u | >Z0 18t | idle 65t in 2 spans (long: t=1221-1252,t=1256-1290) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1327 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 3: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=415t idle=1075t (81.0% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 6, 'process': 4, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=30 max=80 over 54 turns
t=0 E.2 STALE-basis dispatches: 28/47 dispatch turns (basis action already ended: 17; arrival bets while basis showed en route: 11; failed among stale: 4; basis age p50=43 max=160 ticks). Per-dispatch flags are in the step list.
t=294 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=245); STALE basis t=245 showed move in flight, ended ~t=256
t=570 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=410); STALE basis t=410 showed process in flight, ended ~t=415
t=647 E.5 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=544); STALE basis t=544 showed process in flight, ended ~t=549
t=881-989 E.6 integrity 100.0->81.2 over 5 steps (declining)
t=881 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=881 E.8 n_offline 0->1
t=989 E.9 power back ONLINE (offline since t=881)
t=989 E.10 n_offline 1->0
t=1077-1095 E.11 integrity 81.2->76.7 over 2 steps (declining)
t=1077 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1077 E.13 n_offline 0->1
t=1095 E.14 power back ONLINE (offline since t=1077)
t=1095 E.15 n_offline 1->0
t=1191-1327 E.16 integrity 76.7->0.0 over 8 steps (declining)
t=1191 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 deposit
t=1191 E.18 n_offline 0->1
t=1212 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R1>Z2@0.11 move:pending
t=1212 E.20 n_offline 1->2
t=1308 E.21 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1273); STALE basis t=1273 showed process in flight, ended ~t=1283
t=1328 E.22 terminal_state -> terminal_loss
t=1007-1327 TERMINAL SEGMENT (last 15 decision turns):
t=1007 A1 observe() -> ok +18t [T 1.83 P 2.25 B 8.88]
t=1040 A1 deposit(target=0,slot=3) -> success +33t [T 4.02 P 0.91 B 8.51]
t=1058 A0 process(input_slot=1,station=0) -> started +17t [T 3.58 P 0.21 B 8.31]
t=1076 A1 process(input_slot=0,station=0) -> started +17t [T 3.15 P 0.00 B 8.11]
t=1094 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=35) [T 2.72 P 2.96 B 7.91]
t=1114 A0 move_to(target_zone=1) -> pending +19t [T 2.24 P 2.17 B 7.69]
t=1139 A1 observe() -> ok +24t [T 1.66 P 1.23 B 7.43]
t=1164 A1 deposit(target=0,slot=2) -> success +25t [T 1.04 P 0.21 B 9.14]
t=1190 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=75) [T 0.42 P 0.00 B 8.85]
t=1211 A1 move_to(target_zone=2) -> pending +20t [T 0.00 P 0.00 B 8.62]
t=1232 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=41) [T 0.00 P 0.00 B 8.39]
t=1252 A1 gather(resource_node=9) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 8.17]
t=1272 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 7.95]
t=1290 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 0.00 P 0.00 B 7.75]
t=1308 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=35) [T 0.00 P 0.00 B 7.55]
t=1094-1327 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1094 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=35) [T 2.72 P 2.96 B 7.91]
t=1114 A0 move_to(target_zone=1) -> pending +19t [T 2.24 P 2.17 B 7.69]
t=1164 A1 deposit(target=0,slot=2) -> success +25t [T 1.04 P 0.21 B 9.14]
t=1190 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=75) [T 0.42 P 0.00 B 8.85]
t=1211 A1 move_to(target_zone=2) -> pending +20t [T 0.00 P 0.00 B 8.62]
t=1232 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=41) [T 0.00 P 0.00 B 8.39]
t=1252 A1 gather(resource_node=9) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 8.17]
t=1272 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 7.95]
t=1290 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 0.00 P 0.00 B 7.75]
t=1308 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=35) [T 0.00 P 0.00 B 7.55]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:6
t=350-700 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:3
t=700-1050 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=1050-1400 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:5
t=15-32 longest consecutive observe run: 2 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=32 A1 observe() -> ok +17t [T 19.23 P 23.74 B 19.65]
t=56 A0 move_to(target_zone=3) -> pending +24t [T 18.63 P 22.76 B 19.37]
t=78 A1 move_to(target_zone=1) -> pending +21t [T 18.10 P 21.89 B 19.13]
t=98 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=41) [T 17.62 P 21.10 B 18.91]
t=121 A1 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=42) [T 17.07 P 20.20 B 18.65]
t=144 A0 gather(resource_node=10) -> started +22t STALE(ended,age=45) [T 16.52 P 19.29 B 18.40]
t=165 A1 gather(resource_node=7) -> started +20t STALE(ended,age=43) [T 16.02 P 18.47 B 18.17]
t=190 A0 gather(resource_node=10) -> started +24t STALE(ended,age=45) [T 15.42 P 17.48 B 17.89]
t=213 A1 gather(resource_node=7) -> started +22t STALE(ended,age=47) [T 14.86 P 16.58 B 17.64]
t=244 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=53) [T 14.12 P 15.36 B 17.30]
t=264 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=50) [T 13.64 P 14.57 B 17.07]
t=294 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +29t STALE(arrival_bet,age=49) [T 12.92 P 13.39 B 16.74]
t=316 A0 process(input_slot=0,station=0) -> started +21t [T 12.39 P 12.52 B 16.50]
t=336 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=71) [T 11.91 P 11.74 B 16.28]
t=359 A0 observe() -> ok +22t [T 11.38 P 10.87 B 16.04]
t=382 A0 deposit(target=0,slot=3) -> success +23t [T 10.81 P 12.93 B 15.77]
t=409 A0 process(input_slot=1,station=0) -> started +26t [T 10.16 P 11.86 B 15.47]
t=490 A1 observe() -> ok +80t [T 8.24 P 8.71 B 14.59]
t=514 A1 deposit(target=0,slot=3) -> success +24t [T 10.64 P 7.73 B 14.31]
t=543 A1 process(input_slot=1,station=0) -> started +28t [T 9.94 P 6.59 B 13.99]
t=570 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +26t STALE(ended,age=160) [T 9.30 P 5.53 B 13.70]
t=589 A0 deposit(target=0,slot=0) -> success +18t [T 8.84 P 7.78 B 13.49]
t=623 A0 process(input_slot=2,station=0) -> started +33t [T 8.02 P 6.44 B 13.11]
t=647 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=103) [T 7.45 P 5.49 B 12.85]
t=665 A1 deposit(target=0,slot=0) -> success +17t [T 10.02 P 4.79 B 12.65]
t=690 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=66) [T 9.42 P 6.80 B 12.37]
t=716 A0 move_to(target_zone=3) -> pending +25t [T 8.79 P 5.78 B 12.08]
t=740 A1 move_to(target_zone=1) -> pending +23t [T 8.22 P 4.83 B 11.82]
t=760 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=43) [T 7.74 P 4.05 B 11.60]
t=782 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=41) [T 7.21 P 3.18 B 11.36]
t=811 A0 gather(resource_node=10) -> started +28t STALE(ended,age=50) [T 6.51 P 2.04 B 11.04]
t=840 A1 gather(resource_node=8) -> started +28t STALE(ended,age=57) [T 5.82 P 0.90 B 10.72]
t=861 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=49) [T 5.31 P 0.07 B 10.48]
t=880 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=39) [T 4.86 P 0.00 B 10.27]
t=896 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=34) [T 4.47 P 0.00 B 10.10]
t=924 A1 process(input_slot=2,station=0) -> started +27t STALE(arrival_bet,age=43) [T 3.80 P 0.00 B 9.79]
t=958 A0 observe() -> ok +33t [T 3.01 P 0.00 B 9.42]
t=988 A0 deposit(target=0,slot=2) -> success +30t [T 2.26 P 2.96 B 9.08]
t=1007 A1 observe() -> ok +18t [T 1.83 P 2.25 B 8.88]
t=1040 A1 deposit(target=0,slot=3) -> success +33t [T 4.02 P 0.91 B 8.51]
t=1058 A0 process(input_slot=1,station=0) -> started +17t [T 3.58 P 0.21 B 8.31]
t=1076 A1 process(input_slot=0,station=0) -> started +17t [T 3.15 P 0.00 B 8.11]
t=1094 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=35) [T 2.72 P 2.96 B 7.91]
t=1114 A0 move_to(target_zone=1) -> pending +19t [T 2.24 P 2.17 B 7.69]
t=1139 A1 observe() -> ok +24t [T 1.66 P 1.23 B 7.43]
t=1164 A1 deposit(target=0,slot=2) -> success +25t [T 1.04 P 0.21 B 9.14]
t=1190 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=75) [T 0.42 P 0.00 B 8.85]
t=1211 A1 move_to(target_zone=2) -> pending +20t [T 0.00 P 0.00 B 8.62]
t=1232 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=41) [T 0.00 P 0.00 B 8.39]
t=1252 A1 gather(resource_node=9) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 8.17]
t=1272 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 7.95]
t=1290 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 0.00 P 0.00 B 7.75]
t=1308 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=35) [T 0.00 P 0.00 B 7.55]
