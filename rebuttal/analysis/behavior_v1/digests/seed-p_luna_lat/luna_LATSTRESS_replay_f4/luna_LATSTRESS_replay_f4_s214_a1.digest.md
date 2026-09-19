## H. HEADER
t=0-1548 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s214_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=214
t=0-1548 outcome=loss survival=1548/3500 realized_gap=28.50 cv=0.44 turns: decision=57 dispatch=45 dispatch_all=45 observe=4 clock=0 get_rules=0 no_tool=0 fail=8
t=0-1548 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.078 censored=False infra_excluded=False
t=0-1548 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1548 digest_version=1.1 est_tokens=3668 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=322 10% T=12.3/30 P=12.3/30 B=16.4/30 I=100.0
t=692 20% T=12.4/30 P=3.8/30 B=12.4/30 I=100.0
t=1050 30% T=6.8/30 P=0.0/30(OFF) B=8.4/30 I=83.3
t=1399 40% T=2.3/30 P=0.0/30(OFF) B=4.6/30 I=14.3
t=920 thermal first < 25% of max (6.92/30)
t=1215 thermal first < 10% of max (2.84/30)
t=645 power first < 25% of max (5.61/30)
t=739 power first < 10% of max (1.91/30)
t=1146 biofilter first < 25% of max (7.35/30)
t=1548 biofilter first < 10% of max (2.83/30)
t=869-920 power OFFLINE 51t | at onset: A0 Z0 process, A1 Z0 noop:failed_precondition
t=1028-1425 power OFFLINE 397t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1507-1548 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=869 integrity first < 100 (99.10)
t=1548 integrity floor 0.00
t=1548 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=53-1027 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 16t | process x4 | deposit x4 thermal [T 11.0->8.2] | idle 897t in 16 spans (long: t=86-111,t=115-143,t=147-187,t=191-221,t=222-249,t=265-321,t=327-372,t=390-431,t=437-492,t=493-587,t=588-691,t=697-966,t=992-1027) | turns: 14 dispatch, 1 observe, 0 clock, 2 fail
t=1028-1548 A0.C2 Z0>Z1 22t | gather x3 node7x3 ore 10u | >Z0 19t | process x2 | deposit x2 thermal [T 0.1->3.0] | idle 415t in 10 spans (long: t=1043-1072,t=1076-1124,t=1128-1166,t=1170-1214,t=1230-1281,t=1292-1330,t=1331-1370,t=1371-1454,t=1479-1506) | turns: 9 dispatch, 1 observe, 0 clock, 2 fail
t=0-1548 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 7} mean_cycle=747t idle=1312t (84.8% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 8, 'process': 6, 'deposit': 9}
t=67-1049 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 | deposit x4 power [P 9.6->3.0] | idle 912t in 17 spans (long: t=128-158,t=162-203,t=207-265,t=277-352,t=358-412,t=413-448,t=454-515,t=535-644,t=650-738,t=739-775,t=776-816,t=822-868,t=869-919,t=920-1049) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=1050-1548 A1.C2 Z0>Z3 23t | gather x3 node10x3 cryo 10u | >Z0 22t | process x2 | deposit x1 power [P 0.0->3.0] | idle 436t in 8 spans (long: t=1061-1095,t=1099-1145,t=1149-1190,t=1194-1233,t=1245-1303,t=1314-1398,t=1399-1424,t=1425-1534) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=0-1548 A1 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'power': 7} mean_cycle=740t idle=1348t (87.1% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 7, 'process': 6, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=46 max=56 over 57 turns
t=0 E.2 STALE-basis dispatches: 31/53 dispatch turns (basis action already ended: 25; arrival bets while basis showed en route: 6; failed among stale: 8; basis age p50=45 max=274 ticks). Per-dispatch flags are in the step list.
t=221 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=188); STALE basis t=188 showed gather in flight, ended ~t=191
t=515 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=449); STALE basis t=449 showed process in flight, ended ~t=454
t=738 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=645); STALE basis t=645 showed process in flight, ended ~t=650
t=868 E.6 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=817); STALE basis t=817 showed process in flight, ended ~t=822
t=869-920 E.7 integrity 100.0->91.6 over 2 steps (declining)
t=869 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 noop:failed_precondition
t=869 E.9 n_offline 0->1
t=920 E.10 power back ONLINE (offline since t=869)
t=920 E.11 n_offline 1->0
t=966 E.12 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=692); STALE basis t=692 showed process in flight, ended ~t=697
t=1028-1425 E.13 integrity 91.6->10.6 over 17 steps (declining)
t=1028 E.14 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1028 E.15 n_offline 0->1
t=1330 E.16 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1282); STALE basis t=1282 showed process in flight, ended ~t=1292
t=1398 E.17 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1304); STALE basis t=1304 showed process in flight, ended ~t=1314
t=1425 E.18 power back ONLINE (offline since t=1028)
t=1425 E.19 n_offline 1->0
t=1478 E.20 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1455); STALE basis t=1455 showed process in flight, ended ~t=1460
t=1507-1548 E.21 integrity 10.6->0.0 over 3 steps (declining)
t=1507 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1507 E.23 n_offline 0->1
t=1555 E.24 terminal_state -> terminal_loss
t=1166-1548 TERMINAL SEGMENT (last 15 decision turns):
t=1166 A0 gather(resource_node=7) -> started +20t STALE(ended,age=41) [T 3.99 P 0.00 B 7.12]
t=1190 A1 gather(resource_node=10) -> started +23t STALE(ended,age=44) [T 3.42 P 0.00 B 6.85]
t=1214 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=47) [T 2.84 P 0.00 B 6.59]
t=1233 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=42) [T 2.38 P 0.00 B 6.38]
t=1256 A0 observe() -> ok +22t [T 1.86 P 0.00 B 6.13]
t=1281 A0 process(input_slot=0,station=0) -> started +25t [T 1.23 P 0.00 B 5.85]
t=1303 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=69) [T 0.70 P 0.00 B 5.60]
t=1330 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=48) [T 0.06 P 0.00 B 5.31]
t=1370 A0 deposit(target=0,slot=3) -> success +39t [T 2.98 P 0.00 B 4.86]
t=1398 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=94) [T 2.30 P 0.00 B 4.56]
t=1424 A1 deposit(target=0,slot=3) -> success +25t [T 1.68 P 2.96 B 4.27]
t=1454 A0 process(input_slot=1,station=0) -> started +29t [T 0.96 P 1.78 B 3.94]
t=1478 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.38 P 0.84 B 3.67]
t=1506 A0 deposit(target=0,slot=0) -> success +27t [T 2.98 P 0.00 B 3.36]
t=1534 A1 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.00 B 3.05]
t=1281-1548 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1281 A0 process(input_slot=0,station=0) -> started +25t [T 1.23 P 0.00 B 5.85]
t=1303 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=69) [T 0.70 P 0.00 B 5.60]
t=1330 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=48) [T 0.06 P 0.00 B 5.31]
t=1370 A0 deposit(target=0,slot=3) -> success +39t [T 2.98 P 0.00 B 4.86]
t=1398 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=94) [T 2.30 P 0.00 B 4.56]
t=1424 A1 deposit(target=0,slot=3) -> success +25t [T 1.68 P 2.96 B 4.27]
t=1454 A0 process(input_slot=1,station=0) -> started +29t [T 0.96 P 1.78 B 3.94]
t=1478 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.38 P 0.84 B 3.67]
t=1506 A0 deposit(target=0,slot=0) -> success +27t [T 2.98 P 0.00 B 3.36]
t=1534 A1 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.00 B 3.05]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=350-700 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=9 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:2 A1:4
t=1050-1400 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:5
t=1400-1750 dispatch=5 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:2
t=24-37 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=37 A1 observe() -> ok +13t [T 19.11 P 23.54 B 19.59]
t=52 A0 move_to(target_zone=1) -> pending +15t [T 18.73 P 22.91 B 19.41]
t=66 A1 move_to(target_zone=3) -> pending +13t [T 18.39 P 22.36 B 19.26]
t=82 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=29) [T 18.01 P 21.73 B 19.08]
t=97 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=30) [T 17.65 P 21.14 B 18.92]
t=111 A0 gather(resource_node=7) -> started +13t STALE(ended,age=28) [T 17.31 P 20.59 B 18.76]
t=124 A1 gather(resource_node=10) -> started +12t STALE(ended,age=26) [T 17.00 P 20.08 B 18.62]
t=143 A0 gather(resource_node=7) -> started +18t STALE(ended,age=31) [T 16.54 P 19.33 B 18.41]
t=158 A1 gather(resource_node=10) -> started +14t STALE(ended,age=33) [T 16.18 P 18.74 B 18.24]
t=187 A0 gather(resource_node=7) -> started +28t STALE(ended,age=43) [T 15.49 P 17.60 B 17.92]
t=203 A1 gather(resource_node=10) -> started +15t STALE(ended,age=44) [T 15.10 P 16.97 B 17.75]
t=221 A0 gather(resource_node=7) -> failed_precondition valid=false +17t STALE(ended,age=33) [T 14.67 P 16.26 B 17.55]
t=249 A0 move_to(target_zone=0) -> pending +27t [T 14.00 P 15.16 B 17.24]
t=265 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=61) [T 13.62 P 14.53 B 17.06]
t=288 A0 observe() -> ok +22t [T 13.09 P 13.66 B 16.82]
t=321 A0 process(input_slot=0,station=0) -> started +33t [T 12.27 P 12.33 B 16.45]
t=352 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=86) [T 11.53 P 11.11 B 16.10]
t=372 A0 process(input_slot=1,station=0) -> started +19t STALE(ended,age=50) [T 11.05 P 10.32 B 15.88]
t=389 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 13.64 P 9.65 B 15.69]
t=412 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=59) [T 13.09 P 11.74 B 15.44]
t=431 A0 process(input_slot=2,station=0) -> started +18t [T 12.63 P 11.00 B 15.23]
t=448 A1 process(input_slot=1,station=0) -> started +16t [T 12.22 P 10.33 B 15.04]
t=492 A0 deposit(target=0,slot=1) -> success +43t STALE(ended,age=60) [T 14.17 P 8.60 B 14.56]
t=515 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=66) [T 13.62 P 7.69 B 14.30]
t=534 A1 deposit(target=0,slot=0) -> success +18t [T 13.16 P 9.94 B 14.09]
t=587 A0 deposit(target=0,slot=0) -> success +52t [T 14.89 P 7.86 B 13.51]
t=644 A1 process(input_slot=2,station=0) -> started +56t [T 13.52 P 5.61 B 12.88]
t=691 A0 process(input_slot=3,station=0) -> started +46t [T 12.39 P 3.76 B 12.36]
t=738 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +46t STALE(ended,age=93) [T 11.26 P 1.91 B 11.84]
t=775 A1 deposit(target=0,slot=0) -> success +36t [T 10.38 P 3.46 B 11.43]
t=816 A1 process(input_slot=3,station=0) -> started +40t [T 9.39 P 1.84 B 10.98]
t=868 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +51t STALE(ended,age=51) [T 8.14 P 0.00 B 10.41]
t=919 A1 deposit(target=0,slot=0) -> success +50t [T 6.92 P 2.96 B 9.84]
t=966 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +46t STALE(ended,age=274) [T 5.79 P 1.11 B 9.32]
t=991 A0 deposit(target=0,slot=0) -> success +24t [T 8.19 P 0.13 B 9.05]
t=1027 A0 move_to(target_zone=1) -> pending +35t [T 7.33 P 0.00 B 8.65]
t=1049 A1 move_to(target_zone=3) -> pending +21t [T 6.80 P 0.00 B 8.41]
t=1072 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=44) [T 6.25 P 0.00 B 8.15]
t=1095 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=45) [T 5.70 P 0.00 B 7.90]
t=1124 A0 gather(resource_node=7) -> started +28t STALE(ended,age=51) [T 5.00 P 0.00 B 7.58]
t=1145 A1 gather(resource_node=10) -> started +20t STALE(ended,age=49) [T 4.50 P 0.00 B 7.35]
t=1166 A0 gather(resource_node=7) -> started +20t STALE(ended,age=41) [T 3.99 P 0.00 B 7.12]
t=1190 A1 gather(resource_node=10) -> started +23t STALE(ended,age=44) [T 3.42 P 0.00 B 6.85]
t=1214 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=47) [T 2.84 P 0.00 B 6.59]
t=1233 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=42) [T 2.38 P 0.00 B 6.38]
t=1256 A0 observe() -> ok +22t [T 1.86 P 0.00 B 6.13]
t=1281 A0 process(input_slot=0,station=0) -> started +25t [T 1.23 P 0.00 B 5.85]
t=1303 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=69) [T 0.70 P 0.00 B 5.60]
t=1330 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=48) [T 0.06 P 0.00 B 5.31]
t=1370 A0 deposit(target=0,slot=3) -> success +39t [T 2.98 P 0.00 B 4.86]
t=1398 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=94) [T 2.30 P 0.00 B 4.56]
t=1424 A1 deposit(target=0,slot=3) -> success +25t [T 1.68 P 2.96 B 4.27]
t=1454 A0 process(input_slot=1,station=0) -> started +29t [T 0.96 P 1.78 B 3.94]
t=1478 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.38 P 0.84 B 3.67]
t=1506 A0 deposit(target=0,slot=0) -> success +27t [T 2.98 P 0.00 B 3.36]
t=1534 A1 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.00 B 3.05]
