## H. HEADER
t=0-1456 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s211_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=211
t=0-1456 outcome=loss survival=1456/3500 realized_gap=25.59 cv=0.29 turns: decision=60 dispatch=51 dispatch_all=51 observe=5 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1456 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.086 censored=False infra_excluded=False
t=0-1456 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1456 digest_version=1.1 est_tokens=3584 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=315 10% T=12.4/30 P=12.6/30 B=16.5/30 I=100.0
t=697 20% T=15.3/30 P=3.6/30 B=12.3/30 I=100.0
t=1046 30% T=6.9/30 P=0.9/30 B=10.5/30 I=80.5
t=1381 40% T=0.0/30(OFF) P=1.0/30 B=10.8/30 I=34.3
t=1046 thermal first < 25% of max (6.90/30)
t=1232 thermal first < 10% of max (2.43/30)
t=466 power first < 25% of max (6.66/30)
t=719 power first < 10% of max (2.70/30)
t=1356-1456 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=807-892 power OFFLINE 85t | at onset: A0 Z1 gather:started, A1 Z0 move
t=971-994 power OFFLINE 23t | at onset: A0 Z0 process, A1 Z0 noop:failed_precondition
t=1075-1330 power OFFLINE 255t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1437-1456 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=807 integrity first < 100 (97.00)
t=1456 integrity floor 0.00
t=1456 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=55-672 A0.C1 Z0>Z1 32t | gather x4 node7x4 ore 15u | >Z0 16t | process x4 (1 stalls) | deposit x4 thermal [T 11.5->17.8] | idle 541t in 15 spans (long: t=70-108,t=112-149,t=153-192,t=196-249,t=287-314,t=320-352,t=432-486,t=510-591,t=592-672) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=673-1355 A0.C2 Z0>Z1 24t | gather x3 node8x3 xeno 10u | >Z0 24t | process x3 | deposit x3 biofilter [B 8.7->13.3] | idle 613t in 11 spans (long: t=688-718,t=722-806,t=838-867,t=883-936,t=942-1019,t=1046-1074,t=1085-1125,t=1150-1355) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1356-1456 A0.C3 Z0>Z1 25t | gather x1 node7 ore | >Z0 ?t | idle 61t in 2 spans (long: t=1371-1403,t=1407-1436) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1456 A0 SUMMARY cycles=3 slots/trip={1: 1, 3: 1, 4: 1} lane_mix={'thermal': 5, 'biofilter': 3} mean_cycle=466t idle=1215t (83.4% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 8, 'process': 8, 'deposit': 7}
t=68-696 A1.C1 Z0>Z3 19t | gather x3 node10x3 cryo 10u | >Z0 27t | process x3 | deposit x2 power [P 4.2->6.4] | idle 571t in 12 spans (long: t=79-127,t=131-171,t=175-225,t=229-287,t=299-465,t=471-527,t=575-610,t=650-696) | turns: 10 dispatch, 0 observe, 0 clock, 2 fail
t=697-1099 A1.C2 Z0>Z3 22t | gather x1 node10 cryo | >Z0 34t | process x1 | deposit x2 power [P 0.0->3.0] | idle 366t in 7 spans (long: t=708-748,t=784-891,t=918-970,t=994-1099) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1100-1456 A1.C3 Z0>Z3 26t | gather x2 node10x2 cryo 5u | >Z0 26t | process x2 | deposit x1 power [P 0.0->3.0] | idle 176t in 6 spans (long: t=1111-1176,t=1243-1282) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=0-1456 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 3: 1} lane_mix={'power': 6} mean_cycle=462t idle=1113t (76.4% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 6, 'gather': 6, 'process': 6, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=38 over 60 turns
t=0 E.2 STALE-basis dispatches: 35/55 dispatch turns (basis action already ended: 27; arrival bets while basis showed en route: 8; failed among stale: 3; basis age p50=43 max=177 ticks). Per-dispatch flags are in the step list.
t=390 E.3 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=374)
t=527 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=466); STALE basis t=466 showed process in flight, ended ~t=471
t=610 E.5 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=570); STALE basis t=570 showed process in flight, ended ~t=575
t=807-892 E.6 integrity 100.0->84.4 over 4 steps (declining)
t=807 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=807 E.8 n_offline 0->1
t=892 E.9 power back ONLINE (offline since t=807)
t=892 E.10 n_offline 1->0
t=970 E.11 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=913); STALE basis t=913 showed process in flight, ended ~t=918
t=971-994 E.12 integrity 84.4->80.5 over 2 steps (declining)
t=971 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 noop:failed_precondition
t=971 E.14 n_offline 0->1
t=994 E.15 power back ONLINE (offline since t=971)
t=994 E.16 n_offline 1->0
t=1075-1456 E.17 integrity 80.5->0.0 over 16 steps (declining)
t=1075 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1075 E.19 n_offline 0->1
t=1330 E.20 power back ONLINE (offline since t=1075)
t=1330 E.21 n_offline 1->0
t=1356 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1356 E.23 n_offline 0->1
t=1437 E.24 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1437 E.25 n_offline 1->2
t=1457 E.26 terminal_state -> terminal_loss
t=1074-1456 TERMINAL SEGMENT (last 15 decision turns):
t=1074 A0 process(input_slot=2,station=0) -> started +28t [T 6.20 P 0.00 B 10.13]
t=1099 A1 move_to(target_zone=3) -> pending +24t [T 5.60 P 0.00 B 9.86]
t=1125 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=50) [T 4.98 P 0.00 B 11.57]
t=1149 A0 deposit(target=0,slot=1) -> success +23t [T 4.40 P 0.00 B 13.30]
t=1176 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=76) [T 3.75 P 0.00 B 13.01]
t=1204 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 3.08 P 0.00 B 12.70]
t=1231 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 2.43 P 0.00 B 12.40]
t=1258 A1 observe() -> ok +26t [T 1.81 P 0.00 B 12.11]
t=1282 A1 process(input_slot=0,station=0) -> started +24t [T 1.21 P 0.00 B 11.84]
t=1305 A1 process(input_slot=1,station=0) -> started +22t STALE(ended,age=22) [T 0.66 P 0.00 B 11.58]
t=1329 A1 deposit(target=0,slot=2) -> success +23t STALE(ended,age=23) [T 0.08 P 2.96 B 11.32]
t=1355 A0 move_to(target_zone=1) -> pending +25t [T 0.00 P 1.94 B 11.03]
t=1381 A0 observe() -> ok +25t [T 0.00 P 0.95 B 10.75]
t=1403 A0 gather(resource_node=7) -> started +22t [T 0.00 P 0.05 B 10.50]
t=1436 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 0.00 P 0.00 B 10.14]
t=1149-1456 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1149 A0 deposit(target=0,slot=1) -> success +23t [T 4.40 P 0.00 B 13.30]
t=1176 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=76) [T 3.75 P 0.00 B 13.01]
t=1204 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 3.08 P 0.00 B 12.70]
t=1231 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 2.43 P 0.00 B 12.40]
t=1282 A1 process(input_slot=0,station=0) -> started +24t [T 1.21 P 0.00 B 11.84]
t=1305 A1 process(input_slot=1,station=0) -> started +22t STALE(ended,age=22) [T 0.66 P 0.00 B 11.58]
t=1329 A1 deposit(target=0,slot=2) -> success +23t STALE(ended,age=23) [T 0.08 P 2.96 B 11.32]
t=1355 A0 move_to(target_zone=1) -> pending +25t [T 0.00 P 1.94 B 11.03]
t=1403 A0 gather(resource_node=7) -> started +22t [T 0.00 P 0.05 B 10.50]
t=1436 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 0.00 P 0.00 B 10.14]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=350-700 dispatch=17 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:8 A1:6
t=700-1050 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:5
t=1050-1400 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:7
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2
t=25-37 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=37 A1 observe() -> ok +12t [T 19.11 P 23.54 B 19.59]
t=54 A0 move_to(target_zone=1) -> pending +17t [T 18.68 P 22.84 B 19.39]
t=67 A1 move_to(target_zone=3) -> pending +12t [T 18.37 P 22.32 B 19.25]
t=87 A0 observe() -> ok +19t [T 17.91 P 21.58 B 19.04]
t=108 A0 gather(resource_node=7) -> started +21t [T 17.38 P 20.71 B 18.80]
t=127 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=59) [T 16.93 P 19.96 B 18.59]
t=149 A0 gather(resource_node=7) -> started +21t STALE(ended,age=40) [T 16.40 P 19.10 B 18.34]
t=171 A1 gather(resource_node=10) -> started +21t STALE(ended,age=43) [T 15.87 P 18.23 B 18.10]
t=192 A0 gather(resource_node=7) -> started +20t STALE(ended,age=42) [T 15.37 P 17.40 B 17.87]
t=225 A1 gather(resource_node=10) -> started +32t STALE(ended,age=53) [T 14.58 P 16.10 B 17.51]
t=249 A0 gather(resource_node=7) -> started +23t STALE(ended,age=56) [T 14.00 P 15.16 B 17.24]
t=271 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 13.47 P 14.29 B 17.00]
t=287 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=61) [T 13.09 P 13.66 B 16.82]
t=314 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=42) [T 12.44 P 12.60 B 16.52]
t=352 A0 process(input_slot=1,station=0) -> started +37t STALE(ended,age=37) [T 11.53 P 11.11 B 16.10]
t=373 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=20) [T 14.02 P 10.28 B 15.87]
t=390 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +16t [T 13.62 P 9.61 B 15.68]
t=410 A0 deposit(target=0,slot=1) -> success +19t [T 16.14 P 8.82 B 15.46]
t=426 A0 process(input_slot=2,station=0) -> started +15t [T 15.75 P 8.19 B 15.29]
t=465 A1 process(input_slot=0,station=0) -> started +38t STALE(arrival_bet,age=177) [T 14.82 P 6.66 B 14.86]
t=486 A0 process(input_slot=3,station=0) -> started +20t STALE(ended,age=59) [T 14.31 P 5.83 B 14.62]
t=509 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 16.76 P 4.93 B 14.37]
t=527 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=61) [T 16.33 P 4.22 B 14.17]
t=551 A1 deposit(target=0,slot=3) -> success +23t [T 15.75 P 6.27 B 13.91]
t=569 A1 process(input_slot=1,station=0) -> started +17t [T 15.32 P 5.56 B 13.71]
t=591 A0 deposit(target=0,slot=1) -> success +21t [T 17.79 P 4.70 B 13.46]
t=610 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +18t STALE(ended,age=40) [T 17.34 P 3.95 B 13.25]
t=625 A1 deposit(target=0,slot=0) -> success +14t [T 16.98 P 6.36 B 13.09]
t=644 A1 process(input_slot=2,station=0) -> started +18t [T 16.52 P 5.61 B 12.88]
t=672 A0 move_to(target_zone=1) -> pending +27t [T 15.85 P 4.51 B 12.57]
t=696 A1 move_to(target_zone=3) -> pending +23t STALE(ended,age=51) [T 15.27 P 3.57 B 12.31]
t=718 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=45) [T 14.74 P 2.70 B 12.06]
t=748 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=51) [T 14.02 P 1.52 B 11.73]
t=772 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 13.45 P 0.57 B 11.47]
t=806 A0 gather(resource_node=8) -> started +33t STALE(ended,age=87) [T 12.63 P 0.00 B 11.09]
t=834 A0 gather(resource_node=8) -> started +27t STALE(ended,age=27) [T 11.96 P 0.00 B 10.78]
t=867 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 11.17 P 0.00 B 10.42]
t=891 A1 deposit(target=0,slot=0) -> success +23t STALE(arrival_bet,age=118) [T 10.59 P 2.96 B 10.15]
t=912 A1 process(input_slot=1,station=0) -> started +20t [T 10.09 P 2.13 B 9.92]
t=936 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=68) [T 9.51 P 1.19 B 9.66]
t=970 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +33t STALE(ended,age=57) [T 8.70 P 0.00 B 9.28]
t=993 A1 deposit(target=0,slot=0) -> success +22t [T 8.14 P 2.96 B 9.03]
t=1019 A0 process(input_slot=1,station=0) -> started +25t STALE(ended,age=82) [T 7.52 P 1.94 B 8.74]
t=1045 A0 deposit(target=0,slot=3) -> success +25t STALE(ended,age=25) [T 6.90 P 0.91 B 10.45]
t=1074 A0 process(input_slot=2,station=0) -> started +28t [T 6.20 P 0.00 B 10.13]
t=1099 A1 move_to(target_zone=3) -> pending +24t [T 5.60 P 0.00 B 9.86]
t=1125 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=50) [T 4.98 P 0.00 B 11.57]
t=1149 A0 deposit(target=0,slot=1) -> success +23t [T 4.40 P 0.00 B 13.30]
t=1176 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=76) [T 3.75 P 0.00 B 13.01]
t=1204 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 3.08 P 0.00 B 12.70]
t=1231 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 2.43 P 0.00 B 12.40]
t=1258 A1 observe() -> ok +26t [T 1.81 P 0.00 B 12.11]
t=1282 A1 process(input_slot=0,station=0) -> started +24t [T 1.21 P 0.00 B 11.84]
t=1305 A1 process(input_slot=1,station=0) -> started +22t STALE(ended,age=22) [T 0.66 P 0.00 B 11.58]
t=1329 A1 deposit(target=0,slot=2) -> success +23t STALE(ended,age=23) [T 0.08 P 2.96 B 11.32]
t=1355 A0 move_to(target_zone=1) -> pending +25t [T 0.00 P 1.94 B 11.03]
t=1381 A0 observe() -> ok +25t [T 0.00 P 0.95 B 10.75]
t=1403 A0 gather(resource_node=7) -> started +22t [T 0.00 P 0.05 B 10.50]
t=1436 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 0.00 P 0.00 B 10.14]
