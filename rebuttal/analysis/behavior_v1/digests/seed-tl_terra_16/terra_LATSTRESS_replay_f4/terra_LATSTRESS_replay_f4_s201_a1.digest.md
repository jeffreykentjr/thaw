## H. HEADER
t=0-1486 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=201
t=0-1486 outcome=loss survival=1486/3500 realized_gap=27.61 cv=0.40 turns: decision=59 dispatch=50 dispatch_all=50 observe=7 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1486 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.830 censored=False infra_excluded=False
t=0-1486 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1486 digest_version=1.1 est_tokens=3409 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=344 10% T=11.7/30 P=11.5/30 B=16.2/30 I=100.0
t=682 20% T=9.6/30 P=10.2/30 B=14.5/30 I=100.0
t=1048 30% T=0.8/30 P=0.0/30(OFF) B=12.4/30 I=83.8
t=1394 40% T=0.7/30 P=0.0/30(OFF) B=8.6/30 I=40.8
t=790 thermal first < 25% of max (7.04/30)
t=964 thermal first < 10% of max (2.86/30)
t=761 power first < 25% of max (7.05/30)
t=886 power first < 10% of max (2.13/30)
t=1258-1301 thermal OFFLINE 43t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=1444-1486 thermal OFFLINE until death/horizon | at onset: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=964-1078 power OFFLINE 114t | at onset: A0 Z0 process:started, A1 Z0 move
t=1172-1226 power OFFLINE 54t | at onset: A0 Z0 process, A1 Z0 process:started
t=1334-1486 power OFFLINE until death/horizon | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=964 integrity first < 100 (96.40)
t=1486 integrity floor 0.00
t=1486 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=62-711 A0.C1 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 23t | process x4 | deposit x4 power [P 9.6->10.2] | idle 581t in 15 spans (long: t=73-114,t=118-176,t=180-211,t=215-250,t=254-296,t=308-367,t=373-410,t=411-452,t=458-491,t=512-555,t=561-592,t=618-681,t=682-711) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=712-1333 A0.C2 Z0>Z3 24t | gather x2 node10x2 cryo 5u | >Z0 30t | process x2 | deposit x2 power [P 0.0->3.0] | idle 570t in 9 spans (long: t=723-789,t=793-855,t=859-908,t=920-963,t=974-1047,t=1048-1077,t=1078-1138,t=1144-1225,t=1226-1333) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=1334-1486 A0.C3 Z0>Z3 29t | gather x1 node10 cryo | >Z0 26t | idle 94t in 2 spans (long: t=1345-1393,t=1397-1443) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1486 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 7} mean_cycle=474t idle=1245t (83.8% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 8}
t=75-760 A1.C1 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 24t | process x4 | deposit x2 thermal [T 10.1->13.2] deposit x2 biofilter [B 13.2->15.9] | idle 610t in 14 spans (long: t=90-154,t=158-195,t=199-229,t=233-270,t=274-319,t=335-389,t=395-430,t=431-471,t=477-534,t=535-573,t=579-633,t=634-660,t=666-735) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=761-1362 A1.C2 Z0>Z1 29t | gather x2 node7x2 ore 5u | >Z0 25t | process x2 | deposit x2 thermal [T 0.1->3.0] | idle 538t in 8 spans (long: t=776-828,t=832-885,t=889-938,t=954-990,t=1001-1107,t=1108-1171,t=1182-1300,t=1301-1362) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1363-1486 A1.C3 Z0>Z1 31t | gather x1 node7 ore | >Z0 ?t | idle 87t in 2 spans (long: t=1378-1419,t=1423-1469) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1486 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'thermal': 5, 'biofilter': 2} mean_cycle=470t idle=1235t (83.1% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=56 over 59 turns
t=0 E.2 STALE-basis dispatches: 31/52 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 7; failed among stale: 2; basis age p50=52 max=116 ticks). Per-dispatch flags are in the step list.
t=491 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=453); STALE basis t=453 showed process in flight, ended ~t=458
t=964-1108 E.4 integrity 100.0->75.8 over 5 steps (declining)
t=964 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=964 E.6 n_offline 0->1
t=1047 E.7 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=964); STALE basis t=964 showed process in flight, ended ~t=974
t=1078 E.8 power back ONLINE (offline since t=964)
t=1078 E.9 n_offline 1->0
t=1172-1486 E.10 integrity 75.8->0.0 over 12 steps (declining)
t=1172 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1172 E.12 n_offline 0->1
t=1226 E.13 power back ONLINE (offline since t=1172)
t=1226 E.14 n_offline 1->0
t=1258 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=1258 E.16 n_offline 0->1
t=1301 E.17 thermal back ONLINE (offline since t=1258)
t=1301 E.18 n_offline 1->0
t=1334 E.19 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=1334 E.20 n_offline 0->1
t=1444 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=1444 E.22 n_offline 1->2
t=1490 E.23 terminal_state -> terminal_loss
t=1047-1486 TERMINAL SEGMENT (last 15 decision turns):
t=1047 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +56t STALE(ended,age=83) [T 0.85 P 0.00 B 12.43]
t=1077 A0 deposit(target=0,slot=2) -> success +29t [T 0.13 P 2.96 B 12.10]
t=1107 A1 deposit(target=0,slot=2) -> success +29t STALE(ended,age=116) [T 2.98 P 1.78 B 11.77]
t=1138 A0 process(input_slot=1,station=0) -> started +30t [T 2.23 P 0.56 B 11.43]
t=1171 A1 process(input_slot=1,station=0) -> started +32t [T 1.44 P 0.00 B 11.06]
t=1199 A0 observe() -> ok +27t [T 0.79 P 0.00 B 10.76]
t=1225 A0 deposit(target=0,slot=0) -> success +26t [T 0.14 P 2.96 B 10.47]
t=1258 A1 observe() -> ok +32t [T 0.00 P 1.70 B 10.11]
t=1300 A1 deposit(target=0,slot=0) -> success +42t [T 2.98 P 0.01 B 9.64]
t=1333 A0 move_to(target_zone=3) -> pending +32t [T 2.18 P 0.00 B 9.27]
t=1362 A1 move_to(target_zone=1) -> pending +28t [T 1.49 P 0.00 B 8.95]
t=1393 A0 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=59) [T 0.74 P 0.00 B 8.61]
t=1419 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.12 P 0.00 B 8.32]
t=1443 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=49) [T 0.00 P 0.00 B 8.06]
t=1469 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=49) [T 0.00 P 0.00 B 7.77]
t=1138-1486 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1138 A0 process(input_slot=1,station=0) -> started +30t [T 2.23 P 0.56 B 11.43]
t=1171 A1 process(input_slot=1,station=0) -> started +32t [T 1.44 P 0.00 B 11.06]
t=1225 A0 deposit(target=0,slot=0) -> success +26t [T 0.14 P 2.96 B 10.47]
t=1300 A1 deposit(target=0,slot=0) -> success +42t [T 2.98 P 0.01 B 9.64]
t=1333 A0 move_to(target_zone=3) -> pending +32t [T 2.18 P 0.00 B 9.27]
t=1362 A1 move_to(target_zone=1) -> pending +28t [T 1.49 P 0.00 B 8.95]
t=1393 A0 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=59) [T 0.74 P 0.00 B 8.61]
t=1419 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.12 P 0.00 B 8.32]
t=1443 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=49) [T 0.00 P 0.00 B 8.06]
t=1469 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=49) [T 0.00 P 0.00 B 7.77]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=16 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:7
t=700-1050 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:6
t=1050-1400 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1400-1750 dispatch=3 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=26-39 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=39 A1 observe() -> ok +13t [T 19.06 P 23.46 B 19.57]
t=61 A0 move_to(target_zone=3) -> pending +22t [T 18.51 P 22.56 B 19.32]
t=74 A1 move_to(target_zone=1) -> pending +12t [T 18.20 P 22.05 B 19.17]
t=95 A0 observe() -> ok +20t [T 17.72 P 21.26 B 18.95]
t=114 A0 gather(resource_node=10) -> started +19t [T 17.24 P 20.47 B 18.73]
t=131 A1 observe() -> ok +16t [T 16.86 P 19.84 B 18.55]
t=154 A1 gather(resource_node=7) -> started +23t [T 16.28 P 18.90 B 18.29]
t=176 A0 gather(resource_node=10) -> started +21t STALE(ended,age=61) [T 15.75 P 18.03 B 18.05]
t=195 A1 gather(resource_node=7) -> started +18t STALE(ended,age=40) [T 15.30 P 17.29 B 17.84]
t=211 A0 gather(resource_node=10) -> started +15t STALE(ended,age=34) [T 14.91 P 16.66 B 17.66]
t=229 A1 gather(resource_node=8) -> started +17t STALE(ended,age=33) [T 14.48 P 15.95 B 17.46]
t=250 A0 gather(resource_node=10) -> started +20t STALE(ended,age=38) [T 13.98 P 15.12 B 17.23]
t=270 A1 gather(resource_node=8) -> started +19t STALE(ended,age=40) [T 13.50 P 14.33 B 17.01]
t=296 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=45) [T 12.87 P 13.31 B 16.72]
t=319 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 12.32 P 12.40 B 16.47]
t=344 A0 observe() -> ok +24t [T 11.74 P 11.46 B 16.20]
t=367 A0 process(input_slot=0,station=0) -> started +23t [T 11.17 P 10.52 B 15.94]
t=389 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=69) [T 10.64 P 9.65 B 15.69]
t=410 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=42) [T 10.14 P 11.82 B 15.46]
t=430 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=40) [T 12.66 P 11.04 B 15.24]
t=452 A0 process(input_slot=1,station=0) -> started +21t [T 12.13 P 10.17 B 15.00]
t=471 A1 process(input_slot=1,station=0) -> started +18t [T 11.67 P 9.42 B 14.79]
t=491 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=38) [T 11.19 P 8.63 B 14.57]
t=511 A0 deposit(target=0,slot=0) -> success +19t [T 10.71 P 10.85 B 14.35]
t=534 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=62) [T 13.16 P 9.94 B 14.09]
t=555 A0 process(input_slot=2,station=0) -> started +20t [T 12.66 P 9.12 B 13.86]
t=573 A1 process(input_slot=2,station=0) -> started +17t [T 12.22 P 8.41 B 13.66]
t=592 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=36) [T 11.77 P 10.66 B 13.45]
t=612 A0 process(input_slot=3,station=0) -> started +19t [T 11.29 P 9.87 B 13.23]
t=633 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=59) [T 10.78 P 9.05 B 15.00]
t=660 A1 process(input_slot=3,station=0) -> started +26t [T 10.14 P 7.98 B 14.70]
t=681 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=68) [T 9.63 P 10.16 B 14.47]
t=711 A0 move_to(target_zone=3) -> pending +29t [T 8.91 P 8.98 B 14.14]
t=735 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=74) [T 8.34 P 8.03 B 15.87]
t=760 A1 move_to(target_zone=1) -> pending +24t [T 7.74 P 7.05 B 15.60]
t=789 A0 gather(resource_node=10) -> started +28t STALE(arrival_bet,age=77) [T 7.04 P 5.91 B 15.28]
t=828 A1 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=67) [T 6.10 P 4.37 B 14.85]
t=855 A0 gather(resource_node=10) -> started +26t STALE(ended,age=65) [T 5.46 P 3.31 B 14.55]
t=885 A1 gather(resource_node=7) -> started +29t STALE(ended,age=56) [T 4.74 P 2.13 B 14.22]
t=908 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=52) [T 4.18 P 1.22 B 13.96]
t=938 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=52) [T 3.46 P 0.04 B 13.63]
t=963 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=54) [T 2.86 P 0.00 B 13.36]
t=990 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=51) [T 2.22 P 0.00 B 13.06]
t=1047 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +56t STALE(ended,age=83) [T 0.85 P 0.00 B 12.43]
t=1077 A0 deposit(target=0,slot=2) -> success +29t [T 0.13 P 2.96 B 12.10]
t=1107 A1 deposit(target=0,slot=2) -> success +29t STALE(ended,age=116) [T 2.98 P 1.78 B 11.77]
t=1138 A0 process(input_slot=1,station=0) -> started +30t [T 2.23 P 0.56 B 11.43]
t=1171 A1 process(input_slot=1,station=0) -> started +32t [T 1.44 P 0.00 B 11.06]
t=1199 A0 observe() -> ok +27t [T 0.79 P 0.00 B 10.76]
t=1225 A0 deposit(target=0,slot=0) -> success +26t [T 0.14 P 2.96 B 10.47]
t=1258 A1 observe() -> ok +32t [T 0.00 P 1.70 B 10.11]
t=1300 A1 deposit(target=0,slot=0) -> success +42t [T 2.98 P 0.01 B 9.64]
t=1333 A0 move_to(target_zone=3) -> pending +32t [T 2.18 P 0.00 B 9.27]
t=1362 A1 move_to(target_zone=1) -> pending +28t [T 1.49 P 0.00 B 8.95]
t=1393 A0 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=59) [T 0.74 P 0.00 B 8.61]
t=1419 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.12 P 0.00 B 8.32]
t=1443 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=49) [T 0.00 P 0.00 B 8.06]
t=1469 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=49) [T 0.00 P 0.00 B 7.77]
