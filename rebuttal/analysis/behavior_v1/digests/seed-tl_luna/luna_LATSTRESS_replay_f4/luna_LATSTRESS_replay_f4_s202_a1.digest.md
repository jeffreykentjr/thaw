## H. HEADER
t=0-1282 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s202_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=202
t=0-1282 outcome=loss survival=1282/3500 realized_gap=33.69 cv=0.58 turns: decision=45 dispatch=36 dispatch_all=36 observe=9 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1282 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.053 censored=False infra_excluded=False
t=0-1282 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1282 digest_version=1.1 est_tokens=2671 compressed=none warnings=0

## M. BUFFER MILESTONES
t=35 0% T=19.2/30 P=23.6/30 B=19.6/30 I=100.0
t=305 10% T=12.7/30 P=13.0/30 B=16.6/30 I=100.0
t=690 20% T=12.4/30 P=3.8/30 B=12.4/30 I=100.0
t=1044 30% T=3.9/30 P=0.2/30 B=10.5/30 I=68.5
t=899 thermal first < 25% of max (7.42/30)
t=1090 thermal first < 10% of max (2.84/30)
t=456 power first < 25% of max (7.05/30)
t=716 power first < 10% of max (2.82/30)
t=1242-1282 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=800-998 power OFFLINE 198t | at onset: A0 Z0 move, A1 R4>Z3@0.10 move:pending
t=1065-1282 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=800 integrity first < 100 (98.05)
t=1282 integrity floor 0.00
t=1282 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=63-668 A0.C1 Z0>Z1 17t | gather x3 node7x3 ore 10u | >Z0 32t | process x3 | deposit x3 thermal [T 9.5->13.8] | idle 541t in 11 spans (long: t=105-238,t=242-304,t=308-360,t=376-415,t=498-634,t=635-668) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=669-1021 A0.C2 Z0>Z1 21t | gather x1 node8 xeno | >Z0 32t | process x1 | deposit x1 biofilter [B 9.7->11.5] | idle 305t in 5 spans (long: t=684-715,t=719-767,t=783-845,t=856-953,t=954-1021) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1022-1282 A0.C3 Z0>Z1 22t | gather x1 node7 ore | >Z0 41t | process x1 | idle 184t in 3 spans (long: t=1037-1064,t=1068-1155,t=1171-1241) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1282 A0 SUMMARY cycles=3 slots/trip={1: 2, 3: 1} lane_mix={'thermal': 4, 'biofilter': 1} mean_cycle=406t idle=1030t (80.3% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 5, 'process': 5, 'deposit': 4}
t=80-689 A1.C1 Z0>Z3 22t | gather x2 node10x2 cryo 5u | >Z0 23t | process x2 | deposit x2 power [P 3.4->7.7] | idle 564t in 8 spans (long: t=91-118,t=122-274,t=278-392,t=404-530,t=566-592,t=593-689) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=690-1043 A1.C2 Z0>Z4 26t | gather x1 node11 cryo | >Z0 26t | process x1 | deposit x1 power [P 0.0->2.0] | idle 294t in 5 spans (long: t=711-745,t=749-799,t=821-898,t=909-997,t=998-1043) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1044-1282 A1.C3 Z0>Z3 21t | gather x1 node10 cryo | >Z0 45t | idle 137t in 2 spans (long: t=1055-1089,t=1093-1196) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1282 A1 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'power': 4} mean_cycle=400t idle=995t (77.6% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=41 max=89 over 45 turns
t=0 E.2 STALE-basis dispatches: 21/36 dispatch turns (basis action already ended: 13; arrival bets while basis showed en route: 8; failed among stale: 0; basis age p50=51 max=155 ticks). Per-dispatch flags are in the step list.
t=800-998 E.3 integrity 100.0->68.5 over 9 steps (declining)
t=800 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R4>Z3@0.10 move:pending
t=800 E.5 n_offline 0->1
t=998 E.6 power back ONLINE (offline since t=800)
t=998 E.7 n_offline 1->0
t=1065-1282 E.8 integrity 68.5->0.0 over 7 steps (declining)
t=1065 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1065 E.10 n_offline 0->1
t=1242 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1242 E.12 n_offline 1->2
t=1289 E.13 terminal_state -> terminal_loss
t=845-1282 TERMINAL SEGMENT (last 15 decision turns):
t=845 A0 process(input_slot=0,station=0) -> started +19t [T 8.70 P 0.00 B 10.66]
t=867 A1 observe() -> ok +21t [T 8.19 P 0.00 B 10.43]
t=898 A1 process(input_slot=0,station=0) -> started +31t [T 7.42 P 0.00 B 10.08]
t=933 A0 observe() -> ok +34t [T 6.61 P 0.00 B 9.70]
t=953 A0 deposit(target=0,slot=1) -> success +20t [T 6.10 P 0.00 B 11.47]
t=977 A1 observe() -> ok +23t [T 5.55 P 0.00 B 11.21]
t=997 A1 deposit(target=0,slot=1) -> success +20t [T 5.05 P 1.96 B 10.98]
t=1021 A0 move_to(target_zone=1) -> pending +23t [T 4.47 P 1.02 B 10.72]
t=1043 A1 move_to(target_zone=3) -> pending +21t [T 3.94 P 0.15 B 10.47]
t=1064 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=42) [T 3.44 P 0.00 B 10.24]
t=1089 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=45) [T 2.84 P 0.00 B 9.97]
t=1155 A0 move_to(target_zone=0) -> pending +65t STALE(ended,age=90) [T 1.26 P 0.00 B 9.24]
t=1196 A1 move_to(target_zone=0) -> pending +40t STALE(ended,age=106) [T 0.27 P 0.00 B 8.79]
t=1241 A0 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=85) [T 0.00 P 0.00 B 8.29]
t=1269 A1 observe() -> ok +27t [T 0.00 P 0.00 B 7.99]
t=898-1282 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=898 A1 process(input_slot=0,station=0) -> started +31t [T 7.42 P 0.00 B 10.08]
t=953 A0 deposit(target=0,slot=1) -> success +20t [T 6.10 P 0.00 B 11.47]
t=997 A1 deposit(target=0,slot=1) -> success +20t [T 5.05 P 1.96 B 10.98]
t=1021 A0 move_to(target_zone=1) -> pending +23t [T 4.47 P 1.02 B 10.72]
t=1043 A1 move_to(target_zone=3) -> pending +21t [T 3.94 P 0.15 B 10.47]
t=1064 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=42) [T 3.44 P 0.00 B 10.24]
t=1089 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=45) [T 2.84 P 0.00 B 9.97]
t=1155 A0 move_to(target_zone=0) -> pending +65t STALE(ended,age=90) [T 1.26 P 0.00 B 9.24]
t=1196 A1 move_to(target_zone=0) -> pending +40t STALE(ended,age=106) [T 0.27 P 0.00 B 8.79]
t=1241 A0 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=85) [T 0.00 P 0.00 B 8.29]

## C. CONTROLLER TURN USE
t=0-350 dispatch=7 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:6
t=700-1050 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1050-1400 dispatch=5 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:2
t=35-47 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=35 A0 observe() -> ok +34t [T 19.16 P 23.62 B 19.61]
t=47 A1 observe() -> ok +12t [T 18.87 P 23.15 B 19.48]
t=62 A0 move_to(target_zone=1) -> pending +15t [T 18.49 P 22.52 B 19.30]
t=79 A1 move_to(target_zone=3) -> pending +16t [T 18.08 P 21.85 B 19.12]
t=101 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=38) [T 17.55 P 20.99 B 18.87]
t=118 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=38) [T 17.14 P 20.32 B 18.69]
t=208 A0 observe() -> ok +89t [T 15.01 P 16.81 B 17.70]
t=238 A0 gather(resource_node=7) -> started +30t [T 14.26 P 15.59 B 17.36]
t=274 A1 gather(resource_node=10) -> started +35t STALE(ended,age=155) [T 13.40 P 14.18 B 16.96]
t=304 A0 gather(resource_node=7) -> started +29t STALE(ended,age=65) [T 12.68 P 13.00 B 16.63]
t=360 A0 move_to(target_zone=0) -> pending +55t STALE(ended,age=55) [T 11.34 P 10.79 B 16.01]
t=392 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=117) [T 10.57 P 9.53 B 15.66]
t=415 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=54) [T 10.02 P 8.63 B 15.41]
t=436 A0 process(input_slot=1,station=0) -> started +20t STALE(ended,age=20) [T 9.51 P 7.80 B 15.18]
t=455 A0 deposit(target=0,slot=3) -> success +18t STALE(ended,age=18) [T 12.06 P 7.05 B 14.97]
t=474 A0 process(input_slot=2,station=0) -> started +18t [T 11.60 P 6.30 B 14.76]
t=497 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 14.05 P 5.40 B 14.50]
t=515 A1 observe() -> ok +17t [T 13.64 P 4.73 B 14.31]
t=530 A1 process(input_slot=0,station=0) -> started +15t [T 13.26 P 4.10 B 14.14]
t=549 A1 process(input_slot=1,station=0) -> started +18t STALE(ended,age=18) [T 12.80 P 3.35 B 13.93]
t=565 A1 deposit(target=0,slot=2) -> success +15t STALE(ended,age=15) [T 12.42 P 5.72 B 13.75]
t=592 A1 deposit(target=0,slot=0) -> success +26t [T 11.77 P 7.66 B 13.45]
t=634 A0 deposit(target=0,slot=1) -> success +41t [T 13.76 P 6.01 B 12.99]
t=668 A0 move_to(target_zone=1) -> pending +33t [T 12.94 P 4.67 B 12.61]
t=689 A1 move_to(target_zone=4) -> pending +20t [T 12.44 P 3.84 B 12.38]
t=715 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=46) [T 11.82 P 2.82 B 12.10]
t=745 A1 gather(resource_node=11) -> started +29t STALE(arrival_bet,age=55) [T 11.10 P 1.64 B 11.76]
t=767 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=51) [T 10.57 P 0.77 B 11.52]
t=799 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=53) [T 9.80 P 0.00 B 11.17]
t=826 A0 observe() -> ok +26t [T 9.18 P 0.00 B 10.88]
t=845 A0 process(input_slot=0,station=0) -> started +19t [T 8.70 P 0.00 B 10.66]
t=867 A1 observe() -> ok +21t [T 8.19 P 0.00 B 10.43]
t=898 A1 process(input_slot=0,station=0) -> started +31t [T 7.42 P 0.00 B 10.08]
t=933 A0 observe() -> ok +34t [T 6.61 P 0.00 B 9.70]
t=953 A0 deposit(target=0,slot=1) -> success +20t [T 6.10 P 0.00 B 11.47]
t=977 A1 observe() -> ok +23t [T 5.55 P 0.00 B 11.21]
t=997 A1 deposit(target=0,slot=1) -> success +20t [T 5.05 P 1.96 B 10.98]
t=1021 A0 move_to(target_zone=1) -> pending +23t [T 4.47 P 1.02 B 10.72]
t=1043 A1 move_to(target_zone=3) -> pending +21t [T 3.94 P 0.15 B 10.47]
t=1064 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=42) [T 3.44 P 0.00 B 10.24]
t=1089 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=45) [T 2.84 P 0.00 B 9.97]
t=1155 A0 move_to(target_zone=0) -> pending +65t STALE(ended,age=90) [T 1.26 P 0.00 B 9.24]
t=1196 A1 move_to(target_zone=0) -> pending +40t STALE(ended,age=106) [T 0.27 P 0.00 B 8.79]
t=1241 A0 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=85) [T 0.00 P 0.00 B 8.29]
t=1269 A1 observe() -> ok +27t [T 0.00 P 0.00 B 7.99]
