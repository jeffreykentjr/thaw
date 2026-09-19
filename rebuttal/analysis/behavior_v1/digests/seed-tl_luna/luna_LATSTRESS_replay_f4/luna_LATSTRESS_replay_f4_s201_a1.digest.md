## H. HEADER
t=0-1421 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s201_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=201
t=0-1421 outcome=loss survival=1421/3500 realized_gap=25.19 cv=0.33 turns: decision=59 dispatch=50 dispatch_all=50 observe=4 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1421 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.083 censored=False infra_excluded=False
t=0-1421 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1421 digest_version=1.1 est_tokens=3509 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=696 20% T=15.3/30 P=3.6/30 B=12.3/30 I=100.0
t=1043 30% T=7.0/30 P=0.0/30(OFF) B=8.5/30 I=84.5
t=1387 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.7/30 I=20.0
t=1022 thermal first < 25% of max (7.47/30)
t=1217 thermal first < 10% of max (2.79/30)
t=452 power first < 25% of max (7.21/30)
t=637 power first < 10% of max (2.93/30)
t=1163 biofilter first < 25% of max (7.16/30)
t=1335-1421 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 process
t=947-1217 power OFFLINE 270t | at onset: A0 Z3 gather, A1 Z1 gather:started
t=1313-1421 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 process:started
t=947 integrity first < 100 (98.95)
t=1421 integrity floor 0.00
t=1421 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-801 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 20t | process x4 | deposit x4 thermal [T 9.6->16.3] | idle 671t in 16 spans (long: t=88-115,t=119-175,t=179-211,t=215-259,t=260-318,t=334-382,t=388-432,t=452-477,t=483-534,t=560-616,t=654-801) | turns: 14 dispatch, 1 observe, 0 clock, 2 fail
t=802-1263 A0.C2 Z0>Z3 24t | gather x4 node10x4 cryo 15u | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 410t in 8 spans (long: t=813-868,t=872-922,t=926-974,t=978-1021,t=1025-1084,t=1096-1162,t=1173-1216,t=1217-1263) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1264-1421 A0.C3 Z0>Z1 25t | gather x1 node7 ore 20u | >Z0 ?t | idle 128t in 3 spans (long: t=1279-1334,t=1338-1386,t=1387-1412) | turns: 3 dispatch, 0 observe, 0 clock, 1 fail
t=0-1421 A0 SUMMARY cycles=3 slots/trip={1: 1, 4: 2} lane_mix={'thermal': 5, 'power': 4} mean_cycle=455t idle=1209t (85.1% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 11, 'process': 5, 'deposit': 6}
t=67-825 A1.C1 Z0>Z3 18t | gather x4 node10x4 cryo 20u | >Z0 22t | process x4 | deposit x4 power [P 6.2->6.5] | idle 689t in 16 spans (long: t=102-155,t=159-194,t=198-239,t=243-295,t=296-338,t=350-403,t=409-515,t=516-594,t=600-676,t=774-825) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=826-1421 A1.C2 Z0>Z1 43t | gather x4 node8x4 xeno 15u | >Z0 19t | process x3 | deposit x2 biofilter [B 6.6->9.0] | idle 459t in 10 spans (long: t=841-897,t=901-946,t=950-995,t=999-1042,t=1046-1106,t=1122-1193,t=1204-1239,t=1240-1288,t=1323-1361) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=0-1421 A1 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'power': 4, 'biofilter': 4} mean_cycle=676t idle=1148t (80.8% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 9, 'process': 7, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=36 max=42 over 59 turns
t=0 E.2 STALE-basis dispatches: 36/55 dispatch turns (basis action already ended: 29; arrival bets while basis showed en route: 7; failed among stale: 5; basis age p50=49 max=111 ticks). Per-dispatch flags are in the step list.
t=259 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=212); STALE basis t=212 showed gather in flight, ended ~t=215
t=295 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=240); STALE basis t=240 showed gather in flight, ended ~t=243
t=616 E.5 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [heat3,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=555); STALE basis t=555 showed process in flight, ended ~t=560
t=676 E.6 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=595); STALE basis t=595 showed process in flight, ended ~t=600
t=947-1217 E.7 integrity 100.0->58.6 over 11 steps (declining)
t=947 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z1 gather:started
t=947 E.9 n_offline 0->1
t=1217 E.10 power back ONLINE (offline since t=947)
t=1217 E.11 n_offline 1->0
t=1313-1421 E.12 integrity 58.6->0.0 over 6 steps (declining)
t=1313 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:started
t=1313 E.14 n_offline 0->1
t=1335 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 process
t=1335 E.16 n_offline 1->2
t=1386 E.17 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1335); STALE basis t=1335 showed gather in flight, ended ~t=1338
t=1423 E.18 terminal_state -> terminal_loss
t=1042-1421 TERMINAL SEGMENT (last 15 decision turns):
t=1042 A1 gather(resource_node=8) -> started +20t STALE(ended,age=46) [T 6.97 P 0.00 B 8.49]
t=1084 A0 move_to(target_zone=0) -> pending +41t STALE(ended,age=62) [T 5.96 P 0.00 B 8.02]
t=1106 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=63) [T 5.43 P 0.00 B 7.78]
t=1126 A0 observe() -> ok +19t [T 4.98 P 0.00 B 7.57]
t=1162 A0 process(input_slot=0,station=0) -> started +36t [T 4.09 P 0.00 B 7.16]
t=1193 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=86) [T 3.34 P 0.00 B 6.82]
t=1216 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=53) [T 2.79 P 2.96 B 6.56]
t=1239 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=45) [T 2.24 P 2.06 B 8.31]
t=1263 A0 move_to(target_zone=1) -> pending +23t [T 1.66 P 1.11 B 8.05]
t=1288 A1 process(input_slot=1,station=0) -> started +24t [T 1.06 P 0.13 B 7.77]
t=1312 A1 process(input_slot=2,station=0) -> started +23t STALE(ended,age=23) [T 0.49 P 0.00 B 7.50]
t=1334 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=70) [T 0.00 P 0.00 B 7.26]
t=1361 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=48) [T 0.00 P 0.00 B 8.96]
t=1386 A0 gather(resource_node=7) -> failed_precondition valid=false +24t STALE(ended,age=51) [T 0.00 P 0.00 B 8.69]
t=1412 A0 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 8.40]
t=1193-1421 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1193 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=86) [T 3.34 P 0.00 B 6.82]
t=1216 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=53) [T 2.79 P 2.96 B 6.56]
t=1239 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=45) [T 2.24 P 2.06 B 8.31]
t=1263 A0 move_to(target_zone=1) -> pending +23t [T 1.66 P 1.11 B 8.05]
t=1288 A1 process(input_slot=1,station=0) -> started +24t [T 1.06 P 0.13 B 7.77]
t=1312 A1 process(input_slot=2,station=0) -> started +23t STALE(ended,age=23) [T 0.49 P 0.00 B 7.50]
t=1334 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=70) [T 0.00 P 0.00 B 7.26]
t=1361 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=48) [T 0.00 P 0.00 B 8.96]
t=1386 A0 gather(resource_node=7) -> failed_precondition valid=false +24t STALE(ended,age=51) [T 0.00 P 0.00 B 8.69]
t=1412 A0 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 8.40]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:6
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:8 A1:4
t=700-1050 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:9
t=1050-1400 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:6
t=1400-1750 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1
t=25-37 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=37 A1 observe() -> ok +12t [T 19.11 P 23.54 B 19.59]
t=52 A0 move_to(target_zone=1) -> pending +15t [T 18.73 P 22.91 B 19.41]
t=66 A1 move_to(target_zone=3) -> pending +13t [T 18.39 P 22.36 B 19.26]
t=84 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=31) [T 17.96 P 21.65 B 19.06]
t=98 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=31) [T 17.62 P 21.10 B 18.91]
t=115 A0 gather(resource_node=7) -> started +16t STALE(ended,age=30) [T 17.22 P 20.43 B 18.72]
t=155 A1 gather(resource_node=10) -> started +39t STALE(ended,age=56) [T 16.26 P 18.86 B 18.28]
t=175 A0 gather(resource_node=7) -> started +19t STALE(ended,age=59) [T 15.78 P 18.07 B 18.06]
t=194 A1 gather(resource_node=10) -> started +18t STALE(ended,age=38) [T 15.32 P 17.32 B 17.85]
t=211 A0 gather(resource_node=7) -> started +16t STALE(ended,age=35) [T 14.91 P 16.66 B 17.66]
t=239 A1 gather(resource_node=10) -> started +27t STALE(ended,age=44) [T 14.24 P 15.55 B 17.35]
t=259 A0 gather(resource_node=7) -> failed_precondition valid=false +19t STALE(ended,age=47) [T 13.76 P 14.77 B 17.13]
t=295 A1 gather(resource_node=10) -> failed_precondition valid=false +35t STALE(ended,age=55) [T 12.90 P 13.35 B 16.73]
t=318 A0 move_to(target_zone=0) -> pending +22t [T 12.34 P 12.44 B 16.48]
t=338 A1 move_to(target_zone=0) -> pending +19t [T 11.86 P 11.66 B 16.26]
t=361 A0 observe() -> ok +22t [T 11.34 P 10.79 B 16.01]
t=382 A0 process(input_slot=0,station=0) -> started +21t [T 10.81 P 9.93 B 15.77]
t=403 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=64) [T 10.30 P 9.10 B 15.54]
t=432 A0 process(input_slot=1,station=0) -> started +28t STALE(ended,age=49) [T 9.61 P 7.96 B 15.22]
t=451 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=18) [T 12.15 P 7.21 B 15.01]
t=477 A0 process(input_slot=2,station=0) -> started +25t [T 11.53 P 6.19 B 14.72]
t=515 A1 deposit(target=0,slot=0) -> success +37t STALE(ended,age=111) [T 10.62 P 7.69 B 14.30]
t=534 A0 deposit(target=0,slot=1) -> success +18t STALE(ended,age=56) [T 13.16 P 6.94 B 14.09]
t=554 A0 process(input_slot=3,station=0) -> started +19t [T 12.68 P 6.16 B 13.87]
t=594 A1 process(input_slot=1,station=0) -> started +39t [T 11.72 P 4.58 B 13.43]
t=616 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=61) [T 11.19 P 3.71 B 13.19]
t=636 A0 deposit(target=0,slot=0) -> success +19t [T 13.71 P 2.93 B 12.97]
t=653 A0 deposit(target=0,slot=1) -> success +16t [T 16.30 P 2.26 B 12.78]
t=676 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=81) [T 15.75 P 1.35 B 12.53]
t=695 A1 deposit(target=0,slot=0) -> success +18t [T 15.30 P 3.61 B 12.32]
t=716 A1 process(input_slot=2,station=0) -> started +20t [T 14.79 P 2.78 B 12.08]
t=735 A1 process(input_slot=3,station=0) -> started +18t STALE(ended,age=18) [T 14.34 P 2.03 B 11.87]
t=755 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 13.86 P 4.24 B 11.65]
t=773 A1 deposit(target=0,slot=1) -> success +17t [T 13.42 P 6.54 B 11.46]
t=801 A0 move_to(target_zone=3) -> pending +27t [T 12.75 P 5.43 B 11.15]
t=825 A1 move_to(target_zone=1) -> pending +23t [T 12.18 P 4.49 B 10.88]
t=868 A0 gather(resource_node=10) -> started +42t STALE(arrival_bet,age=66) [T 11.14 P 2.80 B 10.41]
t=897 A1 gather(resource_node=8) -> started +28t STALE(arrival_bet,age=71) [T 10.45 P 1.65 B 10.09]
t=922 A0 gather(resource_node=10) -> started +24t STALE(ended,age=53) [T 9.85 P 0.67 B 9.81]
t=946 A1 gather(resource_node=8) -> started +23t STALE(ended,age=48) [T 9.27 P 0.00 B 9.55]
t=974 A0 gather(resource_node=10) -> started +27t STALE(ended,age=51) [T 8.60 P 0.00 B 9.24]
t=995 A1 gather(resource_node=8) -> started +20t STALE(ended,age=48) [T 8.10 P 0.00 B 9.00]
t=1021 A0 gather(resource_node=10) -> started +25t STALE(ended,age=46) [T 7.47 P 0.00 B 8.72]
t=1042 A1 gather(resource_node=8) -> started +20t STALE(ended,age=46) [T 6.97 P 0.00 B 8.49]
t=1084 A0 move_to(target_zone=0) -> pending +41t STALE(ended,age=62) [T 5.96 P 0.00 B 8.02]
t=1106 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=63) [T 5.43 P 0.00 B 7.78]
t=1126 A0 observe() -> ok +19t [T 4.98 P 0.00 B 7.57]
t=1162 A0 process(input_slot=0,station=0) -> started +36t [T 4.09 P 0.00 B 7.16]
t=1193 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=86) [T 3.34 P 0.00 B 6.82]
t=1216 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=53) [T 2.79 P 2.96 B 6.56]
t=1239 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=45) [T 2.24 P 2.06 B 8.31]
t=1263 A0 move_to(target_zone=1) -> pending +23t [T 1.66 P 1.11 B 8.05]
t=1288 A1 process(input_slot=1,station=0) -> started +24t [T 1.06 P 0.13 B 7.77]
t=1312 A1 process(input_slot=2,station=0) -> started +23t STALE(ended,age=23) [T 0.49 P 0.00 B 7.50]
t=1334 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=70) [T 0.00 P 0.00 B 7.26]
t=1361 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=48) [T 0.00 P 0.00 B 8.96]
t=1386 A0 gather(resource_node=7) -> failed_precondition valid=false +24t STALE(ended,age=51) [T 0.00 P 0.00 B 8.69]
t=1412 A0 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 8.40]
