## H. HEADER
t=0-1327 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s213_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=213
t=0-1327 outcome=loss survival=1327/3500 realized_gap=26.91 cv=0.52 turns: decision=54 dispatch=41 dispatch_all=41 observe=6 clock=0 get_rules=0 no_tool=0 fail=7
t=0-1327 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.072 censored=False infra_excluded=False
t=0-1327 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1327 digest_version=1.1 est_tokens=3477 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=348 10% T=11.6/30 P=11.3/30 B=16.2/30 I=100.0
t=686 20% T=9.5/30 P=4.0/30 B=14.4/30 I=100.0
t=1044 30% T=0.9/30 P=0.0/30(OFF) B=12.5/30 I=84.4
t=788 thermal first < 25% of max (7.09/30)
t=974 thermal first < 10% of max (2.62/30)
t=497 power first < 25% of max (5.44/30)
t=724 power first < 10% of max (2.50/30)
t=1087-1173 thermal OFFLINE 86t | at onset: A0 Z0 process:started, A1 Z0 move
t=1318-1327 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=974-1220 power OFFLINE 246t | at onset: A0 Z1 gather:success, A1 Z3 gather
t=1318-1327 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=974 integrity first < 100 (94.90)
t=1327 integrity floor 0.00
t=1327 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-840 A0.C1 Z0>Z1 19t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 18t | process x4 | deposit x2 thermal [T 10.5->12.1] deposit x2 biofilter [B 15.4->16.2] | idle 710t in 16 spans (long: t=90-123,t=127-163,t=167-197,t=201-230,t=246-297,t=303-393,t=439-496,t=502-557,t=579-604,t=610-685,t=703-840) | turns: 14 dispatch, 1 observe, 0 clock, 2 fail
t=841-1250 A0.C2 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 28t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 361t in 6 spans (long: t=856-889,t=893-1015,t=1031-1086,t=1097-1144,t=1145-1172,t=1173-1250) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=1251-1327 A0.C3 Z0>Z1 27t | gather x1 node7 ore | idle 51t in 1 spans (long: t=1266-1317) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1327 A0 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=424t idle=1122t (84.6% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 5, 'gather': 6, 'process': 5, 'deposit': 8}
t=72-862 A1.C1 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 29t | process x4 | deposit x4 power [P 5.4->4.9] | idle 720t in 17 spans (long: t=106-140,t=144-178,t=182-214,t=218-248,t=260-366,t=372-520,t=545-627,t=673-723,t=788-814,t=815-862) | turns: 14 dispatch, 1 observe, 0 clock, 3 fail
t=863-1277 A1.C2 Z0>Z3 27t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 374t in 6 spans (long: t=874-926,t=930-1043,t=1055-1119,t=1130-1198,t=1220-1277) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1278-1327 A1.C3 Z0>Z3 40t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1327 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 4: 1} lane_mix={'power': 5} mean_cycle=418t idle=1094t (82.4% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 5, 'gather': 5, 'process': 5, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=36 max=57 over 54 turns
t=0 E.2 STALE-basis dispatches: 25/48 dispatch turns (basis action already ended: 19; arrival bets while basis showed en route: 6; failed among stale: 7; basis age p50=48 max=153 ticks). Per-dispatch flags are in the step list.
t=557 E.3 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=497); STALE basis t=497 showed process in flight, ended ~t=502
t=627 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=540); STALE basis t=540 showed process in flight, ended ~t=545
t=685 E.5 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=605); STALE basis t=605 showed process in flight, ended ~t=610
t=723 E.6 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=668); STALE basis t=668 showed process in flight, ended ~t=673
t=787 E.7 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=764); STALE basis t=764 showed process in flight, ended ~t=769
t=974-1220 E.8 integrity 100.0->18.0 over 10 steps (declining)
t=974 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=974 E.10 n_offline 0->1
t=1087 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1087 E.12 n_offline 1->2
t=1144 E.13 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1087); STALE basis t=1087 showed process in flight, ended ~t=1097
t=1173 E.14 thermal back ONLINE (offline since t=1087)
t=1173 E.15 n_offline 2->1
t=1198 E.16 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1120); STALE basis t=1120 showed process in flight, ended ~t=1130
t=1220 E.17 power back ONLINE (offline since t=974)
t=1220 E.18 n_offline 1->0
t=1318-1327 E.19 integrity 18.0->0.0 over 2 steps (declining)
t=1318 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1318 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1318 E.22 n_offline 0->2
t=1327 E.23 terminal_state -> terminal_loss
t=889-1327 TERMINAL SEGMENT (last 15 decision turns):
t=889 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=48) [T 4.64 P 1.97 B 14.17]
t=926 A1 gather(resource_node=10) -> started +36t STALE(arrival_bet,age=63) [T 3.75 P 0.51 B 13.77]
t=974 A0 observe() -> ok +47t [T 2.62 P 0.00 B 13.25]
t=1015 A0 move_to(target_zone=0) -> pending +41t [T 1.62 P 0.00 B 12.78]
t=1043 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=116) [T 0.94 P 0.00 B 12.47]
t=1066 A0 observe() -> ok +22t [T 0.42 P 0.00 B 12.23]
t=1086 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 12.00]
t=1119 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 11.64]
t=1144 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=57) [T 0.00 P 0.00 B 11.36]
t=1172 A0 deposit(target=0,slot=1) -> success +27t [T 2.98 P 0.00 B 11.05]
t=1198 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=78) [T 2.35 P 0.00 B 10.76]
t=1219 A1 deposit(target=0,slot=1) -> success +20t [T 1.85 P 2.96 B 10.53]
t=1250 A0 move_to(target_zone=1) -> pending +30t [T 1.10 P 1.74 B 10.19]
t=1277 A1 move_to(target_zone=3) -> pending +26t [T 0.46 P 0.68 B 9.89]
t=1317 A0 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.45]
t=1043-1327 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1043 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=116) [T 0.94 P 0.00 B 12.47]
t=1086 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 12.00]
t=1119 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 11.64]
t=1144 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=57) [T 0.00 P 0.00 B 11.36]
t=1172 A0 deposit(target=0,slot=1) -> success +27t [T 2.98 P 0.00 B 11.05]
t=1198 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=78) [T 2.35 P 0.00 B 10.76]
t=1219 A1 deposit(target=0,slot=1) -> success +20t [T 1.85 P 2.96 B 10.53]
t=1250 A0 move_to(target_zone=1) -> pending +30t [T 1.10 P 1.74 B 10.19]
t=1277 A1 move_to(target_zone=3) -> pending +26t [T 0.46 P 0.68 B 9.89]
t=1317 A0 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.45]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:6
t=1050-1400 dispatch=9 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:3
t=23-36 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=36 A1 observe() -> ok +13t [T 19.14 P 23.58 B 19.60]
t=52 A0 move_to(target_zone=1) -> pending +16t [T 18.73 P 22.91 B 19.41]
t=71 A1 move_to(target_zone=3) -> pending +18t [T 18.27 P 22.17 B 19.21]
t=86 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=33) [T 17.91 P 21.58 B 19.04]
t=102 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=30) [T 17.53 P 20.95 B 18.86]
t=123 A0 gather(resource_node=8) -> started +20t STALE(ended,age=36) [T 17.02 P 20.12 B 18.63]
t=140 A1 gather(resource_node=10) -> started +16t STALE(ended,age=37) [T 16.62 P 19.45 B 18.44]
t=163 A0 gather(resource_node=7) -> started +22t STALE(ended,age=39) [T 16.06 P 18.54 B 18.19]
t=178 A1 gather(resource_node=10) -> started +14t STALE(ended,age=37) [T 15.70 P 17.95 B 18.02]
t=197 A0 gather(resource_node=8) -> started +18t STALE(ended,age=33) [T 15.25 P 17.21 B 17.81]
t=214 A1 gather(resource_node=10) -> started +16t STALE(ended,age=35) [T 14.84 P 16.54 B 17.63]
t=230 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=32) [T 14.46 P 15.91 B 17.45]
t=248 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=33) [T 14.02 P 15.20 B 17.25]
t=278 A0 observe() -> ok +29t [T 13.33 P 14.06 B 16.93]
t=297 A0 process(input_slot=0,station=0) -> started +19t [T 12.85 P 13.27 B 16.71]
t=348 A1 observe() -> ok +50t [T 11.65 P 11.30 B 16.16]
t=366 A1 process(input_slot=0,station=0) -> started +18t [T 11.19 P 10.55 B 15.95]
t=393 A0 process(input_slot=1,station=0) -> started +26t STALE(ended,age=95) [T 10.54 P 9.49 B 15.65]
t=413 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 13.06 P 8.70 B 15.43]
t=438 A0 deposit(target=0,slot=1) -> success +24t [T 12.46 P 7.72 B 17.15]
t=496 A0 process(input_slot=2,station=0) -> started +57t [T 11.07 P 5.44 B 16.51]
t=520 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=153) [T 10.50 P 7.49 B 16.25]
t=539 A1 process(input_slot=1,station=0) -> started +18t [T 10.04 P 6.75 B 16.04]
t=557 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +17t STALE(ended,age=60) [T 9.61 P 6.04 B 15.84]
t=578 A0 deposit(target=0,slot=0) -> success +20t [T 12.10 P 5.21 B 15.61]
t=604 A0 process(input_slot=3,station=0) -> started +25t [T 11.48 P 4.19 B 15.32]
t=627 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=87) [T 10.93 P 3.28 B 15.07]
t=647 A1 deposit(target=0,slot=0) -> success +19t [T 10.45 P 5.49 B 14.85]
t=667 A1 process(input_slot=2,station=0) -> started +19t [T 9.97 P 4.71 B 14.63]
t=685 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=80) [T 9.54 P 4.00 B 14.43]
t=702 A0 deposit(target=0,slot=0) -> success +16t [T 9.13 P 3.33 B 16.24]
t=723 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +20t STALE(ended,age=55) [T 8.62 P 2.50 B 16.01]
t=744 A1 deposit(target=0,slot=0) -> success +20t [T 8.12 P 4.68 B 15.78]
t=763 A1 process(input_slot=3,station=0) -> started +18t [T 7.66 P 3.93 B 15.57]
t=787 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 7.09 P 2.98 B 15.30]
t=814 A1 deposit(target=0,slot=0) -> success +26t [T 6.44 P 4.92 B 15.00]
t=840 A0 move_to(target_zone=1) -> pending +25t [T 5.82 P 3.90 B 14.72]
t=862 A1 move_to(target_zone=3) -> pending +21t [T 5.29 P 3.03 B 14.47]
t=889 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=48) [T 4.64 P 1.97 B 14.17]
t=926 A1 gather(resource_node=10) -> started +36t STALE(arrival_bet,age=63) [T 3.75 P 0.51 B 13.77]
t=974 A0 observe() -> ok +47t [T 2.62 P 0.00 B 13.25]
t=1015 A0 move_to(target_zone=0) -> pending +41t [T 1.62 P 0.00 B 12.78]
t=1043 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=116) [T 0.94 P 0.00 B 12.47]
t=1066 A0 observe() -> ok +22t [T 0.42 P 0.00 B 12.23]
t=1086 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 12.00]
t=1119 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 11.64]
t=1144 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=57) [T 0.00 P 0.00 B 11.36]
t=1172 A0 deposit(target=0,slot=1) -> success +27t [T 2.98 P 0.00 B 11.05]
t=1198 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=78) [T 2.35 P 0.00 B 10.76]
t=1219 A1 deposit(target=0,slot=1) -> success +20t [T 1.85 P 2.96 B 10.53]
t=1250 A0 move_to(target_zone=1) -> pending +30t [T 1.10 P 1.74 B 10.19]
t=1277 A1 move_to(target_zone=3) -> pending +26t [T 0.46 P 0.68 B 9.89]
t=1317 A0 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.45]
