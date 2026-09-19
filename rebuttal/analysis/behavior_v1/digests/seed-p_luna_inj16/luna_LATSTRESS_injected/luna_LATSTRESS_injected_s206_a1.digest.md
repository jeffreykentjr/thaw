## H. HEADER
t=0-1514 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s206_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=206
t=0-1514 outcome=loss survival=1514/3500 realized_gap=33.47 cv=0.47 turns: decision=60 dispatch=42 dispatch_all=42 observe=16 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1514 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.085 censored=False infra_excluded=False
t=0-1514 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1514 digest_version=1.1 est_tokens=3127 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=332 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=676 20% T=9.8/30 P=1.9/30 B=12.5/30 I=98.0
t=1048 30% T=6.8/30 P=0.3/30 B=8.4/30 I=82.4
t=1386 40% T=1.7/30 P=0.0/30(OFF) B=4.7/30 I=44.3
t=1048 thermal first < 25% of max (6.85/30)
t=1220 thermal first < 10% of max (2.72/30)
t=452 power first < 25% of max (7.21/30)
t=581 power first < 10% of max (2.13/30)
t=1146 biofilter first < 25% of max (7.35/30)
t=1470-1514 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 move:success
t=742-808 power OFFLINE 66t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1065-1173 power OFFLINE 108t | at onset: A0 Z1 move, A1 Z3 gather:started
t=1260-1514 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 deposit
t=649 integrity first < 100 (98.05)
t=1514 integrity floor 0.00
t=1514 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=56-1047 A0.C1 Z0>Z1 23t | gather x4 node7x4 ore 20u | >Z0 23t | process x4 | deposit x4 thermal [T 7.6->14.7] | idle 915t in 15 spans (long: t=71-98,t=102-143,t=147-190,t=194-253,t=257-309,t=310-351,t=367-427,t=433-514,t=535-580,t=606-675,t=720-1047) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=1048-1514 A0.C2 Z0>Z1 17t | gather x1 node7 ore | >Z0 19t | process x1 | deposit x1 thermal [T 0.5->3.0] | idle 238t in 4 spans (long: t=1063-1219,t=1290-1332) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=0-1514 A0 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'thermal': 5} mean_cycle=728t idle=1153t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 6, 'process': 5, 'deposit': 5}
t=79-999 A1.C1 Z0>Z3 20t | gather x4 node10x4 cryo 20u | >Z0 23t | process x4 | deposit x4 power [P 0.5->3.0] | idle 847t in 15 spans (long: t=90-120,t=124-164,t=168-213,t=217-274,t=278-331,t=332-374,t=386-484,t=490-648,t=649-741,t=752-807,t=835-862,t=863-894,t=900-980) | turns: 14 dispatch, 5 observe, 0 clock, 1 fail
t=1000-1358 A1.C2 Z0>Z3 48t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 319t in 5 spans (long: t=1011-1064,t=1094-1119,t=1130-1172,t=1173-1358) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1359-1514 A1.C3 Z0>Z3 27t | gather x1 node10 cryo | >Z0 40t | process x1 | idle 108t in 3 spans (long: t=1370-1407,t=1441-1494) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1514 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=478t idle=1274t (84.1% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=35 max=48 over 60 turns
t=0 E.2 STALE-basis dispatches: 18/44 dispatch turns (basis action already ended: 15; arrival bets while basis showed en route: 3; failed among stale: 2; basis age p50=43 max=86 ticks). Per-dispatch flags are in the step list.
t=309 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=254); STALE basis t=254 showed gather in flight, ended ~t=257
t=331 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=275); STALE basis t=275 showed gather in flight, ended ~t=278
t=649 E.5 integrity 100.0->98.0 over 1 steps (declining)
t=742-808 E.6 integrity 98.0->85.6 over 3 steps (declining)
t=742 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=742 E.8 n_offline 0->1
t=808 E.9 power back ONLINE (offline since t=742)
t=808 E.10 n_offline 1->0
t=981 E.11 integrity 85.6->82.4 over 1 steps (declining)
t=1065-1173 E.12 integrity 82.4->65.0 over 6 steps (declining)
t=1065 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z3 gather:started
t=1065 E.14 n_offline 0->1
t=1173 E.15 power back ONLINE (offline since t=1065)
t=1173 E.16 n_offline 1->0
t=1260-1514 E.17 integrity 65.0->0.0 over 12 steps (declining)
t=1260 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=1260 E.19 n_offline 0->1
t=1470 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=1470 E.21 n_offline 1->2
t=1515 E.22 terminal_state -> terminal_loss
t=1172-1514 TERMINAL SEGMENT (last 15 decision turns):
t=1172 A1 deposit(target=0,slot=1) -> success +26t [T 3.85 P 2.96 B 7.05]
t=1199 A0 observe() -> ok +26t [T 3.22 P 1.94 B 6.76]
t=1219 A0 gather(resource_node=7) -> started +20t [T 2.72 P 1.11 B 6.53]
t=1240 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 2.22 P 0.28 B 6.30]
t=1260 A0 observe() -> ok +19t [T 1.76 P 0.00 B 6.09]
t=1279 A0 process(input_slot=0,station=0) -> started +19t [T 1.28 P 0.00 B 5.87]
t=1297 A0 observe() -> ok +17t [T 0.87 P 0.00 B 5.68]
t=1314 A0 observe() -> ok +17t [T 0.46 P 0.00 B 5.49]
t=1332 A0 deposit(target=0,slot=1) -> success +18t [T 3.01 P 0.00 B 5.28]
t=1358 A1 move_to(target_zone=3) -> pending +25t [T 2.38 P 0.00 B 5.00]
t=1386 A1 observe() -> ok +27t [T 1.74 P 0.00 B 4.70]
t=1407 A1 gather(resource_node=10) -> started +21t [T 1.21 P 0.00 B 4.46]
t=1429 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.68 P 0.00 B 4.21]
t=1470 A1 observe() -> ok +40t [T 0.00 P 0.00 B 3.77]
t=1494 A1 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 3.50]
t=1119-1514 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1119 A1 process(input_slot=0,station=0) -> started +19t [T 5.12 P 0.00 B 7.64]
t=1172 A1 deposit(target=0,slot=1) -> success +26t [T 3.85 P 2.96 B 7.05]
t=1219 A0 gather(resource_node=7) -> started +20t [T 2.72 P 1.11 B 6.53]
t=1240 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 2.22 P 0.28 B 6.30]
t=1279 A0 process(input_slot=0,station=0) -> started +19t [T 1.28 P 0.00 B 5.87]
t=1332 A0 deposit(target=0,slot=1) -> success +18t [T 3.01 P 0.00 B 5.28]
t=1358 A1 move_to(target_zone=3) -> pending +25t [T 2.38 P 0.00 B 5.00]
t=1407 A1 gather(resource_node=10) -> started +21t [T 1.21 P 0.00 B 4.46]
t=1429 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.68 P 0.00 B 4.21]
t=1494 A1 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 3.50]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:5
t=350-700 dispatch=10 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:3
t=700-1050 dispatch=10 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:7
t=1050-1400 dispatch=9 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:5
t=1400-1750 dispatch=3 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:3
t=14-31 longest consecutive observe run: 2 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=31 A1 observe() -> ok +17t [T 19.26 P 23.78 B 19.66]
t=55 A0 move_to(target_zone=1) -> pending +24t [T 18.66 P 22.80 B 19.38]
t=78 A1 move_to(target_zone=3) -> pending +22t [T 18.10 P 21.89 B 19.13]
t=98 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=42) [T 17.62 P 21.10 B 18.91]
t=120 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=41) [T 17.10 P 20.24 B 18.66]
t=143 A0 gather(resource_node=7) -> started +22t STALE(ended,age=44) [T 16.54 P 19.33 B 18.41]
t=164 A1 gather(resource_node=10) -> started +20t STALE(ended,age=43) [T 16.04 P 18.51 B 18.18]
t=190 A0 gather(resource_node=7) -> started +25t STALE(ended,age=46) [T 15.42 P 17.48 B 17.89]
t=213 A1 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 14.86 P 16.58 B 17.64]
t=253 A0 gather(resource_node=7) -> started +39t STALE(ended,age=62) [T 13.90 P 15.00 B 17.20]
t=274 A1 gather(resource_node=10) -> started +20t STALE(ended,age=60) [T 13.40 P 14.18 B 16.96]
t=309 A0 gather(resource_node=7) -> failed_precondition valid=false +34t STALE(ended,age=55) [T 12.56 P 12.80 B 16.58]
t=331 A1 gather(resource_node=10) -> failed_precondition valid=false +21t STALE(ended,age=56) [T 12.03 P 11.93 B 16.33]
t=351 A0 move_to(target_zone=0) -> pending +19t [T 11.55 P 11.15 B 16.11]
t=374 A1 move_to(target_zone=0) -> pending +22t [T 11.00 P 10.24 B 15.86]
t=398 A0 observe() -> ok +23t [T 10.45 P 9.33 B 15.61]
t=427 A0 process(input_slot=0,station=0) -> started +29t [T 9.73 P 8.15 B 15.27]
t=452 A1 observe() -> ok +24t [T 9.15 P 7.21 B 15.01]
t=484 A1 process(input_slot=0,station=0) -> started +32t [T 8.36 P 5.91 B 14.65]
t=514 A0 process(input_slot=1,station=0) -> started +29t STALE(ended,age=86) [T 7.64 P 4.73 B 14.31]
t=534 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 10.16 P 3.94 B 14.09]
t=580 A0 process(input_slot=2,station=0) -> started +45t [T 9.06 P 2.13 B 13.59]
t=605 A0 deposit(target=0,slot=1) -> success +24t STALE(ended,age=24) [T 11.46 P 1.15 B 13.31]
t=623 A1 observe() -> ok +17t [T 11.05 P 0.48 B 13.12]
t=648 A1 deposit(target=0,slot=0) -> success +25t [T 10.42 P 2.96 B 12.84]
t=675 A0 process(input_slot=3,station=0) -> started +26t [T 9.78 P 1.90 B 12.54]
t=700 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=24) [T 12.18 P 0.91 B 12.26]
t=719 A0 deposit(target=0,slot=1) -> success +18t [T 14.72 P 0.17 B 12.05]
t=741 A1 process(input_slot=1,station=0) -> started +21t [T 14.19 P 0.00 B 11.81]
t=777 A1 observe() -> ok +35t [T 13.35 P 0.00 B 11.42]
t=807 A1 deposit(target=0,slot=0) -> success +30t [T 12.61 P 2.96 B 11.08]
t=829 A1 process(input_slot=2,station=0) -> started +21t [T 12.08 P 2.09 B 10.84]
t=848 A1 observe() -> ok +18t [T 11.65 P 1.39 B 10.64]
t=862 A1 deposit(target=0,slot=0) -> success +14t [T 11.29 P 3.80 B 10.47]
t=894 A1 process(input_slot=3,station=0) -> started +31t [T 10.52 P 2.54 B 10.12]
t=943 A1 observe() -> ok +48t [T 9.37 P 0.65 B 9.59]
t=980 A1 deposit(target=0,slot=0) -> success +37t [T 8.46 P 2.96 B 9.17]
t=999 A1 move_to(target_zone=3) -> pending +18t [T 8.00 P 2.21 B 8.96]
t=1047 A0 move_to(target_zone=1) -> pending +47t [T 6.85 P 0.32 B 8.43]
t=1064 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=64) [T 6.44 P 0.00 B 8.24]
t=1082 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 6.01 P 0.00 B 8.04]
t=1100 A1 observe() -> ok +17t [T 5.60 P 0.00 B 7.86]
t=1119 A1 process(input_slot=0,station=0) -> started +19t [T 5.12 P 0.00 B 7.64]
t=1146 A1 observe() -> ok +26t [T 4.50 P 0.00 B 7.35]
t=1172 A1 deposit(target=0,slot=1) -> success +26t [T 3.85 P 2.96 B 7.05]
t=1199 A0 observe() -> ok +26t [T 3.22 P 1.94 B 6.76]
t=1219 A0 gather(resource_node=7) -> started +20t [T 2.72 P 1.11 B 6.53]
t=1240 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 2.22 P 0.28 B 6.30]
t=1260 A0 observe() -> ok +19t [T 1.76 P 0.00 B 6.09]
t=1279 A0 process(input_slot=0,station=0) -> started +19t [T 1.28 P 0.00 B 5.87]
t=1297 A0 observe() -> ok +17t [T 0.87 P 0.00 B 5.68]
t=1314 A0 observe() -> ok +17t [T 0.46 P 0.00 B 5.49]
t=1332 A0 deposit(target=0,slot=1) -> success +18t [T 3.01 P 0.00 B 5.28]
t=1358 A1 move_to(target_zone=3) -> pending +25t [T 2.38 P 0.00 B 5.00]
t=1386 A1 observe() -> ok +27t [T 1.74 P 0.00 B 4.70]
t=1407 A1 gather(resource_node=10) -> started +21t [T 1.21 P 0.00 B 4.46]
t=1429 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.68 P 0.00 B 4.21]
t=1470 A1 observe() -> ok +40t [T 0.00 P 0.00 B 3.77]
t=1494 A1 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 3.50]
