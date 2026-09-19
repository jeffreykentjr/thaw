## H. HEADER
t=0-1270 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s210_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=210
t=0-1270 outcome=loss survival=1270/3500 realized_gap=48.75 cv=0.48 turns: decision=44 dispatch=25 dispatch_all=25 observe=19 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1270 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.052 censored=False infra_excluded=False
t=0-1270 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1270 digest_version=1.1 est_tokens=2399 compressed=none warnings=0

## M. BUFFER MILESTONES
t=36 0% T=19.1/30 P=23.6/30 B=19.6/30 I=100.0
t=320 10% T=12.3/30 P=12.4/30 B=16.5/30 I=100.0
t=677 20% T=9.8/30 P=0.0/30(OFF) B=12.5/30 I=93.7
t=1026 30% T=4.4/30 P=0.0/30(OFF) B=8.7/30 I=64.1
t=801 thermal first < 25% of max (6.78/30)
t=1097 thermal first < 10% of max (2.67/30)
t=450 power first < 25% of max (7.29/30)
t=580 power first < 10% of max (2.17/30)
t=1175 biofilter first < 25% of max (7.03/30)
t=1215-1270 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=655-719 power OFFLINE 64t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=801-835 power OFFLINE 34t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=929-1270 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=655 integrity first < 100 (97.00)
t=1270 integrity floor 0.00
t=1270 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=75-955 A0.C1 Z0>Z1 36t | gather x3 node7x3 ore 15u | >Z0 22t | process x3 | deposit x3 thermal [T 8.6->6.7] | idle 816t in 11 spans (long: t=90-130,t=134-184,t=188-296,t=300-360,t=376-449,t=455-520,t=550-606,t=607-862,t=868-928,t=929-955) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=956-1270 A0.C2 Z0>Z1 20t | gather x1 node8 xeno 5u | >Z0 30t | idle 239t in 2 spans (long: t=971-1025,t=1029-1214) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1270 A0 SUMMARY cycles=2 slots/trip={1: 1, 3: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=597t idle=1055t (83.1% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 4, 'process': 3, 'deposit': 3}
t=88-975 A1.C1 Z0>Z3 23t | gather x2 node10x2 cryo 10u | >Z0 20t | process x2 | deposit x2 power [P 0.0->3.0] | idle 837t in 8 spans (long: t=99-145,t=149-237,t=241-408,t=420-654,t=665-718,t=719-745,t=751-834,t=835-975) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=976-1270 A1.C2 Z0>Z3 27t | gather x1 node10 cryo 5u | >Z0 ?t | idle 253t in 2 spans (long: t=987-1123,t=1127-1244) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1270 A1 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=590t idle=1090t (85.8% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 3, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=41 max=55 over 44 turns
t=0 E.2 STALE-basis dispatches: 1/25 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=57 max=57 ticks). Per-dispatch flags are in the step list.
t=655-719 E.3 integrity 100.0->87.5 over 3 steps (declining)
t=655 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=655 E.5 n_offline 0->1
t=719 E.6 power back ONLINE (offline since t=655)
t=719 E.7 n_offline 1->0
t=801-835 E.8 integrity 87.5->81.5 over 2 steps (declining)
t=801 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=801 E.10 n_offline 0->1
t=835 E.11 power back ONLINE (offline since t=801)
t=835 E.12 n_offline 1->0
t=929-1270 E.13 integrity 81.5->0.0 over 12 steps (declining)
t=929 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=929 E.15 n_offline 0->1
t=1215 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1215 E.17 n_offline 1->2
t=1275 E.18 terminal_state -> terminal_loss
t=801-1270 TERMINAL SEGMENT (last 15 decision turns):
t=801 A1 observe() -> ok +55t [T 6.78 P 0.00 B 11.16]
t=834 A1 deposit(target=0,slot=0) -> success +33t [T 5.96 P 2.96 B 10.78]
t=862 A0 process(input_slot=2,station=0) -> started +27t [T 5.29 P 1.86 B 10.47]
t=901 A0 observe() -> ok +38t [T 4.38 P 0.36 B 10.05]
t=928 A0 deposit(target=0,slot=0) -> success +27t [T 6.70 P 0.00 B 9.74]
t=955 A0 move_to(target_zone=1) -> pending +26t [T 6.06 P 0.00 B 9.45]
t=975 A1 move_to(target_zone=3) -> pending +19t [T 5.58 P 0.00 B 9.23]
t=1003 A0 observe() -> ok +27t [T 4.93 P 0.00 B 8.93]
t=1025 A0 gather(resource_node=8) -> started +22t [T 4.38 P 0.00 B 8.67]
t=1073 A0 observe() -> ok +47t [T 3.25 P 0.00 B 8.15]
t=1097 A1 observe() -> ok +24t [T 2.67 P 0.00 B 7.89]
t=1123 A1 gather(resource_node=10) -> started +26t [T 2.02 P 0.00 B 7.59]
t=1175 A1 observe() -> ok +51t [T 0.80 P 0.00 B 7.03]
t=1214 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.59]
t=1244 A1 move_to(target_zone=0) -> pending +29t [T 0.00 P 0.00 B 6.26]
t=745-1270 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=745 A1 process(input_slot=1,station=0) -> started +26t [T 8.10 P 1.90 B 11.76]
t=834 A1 deposit(target=0,slot=0) -> success +33t [T 5.96 P 2.96 B 10.78]
t=862 A0 process(input_slot=2,station=0) -> started +27t [T 5.29 P 1.86 B 10.47]
t=928 A0 deposit(target=0,slot=0) -> success +27t [T 6.70 P 0.00 B 9.74]
t=955 A0 move_to(target_zone=1) -> pending +26t [T 6.06 P 0.00 B 9.45]
t=975 A1 move_to(target_zone=3) -> pending +19t [T 5.58 P 0.00 B 9.23]
t=1025 A0 gather(resource_node=8) -> started +22t [T 4.38 P 0.00 B 8.67]
t=1123 A1 gather(resource_node=10) -> started +26t [T 2.02 P 0.00 B 7.59]
t=1214 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.59]
t=1244 A1 move_to(target_zone=0) -> pending +29t [T 0.00 P 0.00 B 6.26]

## C. CONTROLLER TURN USE
t=0-350 dispatch=7 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=350-700 dispatch=7 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:2
t=700-1050 dispatch=8 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=3 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=36-49 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=36 A0 observe() -> ok +35t [T 19.14 P 23.58 B 19.60]
t=49 A1 observe() -> ok +13t [T 18.82 P 23.07 B 19.46]
t=74 A0 move_to(target_zone=1) -> pending +25t [T 18.20 P 22.05 B 19.17]
t=87 A1 move_to(target_zone=3) -> pending +12t [T 17.89 P 21.54 B 19.03]
t=111 A0 observe() -> ok +23t [T 17.34 P 20.63 B 18.77]
t=130 A0 gather(resource_node=7) -> started +19t [T 16.86 P 19.84 B 18.55]
t=145 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=57) [T 16.50 P 19.25 B 18.39]
t=167 A0 observe() -> ok +21t [T 15.99 P 18.43 B 18.16]
t=184 A0 gather(resource_node=7) -> started +17t [T 15.56 P 17.72 B 17.96]
t=214 A1 observe() -> ok +29t [T 14.86 P 16.58 B 17.64]
t=237 A1 gather(resource_node=10) -> started +23t [T 14.29 P 15.63 B 17.37]
t=265 A0 observe() -> ok +27t [T 13.64 P 14.57 B 17.07]
t=296 A0 gather(resource_node=7) -> started +31t [T 12.87 P 13.31 B 16.72]
t=320 A0 observe() -> ok +23t [T 12.32 P 12.40 B 16.47]
t=360 A0 move_to(target_zone=0) -> pending +40t [T 11.34 P 10.79 B 16.01]
t=383 A1 observe() -> ok +22t [T 10.81 P 9.93 B 15.77]
t=408 A1 move_to(target_zone=0) -> pending +25t [T 10.18 P 8.90 B 15.48]
t=429 A0 observe() -> ok +20t [T 9.70 P 8.11 B 15.26]
t=449 A0 process(input_slot=0,station=0) -> started +20t [T 9.20 P 7.29 B 15.03]
t=474 A0 observe() -> ok +24t [T 8.62 P 6.34 B 14.77]
t=520 A0 deposit(target=0,slot=3) -> success +46t [T 10.50 P 4.49 B 14.25]
t=544 A0 process(input_slot=1,station=0) -> started +23t [T 9.92 P 3.55 B 13.98]
t=580 A0 observe() -> ok +35t [T 9.08 P 2.17 B 13.60]
t=606 A0 deposit(target=0,slot=0) -> success +26t [T 11.43 P 1.11 B 13.30]
t=630 A1 observe() -> ok +23t [T 10.88 P 0.20 B 13.04]
t=654 A1 process(input_slot=0,station=0) -> started +24t [T 10.28 P 0.00 B 12.77]
t=677 A1 observe() -> ok +22t [T 9.75 P 0.00 B 12.53]
t=718 A1 deposit(target=0,slot=2) -> success +41t [T 8.74 P 2.96 B 12.06]
t=745 A1 process(input_slot=1,station=0) -> started +26t [T 8.10 P 1.90 B 11.76]
t=801 A1 observe() -> ok +55t [T 6.78 P 0.00 B 11.16]
t=834 A1 deposit(target=0,slot=0) -> success +33t [T 5.96 P 2.96 B 10.78]
t=862 A0 process(input_slot=2,station=0) -> started +27t [T 5.29 P 1.86 B 10.47]
t=901 A0 observe() -> ok +38t [T 4.38 P 0.36 B 10.05]
t=928 A0 deposit(target=0,slot=0) -> success +27t [T 6.70 P 0.00 B 9.74]
t=955 A0 move_to(target_zone=1) -> pending +26t [T 6.06 P 0.00 B 9.45]
t=975 A1 move_to(target_zone=3) -> pending +19t [T 5.58 P 0.00 B 9.23]
t=1003 A0 observe() -> ok +27t [T 4.93 P 0.00 B 8.93]
t=1025 A0 gather(resource_node=8) -> started +22t [T 4.38 P 0.00 B 8.67]
t=1073 A0 observe() -> ok +47t [T 3.25 P 0.00 B 8.15]
t=1097 A1 observe() -> ok +24t [T 2.67 P 0.00 B 7.89]
t=1123 A1 gather(resource_node=10) -> started +26t [T 2.02 P 0.00 B 7.59]
t=1175 A1 observe() -> ok +51t [T 0.80 P 0.00 B 7.03]
t=1214 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.59]
t=1244 A1 move_to(target_zone=0) -> pending +29t [T 0.00 P 0.00 B 6.26]
