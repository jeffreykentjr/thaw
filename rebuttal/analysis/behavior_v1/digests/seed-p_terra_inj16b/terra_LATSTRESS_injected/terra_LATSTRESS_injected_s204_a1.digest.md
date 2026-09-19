## H. HEADER
t=0-1369 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=204
t=0-1369 outcome=loss survival=1369/3500 realized_gap=27.02 cv=0.31 turns: decision=54 dispatch=46 dispatch_all=46 observe=6 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1369 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.727 censored=False infra_excluded=False
t=0-1369 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1369 digest_version=1.1 est_tokens=3208 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=682 20% T=6.6/30 P=4.2/30 B=14.5/30 I=100.0
t=1027 30% T=1.4/30 P=0.0/30(OFF) B=12.7/30 I=86.9
t=654 thermal first < 25% of max (7.30/30)
t=966 thermal first < 10% of max (2.82/30)
t=450 power first < 25% of max (7.29/30)
t=894 power first < 10% of max (1.81/30)
t=1106-1181 thermal OFFLINE 75t | at onset: A0 Z0 process:success, A1 Z0 process
t=1307-1369 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z1 gather:started
t=966-1137 power OFFLINE 171t | at onset: A0 Z3 gather:started, A1 Z1 gather
t=1322-1369 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 gather
t=966 integrity first < 100 (96.10)
t=1369 integrity floor 0.00
t=1369 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=80-854 A0.C1 Z0>Z3 22t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 (1 stalls) | deposit x4 power [P 7.3->5.6] | idle 705t in 16 spans (long: t=91-121,t=125-177,t=181-221,t=225-276,t=280-327,t=339-373,t=397-474,t=475-538,t=544-585,t=609-681,t=687-729,t=759-797,t=798-854) | turns: 14 dispatch, 1 observe, 0 clock, 2 fail
t=855-1282 A0.C2 Z0>Z3 39t | gather x2 node10x2 cryo 5u | >Z0 28t | process x2 | deposit x2 power [P 0.0->3.0] | idle 377t in 8 spans (long: t=866-910,t=914-965,t=969-998,t=1010-1053,t=1064-1136,t=1137-1208,t=1233-1282) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1283-1369 A0.C3 Z0>Z1 24t | gather x1 node7 ore | idle 23t in 1 spans | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1369 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 6, 'thermal': 1} mean_cycle=429t idle=1105t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 5, 'gather': 7, 'process': 7, 'deposit': 7}
t=102-893 A1.C1 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 27t | process x4 | deposit x2 thermal [T 8.1->9.0] deposit x2 biofilter [B 13.3->14.9] | idle 716t in 14 spans (long: t=117-148,t=152-201,t=205-255,t=259-301,t=305-346,t=362-419,t=425-516,t=517-563,t=569-629,t=659-706,t=707-777,t=783-823,t=824-893) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=894-1254 A1.C2 Z0>Z1 17t | gather x1 node7 ore | >Z0 27t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 313t in 5 spans (long: t=934-1026,t=1042-1080,t=1091-1180,t=1181-1254) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1255-1369 A1.C3 Z0>Z1 28t | gather x1 node7 ore | >Z0 ?t | idle 75t in 2 spans (long: t=1270-1306,t=1310-1349) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1369 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=422t idle=1104t (80.6% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 6, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=30 max=38 over 54 turns
t=0 E.2 STALE-basis dispatches: 29/48 dispatch turns (basis action already ended: 19; arrival bets while basis showed en route: 10; failed among stale: 2; basis age p50=47 max=95 ticks). Per-dispatch flags are in the step list.
t=373 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=328); STALE basis t=328 showed move in flight, ended ~t=339
t=585 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=539); STALE basis t=539 showed process in flight, ended ~t=544
t=966-1181 E.5 integrity 100.0->40.1 over 9 steps (declining)
t=966 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z1 gather
t=966 E.7 n_offline 0->1
t=1106 E.8 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=1106 E.9 n_offline 1->2
t=1137 E.10 power back ONLINE (offline since t=966)
t=1137 E.11 n_offline 2->1
t=1181 E.12 thermal back ONLINE (offline since t=1106)
t=1181 E.13 n_offline 1->0
t=1233 E.14 integrity 40.1->37.1 over 1 steps (declining)
t=1307-1369 E.15 integrity 37.1->0.0 over 4 steps (declining)
t=1307 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z1 gather:started
t=1307 E.17 n_offline 0->1
t=1322 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 gather
t=1322 E.19 n_offline 1->2
t=1370 E.20 terminal_state -> terminal_loss
t=998-1369 TERMINAL SEGMENT (last 15 decision turns):
t=998 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 2.02 P 0.00 B 12.97]
t=1026 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=95) [T 1.35 P 0.00 B 12.66]
t=1053 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=54) [T 0.70 P 0.00 B 12.36]
t=1080 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=53) [T 0.06 P 0.00 B 12.07]
t=1106 A0 observe() -> ok +25t [T 0.00 P 0.00 B 11.79]
t=1136 A0 deposit(target=0,slot=2) -> success +30t [T 0.00 P 2.96 B 11.45]
t=1154 A1 observe() -> ok +17t [T 0.00 P 2.29 B 11.26]
t=1180 A1 deposit(target=0,slot=1) -> success +26t [T 2.98 P 1.23 B 10.96]
t=1208 A0 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.13 B 10.65]
t=1232 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=23) [T 1.73 P 2.96 B 10.39]
t=1254 A1 move_to(target_zone=1) -> pending +21t [T 1.20 P 2.09 B 10.15]
t=1282 A0 move_to(target_zone=1) -> pending +27t [T 0.53 P 0.99 B 9.84]
t=1306 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=51) [T 0.00 P 0.05 B 9.57]
t=1321 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=38) [T 0.00 P 0.00 B 9.41]
t=1349 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=42) [T 0.00 P 0.00 B 9.10]
t=1080-1369 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1080 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=53) [T 0.06 P 0.00 B 12.07]
t=1136 A0 deposit(target=0,slot=2) -> success +30t [T 0.00 P 2.96 B 11.45]
t=1180 A1 deposit(target=0,slot=1) -> success +26t [T 2.98 P 1.23 B 10.96]
t=1208 A0 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.13 B 10.65]
t=1232 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=23) [T 1.73 P 2.96 B 10.39]
t=1254 A1 move_to(target_zone=1) -> pending +21t [T 1.20 P 2.09 B 10.15]
t=1282 A0 move_to(target_zone=1) -> pending +27t [T 0.53 P 0.99 B 9.84]
t=1306 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=51) [T 0.00 P 0.05 B 9.57]
t=1321 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=38) [T 0.00 P 0.00 B 9.41]
t=1349 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=42) [T 0.00 P 0.00 B 9.10]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=1050-1400 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=26-43 longest consecutive observe run: 2 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=43 A1 observe() -> ok +17t [T 18.97 P 23.31 B 19.53]
t=79 A0 move_to(target_zone=3) -> pending +36t [T 18.08 P 21.85 B 19.12]
t=101 A1 move_to(target_zone=1) -> pending +21t [T 17.55 P 20.99 B 18.87]
t=121 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=41) [T 17.07 P 20.20 B 18.65]
t=148 A1 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=46) [T 16.42 P 19.14 B 18.36]
t=177 A0 gather(resource_node=10) -> started +28t STALE(ended,age=55) [T 15.73 P 17.99 B 18.03]
t=201 A1 gather(resource_node=8) -> started +23t STALE(ended,age=52) [T 15.15 P 17.05 B 17.77]
t=221 A0 gather(resource_node=10) -> started +19t STALE(ended,age=43) [T 14.67 P 16.26 B 17.55]
t=255 A1 gather(resource_node=7) -> started +33t STALE(ended,age=53) [T 13.86 P 14.92 B 17.17]
t=276 A0 gather(resource_node=10) -> started +20t STALE(ended,age=54) [T 13.35 P 14.10 B 16.94]
t=301 A1 gather(resource_node=8) -> started +24t STALE(ended,age=45) [T 12.75 P 13.11 B 16.67]
t=327 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=50) [T 12.13 P 12.09 B 16.38]
t=346 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=44) [T 11.67 P 11.34 B 16.17]
t=373 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +26t STALE(arrival_bet,age=45) [T 11.02 P 10.28 B 15.87]
t=391 A0 process(input_slot=0,station=0) -> started +17t [T 10.59 P 9.57 B 15.67]
t=419 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=72) [T 9.92 P 8.47 B 15.36]
t=450 A0 observe() -> ok +30t [T 9.20 P 7.29 B 15.03]
t=474 A0 deposit(target=0,slot=0) -> success +24t [T 8.60 P 9.30 B 14.76]
t=495 A1 observe() -> ok +20t [T 8.12 P 8.52 B 14.54]
t=516 A1 deposit(target=0,slot=0) -> success +21t [T 10.59 P 7.65 B 14.29]
t=538 A0 process(input_slot=1,station=0) -> started +21t [T 10.06 P 6.78 B 14.05]
t=563 A1 process(input_slot=1,station=0) -> started +24t [T 9.46 P 5.80 B 13.77]
t=585 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +21t STALE(ended,age=46) [T 8.94 P 4.94 B 13.53]
t=608 A0 deposit(target=0,slot=0) -> success +22t [T 8.38 P 7.03 B 13.28]
t=629 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=65) [T 7.88 P 6.20 B 15.04]
t=653 A1 process(input_slot=2,station=0) -> started +23t [T 7.30 P 5.26 B 14.78]
t=681 A0 process(input_slot=2,station=0) -> started +27t [T 6.63 P 4.16 B 14.47]
t=706 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=52) [T 9.03 P 3.17 B 14.19]
t=729 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=47) [T 8.48 P 5.27 B 13.94]
t=753 A0 process(input_slot=3,station=0) -> started +23t [T 7.90 P 4.32 B 13.68]
t=777 A1 process(input_slot=3,station=0) -> started +23t [T 7.33 P 3.38 B 13.41]
t=797 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=43) [T 6.85 P 5.59 B 13.19]
t=823 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=45) [T 6.22 P 4.57 B 14.90]
t=854 A0 move_to(target_zone=3) -> pending +30t [T 5.48 P 3.35 B 14.56]
t=893 A1 move_to(target_zone=1) -> pending +38t [T 4.54 P 1.81 B 14.13]
t=910 A0 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=55) [T 4.14 P 1.14 B 13.94]
t=930 A1 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=36) [T 3.66 P 0.36 B 13.72]
t=965 A0 gather(resource_node=10) -> started +34t STALE(ended,age=54) [T 2.82 P 0.00 B 13.34]
t=998 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 2.02 P 0.00 B 12.97]
t=1026 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=95) [T 1.35 P 0.00 B 12.66]
t=1053 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=54) [T 0.70 P 0.00 B 12.36]
t=1080 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=53) [T 0.06 P 0.00 B 12.07]
t=1106 A0 observe() -> ok +25t [T 0.00 P 0.00 B 11.79]
t=1136 A0 deposit(target=0,slot=2) -> success +30t [T 0.00 P 2.96 B 11.45]
t=1154 A1 observe() -> ok +17t [T 0.00 P 2.29 B 11.26]
t=1180 A1 deposit(target=0,slot=1) -> success +26t [T 2.98 P 1.23 B 10.96]
t=1208 A0 process(input_slot=1,station=0) -> started +27t [T 2.30 P 0.13 B 10.65]
t=1232 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=23) [T 1.73 P 2.96 B 10.39]
t=1254 A1 move_to(target_zone=1) -> pending +21t [T 1.20 P 2.09 B 10.15]
t=1282 A0 move_to(target_zone=1) -> pending +27t [T 0.53 P 0.99 B 9.84]
t=1306 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=51) [T 0.00 P 0.05 B 9.57]
t=1321 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=38) [T 0.00 P 0.00 B 9.41]
t=1349 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=42) [T 0.00 P 0.00 B 9.10]
