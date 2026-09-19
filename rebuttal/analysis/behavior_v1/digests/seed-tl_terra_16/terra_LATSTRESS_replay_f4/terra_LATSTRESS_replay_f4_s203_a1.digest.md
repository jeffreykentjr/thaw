## H. HEADER
t=0-1590 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s203_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=203
t=0-1590 outcome=loss survival=1590/3500 realized_gap=27.36 cv=0.42 turns: decision=63 dispatch=54 dispatch_all=54 observe=6 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1590 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.931 censored=False infra_excluded=False
t=0-1590 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1590 digest_version=1.1 est_tokens=3704 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=337 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=699 20% T=15.2/30 P=9.5/30 B=12.3/30 I=100.0
t=1045 30% T=6.9/30 P=3.0/30 B=8.5/30 I=84.4
t=1384 40% T=0.0/30(OFF) P=2.0/30 B=4.7/30 I=44.9
t=1024 thermal first < 25% of max (7.42/30)
t=1242 thermal first < 10% of max (2.19/30)
t=764 power first < 25% of max (6.93/30)
t=878 power first < 10% of max (2.44/30)
t=1149 biofilter first < 25% of max (7.32/30)
t=1359-1440 thermal OFFLINE 81t | at onset: A0 Z0 move, A1 Z0 deposit:success
t=1585-1590 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 gather
t=956-1045 power OFFLINE 89t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1149-1175 power OFFLINE 26t | at onset: A0 Z0 process, A1 Z0 noop:failed_precondition
t=1267-1359 power OFFLINE 92t | at onset: A0 Z1 move, A1 Z0 process:started
t=1440-1590 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=956 integrity first < 100 (97.60)
t=1590 integrity floor 0.00
t=1590 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-719 A0.C1 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 15t | process x4 | deposit x4 thermal [T 11.9->15.9] | idle 590t in 15 spans (long: t=68-110,t=114-148,t=152-183,t=187-220,t=224-257,t=273-319,t=325-355,t=356-393,t=399-465,t=466-492,t=493-536,t=542-575,t=576-620,t=626-670,t=671-719) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=720-1241 A0.C2 Z0>Z1 22t | gather x2 node8x2 xeno 5u | >Z0 45t | process x1 | idle 476t in 5 spans (long: t=735-763,t=767-804,t=808-955,t=971-1098,t=1104-1241) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1242-1529 A0.C3 Z0>Z1 25t | gather x1 node7 ore 5u | >Z0 30t | process x1 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 3.7->5.4] | idle 244t in 6 spans (long: t=1257-1293,t=1297-1328,t=1344-1383,t=1389-1439,t=1440-1500,t=1501-1529) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=1530-1590 A0.C4 Z0>Z1 31t | gather x1 node7 ore | idle 39t in 1 spans (long: t=1545-1584) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1590 A0 SUMMARY cycles=4 slots/trip={1: 2, 2: 1, 4: 1} lane_mix={'thermal': 6, 'biofilter': 2} mean_cycle=384t idle=1349t (84.8% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 7, 'gather': 8, 'process': 6, 'deposit': 7}
t=66-741 A1.C1 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 11.0->9.5] | idle 608t in 14 spans (long: t=77-130,t=134-166,t=170-198,t=202-239,t=243-272,t=284-336,t=342-375,t=376-414,t=420-515,t=516-553,t=559-597,t=598-641,t=647-698,t=699-741) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=742-1474 A1.C2 Z0>Z3 22t | gather x3 node10x3 cryo 10u | >Z0 34t | process x3 | deposit x3 power [P 0.0->3.0] | idle 664t in 13 spans (long: t=753-784,t=788-828,t=832-877,t=881-921,t=933-1000,t=1045-1070,t=1076-1148,t=1149-1174,t=1175-1266,t=1277-1358,t=1359-1474) | turns: 11 dispatch, 0 observe, 0 clock, 2 fail
t=1475-1590 A1.C3 Z0>Z3 26t | gather x1 node10 cryo | idle 74t in 1 spans (long: t=1486-1560) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1590 A1 SUMMARY cycles=3 slots/trip={1: 1, 3: 1, 4: 1} lane_mix={'power': 8} mean_cycle=507t idle=1346t (84.7% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 5, 'gather': 8, 'process': 7, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=34 max=50 over 63 turns
t=0 E.2 STALE-basis dispatches: 35/57 dispatch turns (basis action already ended: 25; arrival bets while basis showed en route: 10; failed among stale: 3; basis age p50=43 max=150 ticks). Per-dispatch flags are in the step list.
t=465 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=394); STALE basis t=394 showed process in flight, ended ~t=399
t=956-1045 E.4 integrity 100.0->84.4 over 4 steps (declining)
t=956 E.5 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=956 E.6 n_offline 0->1
t=1023 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1001); STALE basis t=1001 showed process in flight, ended ~t=1011
t=1045 E.8 power back ONLINE (offline since t=956)
t=1045 E.9 n_offline 1->0
t=1148 E.10 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1071); STALE basis t=1071 showed process in flight, ended ~t=1076
t=1149-1175 E.11 integrity 84.4->76.3 over 2 steps (declining)
t=1149 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 noop:failed_precondition
t=1149 E.13 n_offline 0->1
t=1175 E.14 power back ONLINE (offline since t=1149)
t=1175 E.15 n_offline 1->0
t=1267-1590 E.16 integrity 76.3->0.0 over 13 steps (declining)
t=1267 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:started
t=1267 E.18 n_offline 0->1
t=1359 E.19 power back ONLINE (offline since t=1267)
t=1359 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=1440 E.21 thermal back ONLINE (offline since t=1359)
t=1440 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1585 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1585 E.24 n_offline 1->2
t=1595 E.25 terminal_state -> terminal_loss
t=1174-1590 TERMINAL SEGMENT (last 15 decision turns):
t=1174 A1 deposit(target=0,slot=0) -> success +25t [T 3.80 P 2.96 B 7.03]
t=1204 A0 observe() -> ok +29t [T 3.10 P 1.82 B 6.71]
t=1241 A0 move_to(target_zone=1) -> pending +37t [T 2.19 P 0.32 B 6.29]
t=1266 A1 process(input_slot=2,station=0) -> started +24t [T 1.59 P 0.00 B 6.01]
t=1293 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=51) [T 0.94 P 0.00 B 5.71]
t=1328 A0 move_to(target_zone=0) -> pending +34t STALE(ended,age=34) [T 0.10 P 0.00 B 5.33]
t=1358 A1 deposit(target=0,slot=0) -> success +29t STALE(ended,age=91) [T 0.00 P 2.96 B 5.00]
t=1383 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=54) [T 0.00 P 1.98 B 4.72]
t=1415 A0 observe() -> ok +31t [T 0.00 P 0.76 B 4.38]
t=1439 A0 deposit(target=0,slot=3) -> success +24t [T 2.98 P 0.00 B 4.10]
t=1474 A1 move_to(target_zone=3) -> pending +34t [T 2.14 P 0.00 B 3.72]
t=1500 A0 deposit(target=0,slot=2) -> success +25t [T 1.51 P 0.00 B 5.43]
t=1529 A0 move_to(target_zone=1) -> pending +28t [T 0.82 P 0.00 B 5.11]
t=1560 A1 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=85) [T 0.07 P 0.00 B 4.77]
t=1584 A0 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=54) [T 0.00 P 0.00 B 4.50]
t=1293-1590 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1293 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=51) [T 0.94 P 0.00 B 5.71]
t=1328 A0 move_to(target_zone=0) -> pending +34t STALE(ended,age=34) [T 0.10 P 0.00 B 5.33]
t=1358 A1 deposit(target=0,slot=0) -> success +29t STALE(ended,age=91) [T 0.00 P 2.96 B 5.00]
t=1383 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=54) [T 0.00 P 1.98 B 4.72]
t=1439 A0 deposit(target=0,slot=3) -> success +24t [T 2.98 P 0.00 B 4.10]
t=1474 A1 move_to(target_zone=3) -> pending +34t [T 2.14 P 0.00 B 3.72]
t=1500 A0 deposit(target=0,slot=2) -> success +25t [T 1.51 P 0.00 B 5.43]
t=1529 A0 move_to(target_zone=1) -> pending +28t [T 0.82 P 0.00 B 5.11]
t=1560 A1 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=85) [T 0.07 P 0.00 B 4.77]
t=1584 A0 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=54) [T 0.00 P 0.00 B 4.50]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=350-700 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:7
t=700-1050 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=1400-1750 dispatch=6 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=22-34 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=34 A1 observe() -> ok +12t [T 19.18 P 23.66 B 19.62]
t=52 A0 move_to(target_zone=1) -> pending +18t [T 18.73 P 22.91 B 19.41]
t=65 A1 move_to(target_zone=3) -> pending +12t [T 18.42 P 22.40 B 19.27]
t=79 A0 observe() -> ok +13t [T 18.10 P 21.89 B 19.13]
t=110 A0 gather(resource_node=7) -> started +31t [T 17.34 P 20.63 B 18.77]
t=130 A1 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=64) [T 16.86 P 19.84 B 18.55]
t=148 A0 gather(resource_node=7) -> started +17t STALE(ended,age=37) [T 16.42 P 19.14 B 18.36]
t=166 A1 gather(resource_node=10) -> started +17t STALE(ended,age=35) [T 15.99 P 18.43 B 18.16]
t=183 A0 gather(resource_node=7) -> started +16t STALE(ended,age=34) [T 15.58 P 17.76 B 17.97]
t=198 A1 gather(resource_node=10) -> started +14t STALE(ended,age=31) [T 15.22 P 17.17 B 17.80]
t=220 A0 gather(resource_node=7) -> started +21t STALE(ended,age=36) [T 14.70 P 16.30 B 17.56]
t=239 A1 gather(resource_node=10) -> started +18t STALE(ended,age=40) [T 14.24 P 15.55 B 17.35]
t=257 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=36) [T 13.81 P 14.85 B 17.15]
t=272 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=32) [T 13.45 P 14.25 B 16.99]
t=292 A0 observe() -> ok +19t [T 12.99 P 13.51 B 16.78]
t=319 A0 process(input_slot=0,station=0) -> started +27t [T 12.32 P 12.40 B 16.47]
t=336 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=63) [T 11.91 P 11.74 B 16.28]
t=355 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=35) [T 14.46 P 10.99 B 16.07]
t=375 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=38) [T 13.98 P 13.20 B 15.85]
t=393 A0 process(input_slot=1,station=0) -> started +17t [T 13.54 P 12.49 B 15.65]
t=414 A1 process(input_slot=1,station=0) -> started +20t [T 13.04 P 11.67 B 15.42]
t=465 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +50t STALE(ended,age=71) [T 11.82 P 9.66 B 14.86]
t=492 A0 deposit(target=0,slot=0) -> success +26t [T 14.17 P 8.60 B 14.56]
t=515 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=100) [T 13.62 P 10.69 B 14.30]
t=536 A0 process(input_slot=2,station=0) -> started +20t [T 13.11 P 9.86 B 14.07]
t=553 A1 process(input_slot=2,station=0) -> started +16t [T 12.70 P 9.19 B 13.88]
t=575 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=38) [T 15.18 P 8.33 B 13.64]
t=597 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=43) [T 14.65 P 10.46 B 13.40]
t=620 A0 process(input_slot=3,station=0) -> started +22t [T 14.10 P 9.56 B 13.14]
t=641 A1 process(input_slot=3,station=0) -> started +20t [T 13.59 P 8.73 B 12.91]
t=670 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=49) [T 15.90 P 7.59 B 12.59]
t=698 A1 deposit(target=0,slot=0) -> success +27t STALE(ended,age=56) [T 15.22 P 9.49 B 12.28]
t=719 A0 move_to(target_zone=1) -> pending +20t [T 14.72 P 8.66 B 12.05]
t=741 A1 move_to(target_zone=3) -> pending +21t [T 14.19 P 7.79 B 11.81]
t=763 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=43) [T 13.66 P 6.93 B 11.57]
t=784 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=42) [T 13.16 P 6.10 B 11.33]
t=804 A0 gather(resource_node=8) -> started +19t STALE(ended,age=40) [T 12.68 P 5.32 B 11.11]
t=828 A1 gather(resource_node=10) -> started +23t STALE(ended,age=43) [T 12.10 P 4.37 B 10.85]
t=877 A1 gather(resource_node=10) -> started +48t STALE(ended,age=48) [T 10.93 P 2.44 B 10.31]
t=921 A1 move_to(target_zone=0) -> pending +43t STALE(ended,age=43) [T 9.87 P 0.71 B 9.82]
t=955 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=150) [T 9.06 P 0.00 B 9.45]
t=1000 A1 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=78) [T 7.98 P 0.00 B 8.95]
t=1023 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 7.42 P 0.00 B 8.70]
t=1044 A1 deposit(target=0,slot=3) -> success +20t [T 6.92 P 2.96 B 8.46]
t=1070 A1 process(input_slot=1,station=0) -> started +25t [T 6.30 P 1.94 B 8.18]
t=1098 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=142) [T 5.62 P 0.84 B 7.87]
t=1148 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +49t STALE(ended,age=77) [T 4.42 P 0.00 B 7.32]
t=1174 A1 deposit(target=0,slot=0) -> success +25t [T 3.80 P 2.96 B 7.03]
t=1204 A0 observe() -> ok +29t [T 3.10 P 1.82 B 6.71]
t=1241 A0 move_to(target_zone=1) -> pending +37t [T 2.19 P 0.32 B 6.29]
t=1266 A1 process(input_slot=2,station=0) -> started +24t [T 1.59 P 0.00 B 6.01]
t=1293 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=51) [T 0.94 P 0.00 B 5.71]
t=1328 A0 move_to(target_zone=0) -> pending +34t STALE(ended,age=34) [T 0.10 P 0.00 B 5.33]
t=1358 A1 deposit(target=0,slot=0) -> success +29t STALE(ended,age=91) [T 0.00 P 2.96 B 5.00]
t=1383 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=54) [T 0.00 P 1.98 B 4.72]
t=1415 A0 observe() -> ok +31t [T 0.00 P 0.76 B 4.38]
t=1439 A0 deposit(target=0,slot=3) -> success +24t [T 2.98 P 0.00 B 4.10]
t=1474 A1 move_to(target_zone=3) -> pending +34t [T 2.14 P 0.00 B 3.72]
t=1500 A0 deposit(target=0,slot=2) -> success +25t [T 1.51 P 0.00 B 5.43]
t=1529 A0 move_to(target_zone=1) -> pending +28t [T 0.82 P 0.00 B 5.11]
t=1560 A1 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=85) [T 0.07 P 0.00 B 4.77]
t=1584 A0 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=54) [T 0.00 P 0.00 B 4.50]
