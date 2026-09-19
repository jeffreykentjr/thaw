## H. HEADER
t=0-1369 unit_id=seed-p_terra_inj16/terra_LATSTRESS_injected/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=202
t=0-1369 outcome=loss survival=1369/3500 realized_gap=35.32 cv=0.48 turns: decision=49 dispatch=34 dispatch_all=34 observe=14 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1369 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.622 censored=False infra_excluded=False
t=0-1369 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1369 digest_version=1.1 est_tokens=2920 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=686 20% T=3.5/30 P=3.0/30 B=12.4/30 I=92.5
t=1036 30% T=1.1/30 P=0.0/30(OFF) B=8.6/30 I=74.0
t=542 thermal first < 25% of max (6.99/30)
t=860 thermal first < 10% of max (2.36/30)
t=465 power first < 25% of max (6.70/30)
t=584 power first < 10% of max (2.01/30)
t=1144 biofilter first < 25% of max (7.37/30)
t=1230-1288 thermal OFFLINE 58t | at onset: A0 Z3 gather, A1 Z0 process:started
t=655-686 power OFFLINE 31t | at onset: A0 Z0 process:success, A1 Z0 process
t=786-832 power OFFLINE 46t | at onset: A0 Z0 process, A1 Z0 process:started
t=929-952 power OFFLINE 23t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1036-1097 power OFFLINE 61t | at onset: A0 Z0 process, A1 Z0 process:success
t=1180-1369 power OFFLINE until death/horizon | at onset: A0 Z3 move, A1 R0>Z0@0.07 move:pending
t=655 integrity first < 100 (97.00)
t=1369 integrity floor 0.00
t=1369 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=153-1143 A0.C1 Z0>Z3 26t | gather x4 node10x4 cryo 15u | >Z0 23t | process x4 | deposit x4 power [P 0.0->3.0] | idle 923t in 14 spans (long: t=164-221,t=225-291,t=295-346,t=350-394,t=398-441,t=453-541,t=547-685,t=686-756,t=762-831,t=832-859,t=865-951,t=952-1007,t=1013-1096,t=1097-1143) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=1144-1369 A0.C2 Z0>Z3 19t | gather x1 node10 cryo | >Z0 18t | process x1 | idle 182t in 3 spans (long: t=1155-1205,t=1209-1309,t=1321-1353) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1369 A0 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'power': 5} mean_cycle=608t idle=1105t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 5, 'process': 5, 'deposit': 4}
t=179-1162 A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 28t | process x3 | deposit x3 thermal [T 3.1->3.6] | idle 910t in 12 spans (long: t=194-264,t=268-318,t=322-363,t=367-419,t=423-464,t=480-583,t=589-732,t=733-785,t=796-905,t=906-978,t=984-1059,t=1060-1162) | turns: 12 dispatch, 4 observe, 0 clock, 0 fail
t=1163-1369 A1.C2 Z0>Z1 ?t | ABORTED no gather | >Z0 26t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 66t in 3 spans | turns: 4 dispatch, 1 observe, 0 clock, 1 fail
t=0-1369 A1 SUMMARY cycles=2 slots/trip={0: 1, 4: 1} lane_mix={'thermal': 4} mean_cycle=594t idle=976t (71.3% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 4, 'process': 4, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=41 max=99 over 49 turns
t=0 E.2 STALE-basis dispatches: 13/35 dispatch turns (basis action already ended: 10; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=53 max=118 ticks). Per-dispatch flags are in the step list.
t=655-686 E.3 integrity 100.0->92.5 over 2 steps (declining)
t=655 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=655 E.5 n_offline 0->1
t=686 E.6 power back ONLINE (offline since t=655)
t=686 E.7 n_offline 1->0
t=786-832 E.8 integrity 92.5->82.0 over 3 steps (declining)
t=786 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=786 E.10 n_offline 0->1
t=832 E.11 power back ONLINE (offline since t=786)
t=832 E.12 n_offline 1->0
t=929-952 E.13 integrity 82.0->75.4 over 2 steps (declining)
t=929 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=929 E.15 n_offline 0->1
t=952 E.16 power back ONLINE (offline since t=929)
t=952 E.17 n_offline 1->0
t=1036-1097 E.18 integrity 75.4->65.0 over 4 steps (declining)
t=1036 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=1036 E.20 n_offline 0->1
t=1097 E.21 power back ONLINE (offline since t=1036)
t=1097 E.22 n_offline 1->0
t=1180-1369 E.23 integrity 65.0->0.0 over 10 steps (declining)
t=1180 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 R0>Z0@0.07 move:pending
t=1180 E.25 n_offline 0->1
t=1230 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z0 process:started
t=1230 E.27 n_offline 1->2
t=1264 E.28 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1244)
t=1288 E.29 thermal back ONLINE (offline since t=1230)
t=1288 E.30 n_offline 2->1
t=1373 E.31 terminal_state -> terminal_loss
t=1036-1369 TERMINAL SEGMENT (last 15 decision turns):
t=1036 A1 observe() -> ok +28t [T 1.14 P 0.00 B 8.56]
t=1059 A1 deposit(target=0,slot=0) -> success +23t [T 3.56 P 0.00 B 8.30]
t=1076 A0 observe() -> ok +16t [T 3.18 P 0.00 B 8.12]
t=1096 A0 deposit(target=0,slot=0) -> success +20t [T 2.67 P 2.96 B 7.89]
t=1143 A0 move_to(target_zone=3) -> pending +46t [T 1.54 P 1.11 B 7.37]
t=1162 A1 move_to(target_zone=1) -> pending +18t [T 1.09 P 0.36 B 7.16]
t=1179 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 0.68 P 0.00 B 6.97]
t=1205 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=61) [T 0.06 P 0.00 B 6.69]
t=1229 A1 process(input_slot=3,station=0) -> started +23t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.42]
t=1244 A1 observe() -> ok +14t [T 0.00 P 0.00 B 6.27]
t=1264 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +20t [T 0.00 P 0.00 B 6.03]
t=1287 A1 deposit(target=0,slot=0) -> success +22t [T 2.98 P 0.00 B 5.78]
t=1309 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=103) [T 2.45 P 0.00 B 5.54]
t=1328 A0 observe() -> ok +18t [T 2.02 P 0.00 B 5.34]
t=1353 A0 process(input_slot=0,station=0) -> started +25t [T 1.39 P 0.00 B 5.05]
t=1096-1369 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1096 A0 deposit(target=0,slot=0) -> success +20t [T 2.67 P 2.96 B 7.89]
t=1143 A0 move_to(target_zone=3) -> pending +46t [T 1.54 P 1.11 B 7.37]
t=1162 A1 move_to(target_zone=1) -> pending +18t [T 1.09 P 0.36 B 7.16]
t=1179 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 0.68 P 0.00 B 6.97]
t=1205 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=61) [T 0.06 P 0.00 B 6.69]
t=1229 A1 process(input_slot=3,station=0) -> started +23t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.42]
t=1264 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +20t [T 0.00 P 0.00 B 6.03]
t=1287 A1 deposit(target=0,slot=0) -> success +22t [T 2.98 P 0.00 B 5.78]
t=1309 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=103) [T 2.45 P 0.00 B 5.54]
t=1353 A0 process(input_slot=0,station=0) -> started +25t [T 1.39 P 0.00 B 5.05]

## C. CONTROLLER TURN USE
t=0-350 dispatch=7 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=350-700 dispatch=8 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:5
t=26-125 longest consecutive observe run: 2 turns, 99 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=125 A1 observe() -> ok +99t [T 17.00 P 20.08 B 18.62]
t=152 A0 move_to(target_zone=3) -> pending +27t [T 16.33 P 18.98 B 18.31]
t=178 A1 move_to(target_zone=1) -> pending +25t [T 15.70 P 17.95 B 18.02]
t=200 A0 observe() -> ok +21t [T 15.20 P 17.13 B 17.79]
t=221 A0 gather(resource_node=10) -> started +21t [T 14.67 P 16.26 B 17.55]
t=247 A1 observe() -> ok +25t [T 14.07 P 15.28 B 17.27]
t=264 A1 gather(resource_node=7) -> started +17t [T 13.64 P 14.57 B 17.07]
t=291 A0 gather(resource_node=10) -> started +26t STALE(ended,age=69) [T 12.99 P 13.51 B 16.78]
t=318 A1 gather(resource_node=7) -> started +26t STALE(ended,age=53) [T 12.34 P 12.44 B 16.48]
t=346 A0 gather(resource_node=10) -> started +27t STALE(ended,age=54) [T 11.67 P 11.34 B 16.17]
t=363 A1 gather(resource_node=7) -> started +16t STALE(ended,age=44) [T 11.26 P 10.67 B 15.98]
t=394 A0 gather(resource_node=10) -> started +30t STALE(ended,age=47) [T 10.52 P 9.45 B 15.64]
t=419 A1 gather(resource_node=7) -> started +24t STALE(ended,age=55) [T 9.92 P 8.47 B 15.36]
t=441 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=46) [T 9.39 P 7.60 B 15.12]
t=464 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=44) [T 8.84 P 6.70 B 14.87]
t=493 A0 observe() -> ok +28t [T 8.17 P 5.60 B 14.56]
t=541 A0 process(input_slot=0,station=0) -> started +48t [T 6.99 P 3.67 B 14.02]
t=583 A1 process(input_slot=0,station=0) -> started +41t STALE(arrival_bet,age=118) [T 5.98 P 2.01 B 13.55]
t=655 A0 observe() -> ok +71t [T 4.28 P 0.00 B 12.77]
t=685 A0 deposit(target=0,slot=0) -> success +30t [T 3.54 P 2.96 B 12.43]
t=706 A1 observe() -> ok +20t [T 3.06 P 2.17 B 12.21]
t=732 A1 deposit(target=0,slot=0) -> success +26t [T 5.41 P 1.11 B 11.91]
t=756 A0 process(input_slot=1,station=0) -> started +23t [T 4.83 P 0.17 B 11.64]
t=785 A1 process(input_slot=1,station=0) -> started +28t [T 4.14 P 0.00 B 11.32]
t=805 A0 observe() -> ok +19t [T 3.68 P 0.00 B 11.11]
t=831 A0 deposit(target=0,slot=0) -> success +26t [T 3.03 P 2.96 B 10.81]
t=859 A0 process(input_slot=2,station=0) -> started +27t [T 2.36 P 1.86 B 10.51]
t=876 A1 observe() -> ok +16t [T 1.98 P 1.23 B 10.33]
t=905 A1 deposit(target=0,slot=0) -> success +29t [T 4.26 P 0.05 B 10.00]
t=929 A0 observe() -> ok +23t [T 3.70 P 0.00 B 9.74]
t=951 A0 deposit(target=0,slot=0) -> success +22t [T 3.15 P 2.96 B 9.49]
t=978 A1 process(input_slot=2,station=0) -> started +26t [T 2.50 P 1.90 B 9.19]
t=1007 A0 process(input_slot=3,station=0) -> started +28t [T 1.81 P 0.76 B 8.87]
t=1036 A1 observe() -> ok +28t [T 1.14 P 0.00 B 8.56]
t=1059 A1 deposit(target=0,slot=0) -> success +23t [T 3.56 P 0.00 B 8.30]
t=1076 A0 observe() -> ok +16t [T 3.18 P 0.00 B 8.12]
t=1096 A0 deposit(target=0,slot=0) -> success +20t [T 2.67 P 2.96 B 7.89]
t=1143 A0 move_to(target_zone=3) -> pending +46t [T 1.54 P 1.11 B 7.37]
t=1162 A1 move_to(target_zone=1) -> pending +18t [T 1.09 P 0.36 B 7.16]
t=1179 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 0.68 P 0.00 B 6.97]
t=1205 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=61) [T 0.06 P 0.00 B 6.69]
t=1229 A1 process(input_slot=3,station=0) -> started +23t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.42]
t=1244 A1 observe() -> ok +14t [T 0.00 P 0.00 B 6.27]
t=1264 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +20t [T 0.00 P 0.00 B 6.03]
t=1287 A1 deposit(target=0,slot=0) -> success +22t [T 2.98 P 0.00 B 5.78]
t=1309 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=103) [T 2.45 P 0.00 B 5.54]
t=1328 A0 observe() -> ok +18t [T 2.02 P 0.00 B 5.34]
t=1353 A0 process(input_slot=0,station=0) -> started +25t [T 1.39 P 0.00 B 5.05]
