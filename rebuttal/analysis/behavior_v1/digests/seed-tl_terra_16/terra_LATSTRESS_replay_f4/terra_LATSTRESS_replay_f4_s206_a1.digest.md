## H. HEADER
t=0-1555 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s206_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=206
t=0-1555 outcome=loss survival=1555/3500 realized_gap=25.48 cv=0.32 turns: decision=61 dispatch=56 dispatch_all=56 observe=2 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1555 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.884 censored=False infra_excluded=False
t=0-1555 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1555 digest_version=1.1 est_tokens=3843 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=342 10% T=14.8/30 P=11.5/30 B=16.2/30 I=100.0
t=691 20% T=15.4/30 P=9.8/30 B=12.4/30 I=100.0
t=1047 30% T=6.9/30 P=0.0/30(OFF) B=8.4/30 I=95.3
t=1390 40% T=3.0/30 P=0.0/30(OFF) B=6.7/30 I=30.0
t=1047 thermal first < 25% of max (6.87/30)
t=1231 thermal first < 10% of max (2.46/30)
t=767 power first < 25% of max (6.81/30)
t=891 power first < 10% of max (1.93/30)
t=1316 biofilter first < 25% of max (7.47/30)
t=1341-1390 thermal OFFLINE 49t | at onset: A0 Z0 move, A1 Z0 process:started
t=1526-1555 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=948-971 power OFFLINE 23t | at onset: A0 Z1 gather, A1 Z0 noop:failed_precondition
t=1047-1076 power OFFLINE 29t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=1157-1443 power OFFLINE 286t | at onset: A0 Z0 deposit:success, A1 Z3 move
t=1526-1555 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=948 integrity first < 100 (98.80)
t=1555 integrity floor 0.00
t=1555 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=75-668 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 | deposit x4 thermal [T 12.2->17.2] | idle 517t in 15 spans (long: t=114-145,t=149-182,t=186-217,t=221-262,t=308-341,t=342-379,t=385-414,t=439-487,t=493-527,t=528-567,t=573-615,t=616-668) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=669-1200 A0.C2 Z0>Z1 22t | gather x3 node8x3 xeno 10u | >Z0 29t | process x1 | deposit x1 biofilter [B 7.5->9.2] | idle 481t in 7 spans (long: t=684-715,t=719-766,t=770-890,t=894-1046,t=1062-1105,t=1111-1156,t=1157-1200) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=1201-1480 A0.C3 Z0>Z1 30t | gather x1 node7 ore 10u | >Z0 25t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 232t in 5 spans (long: t=1216-1262,t=1266-1315,t=1331-1365,t=1390-1480) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1481-1555 A0.C4 Z0>Z1 45t | gather x1 node7 ore | idle 56t in 1 spans (long: t=1496-1552) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1555 A0 SUMMARY cycles=4 slots/trip={1: 2, 3: 1, 4: 1} lane_mix={'thermal': 6, 'biofilter': 3} mean_cycle=369t idle=1286t (82.7% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 7, 'gather': 9, 'process': 6, 'deposit': 7}
t=89-690 A1.C1 Z0>Z3 22t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 11.5->11.7] | idle 534t in 14 spans (long: t=100-127,t=131-161,t=165-200,t=204-236,t=240-282,t=294-322,t=328-359,t=360-396,t=402-457,t=458-508,t=514-546,t=547-589,t=595-641,t=642-690) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=691-1127 A1.C2 Z0>Z3 25t | gather x2 node10x2 cryo 5u | >Z0 42t | process x2 | deposit x2 power [P 0.0->3.0] | idle 390t in 9 spans (long: t=702-740,t=744-790,t=794-848,t=860-921,t=971-1017,t=1023-1075,t=1076-1127) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=1128-1525 A1.C3 Z0>Z3 29t | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 357t in 6 spans (long: t=1139-1230,t=1234-1290,t=1302-1340,t=1351-1416,t=1417-1442,t=1443-1525) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1526-1555 A1.C4 Z0>Z3 27t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1555 A1 SUMMARY cycles=4 slots/trip={0: 1, 1: 1, 2: 1, 4: 1} lane_mix={'power': 7} mean_cycle=366t idle=1281t (82.4% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 7, 'gather': 7, 'process': 7, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=31 max=57 over 61 turns
t=0 E.2 STALE-basis dispatches: 41/59 dispatch turns (basis action already ended: 28; arrival bets while basis showed en route: 13; failed among stale: 3; basis age p50=47 max=155 ticks). Per-dispatch flags are in the step list.
t=414 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=380); STALE basis t=380 showed process in flight, ended ~t=385
t=947 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=922); STALE basis t=922 showed process in flight, ended ~t=927
t=948-971 E.5 integrity 100.0->95.5 over 2 steps (declining)
t=948 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 noop:failed_precondition
t=948 E.7 n_offline 0->1
t=971 E.8 power back ONLINE (offline since t=948)
t=971 E.9 n_offline 1->0
t=1047-1076 E.10 integrity 95.5->91.1 over 2 steps (declining)
t=1047 E.11 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=1047 E.12 n_offline 0->1
t=1076 E.13 power back ONLINE (offline since t=1047)
t=1076 E.14 n_offline 1->0
t=1157-1443 E.15 integrity 91.1->22.2 over 11 steps (declining)
t=1157 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 move
t=1157 E.17 n_offline 0->1
t=1341 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=1341 E.19 n_offline 1->2
t=1390 E.20 thermal back ONLINE (offline since t=1341)
t=1390 E.21 n_offline 2->1
t=1416 E.22 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1341); STALE basis t=1341 showed process in flight, ended ~t=1351
t=1443 E.23 power back ONLINE (offline since t=1157)
t=1443 E.24 n_offline 1->0
t=1526-1555 E.25 integrity 22.2->0.0 over 3 steps (declining)
t=1526 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1526 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1526 E.28 n_offline 0->2
t=1563 E.29 terminal_state -> terminal_loss
t=1127-1555 TERMINAL SEGMENT (last 15 decision turns):
t=1127 A1 move_to(target_zone=3) -> pending +21t [T 4.93 P 0.91 B 7.55]
t=1156 A0 deposit(target=0,slot=3) -> success +28t STALE(ended,age=50) [T 4.23 P 0.00 B 9.23]
t=1200 A0 move_to(target_zone=1) -> pending +43t [T 3.18 P 0.00 B 8.74]
t=1230 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=102) [T 2.46 P 0.00 B 8.41]
t=1262 A0 gather(resource_node=7) -> started +31t STALE(arrival_bet,age=61) [T 1.69 P 0.00 B 8.06]
t=1290 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=59) [T 1.02 P 0.00 B 7.75]
t=1315 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=52) [T 0.42 P 0.00 B 7.47]
t=1340 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 7.20]
t=1365 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.92]
t=1389 A0 deposit(target=0,slot=3) -> success +23t STALE(ended,age=23) [T 2.98 P 0.00 B 6.65]
t=1416 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=75) [T 2.33 P 0.00 B 6.36]
t=1442 A1 deposit(target=0,slot=1) -> success +25t [T 1.70 P 2.96 B 6.07]
t=1480 A0 move_to(target_zone=1) -> pending +37t [T 0.79 P 1.46 B 5.65]
t=1525 A1 move_to(target_zone=3) -> pending +44t [T 0.00 P 0.00 B 5.15]
t=1552 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 4.86]
t=1290-1555 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1290 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=59) [T 1.02 P 0.00 B 7.75]
t=1315 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=52) [T 0.42 P 0.00 B 7.47]
t=1340 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 7.20]
t=1365 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.92]
t=1389 A0 deposit(target=0,slot=3) -> success +23t STALE(ended,age=23) [T 2.98 P 0.00 B 6.65]
t=1416 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=75) [T 2.33 P 0.00 B 6.36]
t=1442 A1 deposit(target=0,slot=1) -> success +25t [T 1.70 P 2.96 B 6.07]
t=1480 A0 move_to(target_zone=1) -> pending +37t [T 0.79 P 1.46 B 5.65]
t=1525 A1 move_to(target_zone=3) -> pending +44t [T 0.00 P 0.00 B 5.15]
t=1552 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 4.86]

## C. CONTROLLER TURN USE
t=0-350 dispatch=15 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=350-700 dispatch=16 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:8
t=700-1050 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:6
t=1050-1400 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=1400-1750 dispatch=5 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:2
t=24-50 longest consecutive observe run: 2 turns, 26 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=50 A1 observe() -> ok +26t [T 18.80 P 23.03 B 19.45]
t=74 A0 move_to(target_zone=1) -> pending +24t [T 18.20 P 22.05 B 19.17]
t=88 A1 move_to(target_zone=3) -> pending +13t [T 17.86 P 21.50 B 19.02]
t=110 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=35) [T 17.34 P 20.63 B 18.77]
t=127 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=38) [T 16.93 P 19.96 B 18.59]
t=145 A0 gather(resource_node=7) -> started +17t STALE(ended,age=34) [T 16.50 P 19.25 B 18.39]
t=161 A1 gather(resource_node=10) -> started +15t STALE(ended,age=33) [T 16.11 P 18.62 B 18.21]
t=182 A0 gather(resource_node=7) -> started +20t STALE(ended,age=36) [T 15.61 P 17.80 B 17.98]
t=200 A1 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 15.18 P 17.09 B 17.78]
t=217 A0 gather(resource_node=7) -> started +16t STALE(ended,age=34) [T 14.77 P 16.42 B 17.59]
t=236 A1 gather(resource_node=10) -> started +18t STALE(ended,age=35) [T 14.31 P 15.67 B 17.38]
t=262 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=44) [T 13.69 P 14.65 B 17.10]
t=282 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=45) [T 13.21 P 13.86 B 16.88]
t=302 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=39) [T 12.73 P 13.07 B 16.65]
t=322 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=39) [T 12.25 P 12.29 B 16.43]
t=341 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=38) [T 14.79 P 11.54 B 16.22]
t=359 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=36) [T 14.36 P 13.83 B 16.03]
t=379 A0 process(input_slot=1,station=0) -> started +19t [T 13.88 P 13.04 B 15.80]
t=396 A1 process(input_slot=1,station=0) -> started +16t [T 13.47 P 12.37 B 15.62]
t=414 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=34) [T 13.04 P 11.67 B 15.42]
t=438 A0 deposit(target=0,slot=0) -> success +23t [T 15.46 P 10.72 B 15.15]
t=457 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=60) [T 15.01 P 12.97 B 14.94]
t=487 A0 process(input_slot=2,station=0) -> started +29t [T 14.29 P 11.79 B 14.61]
t=508 A1 process(input_slot=2,station=0) -> started +20t [T 13.78 P 10.97 B 14.38]
t=527 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=39) [T 16.33 P 10.22 B 14.17]
t=546 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=37) [T 15.87 P 12.47 B 13.96]
t=567 A0 process(input_slot=3,station=0) -> started +20t [T 15.37 P 11.64 B 13.73]
t=589 A1 process(input_slot=3,station=0) -> started +21t [T 14.84 P 10.78 B 13.49]
t=615 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=47) [T 17.22 P 9.75 B 13.20]
t=641 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=51) [T 16.59 P 11.73 B 12.91]
t=668 A0 move_to(target_zone=1) -> pending +26t [T 15.94 P 10.67 B 12.61]
t=690 A1 move_to(target_zone=3) -> pending +21t [T 15.42 P 9.80 B 12.37]
t=715 A0 gather(resource_node=8) -> started +24t STALE(arrival_bet,age=46) [T 14.82 P 8.82 B 12.10]
t=740 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=49) [T 14.22 P 7.83 B 11.82]
t=766 A0 gather(resource_node=8) -> started +25t STALE(ended,age=50) [T 13.59 P 6.81 B 11.53]
t=790 A1 gather(resource_node=10) -> started +23t STALE(ended,age=49) [T 13.02 P 5.87 B 11.27]
t=848 A1 move_to(target_zone=0) -> pending +57t STALE(ended,age=57) [T 11.62 P 3.58 B 10.63]
t=890 A0 gather(resource_node=8) -> started +41t STALE(ended,age=123) [T 10.62 P 1.93 B 10.16]
t=921 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=72) [T 9.87 P 0.71 B 9.82]
t=947 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 9.25 P 0.00 B 9.53]
t=970 A1 deposit(target=0,slot=2) -> success +22t [T 8.70 P 2.96 B 9.28]
t=1017 A1 process(input_slot=1,station=0) -> started +46t [T 7.57 P 1.11 B 8.76]
t=1046 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=155) [T 6.87 P 0.00 B 8.44]
t=1075 A1 deposit(target=0,slot=0) -> success +28t STALE(ended,age=57) [T 6.18 P 2.96 B 8.12]
t=1105 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=58) [T 5.46 P 1.78 B 7.79]
t=1127 A1 move_to(target_zone=3) -> pending +21t [T 4.93 P 0.91 B 7.55]
t=1156 A0 deposit(target=0,slot=3) -> success +28t STALE(ended,age=50) [T 4.23 P 0.00 B 9.23]
t=1200 A0 move_to(target_zone=1) -> pending +43t [T 3.18 P 0.00 B 8.74]
t=1230 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=102) [T 2.46 P 0.00 B 8.41]
t=1262 A0 gather(resource_node=7) -> started +31t STALE(arrival_bet,age=61) [T 1.69 P 0.00 B 8.06]
t=1290 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=59) [T 1.02 P 0.00 B 7.75]
t=1315 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=52) [T 0.42 P 0.00 B 7.47]
t=1340 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 7.20]
t=1365 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 6.92]
t=1389 A0 deposit(target=0,slot=3) -> success +23t STALE(ended,age=23) [T 2.98 P 0.00 B 6.65]
t=1416 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=75) [T 2.33 P 0.00 B 6.36]
t=1442 A1 deposit(target=0,slot=1) -> success +25t [T 1.70 P 2.96 B 6.07]
t=1480 A0 move_to(target_zone=1) -> pending +37t [T 0.79 P 1.46 B 5.65]
t=1525 A1 move_to(target_zone=3) -> pending +44t [T 0.00 P 0.00 B 5.15]
t=1552 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 4.86]
