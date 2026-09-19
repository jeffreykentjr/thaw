## H. HEADER
t=0-1180 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s235_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=235
t=0-1180 outcome=loss survival=1180/3500 realized_gap=40.56 cv=0.41 turns: decision=42 dispatch=28 dispatch_all=28 observe=14 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1180 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.048 censored=False infra_excluded=False
t=0-1180 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1180 digest_version=1.1 est_tokens=2492 compressed=none warnings=0

## M. BUFFER MILESTONES
t=29 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=326 10% T=12.2/30 P=12.2/30 B=16.4/30 I=100.0
t=685 20% T=9.6/30 P=1.0/30 B=12.4/30 I=100.0
t=1048 30% T=0.8/30 P=1.7/30 B=10.4/30 I=54.5
t=813 thermal first < 25% of max (6.49/30)
t=987 thermal first < 10% of max (2.31/30)
t=537 power first < 25% of max (6.86/30)
t=643 power first < 10% of max (2.69/30)
t=1092-1180 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=729-1015 power OFFLINE 286t | at onset: A0 Z3 gather:started, A1 Z1 gather
t=1092-1180 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=729 integrity first < 100 (97.30)
t=1180 integrity floor 0.00
t=1180 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=62-642 A0.C1 Z0>Z1 19t | gather x2 node7x2 ore 5u | >Z0 18t | process x2 | deposit x2 thermal [T 10.0->12.3] | idle 527t in 8 spans (long: t=102-186,t=190-232,t=248-325,t=331-440,t=441-471,t=477-571,t=572-642) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=643-1047 A0.C2 Z0>Z3 21t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 365t in 5 spans (long: t=654-728,t=732-812,t=824-900,t=911-1014,t=1015-1047) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1048-1180 A0.C3 Z0>Z1 44t | gather x1 node7 ore | idle 54t in 1 spans (long: t=1063-1117) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1180 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'power': 1} mean_cycle=372t idle=946t (80.2% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 5, 'gather': 4, 'process': 3, 'deposit': 3}
t=81-503 A1.C1 Z0>Z3 18t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 10.2->12.4] | idle 388t in 5 spans (long: t=117-214,t=226-269,t=275-395,t=396-503) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=504-1091 A1.C2 Z0>Z1 33t | gather x2 node8x2 xeno 5u | >Z0 61t | process x1 | deposit x1 biofilter [B 9.7->11.5] | idle 536t in 6 spans (long: t=519-591,t=595-684,t=688-751,t=767-856,t=867-954,t=955-1091) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=1092-1180 A1.C3 Z0>Z1 26t | gather x1 node7 ore | idle 49t in 1 spans (long: t=1107-1156) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1180 A1 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'power': 1, 'biofilter': 2, 'thermal': 1} mean_cycle=366t idle=973t (82.5% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 5, 'gather': 4, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=43 max=60 over 42 turns
t=0 E.2 STALE-basis dispatches: 9/28 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 5; failed among stale: 0; basis age p50=66 max=100 ticks). Per-dispatch flags are in the step list.
t=729-1015 E.3 integrity 100.0->54.5 over 11 steps (declining)
t=729 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z1 gather
t=729 E.5 n_offline 0->1
t=1015 E.6 power back ONLINE (offline since t=729)
t=1015 E.7 n_offline 1->0
t=1092-1180 E.8 integrity 54.5->0.0 over 4 steps (declining)
t=1092 E.9 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1092 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1092 E.11 n_offline 0->2
t=1184 E.12 terminal_state -> terminal_loss
t=728-1180 TERMINAL SEGMENT (last 15 decision turns):
t=728 A0 gather(resource_node=10) -> started +23t [T 8.50 P 0.00 B 11.95]
t=751 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=66) [T 7.95 P 0.00 B 11.70]
t=812 A0 move_to(target_zone=0) -> pending +60t STALE(ended,age=83) [T 6.49 P 0.00 B 11.02]
t=832 A1 observe() -> ok +19t [T 6.03 P 0.00 B 10.81]
t=856 A1 process(input_slot=0,station=0) -> started +24t [T 5.43 P 0.00 B 10.54]
t=876 A0 observe() -> ok +19t [T 4.98 P 0.00 B 10.33]
t=900 A0 process(input_slot=0,station=0) -> started +24t [T 4.38 P 0.00 B 10.05]
t=933 A1 observe() -> ok +32t [T 3.61 P 0.00 B 9.70]
t=954 A1 deposit(target=0,slot=2) -> success +21t [T 3.08 P 0.00 B 11.46]
t=987 A0 observe() -> ok +32t [T 2.31 P 0.00 B 11.10]
t=1014 A0 deposit(target=0,slot=1) -> success +27t [T 1.64 P 2.96 B 10.79]
t=1047 A0 move_to(target_zone=1) -> pending +32t [T 0.85 P 1.66 B 10.43]
t=1091 A1 move_to(target_zone=1) -> pending +43t [T 0.00 P 0.00 B 9.94]
t=1117 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=69) [T 0.00 P 0.00 B 9.66]
t=1156 A1 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.23]
t=751-1180 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=751 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=66) [T 7.95 P 0.00 B 11.70]
t=812 A0 move_to(target_zone=0) -> pending +60t STALE(ended,age=83) [T 6.49 P 0.00 B 11.02]
t=856 A1 process(input_slot=0,station=0) -> started +24t [T 5.43 P 0.00 B 10.54]
t=900 A0 process(input_slot=0,station=0) -> started +24t [T 4.38 P 0.00 B 10.05]
t=954 A1 deposit(target=0,slot=2) -> success +21t [T 3.08 P 0.00 B 11.46]
t=1014 A0 deposit(target=0,slot=1) -> success +27t [T 1.64 P 2.96 B 10.79]
t=1047 A0 move_to(target_zone=1) -> pending +32t [T 0.85 P 1.66 B 10.43]
t=1091 A1 move_to(target_zone=1) -> pending +43t [T 0.00 P 0.00 B 9.94]
t=1117 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=69) [T 0.00 P 0.00 B 9.66]
t=1156 A1 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.23]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=8 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=1050-1400 dispatch=3 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=29-45 longest consecutive observe run: 2 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=29 A0 observe() -> ok +28t [T 19.30 P 23.86 B 19.68]
t=45 A1 observe() -> ok +16t [T 18.92 P 23.23 B 19.50]
t=61 A0 move_to(target_zone=1) -> pending +16t [T 18.51 P 22.56 B 19.32]
t=80 A1 move_to(target_zone=3) -> pending +18t [T 18.06 P 21.81 B 19.11]
t=98 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=36) [T 17.62 P 21.10 B 18.91]
t=113 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=32) [T 17.26 P 20.51 B 18.74]
t=162 A0 observe() -> ok +48t [T 16.11 P 18.62 B 18.21]
t=186 A0 gather(resource_node=7) -> started +24t [T 15.51 P 17.64 B 17.94]
t=214 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=100) [T 14.84 P 16.54 B 17.63]
t=232 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=45) [T 14.41 P 15.83 B 17.43]
t=251 A1 observe() -> ok +18t [T 13.98 P 15.12 B 17.23]
t=269 A1 process(input_slot=0,station=0) -> started +18t [T 13.52 P 14.37 B 17.02]
t=301 A0 observe() -> ok +31t [T 12.78 P 13.15 B 16.68]
t=325 A0 process(input_slot=0,station=0) -> started +24t [T 12.18 P 12.17 B 16.40]
t=376 A1 observe() -> ok +50t [T 10.98 P 10.20 B 15.85]
t=395 A1 deposit(target=0,slot=1) -> success +19t [T 10.50 P 12.41 B 15.63]
t=418 A0 observe() -> ok +22t [T 9.97 P 11.55 B 15.39]
t=440 A0 deposit(target=0,slot=2) -> success +22t [T 12.42 P 10.64 B 15.13]
t=471 A0 process(input_slot=1,station=0) -> started +30t [T 11.67 P 9.42 B 14.79]
t=503 A1 move_to(target_zone=1) -> pending +31t [T 10.90 P 8.16 B 14.44]
t=537 A0 observe() -> ok +33t [T 10.11 P 6.86 B 14.07]
t=571 A0 deposit(target=0,slot=0) -> success +34t [T 12.27 P 5.49 B 13.69]
t=591 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=87) [T 11.79 P 4.70 B 13.46]
t=642 A0 move_to(target_zone=3) -> pending +50t [T 10.57 P 2.69 B 12.90]
t=664 A1 observe() -> ok +21t [T 10.06 P 1.86 B 12.67]
t=684 A1 gather(resource_node=8) -> started +20t [T 9.56 P 1.04 B 12.44]
t=705 A0 observe() -> ok +20t [T 9.08 P 0.25 B 12.22]
t=728 A0 gather(resource_node=10) -> started +23t [T 8.50 P 0.00 B 11.95]
t=751 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=66) [T 7.95 P 0.00 B 11.70]
t=812 A0 move_to(target_zone=0) -> pending +60t STALE(ended,age=83) [T 6.49 P 0.00 B 11.02]
t=832 A1 observe() -> ok +19t [T 6.03 P 0.00 B 10.81]
t=856 A1 process(input_slot=0,station=0) -> started +24t [T 5.43 P 0.00 B 10.54]
t=876 A0 observe() -> ok +19t [T 4.98 P 0.00 B 10.33]
t=900 A0 process(input_slot=0,station=0) -> started +24t [T 4.38 P 0.00 B 10.05]
t=933 A1 observe() -> ok +32t [T 3.61 P 0.00 B 9.70]
t=954 A1 deposit(target=0,slot=2) -> success +21t [T 3.08 P 0.00 B 11.46]
t=987 A0 observe() -> ok +32t [T 2.31 P 0.00 B 11.10]
t=1014 A0 deposit(target=0,slot=1) -> success +27t [T 1.64 P 2.96 B 10.79]
t=1047 A0 move_to(target_zone=1) -> pending +32t [T 0.85 P 1.66 B 10.43]
t=1091 A1 move_to(target_zone=1) -> pending +43t [T 0.00 P 0.00 B 9.94]
t=1117 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=69) [T 0.00 P 0.00 B 9.66]
t=1156 A1 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.23]
