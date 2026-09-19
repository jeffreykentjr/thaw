## H. HEADER
t=0-1383 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s210_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=210
t=0-1383 outcome=loss survival=1383/3500 realized_gap=37.03 cv=0.45 turns: decision=55 dispatch=36 dispatch_all=36 observe=19 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1383 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.073 censored=False infra_excluded=False
t=0-1383 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1383 digest_version=1.1 est_tokens=2834 compressed=none warnings=0

## M. BUFFER MILESTONES
t=27 0% T=19.4/30 P=23.9/30 B=19.7/30 I=100.0
t=342 10% T=11.8/30 P=11.5/30 B=16.2/30 I=100.0
t=676 20% T=12.8/30 P=1.4/30 B=12.5/30 I=100.0
t=1028 30% T=7.3/30 P=0.0/30(OFF) B=8.7/30 I=63.8
t=905 thermal first < 25% of max (7.28/30)
t=1228 thermal first < 10% of max (2.53/30)
t=460 power first < 25% of max (6.89/30)
t=650 power first < 10% of max (2.42/30)
t=1137 biofilter first < 25% of max (7.45/30)
t=1344-1383 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=712-726 power OFFLINE 14t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=807-1119 power OFFLINE 312t | at onset: A0 Z1 gather:started, A1 Z3 move
t=1202-1383 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=712 integrity first < 100 (99.85)
t=1383 integrity floor 0.00
t=1383 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=69-760 A0.C1 Z0>Z1 21t | gather x3 node7x3 ore 15u | >Z0 19t | process x3 | deposit x3 thermal [T 10.1->12.8] | idle 627t in 11 spans (long: t=109-167,t=171-281,t=285-341,t=357-391,t=397-439,t=440-485,t=491-566,t=567-592,t=598-675,t=676-760) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=761-1136 A0.C2 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 22t | process x1 | deposit x1 thermal [T 5.5->7.8] | idle 328t in 5 spans (long: t=776-806,t=810-859,t=875-939,t=950-1007,t=1008-1136) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1137-1383 A0.C3 Z0>Z1 45t | gather x1 node7 ore 5u | >Z0 20t | process x1 | idle 192t in 3 spans (long: t=1152-1201,t=1205-1296,t=1312-1364) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1383 A0 SUMMARY cycles=3 slots/trip={1: 2, 3: 1} lane_mix={'thermal': 5} mean_cycle=437t idle=1147t (82.9% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 6, 'gather': 5, 'process': 5, 'deposit': 4}
t=90-784 A1.C1 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 31t | process x2 | deposit x2 power [P 5.2->3.0] | idle 649t in 8 spans (long: t=101-129,t=133-206,t=210-360,t=372-459,t=465-520,t=521-633,t=639-725,t=726-784) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=785-1181 A1.C2 Z0>Z3 22t | gather x1 node10 cryo | >Z0 23t | process x1 | deposit x1 power [P 0.0->3.0] | idle 357t in 5 spans (long: t=796-821,t=825-881,t=893-1053,t=1064-1118,t=1119-1181) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1182-1383 A1.C3 Z0>Z1 20t | gather x1 node8 xeno | >Z0 27t | idle 115t in 2 spans (long: t=1197-1227,t=1231-1316) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1383 A1 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'power': 3, 'biofilter': 1} mean_cycle=430t idle=1121t (81.1% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=40 max=44 over 55 turns
t=0 E.2 STALE-basis dispatches: 11/36 dispatch turns (basis action already ended: 3; arrival bets while basis showed en route: 8; failed among stale: 0; basis age p50=49 max=153 ticks). Per-dispatch flags are in the step list.
t=712-726 E.3 integrity 100.0->97.9 over 2 steps (declining)
t=712 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=712 E.5 n_offline 0->1
t=726 E.6 power back ONLINE (offline since t=712)
t=726 E.7 n_offline 1->0
t=807-1119 E.8 integrity 97.9->50.3 over 13 steps (declining)
t=807 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=807 E.10 n_offline 0->1
t=1119 E.11 power back ONLINE (offline since t=807)
t=1119 E.12 n_offline 1->0
t=1202-1383 E.13 integrity 50.3->0.0 over 8 steps (declining)
t=1202 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1202 E.15 n_offline 0->1
t=1344 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1344 E.17 n_offline 1->2
t=1385 E.18 terminal_state -> terminal_loss
t=981-1383 TERMINAL SEGMENT (last 15 decision turns):
t=981 A0 observe() -> ok +41t [T 5.46 P 0.00 B 9.17]
t=1007 A0 deposit(target=0,slot=1) -> success +26t [T 7.81 P 0.00 B 8.87]
t=1028 A1 observe() -> ok +20t [T 7.33 P 0.00 B 8.65]
t=1053 A1 process(input_slot=0,station=0) -> started +25t [T 6.70 P 0.00 B 8.36]
t=1097 A1 observe() -> ok +43t [T 5.67 P 0.00 B 7.89]
t=1118 A1 deposit(target=0,slot=1) -> success +21t [T 5.14 P 2.96 B 7.65]
t=1136 A0 move_to(target_zone=1) -> pending +17t [T 4.71 P 2.25 B 7.45]
t=1181 A1 move_to(target_zone=1) -> pending +44t [T 3.63 P 0.48 B 6.95]
t=1201 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=64) [T 3.15 P 0.00 B 6.73]
t=1227 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=45) [T 2.53 P 0.00 B 6.44]
t=1256 A0 observe() -> ok +28t [T 1.86 P 0.00 B 6.13]
t=1296 A0 move_to(target_zone=0) -> pending +40t [T 0.87 P 0.00 B 5.68]
t=1316 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=88) [T 0.39 P 0.00 B 5.46]
t=1344 A0 observe() -> ok +27t [T 0.00 P 0.00 B 5.16]
t=1364 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 4.93]
t=1007-1383 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1007 A0 deposit(target=0,slot=1) -> success +26t [T 7.81 P 0.00 B 8.87]
t=1053 A1 process(input_slot=0,station=0) -> started +25t [T 6.70 P 0.00 B 8.36]
t=1118 A1 deposit(target=0,slot=1) -> success +21t [T 5.14 P 2.96 B 7.65]
t=1136 A0 move_to(target_zone=1) -> pending +17t [T 4.71 P 2.25 B 7.45]
t=1181 A1 move_to(target_zone=1) -> pending +44t [T 3.63 P 0.48 B 6.95]
t=1201 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=64) [T 3.15 P 0.00 B 6.73]
t=1227 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=45) [T 2.53 P 0.00 B 6.44]
t=1296 A0 move_to(target_zone=0) -> pending +40t [T 0.87 P 0.00 B 5.68]
t=1316 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=88) [T 0.39 P 0.00 B 5.46]
t=1364 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 4.93]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=350-700 dispatch=10 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=700-1050 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=9 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:5
t=27-41 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=27 A0 observe() -> ok +26t [T 19.35 P 23.94 B 19.70]
t=41 A1 observe() -> ok +14t [T 19.02 P 23.39 B 19.55]
t=68 A0 move_to(target_zone=1) -> pending +27t [T 18.34 P 22.28 B 19.24]
t=89 A1 move_to(target_zone=3) -> pending +20t [T 17.84 P 21.46 B 19.01]
t=105 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=36) [T 17.46 P 20.83 B 18.83]
t=129 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=39) [T 16.88 P 19.88 B 18.56]
t=151 A0 observe() -> ok +21t [T 16.38 P 19.06 B 18.33]
t=167 A0 gather(resource_node=7) -> started +16t [T 15.97 P 18.39 B 18.15]
t=188 A1 observe() -> ok +20t [T 15.49 P 17.60 B 17.92]
t=206 A1 gather(resource_node=10) -> started +18t [T 15.03 P 16.85 B 17.71]
t=249 A0 observe() -> ok +42t [T 14.02 P 15.20 B 17.25]
t=281 A0 gather(resource_node=7) -> started +32t [T 13.23 P 13.90 B 16.89]
t=301 A0 observe() -> ok +19t [T 12.78 P 13.15 B 16.68]
t=341 A0 move_to(target_zone=0) -> pending +40t [T 11.79 P 11.54 B 16.22]
t=360 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=153) [T 11.34 P 10.79 B 16.01]
t=391 A0 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=49) [T 10.59 P 9.57 B 15.67]
t=411 A0 observe() -> ok +19t [T 10.14 P 8.82 B 15.46]
t=439 A0 deposit(target=0,slot=3) -> success +28t [T 12.44 P 7.68 B 15.14]
t=459 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=98) [T 11.96 P 6.89 B 14.92]
t=485 A0 process(input_slot=1,station=0) -> started +25t [T 11.34 P 5.87 B 14.63]
t=503 A1 observe() -> ok +17t [T 10.93 P 5.20 B 14.45]
t=520 A1 deposit(target=0,slot=2) -> success +17t [T 10.50 P 7.49 B 14.25]
t=544 A0 observe() -> ok +23t [T 9.94 P 6.59 B 13.99]
t=566 A0 deposit(target=0,slot=0) -> success +22t [T 12.39 P 5.68 B 13.74]
t=592 A0 process(input_slot=2,station=0) -> started +25t [T 11.77 P 4.66 B 13.45]
t=610 A1 observe() -> ok +17t [T 11.36 P 3.99 B 13.27]
t=633 A1 process(input_slot=1,station=0) -> started +23t [T 10.78 P 3.05 B 13.00]
t=650 A0 observe() -> ok +16t [T 10.40 P 2.42 B 12.82]
t=675 A0 deposit(target=0,slot=0) -> success +25t [T 12.78 P 1.39 B 12.54]
t=712 A1 observe() -> ok +36t [T 11.91 P 0.00 B 12.14]
t=725 A1 deposit(target=0,slot=0) -> success +13t [T 11.58 P 2.96 B 11.99]
t=760 A0 move_to(target_zone=1) -> pending +34t [T 10.74 P 1.58 B 11.60]
t=784 A1 move_to(target_zone=3) -> pending +23t [T 10.16 P 0.64 B 11.33]
t=806 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=45) [T 9.63 P 0.00 B 11.09]
t=821 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=36) [T 9.27 P 0.00 B 10.93]
t=837 A0 observe() -> ok +15t [T 8.91 P 0.00 B 10.76]
t=859 A0 move_to(target_zone=0) -> pending +22t [T 8.36 P 0.00 B 10.51]
t=881 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=59) [T 7.83 P 0.00 B 10.26]
t=905 A0 observe() -> ok +23t [T 7.28 P 0.00 B 10.01]
t=939 A0 process(input_slot=0,station=0) -> started +34t [T 6.44 P 0.00 B 9.62]
t=981 A0 observe() -> ok +41t [T 5.46 P 0.00 B 9.17]
t=1007 A0 deposit(target=0,slot=1) -> success +26t [T 7.81 P 0.00 B 8.87]
t=1028 A1 observe() -> ok +20t [T 7.33 P 0.00 B 8.65]
t=1053 A1 process(input_slot=0,station=0) -> started +25t [T 6.70 P 0.00 B 8.36]
t=1097 A1 observe() -> ok +43t [T 5.67 P 0.00 B 7.89]
t=1118 A1 deposit(target=0,slot=1) -> success +21t [T 5.14 P 2.96 B 7.65]
t=1136 A0 move_to(target_zone=1) -> pending +17t [T 4.71 P 2.25 B 7.45]
t=1181 A1 move_to(target_zone=1) -> pending +44t [T 3.63 P 0.48 B 6.95]
t=1201 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=64) [T 3.15 P 0.00 B 6.73]
t=1227 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=45) [T 2.53 P 0.00 B 6.44]
t=1256 A0 observe() -> ok +28t [T 1.86 P 0.00 B 6.13]
t=1296 A0 move_to(target_zone=0) -> pending +40t [T 0.87 P 0.00 B 5.68]
t=1316 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=88) [T 0.39 P 0.00 B 5.46]
t=1344 A0 observe() -> ok +27t [T 0.00 P 0.00 B 5.16]
t=1364 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 4.93]
