## H. HEADER
t=0-1313 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s214_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=214
t=0-1313 outcome=loss survival=1313/3500 realized_gap=31.40 cv=0.75 turns: decision=70 dispatch=41 dispatch_all=41 observe=29 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1313 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.109 censored=False infra_excluded=False
t=0-1313 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1313 digest_version=1.1 est_tokens=3094 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=338 10% T=17.9/30 P=14.7/30 B=16.3/30 I=100.0
t=681 20% T=12.7/30 P=4.2/30 B=12.5/30 I=100.0
t=1049 30% T=3.8/30 P=0.0/30(OFF) B=10.4/30 I=72.1
t=919 thermal first < 25% of max (6.94/30)
t=1101 thermal first < 10% of max (2.58/30)
t=640 power first < 25% of max (5.81/30)
t=721 power first < 10% of max (2.62/30)
t=1313 biofilter first < 25% of max (7.43/30)
t=1229-1313 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=805-834 power OFFLINE 29t | at onset: A0 Z0 process, A1 Z0 process:started
t=919-1144 power OFFLINE 225t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z3 move
t=1229-1313 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=805 integrity first < 100 (97.30)
t=1313 integrity floor 0.00
t=1313 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=28-421 A0.C1 Z0>Z1 19t | gather x3 node7x3 ore 10u | >Z0 23t | process x3 | deposit x3 thermal [T 14.3->19.9] | idle 329t in 11 spans (long: t=69-100,t=104-141,t=203-253,t=272-325,t=343-380,t=381-421) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=422-918 A0.C2 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 462t in 5 spans (long: t=433-517,t=521-703,t=715-755,t=761-833,t=834-918) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=919-1166 A0.C3 Z0>Z3 18t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 208t in 5 spans (long: t=930-1008,t=1012-1048,t=1060-1100,t=1111-1143) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1167-1313 A0.C4 Z0>Z1 20t | gather x1 node7 ore | >Z0 27t | idle 97t in 2 spans (long: t=1182-1228,t=1232-1283) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1313 A0 SUMMARY cycles=4 slots/trip={1: 3, 3: 1} lane_mix={'thermal': 4, 'power': 2} mean_cycle=320t idle=1096t (83.5% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 8, 'gather': 6, 'process': 5, 'deposit': 5}
t=35-440 A1.C1 Z0>Z3 12t | gather x2 node10x2 cryo 10u | >Z0 10t | process x2 | deposit x2 power [P 13.8->15.0] | idle 360t in 8 spans (long: t=46-75,t=79-121,t=125-176,t=188-220,t=226-300,t=301-351,t=357-406,t=407-440) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=441-892 A1.C2 Z0>Z1 28t | gather x1 node8 xeno | >Z0 16t | process x1 | deposit x1 biofilter [B 10.6->12.4] | idle 404t in 5 spans (long: t=456-666,t=670-720,t=736-804,t=815-869) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=893-1186 A1.C3 Z0>Z3 26t | gather x1 node10 cryo | >Z0 20t | idle 266t in 3 spans (long: t=904-959,t=963-1028,t=1040-1186) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=1187-1313 A1.C4 Z0>Z1 21t | ABORTED no gather | turns: 1 dispatch, 2 observe, 0 clock, 0 fail
t=0-1313 A1 SUMMARY cycles=4 slots/trip={0: 1, 1: 2, 2: 1} lane_mix={'power': 3, 'biofilter': 1} mean_cycle=319t idle=1030t (78.4% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 7, 'gather': 4, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=15 p90=27 max=122 over 70 turns
t=0 E.2 STALE-basis dispatches: 6/41 dispatch turns (basis action already ended: 6; arrival bets while basis showed en route: 0; failed among stale: 0; basis age p50=53 max=157 ticks). Per-dispatch flags are in the step list.
t=805-834 E.3 integrity 100.0->93.1 over 3 steps (declining)
t=805 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=805 E.5 n_offline 0->1
t=834 E.6 power back ONLINE (offline since t=805)
t=834 E.7 n_offline 1->0
t=919-1144 E.8 integrity 93.1->58.0 over 11 steps (declining)
t=919 E.9 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z3 move
t=919 E.10 n_offline 0->1
t=1144 E.11 power back ONLINE (offline since t=919)
t=1144 E.12 n_offline 1->0
t=1229-1313 E.13 integrity 58.0->0.0 over 5 steps (declining)
t=1229 E.14 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1229 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1229 E.16 n_offline 0->2
t=1320 E.17 terminal_state -> terminal_loss
t=981-1313 TERMINAL SEGMENT (last 15 decision turns):
t=981 A0 observe() -> ok +21t [T 5.46 P 0.00 B 11.17]
t=1008 A0 gather(resource_node=10) -> started +27t [T 4.78 P 0.00 B 10.86]
t=1028 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=68) [T 4.30 P 0.00 B 10.64]
t=1048 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 3.82 P 0.00 B 10.42]
t=1068 A0 observe() -> ok +19t [T 3.37 P 0.00 B 10.21]
t=1100 A0 process(input_slot=0,station=0) -> started +32t [T 2.58 P 0.00 B 9.85]
t=1123 A0 observe() -> ok +22t [T 2.05 P 0.00 B 9.60]
t=1143 A0 deposit(target=0,slot=1) -> success +20t [T 1.54 P 2.96 B 9.37]
t=1166 A0 move_to(target_zone=1) -> pending +22t [T 0.99 P 2.06 B 9.12]
t=1186 A1 move_to(target_zone=1) -> pending +19t STALE(ended,age=157) [T 0.51 P 1.27 B 8.90]
t=1208 A0 observe() -> ok +21t [T 0.01 P 0.44 B 8.66]
t=1228 A0 gather(resource_node=7) -> started +20t [T 0.00 P 0.00 B 8.43]
t=1261 A1 observe() -> ok +32t [T 0.00 P 0.00 B 8.08]
t=1283 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=54) [T 0.00 P 0.00 B 7.82]
t=1311 A1 observe() -> ok +27t [T 0.00 P 0.00 B 7.53]
t=959-1313 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=959 A1 gather(resource_node=10) -> started +22t [T 5.96 P 0.00 B 11.40]
t=1008 A0 gather(resource_node=10) -> started +27t [T 4.78 P 0.00 B 10.86]
t=1028 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=68) [T 4.30 P 0.00 B 10.64]
t=1048 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 3.82 P 0.00 B 10.42]
t=1100 A0 process(input_slot=0,station=0) -> started +32t [T 2.58 P 0.00 B 9.85]
t=1143 A0 deposit(target=0,slot=1) -> success +20t [T 1.54 P 2.96 B 9.37]
t=1166 A0 move_to(target_zone=1) -> pending +22t [T 0.99 P 2.06 B 9.12]
t=1186 A1 move_to(target_zone=1) -> pending +19t STALE(ended,age=157) [T 0.51 P 1.27 B 8.90]
t=1228 A0 gather(resource_node=7) -> started +20t [T 0.00 P 0.00 B 8.43]
t=1283 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=54) [T 0.00 P 0.00 B 7.82]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:6
t=350-700 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:4
t=700-1050 dispatch=12 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=1050-1400 dispatch=6 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:1
t=12-19 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=27 A0 move_to(target_zone=1) -> pending +8t [T 19.33 P 23.90 B 19.69]
t=34 A1 move_to(target_zone=3) -> pending +6t [T 19.16 P 23.62 B 19.61]
t=47 A0 observe() -> ok +12t [T 18.87 P 23.15 B 19.48]
t=57 A1 observe() -> ok +10t [T 18.63 P 22.76 B 19.37]
t=65 A0 gather(resource_node=7) -> started +8t [T 18.42 P 22.40 B 19.27]
t=75 A1 gather(resource_node=10) -> started +9t [T 18.18 P 22.01 B 19.16]
t=90 A0 observe() -> ok +14t [T 17.84 P 21.46 B 19.01]
t=100 A0 gather(resource_node=7) -> started +10t [T 17.58 P 21.02 B 18.88]
t=112 A1 observe() -> ok +11t [T 17.31 P 20.59 B 18.76]
t=121 A1 gather(resource_node=10) -> started +9t [T 17.07 P 20.20 B 18.65]
t=132 A0 observe() -> ok +10t [T 16.83 P 19.80 B 18.54]
t=141 A0 gather(resource_node=7) -> started +9t [T 16.59 P 19.41 B 18.43]
t=151 A1 observe() -> ok +9t [T 16.38 P 19.06 B 18.33]
t=163 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=21) [T 16.06 P 18.54 B 18.19]
t=176 A1 move_to(target_zone=0) -> pending +12t [T 15.75 P 18.03 B 18.05]
t=187 A0 observe() -> ok +10t [T 15.51 P 17.64 B 17.94]
t=197 A0 process(input_slot=0,station=0) -> started +10t [T 15.25 P 17.21 B 17.81]
t=210 A1 observe() -> ok +12t [T 14.96 P 16.73 B 17.68]
t=220 A1 process(input_slot=0,station=0) -> started +10t [T 14.70 P 16.30 B 17.56]
t=238 A0 observe() -> ok +17t [T 14.29 P 15.63 B 17.37]
t=253 A0 deposit(target=0,slot=3) -> success +15t [T 16.90 P 15.00 B 17.20]
t=266 A0 process(input_slot=1,station=0) -> started +12t [T 16.59 P 14.49 B 17.05]
t=284 A1 observe() -> ok +17t [T 16.18 P 13.82 B 16.86]
t=300 A1 deposit(target=0,slot=2) -> success +16t [T 15.78 P 16.15 B 16.68]
t=311 A0 observe() -> ok +10t [T 15.54 P 15.76 B 16.57]
t=325 A0 deposit(target=0,slot=0) -> success +14t [T 18.18 P 15.17 B 16.40]
t=337 A0 process(input_slot=2,station=0) -> started +11t [T 17.89 P 14.70 B 16.27]
t=351 A1 process(input_slot=1,station=0) -> started +13t [T 17.55 P 14.15 B 16.11]
t=369 A0 observe() -> ok +17t [T 17.14 P 13.48 B 15.93]
t=380 A0 deposit(target=0,slot=0) -> success +11t [T 19.86 P 13.00 B 15.79]
t=392 A1 observe() -> ok +11t [T 19.59 P 12.57 B 15.67]
t=406 A1 deposit(target=0,slot=0) -> success +14t [T 19.23 P 14.98 B 15.51]
t=421 A0 move_to(target_zone=3) -> pending +14t [T 18.87 P 14.39 B 15.34]
t=440 A1 move_to(target_zone=1) -> pending +18t [T 18.42 P 13.64 B 15.13]
t=469 A0 observe() -> ok +28t [T 17.74 P 12.54 B 14.82]
t=517 A0 gather(resource_node=10) -> started +48t [T 16.57 P 10.61 B 14.28]
t=640 A1 observe() -> ok +122t [T 13.64 P 5.81 B 12.93]
t=666 A1 gather(resource_node=8) -> started +26t [T 12.99 P 4.75 B 12.64]
t=681 A0 observe() -> ok +14t [T 12.66 P 4.20 B 12.48]
t=703 A0 move_to(target_zone=0) -> pending +22t [T 12.10 P 3.29 B 12.23]
t=720 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=53) [T 11.70 P 2.62 B 12.04]
t=737 A0 observe() -> ok +16t [T 11.31 P 1.99 B 11.86]
t=755 A0 process(input_slot=0,station=0) -> started +18t [T 10.86 P 1.24 B 11.65]
t=774 A1 observe() -> ok +18t [T 10.42 P 0.54 B 11.46]
t=804 A1 process(input_slot=0,station=0) -> started +30t [T 9.68 P 0.00 B 11.11]
t=819 A0 observe() -> ok +14t [T 9.34 P 0.00 B 10.96]
t=833 A0 deposit(target=0,slot=1) -> success +14t [T 8.98 P 2.96 B 10.79]
t=849 A1 observe() -> ok +15t [T 8.62 P 2.37 B 10.63]
t=869 A1 deposit(target=0,slot=1) -> success +20t [T 8.12 P 1.54 B 12.40]
t=892 A1 move_to(target_zone=3) -> pending +22t [T 7.57 P 0.64 B 12.14]
t=918 A0 move_to(target_zone=3) -> pending +25t [T 6.94 P 0.00 B 11.85]
t=937 A1 observe() -> ok +18t [T 6.51 P 0.00 B 11.66]
t=959 A1 gather(resource_node=10) -> started +22t [T 5.96 P 0.00 B 11.40]
t=981 A0 observe() -> ok +21t [T 5.46 P 0.00 B 11.17]
t=1008 A0 gather(resource_node=10) -> started +27t [T 4.78 P 0.00 B 10.86]
t=1028 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=68) [T 4.30 P 0.00 B 10.64]
t=1048 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=39) [T 3.82 P 0.00 B 10.42]
t=1068 A0 observe() -> ok +19t [T 3.37 P 0.00 B 10.21]
t=1100 A0 process(input_slot=0,station=0) -> started +32t [T 2.58 P 0.00 B 9.85]
t=1123 A0 observe() -> ok +22t [T 2.05 P 0.00 B 9.60]
t=1143 A0 deposit(target=0,slot=1) -> success +20t [T 1.54 P 2.96 B 9.37]
t=1166 A0 move_to(target_zone=1) -> pending +22t [T 0.99 P 2.06 B 9.12]
t=1186 A1 move_to(target_zone=1) -> pending +19t STALE(ended,age=157) [T 0.51 P 1.27 B 8.90]
t=1208 A0 observe() -> ok +21t [T 0.01 P 0.44 B 8.66]
t=1228 A0 gather(resource_node=7) -> started +20t [T 0.00 P 0.00 B 8.43]
t=1261 A1 observe() -> ok +32t [T 0.00 P 0.00 B 8.08]
t=1283 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=54) [T 0.00 P 0.00 B 7.82]
t=1311 A1 observe() -> ok +27t [T 0.00 P 0.00 B 7.53]
