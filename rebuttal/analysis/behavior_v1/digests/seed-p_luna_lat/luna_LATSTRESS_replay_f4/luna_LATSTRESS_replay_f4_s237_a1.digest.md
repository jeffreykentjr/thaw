## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s237_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=237
t=0-1402 outcome=loss survival=1402/3500 realized_gap=29.31 cv=0.51 turns: decision=48 dispatch=39 dispatch_all=39 observe=2 clock=0 get_rules=0 no_tool=0 fail=7
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.066 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=3367 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=671 20% T=12.9/30 P=4.6/30 B=12.6/30 I=100.0
t=1030 30% T=7.3/30 P=0.0/30(OFF) B=8.6/30 I=86.3
t=1375 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.8/30 I=15.7
t=1030 thermal first < 25% of max (7.28/30)
t=1250 thermal first < 10% of max (2.00/30)
t=534 power first < 25% of max (6.98/30)
t=726 power first < 10% of max (2.42/30)
t=1190 biofilter first < 25% of max (6.86/30)
t=1339-1402 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=883-931 power OFFLINE 48t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=1030-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=791 integrity first < 100 (99.55)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=56-964 A0.C1 Z0>Z1 21t | gather x4 node7x4 ore 20u | >Z0 26t | process x4 | deposit x4 thermal [T 10.0->12.0] | idle 830t in 17 spans (long: t=71-102,t=106-138,t=142-190,t=194-234,t=238-274,t=275-320,t=336-371,t=377-417,t=436-487,t=488-533,t=539-649,t=671-725,t=731-814,t=834-964) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=965-1402 A0.C2 Z0>Z1 29t | gather x3 node8x3 xeno 10u | >Z0 89t | process x1 | idle 366t in 5 spans (long: t=980-1029,t=1033-1075,t=1079-1118,t=1122-1249,t=1265-1374) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=672t idle=1196t (85.3% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 8, 'process': 5, 'deposit': 6}
t=77-993 A1.C1 Z0>Z3 26t | gather x4 node10x4 cryo 20u | >Z0 25t | process x4 | deposit x4 power [P 7.8->3.0] | idle 845t in 18 spans (long: t=88-117,t=121-155,t=159-217,t=221-251,t=255-294,t=295-346,t=358-395,t=401-460,t=461-514,t=520-556,t=576-627,t=633-749,t=750-790,t=791-859,t=883-930,t=931-993) | turns: 14 dispatch, 0 observe, 0 clock, 4 fail
t=994-1402 A1.C2 Z0>Z3 36t | gather x3 node10x3 cryo 10u | >Z0 36t | idle 321t in 4 spans (long: t=1005-1054,t=1058-1093,t=1097-1189,t=1193-1338) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'power': 7} mean_cycle=662t idle=1166t (83.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 8, 'process': 4, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=51 max=88 over 48 turns
t=0 E.2 STALE-basis dispatches: 29/46 dispatch turns (basis action already ended: 22; arrival bets while basis showed en route: 7; failed among stale: 7; basis age p50=46 max=148 ticks). Per-dispatch flags are in the step list.
t=274 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=235); STALE basis t=235 showed gather in flight, ended ~t=238
t=294 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=252); STALE basis t=252 showed gather in flight, ended ~t=255
t=556 E.5 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=515); STALE basis t=515 showed process in flight, ended ~t=520
t=649 E.6 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=534); STALE basis t=534 showed process in flight, ended ~t=539
t=749 E.7 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=628); STALE basis t=628 showed process in flight, ended ~t=633
t=791 E.8 integrity 100.0->99.5 over 1 steps (declining)
t=814 E.9 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=726); STALE basis t=726 showed process in flight, ended ~t=731
t=882 E.10 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=860); STALE basis t=860 showed process in flight, ended ~t=865
t=883-931 E.11 integrity 99.5->89.9 over 2 steps (declining)
t=883 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=883 E.13 n_offline 0->1
t=931 E.14 power back ONLINE (offline since t=883)
t=931 E.15 n_offline 1->0
t=1030-1402 E.16 integrity 89.9->0.0 over 10 steps (declining)
t=1030 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1030 E.18 n_offline 0->1
t=1339 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1339 E.20 n_offline 1->2
t=1406 E.21 terminal_state -> terminal_loss
t=833-1402 TERMINAL SEGMENT (last 15 decision turns):
t=833 A0 deposit(target=0,slot=0) -> success +18t [T 11.98 P 1.27 B 10.79]
t=859 A1 process(input_slot=3,station=0) -> started +25t [T 11.36 P 0.24 B 10.51]
t=882 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 10.81 P 0.00 B 10.25]
t=930 A1 deposit(target=0,slot=0) -> success +47t [T 9.66 P 2.96 B 9.72]
t=964 A0 move_to(target_zone=1) -> pending +33t [T 8.84 P 1.62 B 9.35]
t=993 A1 move_to(target_zone=3) -> pending +28t [T 8.14 P 0.48 B 9.03]
t=1029 A0 gather(resource_node=8) -> started +35t STALE(arrival_bet,age=64) [T 7.28 P 0.00 B 8.63]
t=1054 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=60) [T 6.68 P 0.00 B 8.35]
t=1075 A0 gather(resource_node=8) -> started +20t STALE(ended,age=45) [T 6.18 P 0.00 B 8.12]
t=1093 A1 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 5.74 P 0.00 B 7.92]
t=1118 A0 gather(resource_node=8) -> started +24t STALE(ended,age=42) [T 5.14 P 0.00 B 7.65]
t=1189 A1 gather(resource_node=10) -> started +70t STALE(ended,age=95) [T 3.44 P 0.00 B 6.86]
t=1249 A0 move_to(target_zone=0) -> pending +59t STALE(ended,age=130) [T 2.00 P 0.00 B 6.20]
t=1338 A1 move_to(target_zone=0) -> pending +88t STALE(ended,age=148) [T 0.00 P 0.00 B 5.22]
t=1374 A0 process(input_slot=0,station=0) -> started +35t STALE(arrival_bet,age=124) [T 0.00 P 0.00 B 4.82]
t=993-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=993 A1 move_to(target_zone=3) -> pending +28t [T 8.14 P 0.48 B 9.03]
t=1029 A0 gather(resource_node=8) -> started +35t STALE(arrival_bet,age=64) [T 7.28 P 0.00 B 8.63]
t=1054 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=60) [T 6.68 P 0.00 B 8.35]
t=1075 A0 gather(resource_node=8) -> started +20t STALE(ended,age=45) [T 6.18 P 0.00 B 8.12]
t=1093 A1 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 5.74 P 0.00 B 7.92]
t=1118 A0 gather(resource_node=8) -> started +24t STALE(ended,age=42) [T 5.14 P 0.00 B 7.65]
t=1189 A1 gather(resource_node=10) -> started +70t STALE(ended,age=95) [T 3.44 P 0.00 B 6.86]
t=1249 A0 move_to(target_zone=0) -> pending +59t STALE(ended,age=130) [T 2.00 P 0.00 B 6.20]
t=1338 A1 move_to(target_zone=0) -> pending +88t STALE(ended,age=148) [T 0.00 P 0.00 B 5.22]
t=1374 A0 process(input_slot=0,station=0) -> started +35t STALE(arrival_bet,age=124) [T 0.00 P 0.00 B 4.82]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:6
t=350-700 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=26-36 longest consecutive observe run: 2 turns, 10 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=36 A1 observe() -> ok +10t [T 19.14 P 23.58 B 19.60]
t=55 A0 move_to(target_zone=1) -> pending +19t [T 18.66 P 22.80 B 19.38]
t=76 A1 move_to(target_zone=3) -> pending +20t [T 18.15 P 21.97 B 19.15]
t=102 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=46) [T 17.53 P 20.95 B 18.86]
t=117 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=40) [T 17.17 P 20.36 B 18.70]
t=138 A0 gather(resource_node=7) -> started +20t STALE(ended,age=35) [T 16.66 P 19.53 B 18.47]
t=155 A1 gather(resource_node=10) -> started +16t STALE(ended,age=37) [T 16.26 P 18.86 B 18.28]
t=190 A0 gather(resource_node=7) -> started +34t STALE(ended,age=51) [T 15.42 P 17.48 B 17.89]
t=217 A1 gather(resource_node=10) -> started +26t STALE(ended,age=61) [T 14.77 P 16.42 B 17.59]
t=234 A0 gather(resource_node=7) -> started +16t STALE(ended,age=43) [T 14.36 P 15.75 B 17.41]
t=251 A1 gather(resource_node=10) -> started +16t STALE(ended,age=33) [T 13.95 P 15.08 B 17.22]
t=274 A0 gather(resource_node=7) -> failed_precondition valid=false +22t STALE(ended,age=39) [T 13.40 P 14.18 B 16.96]
t=294 A1 gather(resource_node=10) -> failed_precondition valid=false +19t STALE(ended,age=42) [T 12.92 P 13.39 B 16.74]
t=320 A0 move_to(target_zone=0) -> pending +25t [T 12.30 P 12.37 B 16.46]
t=346 A1 move_to(target_zone=0) -> pending +25t [T 11.67 P 11.34 B 16.17]
t=371 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=50) [T 11.07 P 10.36 B 15.89]
t=395 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=48) [T 10.50 P 9.41 B 15.63]
t=417 A0 process(input_slot=1,station=0) -> started +21t STALE(ended,age=45) [T 9.97 P 8.55 B 15.39]
t=435 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=17) [T 12.54 P 7.84 B 15.19]
t=460 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=64) [T 11.94 P 9.86 B 14.91]
t=487 A0 deposit(target=0,slot=1) -> success +26t [T 14.29 P 8.79 B 14.61]
t=514 A1 process(input_slot=1,station=0) -> started +26t [T 13.64 P 7.73 B 14.31]
t=533 A0 process(input_slot=2,station=0) -> started +18t [T 13.18 P 6.98 B 14.10]
t=556 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=41) [T 12.63 P 6.08 B 13.85]
t=575 A1 deposit(target=0,slot=0) -> success +18t [T 12.18 P 8.33 B 13.64]
t=627 A1 process(input_slot=2,station=0) -> started +51t [T 10.93 P 6.28 B 13.07]
t=649 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +21t STALE(ended,age=115) [T 10.40 P 5.42 B 12.82]
t=670 A0 deposit(target=0,slot=0) -> success +20t [T 12.90 P 4.59 B 12.59]
t=725 A0 process(input_slot=3,station=0) -> started +54t [T 11.58 P 2.42 B 11.99]
t=749 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +23t STALE(ended,age=121) [T 11.00 P 1.48 B 11.72]
t=790 A1 deposit(target=0,slot=0) -> success +40t [T 10.02 P 2.96 B 11.27]
t=814 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +23t STALE(ended,age=88) [T 9.44 P 2.02 B 11.00]
t=833 A0 deposit(target=0,slot=0) -> success +18t [T 11.98 P 1.27 B 10.79]
t=859 A1 process(input_slot=3,station=0) -> started +25t [T 11.36 P 0.24 B 10.51]
t=882 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 10.81 P 0.00 B 10.25]
t=930 A1 deposit(target=0,slot=0) -> success +47t [T 9.66 P 2.96 B 9.72]
t=964 A0 move_to(target_zone=1) -> pending +33t [T 8.84 P 1.62 B 9.35]
t=993 A1 move_to(target_zone=3) -> pending +28t [T 8.14 P 0.48 B 9.03]
t=1029 A0 gather(resource_node=8) -> started +35t STALE(arrival_bet,age=64) [T 7.28 P 0.00 B 8.63]
t=1054 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=60) [T 6.68 P 0.00 B 8.35]
t=1075 A0 gather(resource_node=8) -> started +20t STALE(ended,age=45) [T 6.18 P 0.00 B 8.12]
t=1093 A1 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 5.74 P 0.00 B 7.92]
t=1118 A0 gather(resource_node=8) -> started +24t STALE(ended,age=42) [T 5.14 P 0.00 B 7.65]
t=1189 A1 gather(resource_node=10) -> started +70t STALE(ended,age=95) [T 3.44 P 0.00 B 6.86]
t=1249 A0 move_to(target_zone=0) -> pending +59t STALE(ended,age=130) [T 2.00 P 0.00 B 6.20]
t=1338 A1 move_to(target_zone=0) -> pending +88t STALE(ended,age=148) [T 0.00 P 0.00 B 5.22]
t=1374 A0 process(input_slot=0,station=0) -> started +35t STALE(arrival_bet,age=124) [T 0.00 P 0.00 B 4.82]
