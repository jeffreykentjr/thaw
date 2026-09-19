## H. HEADER
t=0-1402 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s201_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=201
t=0-1402 outcome=loss survival=1402/3500 realized_gap=34.45 cv=0.45 turns: decision=48 dispatch=37 dispatch_all=37 observe=9 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.059 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=2896 compressed=none warnings=0

## M. BUFFER MILESTONES
t=17 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=333 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=691 20% T=9.4/30 P=0.0/30(OFF) B=12.4/30 I=91.6
t=1047 30% T=6.9/30 P=1.4/30 B=8.4/30 I=67.0
t=1380 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.8/30 I=12.7
t=541 thermal first < 25% of max (7.02/30)
t=1238 thermal first < 10% of max (2.29/30)
t=456 power first < 25% of max (7.05/30)
t=562 power first < 10% of max (2.88/30)
t=1164 biofilter first < 25% of max (7.15/30)
t=1363-1402 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=643-735 power OFFLINE 92t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=850-932 power OFFLINE 82t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1164-1402 power OFFLINE until death/horizon | at onset: A0 Z1 move:success, A1 Z3 move
t=643 integrity first < 100 (98.80)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=71-1098 A0.C1 Z0>Z1 36t | gather x4 node7x4 ore 20u | >Z0 41t | process x4 | deposit x4 thermal [T 6.5->11.6] | idle 946t in 15 spans (long: t=86-132,t=136-218,t=222-299,t=303-352,t=356-437,t=471-540,t=602-690,t=701-767,t=784-849,t=850-1098) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=1099-1402 A0.C2 Z0>Z1 25t | gather x3 node7x3 ore 10u | >Z0 17t | idle 236t in 4 spans (long: t=1114-1189,t=1193-1286,t=1290-1331,t=1335-1362) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 7} mean_cycle=665t idle=1182t (84.3% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 4, 'gather': 8, 'process': 4, 'deposit': 4}
t=84-1123 A1.C1 Z0>Z3 23t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 | deposit x4 power [P 0.0->3.1] | idle 956t in 15 spans (long: t=95-187,t=191-251,t=255-332,t=336-404,t=408-496,t=508-642,t=653-734,t=735-867,t=932-973,t=974-1021,t=1047-1079,t=1080-1123) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=1124-1402 A1.C2 Z0>Z3 40t | gather x2 node10x2 cryo 5u | >Z0 ?t | idle 236t in 3 spans (long: t=1135-1265,t=1269-1303,t=1307-1379) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=658t idle=1192t (85.0% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=47 max=65 over 48 turns
t=0 E.2 STALE-basis dispatches: 20/39 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 0; failed among stale: 2; basis age p50=52 max=96 ticks). Per-dispatch flags are in the step list.
t=437 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=353); STALE basis t=353 showed gather in flight, ended ~t=356
t=643-735 E.4 integrity 100.0->85.1 over 4 steps (declining)
t=643 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=643 E.6 n_offline 0->1
t=735 E.7 power back ONLINE (offline since t=643)
t=735 E.8 n_offline 1->0
t=850-932 E.9 integrity 85.1->67.0 over 4 steps (declining)
t=850 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=850 E.11 n_offline 0->1
t=932 E.12 power back ONLINE (offline since t=850)
t=932 E.13 n_offline 1->0
t=1046 E.14 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1022); STALE basis t=1022 showed process in flight, ended ~t=1027
t=1164-1402 E.15 integrity 67.0->0.0 over 10 steps (declining)
t=1164 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1164 E.17 n_offline 0->1
t=1363 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1363 E.19 n_offline 1->2
t=1408 E.20 terminal_state -> terminal_loss
t=973-1402 TERMINAL SEGMENT (last 15 decision turns):
t=973 A1 deposit(target=0,slot=1) -> success +41t [T 8.62 P 4.31 B 9.25]
t=1021 A1 process(input_slot=3,station=0) -> started +47t [T 7.47 P 2.42 B 8.72]
t=1046 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +24t STALE(ended,age=24) [T 6.87 P 1.43 B 8.44]
t=1079 A1 deposit(target=0,slot=0) -> success +32t [T 6.08 P 3.14 B 8.08]
t=1098 A0 move_to(target_zone=1) -> pending +18t [T 5.62 P 2.39 B 7.87]
t=1123 A1 move_to(target_zone=3) -> pending +24t [T 5.02 P 1.40 B 7.59]
t=1164 A0 observe() -> ok +40t [T 4.06 P 0.00 B 7.15]
t=1189 A0 gather(resource_node=7) -> started +25t [T 3.44 P 0.00 B 6.86]
t=1238 A1 observe() -> ok +48t [T 2.29 P 0.00 B 6.33]
t=1265 A1 gather(resource_node=10) -> started +27t [T 1.62 P 0.00 B 6.02]
t=1286 A0 gather(resource_node=7) -> started +20t STALE(ended,age=96) [T 1.11 P 0.00 B 5.79]
t=1303 A1 gather(resource_node=10) -> started +16t STALE(ended,age=37) [T 0.70 P 0.00 B 5.60]
t=1331 A0 gather(resource_node=7) -> started +27t STALE(ended,age=44) [T 0.03 P 0.00 B 5.29]
t=1362 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 4.95]
t=1379 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=75) [T 0.00 P 0.00 B 4.77]
t=1079-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1079 A1 deposit(target=0,slot=0) -> success +32t [T 6.08 P 3.14 B 8.08]
t=1098 A0 move_to(target_zone=1) -> pending +18t [T 5.62 P 2.39 B 7.87]
t=1123 A1 move_to(target_zone=3) -> pending +24t [T 5.02 P 1.40 B 7.59]
t=1189 A0 gather(resource_node=7) -> started +25t [T 3.44 P 0.00 B 6.86]
t=1265 A1 gather(resource_node=10) -> started +27t [T 1.62 P 0.00 B 6.02]
t=1286 A0 gather(resource_node=7) -> started +20t STALE(ended,age=96) [T 1.11 P 0.00 B 5.79]
t=1303 A1 gather(resource_node=10) -> started +16t STALE(ended,age=37) [T 0.70 P 0.00 B 5.60]
t=1331 A0 gather(resource_node=7) -> started +27t STALE(ended,age=44) [T 0.03 P 0.00 B 5.29]
t=1362 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 4.95]
t=1379 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=75) [T 0.00 P 0.00 B 4.77]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:3
t=700-1050 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:6
t=1050-1400 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=17-42 longest consecutive observe run: 2 turns, 25 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=17 A0 observe() -> ok +16t [T 19.59 P 24.33 B 19.81]
t=42 A1 observe() -> ok +25t [T 18.99 P 23.35 B 19.54]
t=70 A0 move_to(target_zone=1) -> pending +28t [T 18.30 P 22.21 B 19.22]
t=83 A1 move_to(target_zone=3) -> pending +12t [T 17.98 P 21.69 B 19.07]
t=107 A0 observe() -> ok +23t [T 17.43 P 20.79 B 18.82]
t=132 A0 gather(resource_node=7) -> started +25t [T 16.81 P 19.77 B 18.53]
t=164 A1 observe() -> ok +31t [T 16.06 P 18.54 B 18.19]
t=187 A1 gather(resource_node=10) -> started +23t [T 15.49 P 17.60 B 17.92]
t=218 A0 gather(resource_node=7) -> started +30t STALE(ended,age=85) [T 14.74 P 16.38 B 17.58]
t=251 A1 gather(resource_node=10) -> started +32t STALE(ended,age=63) [T 13.95 P 15.08 B 17.22]
t=299 A0 gather(resource_node=7) -> started +47t STALE(ended,age=80) [T 12.80 P 13.19 B 16.69]
t=332 A1 gather(resource_node=10) -> started +32t STALE(ended,age=80) [T 12.01 P 11.89 B 16.32]
t=352 A0 gather(resource_node=7) -> started +19t STALE(ended,age=52) [T 11.53 P 11.11 B 16.10]
t=404 A1 gather(resource_node=10) -> started +51t STALE(ended,age=71) [T 10.28 P 9.06 B 15.53]
t=437 A0 gather(resource_node=7) -> failed_precondition valid=false +32t STALE(ended,age=84) [T 9.49 P 7.76 B 15.16]
t=455 A0 move_to(target_zone=0) -> pending +17t [T 9.06 P 7.05 B 14.97]
t=496 A1 move_to(target_zone=0) -> pending +40t STALE(ended,age=91) [T 8.07 P 5.44 B 14.51]
t=519 A0 observe() -> ok +22t [T 7.54 P 4.57 B 14.27]
t=540 A0 process(input_slot=0,station=0) -> started +21t [T 7.02 P 3.71 B 14.03]
t=561 A0 process(input_slot=1,station=0) -> started +20t STALE(ended,age=20) [T 6.51 P 2.88 B 13.80]
t=576 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 9.15 P 2.29 B 13.63]
t=601 A0 deposit(target=0,slot=1) -> success +24t [T 11.55 P 1.31 B 13.35]
t=620 A1 observe() -> ok +18t [T 11.12 P 0.60 B 13.16]
t=642 A1 process(input_slot=0,station=0) -> started +22t [T 10.57 P 0.00 B 12.90]
t=690 A0 process(input_slot=2,station=0) -> started +47t [T 9.42 P 0.00 B 12.37]
t=713 A1 observe() -> ok +22t [T 8.89 P 0.00 B 12.13]
t=734 A1 deposit(target=0,slot=0) -> success +21t [T 8.36 P 2.96 B 11.89]
t=767 A0 process(input_slot=3,station=0) -> started +32t STALE(ended,age=76) [T 7.57 P 1.66 B 11.52]
t=783 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=15) [T 10.18 P 1.03 B 11.34]
t=849 A0 deposit(target=0,slot=1) -> success +65t [T 11.60 P 0.00 B 10.62]
t=867 A1 process(input_slot=1,station=0) -> started +17t [T 11.17 P 0.00 B 10.42]
t=896 A1 process(input_slot=2,station=0) -> started +28t STALE(ended,age=28) [T 10.47 P 0.00 B 10.10]
t=931 A1 deposit(target=0,slot=0) -> success +34t STALE(ended,age=34) [T 9.63 P 2.96 B 9.71]
t=973 A1 deposit(target=0,slot=1) -> success +41t [T 8.62 P 4.31 B 9.25]
t=1021 A1 process(input_slot=3,station=0) -> started +47t [T 7.47 P 2.42 B 8.72]
t=1046 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +24t STALE(ended,age=24) [T 6.87 P 1.43 B 8.44]
t=1079 A1 deposit(target=0,slot=0) -> success +32t [T 6.08 P 3.14 B 8.08]
t=1098 A0 move_to(target_zone=1) -> pending +18t [T 5.62 P 2.39 B 7.87]
t=1123 A1 move_to(target_zone=3) -> pending +24t [T 5.02 P 1.40 B 7.59]
t=1164 A0 observe() -> ok +40t [T 4.06 P 0.00 B 7.15]
t=1189 A0 gather(resource_node=7) -> started +25t [T 3.44 P 0.00 B 6.86]
t=1238 A1 observe() -> ok +48t [T 2.29 P 0.00 B 6.33]
t=1265 A1 gather(resource_node=10) -> started +27t [T 1.62 P 0.00 B 6.02]
t=1286 A0 gather(resource_node=7) -> started +20t STALE(ended,age=96) [T 1.11 P 0.00 B 5.79]
t=1303 A1 gather(resource_node=10) -> started +16t STALE(ended,age=37) [T 0.70 P 0.00 B 5.60]
t=1331 A0 gather(resource_node=7) -> started +27t STALE(ended,age=44) [T 0.03 P 0.00 B 5.29]
t=1362 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 4.95]
t=1379 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=75) [T 0.00 P 0.00 B 4.77]
