## H. HEADER
t=0-1540 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s210_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=210
t=0-1540 outcome=loss survival=1540/3500 realized_gap=26.30 cv=0.37 turns: decision=60 dispatch=56 dispatch_all=56 observe=3 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1540 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.859 censored=False infra_excluded=False
t=0-1540 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1540 digest_version=1.1 est_tokens=3545 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=336 10% T=11.9/30 P=11.8/30 B=16.3/30 I=100.0
t=688 20% T=12.5/30 P=6.9/30 B=12.4/30 I=100.0
t=1039 30% T=4.1/30 P=2.1/30 B=10.5/30 I=88.6
t=1389 40% T=0.0/30(OFF) P=1.7/30 B=8.7/30 I=34.1
t=939 thermal first < 25% of max (6.46/30)
t=1092 thermal first < 10% of max (2.79/30)
t=460 power first < 25% of max (6.89/30)
t=870 power first < 10% of max (2.76/30)
t=1513 biofilter first < 25% of max (7.30/30)
t=1338-1435 thermal OFFLINE 97t | at onset: A0 Z2 gather:started, A1 Z0 process
t=1539-1540 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=962-1017 power OFFLINE 55t | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1124-1356 power OFFLINE 232t | at onset: A0 Z0 deposit:success, A1 Z3 move
t=1435-1540 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=962 integrity first < 100 (96.70)
t=1540 integrity floor 0.00
t=1540 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=66-706 A0.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 19t | process x3 | deposit x3 thermal [T 10.1->13.1] | idle 571t in 13 spans (long: t=106-148,t=152-215,t=219-255,t=259-316,t=332-385,t=391-432,t=433-459,t=465-541,t=560-601,t=607-662,t=663-706) | turns: 12 dispatch, 1 observe, 0 clock, 1 fail
t=707-1283 A0.C2 Z0>Z1 24t | gather x3 node8x3 xeno 15u | >Z0 23t | process x3 | deposit x2 biofilter [B 8.8->10.6] deposit x1 thermal [T 2.8->5.0] | idle 502t in 11 spans (long: t=722-747,t=751-816,t=820-846,t=850-938,t=987-1038,t=1068-1123,t=1124-1149,t=1160-1211,t=1212-1283) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1284-1460 A0.C3 Z0>Z2 32t | gather x1 node9 ore 5u | >Z0 20t | process x1 | deposit x1 thermal [T 0.0->2.0] | idle 146t in 5 spans (long: t=1293-1337,t=1341-1388,t=1435-1460) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1461-1540 A0.C4 Z0>Z2 32t | gather x1 node9 ore 5u | >Z0 26t | process x1 | idle 54t in 3 spans | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1540 A0 SUMMARY cycles=4 slots/trip={1: 2, 3: 1, 4: 1} lane_mix={'thermal': 6, 'biofilter': 3} mean_cycle=368t idle=1273t (82.7% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 8, 'gather': 9, 'process': 8, 'deposit': 8}
t=87-802 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 31t | process x4 | deposit x4 power [P 6.9->6.6] | idle 648t in 14 spans (long: t=98-126,t=130-166,t=170-235,t=239-287,t=291-335,t=347-412,t=418-479,t=510-577,t=578-639,t=645-687,t=688-730,t=736-772,t=773-802) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=803-1091 A1.C2 Z0>Z3 14t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 5 spans (long: t=814-869,t=873-961,t=1017-1091) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1092-1540 A1.C3 Z0>Z3 32t | gather x1 node10 cryo | >Z0 47t | process x1 | deposit x1 power [P 0.0->3.0] | idle 225t in 4 spans (long: t=1103-1170,t=1174-1236,t=1248-1315,t=1326-1355) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1540 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=484t idle=1122t (72.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 6, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=68 over 60 turns
t=0 E.2 STALE-basis dispatches: 41/57 dispatch turns (basis action already ended: 28; arrival bets while basis showed en route: 13; failed among stale: 1; basis age p50=50 max=91 ticks). Per-dispatch flags are in the step list.
t=541 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=460); STALE basis t=460 showed process in flight, ended ~t=465
t=962-1017 E.4 integrity 100.0->88.6 over 4 steps (declining)
t=962 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=962 E.6 n_offline 0->1
t=1017 E.7 power back ONLINE (offline since t=962)
t=1017 E.8 n_offline 1->0
t=1124-1540 E.9 integrity 88.6->0.0 over 17 steps (declining)
t=1124 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 move
t=1124 E.11 n_offline 0->1
t=1338 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z2 gather:started, A1 Z0 process
t=1338 E.13 n_offline 1->2
t=1356 E.14 power back ONLINE (offline since t=1124)
t=1356 E.15 n_offline 2->1
t=1435 E.16 thermal back ONLINE (offline since t=1338)
t=1435 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1539 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1539 E.19 n_offline 1->2
t=1549 E.20 terminal_state -> terminal_loss
t=1149-1540 TERMINAL SEGMENT (last 15 decision turns):
t=1149 A0 process(input_slot=1,station=0) -> started +25t [T 4.40 P 0.00 B 9.30]
t=1170 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=78) [T 3.90 P 0.00 B 9.07]
t=1211 A0 deposit(target=0,slot=0) -> success +40t STALE(ended,age=61) [T 2.91 P 0.00 B 10.62]
t=1236 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=65) [T 2.31 P 0.00 B 10.34]
t=1283 A0 move_to(target_zone=2) -> pending +46t [T 1.18 P 0.00 B 9.82]
t=1315 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=78) [T 0.42 P 0.00 B 9.47]
t=1337 A0 gather(resource_node=9) -> started +21t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 9.23]
t=1355 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=39) [T 0.00 P 2.96 B 9.03]
t=1388 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=50) [T 0.00 P 1.66 B 8.67]
t=1408 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 0.00 P 0.87 B 8.45]
t=1434 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=25) [T 1.98 P 0.00 B 8.16]
t=1460 A0 move_to(target_zone=2) -> pending +25t [T 1.35 P 0.00 B 7.87]
t=1492 A0 gather(resource_node=9) -> started +31t STALE(arrival_bet,age=31) [T 0.58 P 0.00 B 7.52]
t=1512 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 0.10 P 0.00 B 7.30]
t=1538 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 7.01]
t=1315-1540 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1315 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=78) [T 0.42 P 0.00 B 9.47]
t=1337 A0 gather(resource_node=9) -> started +21t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 9.23]
t=1355 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=39) [T 0.00 P 2.96 B 9.03]
t=1388 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=50) [T 0.00 P 1.66 B 8.67]
t=1408 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 0.00 P 0.87 B 8.45]
t=1434 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=25) [T 1.98 P 0.00 B 8.16]
t=1460 A0 move_to(target_zone=2) -> pending +25t [T 1.35 P 0.00 B 7.87]
t=1492 A0 gather(resource_node=9) -> started +31t STALE(arrival_bet,age=31) [T 0.58 P 0.00 B 7.52]
t=1512 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 0.10 P 0.00 B 7.30]
t=1538 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 7.01]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:6
t=700-1050 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=1050-1400 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=1400-1750 dispatch=6 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6
t=26-39 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=39 A1 observe() -> ok +13t [T 19.06 P 23.46 B 19.57]
t=65 A0 move_to(target_zone=1) -> pending +26t [T 18.42 P 22.40 B 19.27]
t=86 A1 move_to(target_zone=3) -> pending +20t [T 17.91 P 21.58 B 19.04]
t=102 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=36) [T 17.53 P 20.95 B 18.86]
t=126 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=39) [T 16.95 P 20.00 B 18.60]
t=148 A0 gather(resource_node=7) -> started +21t STALE(ended,age=45) [T 16.42 P 19.14 B 18.36]
t=166 A1 gather(resource_node=10) -> started +17t STALE(ended,age=39) [T 15.99 P 18.43 B 18.16]
t=215 A0 gather(resource_node=7) -> started +48t STALE(ended,age=66) [T 14.82 P 16.50 B 17.62]
t=235 A1 gather(resource_node=10) -> started +19t STALE(ended,age=68) [T 14.34 P 15.71 B 17.39]
t=255 A0 gather(resource_node=7) -> started +19t STALE(ended,age=39) [T 13.86 P 14.92 B 17.17]
t=287 A1 gather(resource_node=10) -> started +31t STALE(ended,age=51) [T 13.09 P 13.66 B 16.82]
t=316 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=60) [T 12.39 P 12.52 B 16.50]
t=335 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=47) [T 11.94 P 11.78 B 16.29]
t=367 A0 observe() -> ok +31t [T 11.19 P 10.55 B 15.95]
t=385 A0 process(input_slot=0,station=0) -> started +18t [T 10.74 P 9.81 B 15.74]
t=412 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=76) [T 10.09 P 8.74 B 15.44]
t=432 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=46) [T 12.61 P 7.96 B 15.22]
t=459 A0 process(input_slot=1,station=0) -> started +26t [T 11.96 P 6.89 B 14.92]
t=479 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=66) [T 11.48 P 9.11 B 14.70]
t=504 A1 process(input_slot=1,station=0) -> started +24t [T 10.88 P 8.12 B 14.42]
t=541 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +36t STALE(ended,age=81) [T 9.99 P 6.67 B 14.02]
t=559 A0 deposit(target=0,slot=0) -> success +17t [T 12.56 P 5.96 B 13.82]
t=577 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=72) [T 12.13 P 8.25 B 13.62]
t=601 A0 process(input_slot=2,station=0) -> started +23t [T 11.55 P 7.31 B 13.35]
t=639 A1 process(input_slot=2,station=0) -> started +37t [T 10.64 P 5.81 B 12.93]
t=662 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=60) [T 13.09 P 4.90 B 12.68]
t=687 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=47) [T 12.49 P 6.92 B 12.40]
t=706 A0 move_to(target_zone=1) -> pending +18t [T 12.03 P 6.17 B 12.19]
t=730 A1 process(input_slot=3,station=0) -> started +23t [T 11.46 P 5.23 B 11.93]
t=747 A0 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=40) [T 11.05 P 4.56 B 11.74]
t=772 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=41) [T 10.45 P 6.57 B 11.47]
t=802 A1 move_to(target_zone=3) -> pending +29t [T 9.73 P 5.39 B 11.14]
t=816 A0 gather(resource_node=8) -> started +13t STALE(ended,age=68) [T 9.39 P 4.84 B 10.98]
t=846 A0 gather(resource_node=8) -> started +29t STALE(ended,age=29) [T 8.67 P 3.66 B 10.65]
t=869 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=66) [T 8.12 P 2.76 B 10.40]
t=938 A0 move_to(target_zone=0) -> pending +68t STALE(ended,age=91) [T 6.46 P 0.04 B 9.63]
t=961 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=91) [T 5.91 P 0.00 B 9.38]
t=976 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=37) [T 5.55 P 0.00 B 9.21]
t=992 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=30) [T 5.17 P 0.00 B 9.04]
t=1016 A1 deposit(target=0,slot=1) -> success +23t STALE(ended,age=23) [T 4.59 P 2.96 B 8.77]
t=1038 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=61) [T 4.06 P 2.09 B 10.53]
t=1062 A0 process(input_slot=3,station=0) -> started +23t [T 3.49 P 1.15 B 10.26]
t=1091 A1 move_to(target_zone=3) -> pending +28t [T 2.79 P 0.01 B 9.94]
t=1123 A0 deposit(target=0,slot=0) -> success +31t STALE(ended,age=60) [T 5.02 P 0.00 B 9.59]
t=1149 A0 process(input_slot=1,station=0) -> started +25t [T 4.40 P 0.00 B 9.30]
t=1170 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=78) [T 3.90 P 0.00 B 9.07]
t=1211 A0 deposit(target=0,slot=0) -> success +40t STALE(ended,age=61) [T 2.91 P 0.00 B 10.62]
t=1236 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=65) [T 2.31 P 0.00 B 10.34]
t=1283 A0 move_to(target_zone=2) -> pending +46t [T 1.18 P 0.00 B 9.82]
t=1315 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=78) [T 0.42 P 0.00 B 9.47]
t=1337 A0 gather(resource_node=9) -> started +21t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 9.23]
t=1355 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=39) [T 0.00 P 2.96 B 9.03]
t=1388 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=50) [T 0.00 P 1.66 B 8.67]
t=1408 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 0.00 P 0.87 B 8.45]
t=1434 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=25) [T 1.98 P 0.00 B 8.16]
t=1460 A0 move_to(target_zone=2) -> pending +25t [T 1.35 P 0.00 B 7.87]
t=1492 A0 gather(resource_node=9) -> started +31t STALE(arrival_bet,age=31) [T 0.58 P 0.00 B 7.52]
t=1512 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 0.10 P 0.00 B 7.30]
t=1538 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 7.01]
