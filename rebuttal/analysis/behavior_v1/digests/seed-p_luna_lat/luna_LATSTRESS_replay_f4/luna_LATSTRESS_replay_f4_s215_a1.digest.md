## H. HEADER
t=0-1195 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s215_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=215
t=0-1195 outcome=loss survival=1195/3500 realized_gap=34.84 cv=0.32 turns: decision=58 dispatch=33 dispatch_all=33 observe=25 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1195 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.079 censored=False infra_excluded=False
t=0-1195 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1195 digest_version=1.1 est_tokens=2646 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=349 10% T=11.6/30 P=14.3/30 B=16.1/30 I=100.0
t=688 20% T=6.5/30 P=3.9/30 B=14.4/30 I=100.0
t=1039 30% T=1.1/30 P=0.0/30(OFF) B=12.5/30 I=73.6
t=524 thermal first < 25% of max (7.42/30)
t=979 thermal first < 10% of max (2.50/30)
t=617 power first < 25% of max (6.71/30)
t=726 power first < 10% of max (2.42/30)
t=1103-1195 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z3 gather:success
t=798-902 power OFFLINE 104t | at onset: A0 Z3 gather:success, A1 Z0 deposit
t=979-1195 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 process:success
t=798 integrity first < 100 (98.35)
t=1195 integrity floor 0.00
t=1195 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=50-706 A0.C1 Z0>Z3 15t | gather x2 node10x2 cryo 10u | >Z0 15t | process x2 | deposit x2 power [P 12.9->12.5] | idle 611t in 8 spans (long: t=85-129,t=133-196,t=208-250,t=256-324,t=354-469,t=470-706) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=707-1195 A0.C2 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 23t | process x1 | deposit x1 power [P 0.0->3.0] | idle 156t in 4 spans (long: t=718-778,t=782-818,t=830-864,t=875-901) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=0-1195 A0 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=572t idle=767t (64.2% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 4, 'gather': 3, 'process': 3, 'deposit': 3}
t=65-432 A1.C1 Z0>Z1 17t | gather x2 node8x2 xeno 5u | >Z0 21t | process x1 | deposit x1 biofilter [B 15.8->17.6] | idle 321t in 6 spans (long: t=99-163,t=167-211,t=227-287,t=293-401,t=402-432) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=433-1038 A1.C2 Z0>Z1 19t | gather x2 node7x2 ore 15u | >Z0 17t | process x3 | deposit x2 thermal [T 4.6->8.1] deposit x1 biofilter [B 11.2->12.8] | idle 545t in 10 spans (long: t=448-502,t=506-545,t=549-578,t=622-665,t=693-743,t=744-957,t=963-1012,t=1013-1038) | turns: 10 dispatch, 7 observe, 0 clock, 0 fail
t=1039-1195 A1.C3 Z0>Z3 25t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | idle 98t in 3 spans (long: t=1050-1082,t=1086-1122,t=1134-1164) | turns: 4 dispatch, 4 observe, 0 clock, 0 fail
t=0-1195 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 2} lane_mix={'biofilter': 2, 'thermal': 2, 'power': 1} mean_cycle=376t idle=964t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 6, 'gather': 5, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=18 p90=25 max=55 over 58 turns
t=0 E.2 STALE-basis dispatches: 3/33 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=31 max=47 ticks). Per-dispatch flags are in the step list.
t=798-902 E.3 integrity 100.0->82.9 over 6 steps (declining)
t=798 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:success, A1 Z0 deposit
t=798 E.5 n_offline 0->1
t=902 E.6 power back ONLINE (offline since t=798)
t=902 E.7 n_offline 1->0
t=979-1195 E.8 integrity 82.9->0.0 over 11 steps (declining)
t=979 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=979 E.10 n_offline 0->1
t=1103 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:success
t=1103 E.12 n_offline 1->2
t=1196 E.13 terminal_state -> terminal_loss
t=842-1195 TERMINAL SEGMENT (last 15 decision turns):
t=842 A0 observe() -> ok +23t [T 5.79 P 0.00 B 12.70]
t=864 A0 process(input_slot=0,station=0) -> started +22t [T 5.24 P 0.00 B 12.45]
t=884 A0 observe() -> ok +19t [T 4.78 P 0.00 B 12.24]
t=901 A0 deposit(target=0,slot=1) -> success +17t [T 4.35 P 2.96 B 12.04]
t=957 A1 process(input_slot=1,station=0) -> started +55t [T 3.01 P 0.76 B 11.42]
t=979 A1 observe() -> ok +21t [T 2.50 P 0.00 B 11.19]
t=1012 A1 deposit(target=0,slot=0) -> success +33t [T 1.69 P 0.00 B 12.82]
t=1038 A1 move_to(target_zone=3) -> pending +25t [T 1.06 P 0.00 B 12.53]
t=1064 A1 observe() -> ok +25t [T 0.46 P 0.00 B 12.25]
t=1082 A1 gather(resource_node=10) -> started +18t [T 0.01 P 0.00 B 12.04]
t=1103 A1 observe() -> ok +20t [T 0.00 P 0.00 B 11.82]
t=1122 A1 move_to(target_zone=0) -> pending +19t [T 0.00 P 0.00 B 11.60]
t=1142 A1 observe() -> ok +19t [T 0.00 P 0.00 B 11.39]
t=1164 A1 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 11.14]
t=1186 A1 observe() -> ok +21t [T 0.00 P 0.00 B 10.91]
t=778-1195 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=778 A0 gather(resource_node=10) -> started +18t [T 7.30 P 0.34 B 13.40]
t=818 A0 move_to(target_zone=0) -> pending +20t [T 6.34 P 0.00 B 12.96]
t=864 A0 process(input_slot=0,station=0) -> started +22t [T 5.24 P 0.00 B 12.45]
t=901 A0 deposit(target=0,slot=1) -> success +17t [T 4.35 P 2.96 B 12.04]
t=957 A1 process(input_slot=1,station=0) -> started +55t [T 3.01 P 0.76 B 11.42]
t=1012 A1 deposit(target=0,slot=0) -> success +33t [T 1.69 P 0.00 B 12.82]
t=1038 A1 move_to(target_zone=3) -> pending +25t [T 1.06 P 0.00 B 12.53]
t=1082 A1 gather(resource_node=10) -> started +18t [T 0.01 P 0.00 B 12.04]
t=1122 A1 move_to(target_zone=0) -> pending +19t [T 0.00 P 0.00 B 11.60]
t=1164 A1 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 11.14]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=350-700 dispatch=9 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:8
t=700-1050 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=3 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:3
t=22-35 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=35 A1 observe() -> ok +13t [T 19.16 P 23.62 B 19.61]
t=49 A0 move_to(target_zone=3) -> pending +14t [T 18.80 P 23.03 B 19.45]
t=64 A1 move_to(target_zone=1) -> pending +14t [T 18.44 P 22.44 B 19.28]
t=81 A0 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=31) [T 18.03 P 21.77 B 19.09]
t=95 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=30) [T 17.70 P 21.22 B 18.94]
t=113 A0 observe() -> ok +17t [T 17.29 P 20.55 B 18.75]
t=129 A0 gather(resource_node=10) -> started +16t [T 16.88 P 19.88 B 18.56]
t=146 A1 observe() -> ok +16t [T 16.50 P 19.25 B 18.39]
t=163 A1 gather(resource_node=8) -> started +17t [T 16.06 P 18.54 B 18.19]
t=180 A0 observe() -> ok +16t [T 15.68 P 17.92 B 18.01]
t=196 A0 move_to(target_zone=0) -> pending +16t [T 15.27 P 17.25 B 17.83]
t=211 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=47) [T 14.91 P 16.66 B 17.66]
t=233 A0 observe() -> ok +21t [T 14.41 P 15.83 B 17.43]
t=250 A0 process(input_slot=0,station=0) -> started +17t [T 13.98 P 15.12 B 17.23]
t=269 A1 observe() -> ok +18t [T 13.54 P 14.41 B 17.03]
t=287 A1 process(input_slot=0,station=0) -> started +18t [T 13.09 P 13.66 B 16.82]
t=307 A0 observe() -> ok +19t [T 12.63 P 12.92 B 16.61]
t=324 A0 deposit(target=0,slot=2) -> success +17t [T 12.20 P 15.21 B 16.41]
t=348 A0 process(input_slot=1,station=0) -> started +23t [T 11.62 P 14.26 B 16.15]
t=383 A1 observe() -> ok +34t [T 10.81 P 12.93 B 15.77]
t=401 A1 deposit(target=0,slot=2) -> success +18t [T 10.35 P 12.18 B 17.56]
t=432 A1 move_to(target_zone=1) -> pending +30t [T 9.61 P 10.96 B 17.22]
t=452 A0 observe() -> ok +19t [T 9.15 P 10.21 B 17.01]
t=469 A0 deposit(target=0,slot=0) -> success +17t [T 8.72 P 12.50 B 16.81]
t=487 A1 observe() -> ok +17t [T 8.31 P 11.83 B 16.62]
t=502 A1 gather(resource_node=7) -> started +15t [T 7.93 P 11.20 B 16.45]
t=524 A1 observe() -> ok +21t [T 7.42 P 10.38 B 16.22]
t=545 A1 gather(resource_node=7) -> started +21t [T 6.90 P 9.51 B 15.97]
t=564 A1 observe() -> ok +18t [T 6.46 P 8.80 B 15.77]
t=578 A1 move_to(target_zone=0) -> pending +14t [T 6.10 P 8.21 B 15.61]
t=596 A1 observe() -> ok +17t [T 5.70 P 7.54 B 15.42]
t=616 A1 process(input_slot=0,station=0) -> started +20t [T 5.19 P 6.71 B 15.19]
t=642 A1 observe() -> ok +25t [T 4.59 P 5.73 B 14.91]
t=665 A1 deposit(target=0,slot=3) -> success +23t [T 7.02 P 4.79 B 14.65]
t=687 A1 process(input_slot=2,station=0) -> started +21t [T 6.49 P 3.92 B 14.40]
t=706 A0 move_to(target_zone=3) -> pending +18t [T 6.03 P 3.17 B 14.19]
t=726 A1 observe() -> ok +19t [T 5.58 P 2.42 B 13.99]
t=743 A1 deposit(target=0,slot=0) -> success +17t [T 8.14 P 1.72 B 13.79]
t=760 A0 observe() -> ok +16t [T 7.76 P 1.09 B 13.61]
t=778 A0 gather(resource_node=10) -> started +18t [T 7.30 P 0.34 B 13.40]
t=798 A0 observe() -> ok +19t [T 6.85 P 0.00 B 13.19]
t=818 A0 move_to(target_zone=0) -> pending +20t [T 6.34 P 0.00 B 12.96]
t=842 A0 observe() -> ok +23t [T 5.79 P 0.00 B 12.70]
t=864 A0 process(input_slot=0,station=0) -> started +22t [T 5.24 P 0.00 B 12.45]
t=884 A0 observe() -> ok +19t [T 4.78 P 0.00 B 12.24]
t=901 A0 deposit(target=0,slot=1) -> success +17t [T 4.35 P 2.96 B 12.04]
t=957 A1 process(input_slot=1,station=0) -> started +55t [T 3.01 P 0.76 B 11.42]
t=979 A1 observe() -> ok +21t [T 2.50 P 0.00 B 11.19]
t=1012 A1 deposit(target=0,slot=0) -> success +33t [T 1.69 P 0.00 B 12.82]
t=1038 A1 move_to(target_zone=3) -> pending +25t [T 1.06 P 0.00 B 12.53]
t=1064 A1 observe() -> ok +25t [T 0.46 P 0.00 B 12.25]
t=1082 A1 gather(resource_node=10) -> started +18t [T 0.01 P 0.00 B 12.04]
t=1103 A1 observe() -> ok +20t [T 0.00 P 0.00 B 11.82]
t=1122 A1 move_to(target_zone=0) -> pending +19t [T 0.00 P 0.00 B 11.60]
t=1142 A1 observe() -> ok +19t [T 0.00 P 0.00 B 11.39]
t=1164 A1 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 11.14]
t=1186 A1 observe() -> ok +21t [T 0.00 P 0.00 B 10.91]
