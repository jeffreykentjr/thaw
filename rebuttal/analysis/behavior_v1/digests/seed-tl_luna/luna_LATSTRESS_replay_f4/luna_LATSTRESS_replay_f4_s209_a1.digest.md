## H. HEADER
t=0-1383 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s209_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=209
t=0-1383 outcome=loss survival=1383/3500 realized_gap=40.56 cv=0.51 turns: decision=55 dispatch=33 dispatch_all=33 observe=22 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1383 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.073 censored=False infra_excluded=False
t=0-1383 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1383 digest_version=1.1 est_tokens=2644 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=340 10% T=11.8/30 P=11.6/30 B=16.2/30 I=100.0
t=688 20% T=9.5/30 P=3.9/30 B=12.4/30 I=100.0
t=1050 30% T=3.8/30 P=0.0/30(OFF) B=8.4/30 I=60.5
t=797 thermal first < 25% of max (6.87/30)
t=969 thermal first < 10% of max (2.74/30)
t=461 power first < 25% of max (6.86/30)
t=562 power first < 10% of max (2.88/30)
t=1153 biofilter first < 25% of max (7.27/30)
t=1348-1383 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z3 move
t=797-1072 power OFFLINE 275t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1153-1383 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=797 integrity first < 100 (98.50)
t=1383 integrity floor 0.00
t=1383 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=78-687 A0.C1 Z0>Z1 17t | gather x2 node7x2 ore 10u | >Z0 16t | process x2 | deposit x2 thermal [T 10.6->13.3] | idle 556t in 8 spans (long: t=111-207,t=211-301,t=317-369,t=375-414,t=415-440,t=446-529,t=530-687) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=688-1201 A0.C2 Z0>Z1 18t | gather x2 node7x2 ore 10u | >Z0 21t | process x2 | deposit x2 thermal [T 2.2->4.3] | idle 455t in 8 spans (long: t=731-796,t=800-847,t=863-943,t=954-1017,t=1018-1103,t=1109-1152,t=1153-1201) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=1202-1383 A0.C3 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 ?t | idle 154t in 2 spans (long: t=1217-1290,t=1294-1375) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1383 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 2} lane_mix={'thermal': 5} mean_cycle=434t idle=1165t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 6, 'gather': 5, 'process': 4, 'deposit': 4}
t=95-705 A1.C1 Z0>Z3 13t | gather x2 node10x2 cryo 10u | >Z0 22t | process x2 | deposit x2 power [P 2.9->4.7] | idle 565t in 8 spans (long: t=130-240,t=244-317,t=329-485,t=491-599,t=630-667,t=668-705) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=706-1177 A1.C2 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 432t in 5 spans (long: t=717-745,t=749-891,t=903-968,t=979-1071,t=1072-1177) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1178-1383 A1.C3 Z0>Z3 24t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-1383 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=429t idle=997t (72.1% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 5, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=32 max=64 over 55 turns
t=0 E.2 STALE-basis dispatches: 5/33 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 5; failed among stale: 0; basis age p50=39 max=76 ticks). Per-dispatch flags are in the step list.
t=797-1072 E.3 integrity 100.0->57.4 over 12 steps (declining)
t=797 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=797 E.5 n_offline 0->1
t=1072 E.6 power back ONLINE (offline since t=797)
t=1072 E.7 n_offline 1->0
t=1153-1383 E.8 integrity 57.4->0.0 over 9 steps (declining)
t=1153 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1153 E.10 n_offline 0->1
t=1348 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 move
t=1348 E.12 n_offline 1->2
t=1386 E.13 terminal_state -> terminal_loss
t=968-1383 TERMINAL SEGMENT (last 15 decision turns):
t=968 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=76) [T 2.74 P 0.00 B 9.30]
t=990 A0 observe() -> ok +21t [T 2.24 P 0.00 B 9.07]
t=1017 A0 deposit(target=0,slot=2) -> success +27t [T 4.57 P 0.00 B 8.76]
t=1050 A1 observe() -> ok +32t [T 3.80 P 0.00 B 8.41]
t=1071 A1 deposit(target=0,slot=1) -> success +21t [T 3.27 P 2.96 B 8.17]
t=1103 A0 process(input_slot=1,station=0) -> started +31t [T 2.50 P 1.70 B 7.81]
t=1130 A0 observe() -> ok +26t [T 1.88 P 0.68 B 7.53]
t=1152 A0 deposit(target=0,slot=0) -> success +22t [T 4.33 P 0.00 B 7.27]
t=1177 A1 move_to(target_zone=3) -> pending +24t [T 3.73 P 0.00 B 7.00]
t=1201 A0 move_to(target_zone=1) -> pending +23t [T 3.15 P 0.00 B 6.73]
t=1226 A0 observe() -> ok +24t [T 2.58 P 0.00 B 6.47]
t=1290 A0 gather(resource_node=7) -> started +64t [T 1.02 P 0.00 B 5.75]
t=1319 A1 observe() -> ok +28t [T 0.34 P 0.00 B 5.44]
t=1348 A0 observe() -> ok +29t [T 0.00 P 0.00 B 5.12]
t=1375 A0 move_to(target_zone=0) -> pending +27t [T 0.00 P 0.00 B 4.81]
t=943-1383 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=943 A0 process(input_slot=0,station=0) -> started +25t [T 3.34 P 0.00 B 9.58]
t=968 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=76) [T 2.74 P 0.00 B 9.30]
t=1017 A0 deposit(target=0,slot=2) -> success +27t [T 4.57 P 0.00 B 8.76]
t=1071 A1 deposit(target=0,slot=1) -> success +21t [T 3.27 P 2.96 B 8.17]
t=1103 A0 process(input_slot=1,station=0) -> started +31t [T 2.50 P 1.70 B 7.81]
t=1152 A0 deposit(target=0,slot=0) -> success +22t [T 4.33 P 0.00 B 7.27]
t=1177 A1 move_to(target_zone=3) -> pending +24t [T 3.73 P 0.00 B 7.00]
t=1201 A0 move_to(target_zone=1) -> pending +23t [T 3.15 P 0.00 B 6.73]
t=1290 A0 gather(resource_node=7) -> started +64t [T 1.02 P 0.00 B 5.75]
t=1375 A0 move_to(target_zone=0) -> pending +27t [T 0.00 P 0.00 B 4.81]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=700-1050 dispatch=9 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:2
t=24-35 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=35 A1 observe() -> ok +11t [T 19.16 P 23.62 B 19.61]
t=77 A0 move_to(target_zone=1) -> pending +42t [T 18.13 P 21.93 B 19.14]
t=94 A1 move_to(target_zone=3) -> pending +16t [T 17.72 P 21.26 B 18.95]
t=107 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=29) [T 17.41 P 20.75 B 18.81]
t=126 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=31) [T 16.95 P 20.00 B 18.60]
t=151 A0 observe() -> ok +24t [T 16.38 P 19.06 B 18.33]
t=185 A1 observe() -> ok +34t [T 15.56 P 17.72 B 17.96]
t=207 A0 gather(resource_node=7) -> started +22t [T 15.01 P 16.81 B 17.70]
t=240 A1 gather(resource_node=10) -> started +32t [T 14.22 P 15.51 B 17.34]
t=267 A0 observe() -> ok +26t [T 13.59 P 14.49 B 17.05]
t=283 A1 observe() -> ok +16t [T 13.21 P 13.86 B 16.88]
t=301 A0 move_to(target_zone=0) -> pending +18t [T 12.75 P 13.11 B 16.67]
t=317 A1 move_to(target_zone=0) -> pending +15t [T 12.37 P 12.48 B 16.49]
t=340 A0 observe() -> ok +22t [T 11.84 P 11.62 B 16.25]
t=369 A0 process(input_slot=0,station=0) -> started +29t [T 11.12 P 10.44 B 15.92]
t=391 A0 observe() -> ok +21t [T 10.62 P 9.61 B 15.68]
t=414 A0 deposit(target=0,slot=2) -> success +23t [T 13.04 P 8.67 B 15.42]
t=440 A0 process(input_slot=1,station=0) -> started +25t [T 12.42 P 7.64 B 15.13]
t=461 A1 observe() -> ok +20t [T 11.94 P 6.86 B 14.91]
t=485 A1 process(input_slot=0,station=0) -> started +24t [T 11.34 P 5.87 B 14.63]
t=511 A0 observe() -> ok +25t [T 10.74 P 4.89 B 14.36]
t=529 A0 deposit(target=0,slot=0) -> success +18t [T 13.28 P 4.14 B 14.15]
t=562 A1 observe() -> ok +32t [T 12.51 P 2.88 B 13.80]
t=599 A1 deposit(target=0,slot=2) -> success +37t [T 11.60 P 4.38 B 13.38]
t=624 A1 process(input_slot=1,station=0) -> started +24t [T 11.00 P 3.40 B 13.10]
t=649 A1 observe() -> ok +24t [T 10.42 P 2.46 B 12.84]
t=667 A1 deposit(target=0,slot=0) -> success +18t [T 9.97 P 4.71 B 12.63]
t=687 A0 move_to(target_zone=1) -> pending +19t [T 9.49 P 3.92 B 12.40]
t=705 A1 move_to(target_zone=3) -> pending +17t [T 9.06 P 3.21 B 12.21]
t=727 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=39) [T 8.53 P 2.35 B 11.96]
t=745 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=39) [T 8.10 P 1.64 B 11.76]
t=767 A0 observe() -> ok +21t [T 7.59 P 0.81 B 11.53]
t=796 A0 gather(resource_node=7) -> started +29t [T 6.87 P 0.00 B 11.20]
t=823 A0 observe() -> ok +26t [T 6.25 P 0.00 B 10.91]
t=847 A0 move_to(target_zone=0) -> pending +24t [T 5.65 P 0.00 B 10.64]
t=869 A1 observe() -> ok +21t [T 5.14 P 0.00 B 10.41]
t=891 A1 move_to(target_zone=0) -> pending +22t [T 4.59 P 0.00 B 10.15]
t=918 A0 observe() -> ok +26t [T 3.97 P 0.00 B 9.87]
t=943 A0 process(input_slot=0,station=0) -> started +25t [T 3.34 P 0.00 B 9.58]
t=968 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=76) [T 2.74 P 0.00 B 9.30]
t=990 A0 observe() -> ok +21t [T 2.24 P 0.00 B 9.07]
t=1017 A0 deposit(target=0,slot=2) -> success +27t [T 4.57 P 0.00 B 8.76]
t=1050 A1 observe() -> ok +32t [T 3.80 P 0.00 B 8.41]
t=1071 A1 deposit(target=0,slot=1) -> success +21t [T 3.27 P 2.96 B 8.17]
t=1103 A0 process(input_slot=1,station=0) -> started +31t [T 2.50 P 1.70 B 7.81]
t=1130 A0 observe() -> ok +26t [T 1.88 P 0.68 B 7.53]
t=1152 A0 deposit(target=0,slot=0) -> success +22t [T 4.33 P 0.00 B 7.27]
t=1177 A1 move_to(target_zone=3) -> pending +24t [T 3.73 P 0.00 B 7.00]
t=1201 A0 move_to(target_zone=1) -> pending +23t [T 3.15 P 0.00 B 6.73]
t=1226 A0 observe() -> ok +24t [T 2.58 P 0.00 B 6.47]
t=1290 A0 gather(resource_node=7) -> started +64t [T 1.02 P 0.00 B 5.75]
t=1319 A1 observe() -> ok +28t [T 0.34 P 0.00 B 5.44]
t=1348 A0 observe() -> ok +29t [T 0.00 P 0.00 B 5.12]
t=1375 A0 move_to(target_zone=0) -> pending +27t [T 0.00 P 0.00 B 4.81]
