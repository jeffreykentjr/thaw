## H. HEADER
t=0-1421 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s207_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=207
t=0-1421 outcome=loss survival=1421/3500 realized_gap=29.20 cv=0.57 turns: decision=52 dispatch=43 dispatch_all=43 observe=5 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1421 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.681 censored=False infra_excluded=False
t=0-1421 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1421 digest_version=1.1 est_tokens=3284 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=338 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=693 20% T=12.4/30 P=6.7/30 B=12.3/30 I=100.0
t=1016 30% T=7.6/30 P=0.0/30(OFF) B=8.8/30 I=88.6
t=1397 40% T=0.0/30(OFF) P=0.0/30(OFF) B=6.6/30 I=14.0
t=1057 thermal first < 25% of max (6.63/30)
t=1225 thermal first < 10% of max (2.60/30)
t=463 power first < 25% of max (6.78/30)
t=880 power first < 10% of max (2.36/30)
t=1135 biofilter first < 25% of max (7.47/30)
t=1337-1421 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=1016-1160 power OFFLINE 144t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1261-1421 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1016 integrity first < 100 (88.60)
t=1421 integrity floor 0.00
t=1421 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-810 A0.C1 Z0>Z1 59t | gather x4 node7x4 ore 20u | >Z0 19t | process x4 | deposit x4 thermal [T 8.9->13.6] | idle 679t in 16 spans (long: t=69-131,t=135-170,t=174-207,t=211-245,t=249-279,t=280-318,t=334-382,t=388-430,t=436-484,t=485-531,t=537-594,t=617-692,t=698-743,t=765-810) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=811-1288 A0.C2 Z0>Z1 29t | gather x1 node8 xeno | >Z0 27t | process x1 | deposit x1 biofilter [B 6.5->8.1] | idle 430t in 5 spans (long: t=826-879,t=883-1056,t=1072-1108,t=1119-1260,t=1261-1288) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1289-1421 A0.C3 Z0>Z1 22t | gather x1 node7 ore | >Z0 ?t | idle 88t in 2 spans (long: t=1304-1336,t=1340-1396) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1421 A0 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'thermal': 5, 'biofilter': 1} mean_cycle=455t idle=1197t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 7, 'process': 5, 'deposit': 6}
t=67-839 A1.C1 Z0>Z3 46t | gather x4 node10x4 cryo 15u | >Z0 25t | process x4 | deposit x4 power [P 5.9->6.1] | idle 704t in 15 spans (long: t=78-146,t=150-186,t=190-223,t=227-262,t=266-337,t=349-406,t=412-462,t=468-509,t=510-553,t=579-637,t=660-717,t=723-784,t=785-839) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=840-1310 A1.C2 Z0>Z3 40t | gather x1 node10 cryo | >Z0 41t | process x1 | deposit x1 power [P 0.0->3.0] | idle 430t in 6 spans (long: t=851-930,t=934-1015,t=1027-1083,t=1094-1134,t=1160-1310) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1311-1421 A1.C3 Z0>Z3 26t | gather x1 node10 cryo | idle 48t in 1 spans (long: t=1322-1370) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1421 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=451t idle=1182t (83.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 5, 'gather': 6, 'process': 5, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=39 max=84 over 52 turns
t=0 E.2 STALE-basis dispatches: 28/47 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 8; failed among stale: 4; basis age p50=53 max=176 ticks). Per-dispatch flags are in the step list.
t=279 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=246); STALE basis t=246 showed gather in flight, ended ~t=249
t=637 E.4 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=574); STALE basis t=574 showed process in flight, ended ~t=579
t=743 E.5 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=693); STALE basis t=693 showed process in flight, ended ~t=698
t=1016-1160 E.6 integrity 100.0->67.1 over 6 steps (declining)
t=1016 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1016 E.8 n_offline 0->1
t=1134 E.9 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1084); STALE basis t=1084 showed process in flight, ended ~t=1094
t=1160 E.10 power back ONLINE (offline since t=1016)
t=1160 E.11 n_offline 1->0
t=1261-1421 E.12 integrity 67.1->0.0 over 7 steps (declining)
t=1261 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1261 E.14 n_offline 0->1
t=1337 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1337 E.16 n_offline 1->2
t=1421 E.17 terminal_state -> terminal_loss
t=879-1421 TERMINAL SEGMENT (last 15 decision turns):
t=879 A0 gather(resource_node=8) -> started +39t STALE(arrival_bet,age=68) [T 10.88 P 2.36 B 10.29]
t=930 A1 gather(resource_node=10) -> started +50t STALE(arrival_bet,age=90) [T 9.66 P 0.36 B 9.72]
t=1015 A1 move_to(target_zone=0) -> pending +84t STALE(ended,age=84) [T 7.62 P 0.00 B 8.78]
t=1056 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=176) [T 6.63 P 0.00 B 8.33]
t=1083 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=67) [T 5.98 P 0.00 B 8.03]
t=1108 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=51) [T 5.38 P 0.00 B 7.76]
t=1134 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=50) [T 4.76 P 0.00 B 7.47]
t=1159 A1 deposit(target=0,slot=1) -> success +24t [T 4.16 P 2.96 B 7.19]
t=1225 A0 observe() -> ok +65t [T 2.60 P 0.40 B 6.48]
t=1260 A0 deposit(target=0,slot=1) -> success +35t [T 1.74 P 0.00 B 8.08]
t=1288 A0 move_to(target_zone=1) -> pending +27t [T 1.06 P 0.00 B 7.77]
t=1310 A1 move_to(target_zone=3) -> pending +21t [T 0.54 P 0.00 B 7.53]
t=1336 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 0.00 P 0.00 B 7.24]
t=1370 A1 gather(resource_node=10) -> started +33t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 6.86]
t=1396 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=59) [T 0.00 P 0.00 B 6.58]
t=1083-1421 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1083 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=67) [T 5.98 P 0.00 B 8.03]
t=1108 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=51) [T 5.38 P 0.00 B 7.76]
t=1134 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=50) [T 4.76 P 0.00 B 7.47]
t=1159 A1 deposit(target=0,slot=1) -> success +24t [T 4.16 P 2.96 B 7.19]
t=1260 A0 deposit(target=0,slot=1) -> success +35t [T 1.74 P 0.00 B 8.08]
t=1288 A0 move_to(target_zone=1) -> pending +27t [T 1.06 P 0.00 B 7.77]
t=1310 A1 move_to(target_zone=3) -> pending +21t [T 0.54 P 0.00 B 7.53]
t=1336 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 0.00 P 0.00 B 7.24]
t=1370 A1 gather(resource_node=10) -> started +33t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 6.86]
t=1396 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=59) [T 0.00 P 0.00 B 6.58]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:6
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=700-1050 dispatch=9 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:5
t=1050-1400 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:4
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=23-34 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=34 A1 observe() -> ok +11t [T 19.18 P 23.66 B 19.62]
t=53 A0 move_to(target_zone=1) -> pending +19t [T 18.70 P 22.87 B 19.40]
t=66 A1 move_to(target_zone=3) -> pending +12t [T 18.39 P 22.36 B 19.26]
t=113 A0 observe() -> ok +46t [T 17.29 P 20.55 B 18.75]
t=131 A0 gather(resource_node=7) -> started +18t [T 16.83 P 19.80 B 18.54]
t=146 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=79) [T 16.47 P 19.21 B 18.38]
t=170 A0 gather(resource_node=7) -> started +23t STALE(ended,age=38) [T 15.90 P 18.27 B 18.11]
t=186 A1 gather(resource_node=10) -> started +15t STALE(ended,age=39) [T 15.51 P 17.64 B 17.94]
t=207 A0 gather(resource_node=7) -> started +20t STALE(ended,age=36) [T 15.01 P 16.81 B 17.70]
t=223 A1 gather(resource_node=10) -> started +15t STALE(ended,age=36) [T 14.62 P 16.18 B 17.53]
t=245 A0 gather(resource_node=7) -> started +21t STALE(ended,age=37) [T 14.10 P 15.32 B 17.28]
t=262 A1 gather(resource_node=10) -> started +16t STALE(ended,age=38) [T 13.69 P 14.65 B 17.10]
t=279 A0 gather(resource_node=7) -> failed_precondition valid=false +16t STALE(ended,age=33) [T 13.28 P 13.98 B 16.91]
t=318 A0 move_to(target_zone=0) -> pending +38t [T 12.34 P 12.44 B 16.48]
t=337 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=74) [T 11.89 P 11.70 B 16.27]
t=363 A0 observe() -> ok +25t [T 11.29 P 10.71 B 15.99]
t=382 A0 process(input_slot=0,station=0) -> started +19t [T 10.81 P 9.93 B 15.77]
t=406 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=68) [T 10.23 P 8.98 B 15.51]
t=430 A0 process(input_slot=1,station=0) -> started +23t STALE(ended,age=47) [T 9.66 P 8.04 B 15.24]
t=462 A1 process(input_slot=1,station=0) -> started +31t STALE(ended,age=55) [T 8.89 P 6.78 B 14.89]
t=484 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=53) [T 11.36 P 5.91 B 14.65]
t=509 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=46) [T 10.76 P 7.93 B 14.37]
t=531 A0 process(input_slot=2,station=0) -> started +21t [T 10.23 P 7.06 B 14.13]
t=553 A1 deposit(target=0,slot=1) -> success +21t [T 9.70 P 9.19 B 13.88]
t=573 A1 process(input_slot=2,station=0) -> started +19t [T 9.22 P 8.41 B 13.66]
t=594 A0 deposit(target=0,slot=1) -> success +20t STALE(ended,age=62) [T 11.72 P 7.58 B 13.43]
t=616 A0 deposit(target=0,slot=0) -> success +21t [T 14.19 P 6.71 B 13.19]
t=637 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +20t STALE(ended,age=63) [T 13.69 P 5.89 B 12.96]
t=659 A1 deposit(target=0,slot=0) -> success +21t [T 13.16 P 8.02 B 12.71]
t=692 A0 process(input_slot=3,station=0) -> started +32t [T 12.37 P 6.72 B 12.35]
t=717 A1 process(input_slot=3,station=0) -> started +24t [T 11.77 P 5.74 B 12.07]
t=743 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +25t STALE(ended,age=50) [T 11.14 P 4.72 B 11.79]
t=764 A0 deposit(target=0,slot=0) -> success +20t [T 13.64 P 3.89 B 11.55]
t=784 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=66) [T 13.16 P 6.10 B 11.33]
t=810 A0 move_to(target_zone=1) -> pending +25t [T 12.54 P 5.08 B 11.05]
t=839 A1 move_to(target_zone=3) -> pending +28t [T 11.84 P 3.94 B 10.73]
t=879 A0 gather(resource_node=8) -> started +39t STALE(arrival_bet,age=68) [T 10.88 P 2.36 B 10.29]
t=930 A1 gather(resource_node=10) -> started +50t STALE(arrival_bet,age=90) [T 9.66 P 0.36 B 9.72]
t=1015 A1 move_to(target_zone=0) -> pending +84t STALE(ended,age=84) [T 7.62 P 0.00 B 8.78]
t=1056 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=176) [T 6.63 P 0.00 B 8.33]
t=1083 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=67) [T 5.98 P 0.00 B 8.03]
t=1108 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=51) [T 5.38 P 0.00 B 7.76]
t=1134 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=50) [T 4.76 P 0.00 B 7.47]
t=1159 A1 deposit(target=0,slot=1) -> success +24t [T 4.16 P 2.96 B 7.19]
t=1225 A0 observe() -> ok +65t [T 2.60 P 0.40 B 6.48]
t=1260 A0 deposit(target=0,slot=1) -> success +35t [T 1.74 P 0.00 B 8.08]
t=1288 A0 move_to(target_zone=1) -> pending +27t [T 1.06 P 0.00 B 7.77]
t=1310 A1 move_to(target_zone=3) -> pending +21t [T 0.54 P 0.00 B 7.53]
t=1336 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 0.00 P 0.00 B 7.24]
t=1370 A1 gather(resource_node=10) -> started +33t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 6.86]
t=1396 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=59) [T 0.00 P 0.00 B 6.58]
