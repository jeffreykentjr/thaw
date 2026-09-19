## H. HEADER
t=0-1195 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s205_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=205
t=0-1195 outcome=loss survival=1195/3500 realized_gap=34.53 cv=0.35 turns: decision=47 dispatch=33 dispatch_all=33 observe=14 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1195 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.057 censored=False infra_excluded=False
t=0-1195 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1195 digest_version=1.1 est_tokens=2651 compressed=none warnings=0

## M. BUFFER MILESTONES
t=30 0% T=19.3/30 P=23.8/30 B=19.7/30 I=100.0
t=332 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=687 20% T=9.5/30 P=4.0/30 B=12.4/30 I=100.0
t=1039 30% T=1.1/30 P=0.5/30 B=10.5/30 I=71.6
t=773 thermal first < 25% of max (7.45/30)
t=959 thermal first < 10% of max (2.98/30)
t=447 power first < 25% of max (7.41/30)
t=728 power first < 10% of max (2.35/30)
t=1101-1195 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=815-977 power OFFLINE 162t | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1074-1195 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=815 integrity first < 100 (95.80)
t=1195 integrity floor 0.00
t=1195 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=81-670 A0.C1 Z0>Z1 41t | gather x2 node7x2 ore 5u | >Z0 22t | process x2 | deposit x2 thermal [T 9.3->11.6] | idle 536t in 8 spans (long: t=96-156,t=160-248,t=252-309,t=325-372,t=378-470,t=471-544,t=550-600,t=601-670) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=671-998 A0.C2 Z0>Z1 16t | gather x1 node8 xeno | >Z0 42t | process x1 | deposit x1 biofilter [B 9.9->11.6] | idle 280t in 5 spans (long: t=686-727,t=731-772,t=788-859,t=870-940,t=941-998) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=999-1195 A0.C3 Z0>Z1 19t | gather x1 node7 ore | >Z0 30t | process x1 | idle 151t in 3 spans (long: t=1042-1100,t=1116-1185) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1195 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=371t idle=967t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 6, 'gather': 4, 'process': 4, 'deposit': 3}
t=122-686 A1.C1 Z0>Z3 35t | gather x2 node10x2 cryo 5u | >Z0 19t | process x2 | deposit x2 power [P 5.5->5.6] | idle 519t in 8 spans (long: t=133-188,t=192-287,t=291-331,t=343-410,t=416-519,t=520-563,t=569-645,t=646-686) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=687-1017 A1.C2 Z0>Z3 41t | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 291t in 5 spans (long: t=698-747,t=751-814,t=826-892,t=903-976,t=977-1017) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1018-1195 A1.C3 Z0>Z1 21t | gather x1 node7 ore | >Z0 25t | idle 93t in 2 spans (long: t=1033-1073,t=1077-1130) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1195 A1 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'power': 3, 'thermal': 1} mean_cycle=357t idle=903t (75.6% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=36 max=41 over 47 turns
t=0 E.2 STALE-basis dispatches: 13/33 dispatch turns (basis action already ended: 6; arrival bets while basis showed en route: 7; failed among stale: 0; basis age p50=60 max=77 ticks). Per-dispatch flags are in the step list.
t=815-977 E.3 integrity 100.0->71.6 over 8 steps (declining)
t=815 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=815 E.5 n_offline 0->1
t=977 E.6 power back ONLINE (offline since t=815)
t=977 E.7 n_offline 1->0
t=1074-1195 E.8 integrity 71.6->0.0 over 6 steps (declining)
t=1074 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=1074 E.10 n_offline 0->1
t=1101 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=1101 E.12 n_offline 1->2
t=1196 E.13 terminal_state -> terminal_loss
t=840-1195 TERMINAL SEGMENT (last 15 decision turns):
t=840 A0 observe() -> ok +25t [T 5.84 P 0.00 B 10.73]
t=859 A0 process(input_slot=0,station=0) -> started +19t [T 5.36 P 0.00 B 10.51]
t=892 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=77) [T 4.57 P 0.00 B 10.14]
t=916 A0 observe() -> ok +23t [T 4.02 P 0.00 B 9.89]
t=940 A0 deposit(target=0,slot=1) -> success +24t [T 3.42 P 0.00 B 11.61]
t=959 A1 observe() -> ok +18t [T 2.98 P 0.00 B 11.41]
t=976 A1 deposit(target=0,slot=1) -> success +17t [T 2.55 P 2.96 B 11.21]
t=998 A0 move_to(target_zone=1) -> pending +21t [T 2.02 P 2.09 B 10.97]
t=1017 A1 move_to(target_zone=1) -> pending +18t [T 1.57 P 1.35 B 10.76]
t=1038 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=39) [T 1.06 P 0.52 B 10.53]
t=1073 A1 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=55) [T 0.22 P 0.00 B 10.14]
t=1100 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=61) [T 0.00 P 0.00 B 9.85]
t=1130 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=56) [T 0.00 P 0.00 B 9.51]
t=1156 A0 observe() -> ok +25t [T 0.00 P 0.00 B 9.24]
t=1185 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 8.91]
t=892-1195 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=892 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=77) [T 4.57 P 0.00 B 10.14]
t=940 A0 deposit(target=0,slot=1) -> success +24t [T 3.42 P 0.00 B 11.61]
t=976 A1 deposit(target=0,slot=1) -> success +17t [T 2.55 P 2.96 B 11.21]
t=998 A0 move_to(target_zone=1) -> pending +21t [T 2.02 P 2.09 B 10.97]
t=1017 A1 move_to(target_zone=1) -> pending +18t [T 1.57 P 1.35 B 10.76]
t=1038 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=39) [T 1.06 P 0.52 B 10.53]
t=1073 A1 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=55) [T 0.22 P 0.00 B 10.14]
t=1100 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=61) [T 0.00 P 0.00 B 9.85]
t=1130 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=56) [T 0.00 P 0.00 B 9.51]
t=1185 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 8.91]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=10 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1050-1400 dispatch=4 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=30-62 longest consecutive observe run: 2 turns, 32 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=30 A0 observe() -> ok +29t [T 19.28 P 23.82 B 19.67]
t=62 A1 observe() -> ok +32t [T 18.51 P 22.56 B 19.32]
t=80 A0 move_to(target_zone=1) -> pending +18t [T 18.06 P 21.81 B 19.11]
t=121 A1 move_to(target_zone=3) -> pending +40t [T 17.07 P 20.20 B 18.65]
t=156 A0 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=75) [T 16.23 P 18.82 B 18.27]
t=188 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=66) [T 15.46 P 17.56 B 17.91]
t=210 A0 observe() -> ok +21t [T 14.96 P 16.73 B 17.68]
t=248 A0 gather(resource_node=7) -> started +38t [T 14.02 P 15.20 B 17.25]
t=269 A1 observe() -> ok +20t [T 13.54 P 14.41 B 17.03]
t=287 A1 gather(resource_node=10) -> started +18t [T 13.09 P 13.66 B 16.82]
t=309 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=60) [T 12.56 P 12.80 B 16.58]
t=331 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=43) [T 12.03 P 11.93 B 16.33]
t=351 A0 observe() -> ok +19t [T 11.58 P 11.18 B 16.13]
t=372 A0 process(input_slot=0,station=0) -> started +21t [T 11.05 P 10.32 B 15.88]
t=397 A1 observe() -> ok +24t [T 10.47 P 9.37 B 15.62]
t=410 A1 process(input_slot=0,station=0) -> started +13t [T 10.14 P 8.82 B 15.46]
t=447 A0 observe() -> ok +36t [T 9.27 P 7.41 B 15.07]
t=470 A0 deposit(target=0,slot=2) -> success +23t [T 11.70 P 6.46 B 14.80]
t=496 A1 observe() -> ok +25t [T 11.10 P 5.48 B 14.52]
t=519 A1 deposit(target=0,slot=2) -> success +23t [T 10.52 P 7.53 B 14.26]
t=544 A0 process(input_slot=1,station=0) -> started +24t [T 9.92 P 6.55 B 13.98]
t=563 A1 process(input_slot=1,station=0) -> started +18t [T 9.46 P 5.80 B 13.77]
t=582 A0 observe() -> ok +18t [T 9.03 P 5.09 B 13.57]
t=600 A0 deposit(target=0,slot=0) -> success +18t [T 11.58 P 4.34 B 13.37]
t=624 A1 observe() -> ok +23t [T 11.02 P 3.44 B 13.11]
t=645 A1 deposit(target=0,slot=0) -> success +21t [T 10.50 P 5.57 B 12.87]
t=670 A0 move_to(target_zone=1) -> pending +24t [T 9.90 P 4.59 B 12.59]
t=686 A1 move_to(target_zone=3) -> pending +15t [T 9.51 P 3.96 B 12.42]
t=727 A0 gather(resource_node=8) -> started +40t STALE(arrival_bet,age=56) [T 8.53 P 2.35 B 11.96]
t=747 A1 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=60) [T 8.05 P 1.56 B 11.74]
t=772 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=44) [T 7.45 P 0.57 B 11.47]
t=814 A1 move_to(target_zone=0) -> pending +41t STALE(ended,age=66) [T 6.44 P 0.00 B 11.00]
t=840 A0 observe() -> ok +25t [T 5.84 P 0.00 B 10.73]
t=859 A0 process(input_slot=0,station=0) -> started +19t [T 5.36 P 0.00 B 10.51]
t=892 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=77) [T 4.57 P 0.00 B 10.14]
t=916 A0 observe() -> ok +23t [T 4.02 P 0.00 B 9.89]
t=940 A0 deposit(target=0,slot=1) -> success +24t [T 3.42 P 0.00 B 11.61]
t=959 A1 observe() -> ok +18t [T 2.98 P 0.00 B 11.41]
t=976 A1 deposit(target=0,slot=1) -> success +17t [T 2.55 P 2.96 B 11.21]
t=998 A0 move_to(target_zone=1) -> pending +21t [T 2.02 P 2.09 B 10.97]
t=1017 A1 move_to(target_zone=1) -> pending +18t [T 1.57 P 1.35 B 10.76]
t=1038 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=39) [T 1.06 P 0.52 B 10.53]
t=1073 A1 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=55) [T 0.22 P 0.00 B 10.14]
t=1100 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=61) [T 0.00 P 0.00 B 9.85]
t=1130 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=56) [T 0.00 P 0.00 B 9.51]
t=1156 A0 observe() -> ok +25t [T 0.00 P 0.00 B 9.24]
t=1185 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 8.91]
