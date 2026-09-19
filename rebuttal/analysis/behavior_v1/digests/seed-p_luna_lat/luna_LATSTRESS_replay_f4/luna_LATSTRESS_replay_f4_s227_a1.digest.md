## H. HEADER
t=0-1482 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s227_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=227
t=0-1482 outcome=loss survival=1482/3500 realized_gap=32.74 cv=0.55 turns: decision=52 dispatch=41 dispatch_all=41 observe=8 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1482 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.067 censored=False infra_excluded=False
t=0-1482 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1482 digest_version=1.1 est_tokens=3048 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=346 10% T=11.7/30 P=11.4/30 B=16.2/30 I=100.0
t=678 20% T=15.7/30 P=1.3/30 B=12.5/30 I=100.0
t=1024 30% T=7.4/30 P=0.0/30(OFF) B=8.7/30 I=87.2
t=1381 40% T=0.0/30(OFF) P=1.9/30 B=4.8/30 I=39.2
t=1024 thermal first < 25% of max (7.42/30)
t=1215 thermal first < 10% of max (2.84/30)
t=468 power first < 25% of max (6.58/30)
t=567 power first < 10% of max (2.68/30)
t=1156 biofilter first < 25% of max (7.24/30)
t=1353-1482 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 deposit:success
t=1024-1267 power OFFLINE 243t | at onset: A0 Z1 move, A1 Z3 move:success
t=1457-1482 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 deposit
t=754 integrity first < 100 (93.70)
t=1482 integrity floor 0.00
t=1482 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=49-937 A0.C1 Z0>Z1 34t | gather x4 node7x4 ore 20u | >Z0 16t | process x4 | deposit x4 thermal [T 10.7->19.3] | idle 812t in 15 spans (long: t=64-100,t=104-138,t=142-174,t=178-207,t=211-241,t=275-310,t=351-387,t=393-434,t=435-467,t=468-493,t=494-527,t=528-937) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=938-1482 A0.C2 Z0>Z1 41t | gather x2 node7x2 ore | idle 499t in 2 spans (long: t=953-1404,t=1408-1456) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1482 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'thermal': 6} mean_cycle=716t idle=1311t (88.5% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 3, 'gather': 7, 'process': 4, 'deposit': 4}
t=61-978 A1.C1 Z0>Z3 22t | gather x4 node10x4 cryo 15u | >Z0 17t | process x4 (1 stalls) | deposit x4 power [P 1.9->4.8] | idle 849t in 15 spans (long: t=72-118,t=122-154,t=158-190,t=194-222,t=226-275,t=287-566,t=678-753,t=754-799,t=800-859,t=860-978) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=979-1482 A1.C2 Z0>Z3 45t | gather x4 node10x4 cryo 15u | >Z0 28t | process x2 | deposit x2 power [P 0.0->3.0] | idle 315t in 10 spans (long: t=990-1068,t=1100-1130,t=1159-1186,t=1198-1239,t=1267-1294,t=1319-1352) | turns: 10 dispatch, 2 observe, 0 clock, 1 fail
t=0-1482 A1 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'power': 8} mean_cycle=710t idle=1164t (78.5% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 4, 'gather': 8, 'process': 7, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=45 max=77 over 52 turns
t=0 E.2 STALE-basis dispatches: 24/44 dispatch turns (basis action already ended: 23; arrival bets while basis showed en route: 1; failed among stale: 3; basis age p50=31 max=57 ticks). Per-dispatch flags are in the step list.
t=241 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=208); STALE basis t=208 showed gather in flight, ended ~t=211
t=677 E.4 A1 process(input_slot=3,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [fuel3,fuel3,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=651); STALE basis t=651 showed process in flight, ended ~t=656
t=754 E.5 integrity 100.0->93.7 over 1 steps (declining)
t=1024-1267 E.6 integrity 93.7->50.9 over 9 steps (declining)
t=1024 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z3 move:success
t=1024 E.8 n_offline 0->1
t=1267 E.9 power back ONLINE (offline since t=1024)
t=1267 E.10 n_offline 1->0
t=1318 E.11 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1295); STALE basis t=1295 showed process in flight, ended ~t=1300
t=1353-1482 E.12 integrity 50.9->0.0 over 5 steps (declining)
t=1353 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 deposit:success
t=1353 E.14 n_offline 0->1
t=1457 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 deposit
t=1457 E.16 n_offline 1->2
t=1485 E.17 terminal_state -> terminal_loss
t=1024-1482 TERMINAL SEGMENT (last 15 decision turns):
t=1024 A1 observe() -> ok +45t [T 7.42 P 0.00 B 8.70]
t=1068 A1 gather(resource_node=10) -> started +44t [T 6.34 P 0.00 B 8.20]
t=1096 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 5.67 P 0.00 B 7.89]
t=1130 A1 gather(resource_node=10) -> started +33t STALE(ended,age=33) [T 4.86 P 0.00 B 7.51]
t=1155 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 4.26 P 0.00 B 7.24]
t=1186 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 3.51 P 0.00 B 6.90]
t=1215 A1 observe() -> ok +28t [T 2.84 P 0.00 B 6.59]
t=1239 A1 process(input_slot=0,station=0) -> started +24t [T 2.24 P 0.00 B 6.31]
t=1266 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=26) [T 1.59 P 2.96 B 6.01]
t=1294 A1 process(input_slot=1,station=0) -> started +27t [T 0.92 P 1.86 B 5.70]
t=1318 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.34 P 0.91 B 5.44]
t=1352 A1 deposit(target=0,slot=0) -> success +33t [T 0.00 P 2.96 B 5.06]
t=1381 A0 observe() -> ok +28t [T 0.00 P 1.86 B 4.75]
t=1404 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.91 B 4.49]
t=1456 A0 gather(resource_node=7) -> started +51t STALE(ended,age=51) [T 0.00 P 0.00 B 3.91]
t=1130-1482 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1130 A1 gather(resource_node=10) -> started +33t STALE(ended,age=33) [T 4.86 P 0.00 B 7.51]
t=1155 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 4.26 P 0.00 B 7.24]
t=1186 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 3.51 P 0.00 B 6.90]
t=1239 A1 process(input_slot=0,station=0) -> started +24t [T 2.24 P 0.00 B 6.31]
t=1266 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=26) [T 1.59 P 2.96 B 6.01]
t=1294 A1 process(input_slot=1,station=0) -> started +27t [T 0.92 P 1.86 B 5.70]
t=1318 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.34 P 0.91 B 5.44]
t=1352 A1 deposit(target=0,slot=0) -> success +33t [T 0.00 P 2.96 B 5.06]
t=1404 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.91 B 4.49]
t=1456 A0 gather(resource_node=7) -> started +51t STALE(ended,age=51) [T 0.00 P 0.00 B 3.91]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:6
t=350-700 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=5 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:4
t=1050-1400 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A1:9
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2
t=22-33 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=33 A1 observe() -> ok +11t [T 19.21 P 23.70 B 19.64]
t=48 A0 move_to(target_zone=1) -> pending +15t [T 18.82 P 23.07 B 19.46]
t=60 A1 move_to(target_zone=3) -> pending +11t [T 18.54 P 22.60 B 19.33]
t=83 A0 observe() -> ok +22t [T 18.01 P 21.73 B 19.08]
t=100 A0 gather(resource_node=7) -> started +17t [T 17.58 P 21.02 B 18.88]
t=118 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=57) [T 17.14 P 20.32 B 18.69]
t=138 A0 gather(resource_node=7) -> started +19t STALE(ended,age=37) [T 16.66 P 19.53 B 18.47]
t=154 A1 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 16.28 P 18.90 B 18.29]
t=174 A0 gather(resource_node=7) -> started +19t STALE(ended,age=35) [T 15.80 P 18.11 B 18.07]
t=190 A1 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 15.42 P 17.48 B 17.89]
t=207 A0 gather(resource_node=7) -> started +16t STALE(ended,age=32) [T 15.01 P 16.81 B 17.70]
t=222 A1 gather(resource_node=10) -> started +14t STALE(ended,age=31) [T 14.65 P 16.22 B 17.54]
t=241 A0 gather(resource_node=7) -> failed_precondition valid=false +18t STALE(ended,age=33) [T 14.19 P 15.47 B 17.33]
t=259 A0 move_to(target_zone=0) -> pending +17t [T 13.76 P 14.77 B 17.13]
t=275 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=52) [T 13.38 P 14.14 B 16.95]
t=293 A0 observe() -> ok +17t [T 12.97 P 13.47 B 16.77]
t=310 A0 process(input_slot=0,station=0) -> started +17t [T 12.54 P 12.76 B 16.57]
t=328 A0 process(input_slot=1,station=0) -> started +17t STALE(ended,age=17) [T 12.10 P 12.05 B 16.37]
t=345 A0 process(input_slot=2,station=0) -> started +16t STALE(ended,age=16) [T 11.70 P 11.38 B 16.18]
t=387 A0 process(input_slot=3,station=0) -> started +41t STALE(ended,age=41) [T 10.69 P 9.73 B 15.72]
t=434 A0 deposit(target=0,slot=0) -> success +46t STALE(ended,age=46) [T 12.56 P 7.88 B 15.20]
t=467 A0 deposit(target=0,slot=1) -> success +32t [T 14.77 P 6.58 B 14.83]
t=493 A0 deposit(target=0,slot=2) -> success +25t [T 17.14 P 5.56 B 14.55]
t=527 A0 deposit(target=0,slot=3) -> success +33t [T 19.33 P 4.22 B 14.17]
t=548 A1 observe() -> ok +20t [T 18.85 P 3.43 B 13.95]
t=566 A1 process(input_slot=0,station=0) -> started +18t [T 18.39 P 2.68 B 13.74]
t=586 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=19) [T 17.91 P 1.90 B 13.52]
t=608 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=21) [T 17.38 P 4.03 B 13.28]
t=630 A1 process(input_slot=2,station=0) -> started +21t [T 16.86 P 3.16 B 13.03]
t=650 A1 process(input_slot=3,station=0) -> started +19t STALE(ended,age=19) [T 16.38 P 2.38 B 12.81]
t=677 A1 process(input_slot=3,station=0) -> failed_precondition valid=false +26t STALE(ended,age=26) [T 15.73 P 1.31 B 12.52]
t=753 A1 deposit(target=0,slot=1) -> success +75t [T 13.90 P 2.96 B 11.68]
t=799 A1 deposit(target=0,slot=2) -> success +45t [T 12.80 P 4.15 B 11.17]
t=859 A1 deposit(target=0,slot=0) -> success +59t [T 11.36 P 4.79 B 10.51]
t=937 A0 move_to(target_zone=1) -> pending +77t [T 9.49 P 1.72 B 9.64]
t=978 A1 move_to(target_zone=3) -> pending +40t [T 8.50 P 0.10 B 9.19]
t=1024 A1 observe() -> ok +45t [T 7.42 P 0.00 B 8.70]
t=1068 A1 gather(resource_node=10) -> started +44t [T 6.34 P 0.00 B 8.20]
t=1096 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 5.67 P 0.00 B 7.89]
t=1130 A1 gather(resource_node=10) -> started +33t STALE(ended,age=33) [T 4.86 P 0.00 B 7.51]
t=1155 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 4.26 P 0.00 B 7.24]
t=1186 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 3.51 P 0.00 B 6.90]
t=1215 A1 observe() -> ok +28t [T 2.84 P 0.00 B 6.59]
t=1239 A1 process(input_slot=0,station=0) -> started +24t [T 2.24 P 0.00 B 6.31]
t=1266 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=26) [T 1.59 P 2.96 B 6.01]
t=1294 A1 process(input_slot=1,station=0) -> started +27t [T 0.92 P 1.86 B 5.70]
t=1318 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.34 P 0.91 B 5.44]
t=1352 A1 deposit(target=0,slot=0) -> success +33t [T 0.00 P 2.96 B 5.06]
t=1381 A0 observe() -> ok +28t [T 0.00 P 1.86 B 4.75]
t=1404 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.91 B 4.49]
t=1456 A0 gather(resource_node=7) -> started +51t STALE(ended,age=51) [T 0.00 P 0.00 B 3.91]
