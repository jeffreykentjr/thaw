## H. HEADER
t=0-1346 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s203_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=203
t=0-1346 outcome=loss survival=1346/3500 realized_gap=38.21 cv=0.43 turns: decision=55 dispatch=33 dispatch_all=33 observe=21 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1346 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.073 censored=False infra_excluded=False
t=0-1346 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1346 digest_version=1.1 est_tokens=2788 compressed=none warnings=0

## M. BUFFER MILESTONES
t=18 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=684 20% T=6.6/30 P=0.0/30(OFF) B=12.4/30 I=92.6
t=1034 30% T=4.2/30 P=1.9/30 B=8.6/30 I=67.0
t=527 thermal first < 25% of max (7.35/30)
t=1099 thermal first < 10% of max (2.62/30)
t=449 power first < 25% of max (7.33/30)
t=561 power first < 10% of max (2.92/30)
t=1136 biofilter first < 25% of max (7.46/30)
t=1210-1346 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 process:success
t=653-727 power OFFLINE 74t | at onset: A0 Z0 process, A1 Z0 move:success
t=905-1008 power OFFLINE 103t | at onset: A0 Z0 process, A1 Z0 process:started
t=1099-1239 power OFFLINE 140t | at onset: A0 Z1 gather:started, A1 Z0 process
t=1330-1346 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=653 integrity first < 100 (97.30)
t=1346 integrity floor 0.00
t=1346 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=69-1059 A0.C1 Z0>Z1 22t | gather x4 node7x4 ore 20u | >Z0 26t | process x3 | deposit x3 thermal [T 6.1->6.1] | idle 922t in 12 spans (long: t=110-189,t=193-272,t=276-338,t=342-448,t=464-560,t=566-603,t=627-840,t=841-877,t=883-954,t=955-1059) | turns: 12 dispatch, 7 observe, 0 clock, 0 fail
t=1060-1346 A0.C2 Z0>Z1 16t | gather x3 node8x3 xeno 20u | >Z0 17t | process x1 | deposit x1 biofilter [B 5.6->7.3] | idle 219t in 7 spans (long: t=1102-1135,t=1208-1282,t=1288-1329) | turns: 7 dispatch, 4 observe, 0 clock, 1 fail
t=0-1346 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=638t idle=1141t (84.8% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 4, 'gather': 8, 'process': 4, 'deposit': 4}
t=91-1346 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 20u | >Z0 21t | process x4 | deposit x4 power [P 0.0->3.0] | idle 1071t in 13 spans (long: t=102-130,t=134-215,t=219-291,t=295-365,t=369-505,t=517-683,t=694-726,t=752-788,t=789-904,t=915-1007,t=1008-1033,t=1039-1238) | turns: 14 dispatch, 8 observe, 0 clock, 0 fail
t=0-1346 A1 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'power': 4} mean_cycle=1255t idle=1071t (79.6% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 2, 'gather': 4, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=32 max=60 over 55 turns
t=0 E.2 STALE-basis dispatches: 6/34 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 2; failed among stale: 1; basis age p50=37 max=73 ticks). Per-dispatch flags are in the step list.
t=653-727 E.3 integrity 100.0->86.3 over 4 steps (declining)
t=653 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 move:success
t=653 E.5 n_offline 0->1
t=727 E.6 power back ONLINE (offline since t=653)
t=727 E.7 n_offline 1->0
t=905-1008 E.8 integrity 86.3->67.0 over 5 steps (declining)
t=905 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=905 E.10 n_offline 0->1
t=1008 E.11 power back ONLINE (offline since t=905)
t=1008 E.12 n_offline 1->0
t=1099-1346 E.13 integrity 67.0->0.0 over 13 steps (declining)
t=1099 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 process
t=1099 E.15 n_offline 0->1
t=1173 E.16 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,-,ore5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1156); STALE basis t=1156 showed gather in flight, ended ~t=1159
t=1210 E.17 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:success
t=1210 E.18 n_offline 1->2
t=1239 E.19 power back ONLINE (offline since t=1099)
t=1239 E.20 n_offline 2->1
t=1330 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1330 E.22 n_offline 1->2
t=1350 E.23 terminal_state -> terminal_loss
t=1033-1346 TERMINAL SEGMENT (last 15 decision turns):
t=1033 A1 process(input_slot=3,station=0) -> started +25t [T 4.18 P 1.94 B 8.58]
t=1059 A0 move_to(target_zone=1) -> pending +25t [T 3.56 P 0.91 B 8.30]
t=1076 A0 observe() -> ok +16t [T 3.18 P 0.28 B 8.12]
t=1098 A0 gather(resource_node=8) -> started +22t [T 2.62 P 0.00 B 7.87]
t=1119 A0 observe() -> ok +20t [T 2.14 P 0.00 B 7.65]
t=1135 A0 gather(resource_node=8) -> started +16t [T 1.74 P 0.00 B 7.46]
t=1155 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 1.26 P 0.00 B 7.24]
t=1173 A0 gather(resource_node=8) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 0.82 P 0.00 B 7.04]
t=1192 A0 move_to(target_zone=0) -> pending +18t [T 0.37 P 0.00 B 6.83]
t=1210 A1 observe() -> ok +17t [T 0.00 P 0.00 B 6.64]
t=1238 A1 deposit(target=0,slot=0) -> success +28t [T 0.00 P 2.96 B 6.32]
t=1260 A0 observe() -> ok +21t [T 0.00 P 2.13 B 6.09]
t=1282 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 1.23 B 5.84]
t=1306 A0 observe() -> ok +23t [T 0.00 P 0.32 B 5.58]
t=1329 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 7.32]
t=1033-1346 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1033 A1 process(input_slot=3,station=0) -> started +25t [T 4.18 P 1.94 B 8.58]
t=1059 A0 move_to(target_zone=1) -> pending +25t [T 3.56 P 0.91 B 8.30]
t=1098 A0 gather(resource_node=8) -> started +22t [T 2.62 P 0.00 B 7.87]
t=1135 A0 gather(resource_node=8) -> started +16t [T 1.74 P 0.00 B 7.46]
t=1155 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 1.26 P 0.00 B 7.24]
t=1173 A0 gather(resource_node=8) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 0.82 P 0.00 B 7.04]
t=1192 A0 move_to(target_zone=0) -> pending +18t [T 0.37 P 0.00 B 6.83]
t=1238 A1 deposit(target=0,slot=0) -> success +28t [T 0.00 P 2.96 B 6.32]
t=1282 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 1.23 B 5.84]
t=1329 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 7.32]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:6
t=1050-1400 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:1
t=18-34 longest consecutive observe run: 2 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=18 A0 observe() -> ok +17t [T 19.57 P 24.29 B 19.80]
t=34 A1 observe() -> ok +16t [T 19.18 P 23.66 B 19.62]
t=68 A0 move_to(target_zone=1) -> pending +34t [T 18.34 P 22.28 B 19.24]
t=90 A1 move_to(target_zone=3) -> pending +21t [T 17.82 P 21.42 B 19.00]
t=106 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=37) [T 17.43 P 20.79 B 18.82]
t=130 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=39) [T 16.86 P 19.84 B 18.55]
t=152 A0 observe() -> ok +21t [T 16.35 P 19.02 B 18.32]
t=167 A1 observe() -> ok +15t [T 15.99 P 18.43 B 18.16]
t=189 A0 gather(resource_node=7) -> started +22t [T 15.44 P 17.52 B 17.90]
t=215 A1 gather(resource_node=10) -> started +25t [T 14.82 P 16.50 B 17.62]
t=234 A0 observe() -> ok +18t [T 14.38 P 15.79 B 17.42]
t=253 A1 observe() -> ok +19t [T 13.93 P 15.04 B 17.21]
t=272 A0 gather(resource_node=7) -> started +19t [T 13.45 P 14.25 B 16.99]
t=291 A1 gather(resource_node=10) -> started +18t [T 12.99 P 13.51 B 16.78]
t=338 A0 gather(resource_node=7) -> started +46t STALE(ended,age=65) [T 11.86 P 11.66 B 16.26]
t=365 A1 gather(resource_node=10) -> started +26t STALE(ended,age=73) [T 11.22 P 10.59 B 15.96]
t=426 A0 observe() -> ok +60t [T 9.78 P 8.23 B 15.30]
t=448 A0 move_to(target_zone=0) -> pending +22t [T 9.22 P 7.33 B 15.04]
t=475 A1 observe() -> ok +26t [T 8.60 P 6.30 B 14.76]
t=505 A1 move_to(target_zone=0) -> pending +30t [T 7.86 P 5.08 B 14.41]
t=527 A0 observe() -> ok +21t [T 7.35 P 4.26 B 14.18]
t=560 A0 process(input_slot=0,station=0) -> started +33t [T 6.54 P 2.92 B 13.81]
t=580 A0 observe() -> ok +19t [T 6.08 P 2.17 B 13.60]
t=603 A0 deposit(target=0,slot=0) -> success +23t [T 8.50 P 1.23 B 13.33]
t=621 A0 process(input_slot=1,station=0) -> started +17t [T 8.07 P 0.52 B 13.13]
t=653 A1 observe() -> ok +31t [T 7.33 P 0.00 B 12.79]
t=683 A1 process(input_slot=0,station=0) -> started +30t [T 6.58 P 0.00 B 12.45]
t=706 A1 observe() -> ok +22t [T 6.06 P 0.00 B 12.21]
t=726 A1 deposit(target=0,slot=0) -> success +20t [T 5.55 P 2.96 B 11.97]
t=746 A1 process(input_slot=1,station=0) -> started +19t [T 5.07 P 2.17 B 11.75]
t=761 A1 observe() -> ok +14t [T 4.74 P 1.62 B 11.60]
t=788 A1 deposit(target=0,slot=0) -> success +27t [T 4.06 P 3.52 B 11.29]
t=808 A0 observe() -> ok +19t [T 3.61 P 2.77 B 11.08]
t=840 A0 deposit(target=0,slot=0) -> success +32t [T 5.82 P 1.47 B 10.72]
t=877 A0 process(input_slot=2,station=0) -> started +36t [T 4.93 P 0.02 B 10.31]
t=904 A1 process(input_slot=2,station=0) -> started +26t [T 4.28 P 0.00 B 10.01]
t=922 A0 observe() -> ok +17t [T 3.87 P 0.00 B 9.82]
t=954 A0 deposit(target=0,slot=0) -> success +32t [T 6.08 P 0.00 B 9.46]
t=978 A1 observe() -> ok +23t [T 5.53 P 0.00 B 9.20]
t=1007 A1 deposit(target=0,slot=0) -> success +29t [T 4.81 P 2.96 B 8.87]
t=1033 A1 process(input_slot=3,station=0) -> started +25t [T 4.18 P 1.94 B 8.58]
t=1059 A0 move_to(target_zone=1) -> pending +25t [T 3.56 P 0.91 B 8.30]
t=1076 A0 observe() -> ok +16t [T 3.18 P 0.28 B 8.12]
t=1098 A0 gather(resource_node=8) -> started +22t [T 2.62 P 0.00 B 7.87]
t=1119 A0 observe() -> ok +20t [T 2.14 P 0.00 B 7.65]
t=1135 A0 gather(resource_node=8) -> started +16t [T 1.74 P 0.00 B 7.46]
t=1155 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 1.26 P 0.00 B 7.24]
t=1173 A0 gather(resource_node=8) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 0.82 P 0.00 B 7.04]
t=1192 A0 move_to(target_zone=0) -> pending +18t [T 0.37 P 0.00 B 6.83]
t=1210 A1 observe() -> ok +17t [T 0.00 P 0.00 B 6.64]
t=1238 A1 deposit(target=0,slot=0) -> success +28t [T 0.00 P 2.96 B 6.32]
t=1260 A0 observe() -> ok +21t [T 0.00 P 2.13 B 6.09]
t=1282 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 1.23 B 5.84]
t=1306 A0 observe() -> ok +23t [T 0.00 P 0.32 B 5.58]
t=1329 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 7.32]
