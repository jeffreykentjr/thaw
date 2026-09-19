## H. HEADER
t=0-1424 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s216_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=216
t=0-1424 outcome=loss survival=1424/3500 realized_gap=25.81 cv=0.39 turns: decision=58 dispatch=44 dispatch_all=44 observe=4 clock=0 get_rules=0 no_tool=0 fail=10
t=0-1424 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.085 censored=False infra_excluded=False
t=0-1424 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1424 digest_version=1.1 est_tokens=3865 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=349 10% T=11.6/30 P=11.3/30 B=16.1/30 I=100.0
t=686 20% T=9.5/30 P=7.0/30 B=12.4/30 I=100.0
t=1035 30% T=1.2/30 P=0.0/30(OFF) B=12.6/30 I=85.7
t=1399 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.6/30 I=14.9
t=777 thermal first < 25% of max (7.35/30)
t=986 thermal first < 10% of max (2.34/30)
t=686 power first < 25% of max (7.00/30)
t=891 power first < 10% of max (1.93/30)
t=1239-1259 thermal OFFLINE 20t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 process
t=1399-1424 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 process
t=955-1315 power OFFLINE 360t | at onset: A0 Z0 noop:failed_precondition, A1 Z3 gather
t=1399-1424 power OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 process
t=955 integrity first < 100 (97.75)
t=1424 integrity floor 0.00
t=1424 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-549 A0.C1 Z0>Z1 29t | gather x4 node7x4 ore 15u | >Z0 18t | process x2 | deposit x2 thermal [T 11.6->14.9] | idle 433t in 11 spans (long: t=69-99,t=103-133,t=137-167,t=171-202,t=206-266,t=282-323,t=329-370,t=371-405,t=411-445,t=463-549) | turns: 10 dispatch, 0 observe, 0 clock, 1 fail
t=550-1398 A0.C2 Z0>Z1 28t | gather x2 node8x2 xeno 20u | >Z0 23t | process x4 | deposit x2 biofilter [B 10.8->13.1] deposit x2 thermal [T 0.2->3.0] | idle 767t in 16 spans (long: t=565-617,t=621-658,t=662-730,t=769-798,t=804-851,t=852-890,t=896-954,t=955-985,t=986-1011,t=1022-1074,t=1096-1149,t=1160-1238,t=1259-1398) | turns: 12 dispatch, 1 observe, 0 clock, 4 fail
t=1399-1424 A0.C3 Z0>Z1 23t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1424 A0 SUMMARY cycles=3 slots/trip={0: 1, 2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=456t idle=1200t (84.3% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 5, 'gather': 7, 'process': 6, 'deposit': 10}
t=83-828 A1.C1 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 39t | process x4 | deposit x4 power [P 10.4->9.2] | idle 675t in 17 spans (long: t=119-150,t=154-184,t=188-227,t=231-284,t=296-348,t=354-387,t=388-423,t=429-480,t=529-577,t=599-636,t=642-685,t=706-828) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=829-1424 A1.C2 Z0>Z3 23t | gather x2 node10x2 cryo 5u | >Z0 28t | process x2 | deposit x1 power [P 0.0->3.0] | idle 542t in 8 spans (long: t=840-915,t=919-1034,t=1038-1121,t=1133-1216,t=1227-1285,t=1286-1314,t=1344-1421) | turns: 7 dispatch, 1 observe, 0 clock, 2 fail
t=0-1424 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=670t idle=1217t (85.5% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 4, 'gather': 6, 'process': 6, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=38 max=59 over 58 turns
t=0 E.2 STALE-basis dispatches: 30/54 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 6; failed among stale: 10; basis age p50=53 max=118 ticks). Per-dispatch flags are in the step list.
t=445 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=406); STALE basis t=406 showed process in flight, ended ~t=411
t=480 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=424); STALE basis t=424 showed process in flight, ended ~t=429
t=577 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=524); STALE basis t=524 showed process in flight, ended ~t=529
t=685 E.6 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=637); STALE basis t=637 showed process in flight, ended ~t=642
t=730 E.7 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,-,ore5,ore5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=659); STALE basis t=659 showed gather in flight, ended ~t=662
t=954 E.8 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=891); STALE basis t=891 showed process in flight, ended ~t=896
t=955-1315 E.9 integrity 100.0->21.3 over 14 steps (declining)
t=955 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z3 gather
t=955 E.11 n_offline 0->1
t=1074 E.12 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1012); STALE basis t=1012 showed process in flight, ended ~t=1022
t=1238 E.13 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1150); STALE basis t=1150 showed process in flight, ended ~t=1160
t=1239 E.14 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 process
t=1239 E.15 n_offline 1->2
t=1259 E.16 thermal back ONLINE (offline since t=1239)
t=1259 E.17 n_offline 2->1
t=1285 E.18 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1217); STALE basis t=1217 showed process in flight, ended ~t=1227
t=1315 E.19 power back ONLINE (offline since t=955)
t=1315 E.20 n_offline 1->0
t=1399-1424 E.21 integrity 21.3->0.0 over 3 steps (declining)
t=1399 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 process
t=1399 E.23 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 process
t=1399 E.24 n_offline 0->2
t=1421 E.25 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1339); STALE basis t=1339 showed process in flight, ended ~t=1344
t=1432 E.26 terminal_state -> terminal_loss
t=1011-1424 TERMINAL SEGMENT (last 15 decision turns):
t=1011 A0 process(input_slot=2,station=0) -> started +25t [T 1.71 P 0.00 B 12.83]
t=1034 A1 gather(resource_node=10) -> started +22t STALE(ended,age=118) [T 1.16 P 0.00 B 12.57]
t=1074 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +39t STALE(ended,age=62) [T 0.20 P 0.00 B 12.13]
t=1095 A0 deposit(target=0,slot=0) -> success +20t [T 2.98 P 0.00 B 11.90]
t=1121 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=86) [T 2.35 P 0.00 B 11.61]
t=1149 A0 process(input_slot=3,station=0) -> started +27t [T 1.68 P 0.00 B 11.30]
t=1174 A1 observe() -> ok +24t [T 1.10 P 0.00 B 11.04]
t=1216 A1 process(input_slot=0,station=0) -> started +42t [T 0.07 P 0.00 B 10.56]
t=1238 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.00 P 0.00 B 10.32]
t=1258 A0 deposit(target=0,slot=0) -> success +19t [T 2.98 P 0.00 B 10.10]
t=1285 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=68) [T 2.33 P 0.00 B 9.80]
t=1314 A1 deposit(target=0,slot=2) -> success +28t [T 1.63 P 2.96 B 9.48]
t=1338 A1 process(input_slot=1,station=0) -> started +23t [T 1.06 P 2.02 B 9.22]
t=1398 A0 move_to(target_zone=1) -> pending +59t [T 0.00 P 0.00 B 8.56]
t=1421 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=82) [T 0.00 P 0.00 B 8.30]
t=1121-1424 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1121 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=86) [T 2.35 P 0.00 B 11.61]
t=1149 A0 process(input_slot=3,station=0) -> started +27t [T 1.68 P 0.00 B 11.30]
t=1216 A1 process(input_slot=0,station=0) -> started +42t [T 0.07 P 0.00 B 10.56]
t=1238 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.00 P 0.00 B 10.32]
t=1258 A0 deposit(target=0,slot=0) -> success +19t [T 2.98 P 0.00 B 10.10]
t=1285 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=68) [T 2.33 P 0.00 B 9.80]
t=1314 A1 deposit(target=0,slot=2) -> success +28t [T 1.63 P 2.96 B 9.48]
t=1338 A1 process(input_slot=1,station=0) -> started +23t [T 1.06 P 2.02 B 9.22]
t=1398 A0 move_to(target_zone=1) -> pending +59t [T 0.00 P 0.00 B 8.56]
t=1421 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=82) [T 0.00 P 0.00 B 8.30]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=350-700 dispatch=16 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:6 A1:6
t=700-1050 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:4
t=1050-1400 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:4 A1:4
t=1400-1750 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance -
t=25-38 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=38 A1 observe() -> ok +13t [T 19.09 P 23.50 B 19.58]
t=53 A0 move_to(target_zone=1) -> pending +15t [T 18.70 P 22.87 B 19.40]
t=82 A1 move_to(target_zone=3) -> pending +28t [T 18.01 P 21.73 B 19.08]
t=99 A0 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=45) [T 17.60 P 21.06 B 18.90]
t=115 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=32) [T 17.22 P 20.43 B 18.72]
t=133 A0 gather(resource_node=7) -> started +17t STALE(ended,age=33) [T 16.78 P 19.73 B 18.52]
t=150 A1 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 16.38 P 19.06 B 18.33]
t=167 A0 gather(resource_node=7) -> started +16t STALE(ended,age=33) [T 15.97 P 18.39 B 18.15]
t=184 A1 gather(resource_node=10) -> started +16t STALE(ended,age=33) [T 15.56 P 17.72 B 17.96]
t=202 A0 gather(resource_node=7) -> started +17t STALE(ended,age=34) [T 15.13 P 17.01 B 17.76]
t=227 A1 gather(resource_node=10) -> started +24t STALE(ended,age=42) [T 14.53 P 16.03 B 17.48]
t=266 A0 move_to(target_zone=0) -> pending +38t STALE(ended,age=63) [T 13.59 P 14.49 B 17.05]
t=284 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=56) [T 13.16 P 13.78 B 16.85]
t=323 A0 process(input_slot=0,station=0) -> started +38t STALE(arrival_bet,age=56) [T 12.22 P 12.25 B 16.42]
t=348 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=63) [T 11.62 P 11.26 B 16.15]
t=370 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=46) [T 14.10 P 10.40 B 15.90]
t=387 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=38) [T 13.69 P 12.73 B 15.72]
t=405 A0 process(input_slot=1,station=0) -> started +17t [T 13.26 P 12.02 B 15.52]
t=423 A1 process(input_slot=1,station=0) -> started +17t [T 12.82 P 11.31 B 15.32]
t=445 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +21t STALE(ended,age=39) [T 12.30 P 10.45 B 15.08]
t=462 A0 deposit(target=0,slot=0) -> success +16t [T 14.89 P 9.78 B 14.89]
t=480 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=56) [T 14.46 P 9.07 B 14.69]
t=498 A1 deposit(target=0,slot=0) -> success +17t [T 14.02 P 11.36 B 14.49]
t=523 A1 process(input_slot=2,station=0) -> started +24t [T 13.42 P 10.38 B 14.22]
t=549 A0 move_to(target_zone=1) -> pending +25t [T 12.80 P 9.35 B 13.93]
t=577 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +27t STALE(ended,age=53) [T 12.13 P 8.25 B 13.62]
t=598 A1 deposit(target=0,slot=0) -> success +20t [T 11.62 P 10.42 B 13.39]
t=617 A0 gather(resource_node=8) -> started +18t STALE(arrival_bet,age=67) [T 11.17 P 9.68 B 13.18]
t=636 A1 process(input_slot=3,station=0) -> started +18t [T 10.71 P 8.93 B 12.97]
t=658 A0 gather(resource_node=8) -> started +21t STALE(ended,age=40) [T 10.18 P 8.06 B 12.72]
t=685 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +26t STALE(ended,age=48) [T 9.54 P 7.00 B 12.43]
t=705 A1 deposit(target=0,slot=0) -> success +19t [T 9.06 P 9.21 B 12.21]
t=730 A0 gather(resource_node=8) -> failed_precondition valid=false +24t STALE(ended,age=71) [T 8.46 P 8.23 B 11.93]
t=753 A0 move_to(target_zone=0) -> pending +22t [T 7.90 P 7.32 B 11.68]
t=777 A0 observe() -> ok +23t [T 7.35 P 6.42 B 11.42]
t=798 A0 process(input_slot=0,station=0) -> started +21t [T 6.82 P 5.55 B 11.18]
t=828 A1 move_to(target_zone=3) -> pending +29t [T 6.10 P 4.37 B 10.85]
t=851 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=52) [T 5.55 P 3.47 B 12.59]
t=890 A0 process(input_slot=1,station=0) -> started +38t [T 4.62 P 1.93 B 12.16]
t=915 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=86) [T 4.02 P 0.95 B 11.89]
t=954 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +38t STALE(ended,age=63) [T 3.08 P 0.00 B 11.46]
t=985 A0 deposit(target=0,slot=0) -> success +30t [T 2.34 P 0.00 B 13.11]
t=1011 A0 process(input_slot=2,station=0) -> started +25t [T 1.71 P 0.00 B 12.83]
t=1034 A1 gather(resource_node=10) -> started +22t STALE(ended,age=118) [T 1.16 P 0.00 B 12.57]
t=1074 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +39t STALE(ended,age=62) [T 0.20 P 0.00 B 12.13]
t=1095 A0 deposit(target=0,slot=0) -> success +20t [T 2.98 P 0.00 B 11.90]
t=1121 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=86) [T 2.35 P 0.00 B 11.61]
t=1149 A0 process(input_slot=3,station=0) -> started +27t [T 1.68 P 0.00 B 11.30]
t=1174 A1 observe() -> ok +24t [T 1.10 P 0.00 B 11.04]
t=1216 A1 process(input_slot=0,station=0) -> started +42t [T 0.07 P 0.00 B 10.56]
t=1238 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.00 P 0.00 B 10.32]
t=1258 A0 deposit(target=0,slot=0) -> success +19t [T 2.98 P 0.00 B 10.10]
t=1285 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=68) [T 2.33 P 0.00 B 9.80]
t=1314 A1 deposit(target=0,slot=2) -> success +28t [T 1.63 P 2.96 B 9.48]
t=1338 A1 process(input_slot=1,station=0) -> started +23t [T 1.06 P 2.02 B 9.22]
t=1398 A0 move_to(target_zone=1) -> pending +59t [T 0.00 P 0.00 B 8.56]
t=1421 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=82) [T 0.00 P 0.00 B 8.30]
