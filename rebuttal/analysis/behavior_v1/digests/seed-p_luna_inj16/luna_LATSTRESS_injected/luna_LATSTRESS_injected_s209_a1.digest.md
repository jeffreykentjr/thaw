## H. HEADER
t=0-1195 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s209_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=209
t=0-1195 outcome=loss survival=1195/3500 realized_gap=35.03 cv=0.45 turns: decision=44 dispatch=31 dispatch_all=31 observe=13 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1195 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.051 censored=False infra_excluded=False
t=0-1195 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1195 digest_version=1.1 est_tokens=2568 compressed=none warnings=0

## M. BUFFER MILESTONES
t=47 0% T=18.9/30 P=23.2/30 B=19.5/30 I=100.0
t=329 10% T=12.1/30 P=12.1/30 B=16.4/30 I=100.0
t=682 20% T=9.6/30 P=4.2/30 B=12.5/30 I=100.0
t=1011 30% T=1.7/30 P=1.9/30 B=10.8/30 I=70.4
t=771 thermal first < 25% of max (7.50/30)
t=962 thermal first < 10% of max (2.91/30)
t=525 power first < 25% of max (7.34/30)
t=727 power first < 10% of max (2.39/30)
t=1092-1195 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=808-985 power OFFLINE 177t | at onset: A0 Z0 move:success, A1 Z0 move
t=1072-1195 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=808 integrity first < 100 (96.85)
t=1195 integrity floor 0.00
t=1195 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=83-651 A0.C1 Z0>Z1 66t | gather x2 node7x2 ore 5u | >Z0 30t | process x2 | deposit x2 thermal [T 10.5->12.6] | idle 515t in 8 spans (long: t=98-172,t=176-229,t=233-298,t=314-353,t=359-419,t=420-499,t=505-558,t=559-651) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=652-1010 A0.C2 Z0>Z1 30t | gather x1 node8 xeno | >Z0 20t | process x1 | deposit x1 biofilter [B 9.9->11.7] | idle 311t in 5 spans (long: t=667-707,t=711-750,t=766-855,t=866-934,t=935-1010) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1011-1195 A0.C3 Z0>Z1 61t | gather x1 node7 ore | >Z0 14t | idle 89t in 2 spans (long: t=1026-1091) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1195 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=370t idle=915t (76.6% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}
t=149-681 A1.C1 Z0>Z3 24t | gather x2 node10x2 cryo 5u | >Z0 25t | process x2 | deposit x2 power [P 7.8->7.3] | idle 487t in 8 spans (long: t=160-191,t=195-276,t=280-328,t=340-374,t=380-465,t=466-524,t=530-600,t=601-681) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=682-1071 A1.C2 Z0>Z3 26t | gather x1 node10 cryo | >Z0 37t | process x1 | deposit x1 power [P 0.0->3.0] | idle 350t in 5 spans (long: t=693-726,t=730-770,t=782-896,t=907-984,t=985-1071) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1072-1195 A1.C3 Z0>Z3 20t | ABORTED no gather | >Z0 28t | idle 50t in 1 spans (long: t=1083-1133) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1195 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=348t idle=887t (74.2% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 6, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=46 max=65 over 44 turns
t=0 E.2 STALE-basis dispatches: 13/31 dispatch turns (basis action already ended: 6; arrival bets while basis showed en route: 7; failed among stale: 0; basis age p50=51 max=89 ticks). Per-dispatch flags are in the step list.
t=82 E.3 request_retries=1 on move_to
t=808-985 E.4 integrity 100.0->70.4 over 8 steps (declining)
t=808 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=808 E.6 n_offline 0->1
t=985 E.7 power back ONLINE (offline since t=808)
t=985 E.8 n_offline 1->0
t=1072-1195 E.9 integrity 70.4->0.0 over 6 steps (declining)
t=1072 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1072 E.11 n_offline 0->1
t=1092 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1092 E.13 n_offline 1->2
t=1202 E.14 terminal_state -> terminal_loss
t=770-1195 TERMINAL SEGMENT (last 15 decision turns):
t=770 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=43) [T 7.50 P 0.65 B 11.49]
t=808 A0 observe() -> ok +37t [T 6.61 P 0.00 B 11.08]
t=855 A0 process(input_slot=0,station=0) -> started +47t [T 5.46 P 0.00 B 10.55]
t=872 A1 observe() -> ok +16t [T 5.07 P 0.00 B 10.37]
t=896 A1 process(input_slot=0,station=0) -> started +24t [T 4.47 P 0.00 B 10.10]
t=915 A0 observe() -> ok +18t [T 4.04 P 0.00 B 9.90]
t=934 A0 deposit(target=0,slot=1) -> success +19t [T 3.56 P 0.00 B 11.68]
t=962 A1 observe() -> ok +27t [T 2.91 P 0.00 B 11.38]
t=984 A1 deposit(target=0,slot=1) -> success +22t [T 2.36 P 2.96 B 11.13]
t=1010 A0 move_to(target_zone=1) -> pending +25t [T 1.74 P 1.94 B 10.84]
t=1071 A1 move_to(target_zone=3) -> pending +60t [T 0.27 P 0.00 B 10.17]
t=1091 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=80) [T 0.00 P 0.00 B 9.94]
t=1119 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=27) [T 0.00 P 0.00 B 9.64]
t=1133 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=61) [T 0.00 P 0.00 B 9.48]
t=1162 A0 observe() -> ok +28t [T 0.00 P 0.00 B 9.17]
t=770-1195 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=770 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=43) [T 7.50 P 0.65 B 11.49]
t=855 A0 process(input_slot=0,station=0) -> started +47t [T 5.46 P 0.00 B 10.55]
t=896 A1 process(input_slot=0,station=0) -> started +24t [T 4.47 P 0.00 B 10.10]
t=934 A0 deposit(target=0,slot=1) -> success +19t [T 3.56 P 0.00 B 11.68]
t=984 A1 deposit(target=0,slot=1) -> success +22t [T 2.36 P 2.96 B 11.13]
t=1010 A0 move_to(target_zone=1) -> pending +25t [T 1.74 P 1.94 B 10.84]
t=1071 A1 move_to(target_zone=3) -> pending +60t [T 0.27 P 0.00 B 10.17]
t=1091 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=80) [T 0.00 P 0.00 B 9.94]
t=1119 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=27) [T 0.00 P 0.00 B 9.64]
t=1133 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=61) [T 0.00 P 0.00 B 9.48]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=9 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=4 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=47-62 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=47 A0 observe() -> ok +46t [T 18.87 P 23.15 B 19.48]
t=62 A1 observe() -> ok +15t [T 18.51 P 22.56 B 19.32]
t=82 A0 move_to(target_zone=1) -> pending +20t [T 18.01 P 21.73 B 19.08]
t=148 A1 move_to(target_zone=3) -> pending +65t [T 16.42 P 19.14 B 18.36]
t=172 A0 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=89) [T 15.85 P 18.19 B 18.09]
t=191 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=42) [T 15.39 P 17.44 B 17.88]
t=212 A0 observe() -> ok +20t [T 14.91 P 16.66 B 17.66]
t=229 A0 gather(resource_node=7) -> started +17t [T 14.48 P 15.95 B 17.46]
t=256 A1 observe() -> ok +26t [T 13.86 P 14.92 B 17.17]
t=276 A1 gather(resource_node=10) -> started +20t [T 13.35 P 14.10 B 16.94]
t=298 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=68) [T 12.82 P 13.23 B 16.70]
t=328 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=51) [T 12.10 P 12.05 B 16.37]
t=353 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=54) [T 11.50 P 11.07 B 16.09]
t=374 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=45) [T 11.00 P 10.24 B 15.86]
t=396 A0 observe() -> ok +21t [T 10.50 P 9.41 B 15.63]
t=419 A0 deposit(target=0,slot=2) -> success +23t [T 12.92 P 8.47 B 15.36]
t=437 A1 observe() -> ok +17t [T 12.51 P 7.80 B 15.18]
t=465 A1 deposit(target=0,slot=2) -> success +28t [T 11.82 P 9.66 B 14.86]
t=499 A0 process(input_slot=1,station=0) -> started +33t [T 11.00 P 8.32 B 14.48]
t=524 A1 process(input_slot=1,station=0) -> started +24t [T 10.40 P 7.34 B 14.20]
t=543 A0 observe() -> ok +18t [T 9.97 P 6.63 B 14.01]
t=558 A0 deposit(target=0,slot=0) -> success +15t [T 12.58 P 6.00 B 13.83]
t=578 A1 observe() -> ok +19t [T 12.13 P 5.25 B 13.62]
t=600 A1 deposit(target=0,slot=0) -> success +22t [T 11.58 P 7.34 B 13.37]
t=651 A0 move_to(target_zone=1) -> pending +50t [T 10.35 P 5.34 B 12.80]
t=681 A1 move_to(target_zone=3) -> pending +29t [T 9.63 P 4.16 B 12.47]
t=707 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=55) [T 9.01 P 3.13 B 12.18]
t=726 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=44) [T 8.55 P 2.39 B 11.97]
t=750 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=42) [T 7.98 P 1.44 B 11.71]
t=770 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=43) [T 7.50 P 0.65 B 11.49]
t=808 A0 observe() -> ok +37t [T 6.61 P 0.00 B 11.08]
t=855 A0 process(input_slot=0,station=0) -> started +47t [T 5.46 P 0.00 B 10.55]
t=872 A1 observe() -> ok +16t [T 5.07 P 0.00 B 10.37]
t=896 A1 process(input_slot=0,station=0) -> started +24t [T 4.47 P 0.00 B 10.10]
t=915 A0 observe() -> ok +18t [T 4.04 P 0.00 B 9.90]
t=934 A0 deposit(target=0,slot=1) -> success +19t [T 3.56 P 0.00 B 11.68]
t=962 A1 observe() -> ok +27t [T 2.91 P 0.00 B 11.38]
t=984 A1 deposit(target=0,slot=1) -> success +22t [T 2.36 P 2.96 B 11.13]
t=1010 A0 move_to(target_zone=1) -> pending +25t [T 1.74 P 1.94 B 10.84]
t=1071 A1 move_to(target_zone=3) -> pending +60t [T 0.27 P 0.00 B 10.17]
t=1091 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=80) [T 0.00 P 0.00 B 9.94]
t=1119 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=27) [T 0.00 P 0.00 B 9.64]
t=1133 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=61) [T 0.00 P 0.00 B 9.48]
t=1162 A0 observe() -> ok +28t [T 0.00 P 0.00 B 9.17]
