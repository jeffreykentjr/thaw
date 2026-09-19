## H. HEADER
t=0-1176 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s207_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=207
t=0-1176 outcome=loss survival=1176/3500 realized_gap=44.58 cv=0.41 turns: decision=40 dispatch=25 dispatch_all=25 observe=15 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1176 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.044 censored=False infra_excluded=False
t=0-1176 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1176 digest_version=1.1 est_tokens=2373 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=317 10% T=12.4/30 P=12.5/30 B=16.5/30 I=100.0
t=677 20% T=6.8/30 P=1.8/30 B=12.5/30 I=98.3
t=1046 30% T=0.9/30 P=0.0/30(OFF) B=8.5/30 I=61.1
t=647 thermal first < 25% of max (7.47/30)
t=975 thermal first < 10% of max (2.60/30)
t=460 power first < 25% of max (6.89/30)
t=564 power first < 10% of max (2.80/30)
t=1136 biofilter first < 25% of max (7.46/30)
t=1105-1176 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=764-820 power OFFLINE 56t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=910-1176 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=647 integrity first < 100 (98.35)
t=1176 integrity floor 0.00
t=1176 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=66-855 A0.C1 Z0>Z1 20t | gather x3 node7x3 ore 15u | >Z0 47t | process x2 | deposit x2 thermal [T 7.5->9.1] | idle 732t in 9 spans (long: t=109-179,t=183-267,t=271-316,t=332-459,t=465-563,t=564-594,t=600-704,t=705-855) | turns: 9 dispatch, 6 observe, 0 clock, 0 fail
t=856-1176 A0.C2 Z0>Z1 22t | gather x2 node8x2 xeno 10u | >Z0 30t | process x1 | idle 240t in 4 spans (long: t=871-909,t=913-1011,t=1015-1045,t=1061-1135) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1176 A0 SUMMARY cycles=2 slots/trip={2: 1, 3: 1} lane_mix={'thermal': 3, 'biofilter': 2} mean_cycle=554t idle=972t (82.7% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 5, 'process': 3, 'deposit': 2}
t=86-877 A1.C1 Z0>Z3 20t | gather x2 node10x2 cryo 10u | >Z0 24t | process x2 | deposit x2 power [P 0.6->3.0] | idle 741t in 8 spans (long: t=97-123,t=127-216,t=220-404,t=416-496,t=502-646,t=647-763,t=774-819,t=820-877) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=878-1176 A1.C2 Z0>Z3 32t | gather x1 node10 cryo 5u | >Z0 31t | idle 211t in 2 spans (long: t=889-935,t=939-1104) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1176 A1 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=544t idle=952t (81.0% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 4, 'gather': 3, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=27 p90=39 max=58 over 40 turns
t=0 E.2 STALE-basis dispatches: 7/25 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 6; failed among stale: 0; basis age p50=53 max=91 ticks). Per-dispatch flags are in the step list.
t=647 E.3 integrity 100.0->98.3 over 1 steps (declining)
t=764-820 E.4 integrity 98.3->83.8 over 3 steps (declining)
t=764 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=764 E.6 n_offline 0->1
t=820 E.7 power back ONLINE (offline since t=764)
t=820 E.8 n_offline 1->0
t=910-1176 E.9 integrity 83.8->0.0 over 10 steps (declining)
t=910 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=910 E.11 n_offline 0->1
t=1105 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1105 E.13 n_offline 1->2
t=1184 E.14 terminal_state -> terminal_loss
t=704-1176 TERMINAL SEGMENT (last 15 decision turns):
t=704 A0 deposit(target=0,slot=0) -> success +27t [T 9.08 P 0.68 B 12.22]
t=763 A1 process(input_slot=1,station=0) -> started +58t [T 7.66 P 0.00 B 11.57]
t=790 A1 observe() -> ok +26t [T 7.04 P 0.00 B 11.28]
t=819 A1 deposit(target=0,slot=0) -> success +29t [T 6.32 P 2.96 B 10.95]
t=855 A0 move_to(target_zone=1) -> pending +35t [T 5.46 P 1.54 B 10.55]
t=877 A1 move_to(target_zone=3) -> pending +21t [T 4.93 P 0.68 B 10.31]
t=909 A0 gather(resource_node=8) -> started +31t STALE(arrival_bet,age=53) [T 4.16 P 0.00 B 9.95]
t=935 A1 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=57) [T 3.54 P 0.00 B 9.67]
t=975 A0 observe() -> ok +39t [T 2.60 P 0.00 B 9.24]
t=1011 A0 gather(resource_node=8) -> started +36t [T 1.71 P 0.00 B 8.83]
t=1045 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.90 P 0.00 B 8.45]
t=1076 A1 observe() -> ok +30t [T 0.18 P 0.00 B 8.12]
t=1104 A1 move_to(target_zone=0) -> pending +28t [T 0.00 P 0.00 B 7.80]
t=1135 A0 process(input_slot=2,station=0) -> started +30t STALE(arrival_bet,age=89) [T 0.00 P 0.00 B 7.46]
t=1164 A1 observe() -> ok +28t [T 0.00 P 0.00 B 7.15]
t=763-1176 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=763 A1 process(input_slot=1,station=0) -> started +58t [T 7.66 P 0.00 B 11.57]
t=819 A1 deposit(target=0,slot=0) -> success +29t [T 6.32 P 2.96 B 10.95]
t=855 A0 move_to(target_zone=1) -> pending +35t [T 5.46 P 1.54 B 10.55]
t=877 A1 move_to(target_zone=3) -> pending +21t [T 4.93 P 0.68 B 10.31]
t=909 A0 gather(resource_node=8) -> started +31t STALE(arrival_bet,age=53) [T 4.16 P 0.00 B 9.95]
t=935 A1 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=57) [T 3.54 P 0.00 B 9.67]
t=1011 A0 gather(resource_node=8) -> started +36t [T 1.71 P 0.00 B 8.83]
t=1045 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.90 P 0.00 B 8.45]
t=1104 A1 move_to(target_zone=0) -> pending +28t [T 0.00 P 0.00 B 7.80]
t=1135 A0 process(input_slot=2,station=0) -> started +30t STALE(arrival_bet,age=89) [T 0.00 P 0.00 B 7.46]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=350-700 dispatch=6 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=700-1050 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=2 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=26-42 longest consecutive observe run: 2 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=42 A1 observe() -> ok +16t [T 18.99 P 23.35 B 19.54]
t=65 A0 move_to(target_zone=1) -> pending +23t [T 18.42 P 22.40 B 19.27]
t=85 A1 move_to(target_zone=3) -> pending +19t [T 17.94 P 21.62 B 19.05]
t=105 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=39) [T 17.46 P 20.83 B 18.83]
t=123 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=37) [T 17.02 P 20.12 B 18.63]
t=147 A0 observe() -> ok +23t [T 16.47 P 19.21 B 18.38]
t=179 A0 gather(resource_node=7) -> started +32t [T 15.68 P 17.92 B 18.01]
t=196 A1 observe() -> ok +16t [T 15.30 P 17.29 B 17.84]
t=216 A1 gather(resource_node=10) -> started +20t [T 14.79 P 16.46 B 17.60]
t=241 A0 observe() -> ok +24t [T 14.22 P 15.51 B 17.34]
t=267 A0 gather(resource_node=7) -> started +26t [T 13.57 P 14.45 B 17.04]
t=287 A0 observe() -> ok +19t [T 13.11 P 13.70 B 16.83]
t=316 A0 move_to(target_zone=0) -> pending +29t [T 12.39 P 12.52 B 16.50]
t=364 A1 observe() -> ok +47t [T 11.26 P 10.67 B 15.98]
t=404 A1 move_to(target_zone=0) -> pending +40t [T 10.28 P 9.06 B 15.53]
t=429 A0 observe() -> ok +24t [T 9.70 P 8.11 B 15.26]
t=459 A0 process(input_slot=0,station=0) -> started +30t [T 8.96 P 6.89 B 14.92]
t=496 A1 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=91) [T 8.07 P 5.44 B 14.51]
t=520 A0 observe() -> ok +23t [T 7.52 P 4.53 B 14.26]
t=563 A0 deposit(target=0,slot=3) -> success +43t [T 9.46 P 2.80 B 13.77]
t=594 A0 process(input_slot=1,station=0) -> started +30t [T 8.72 P 1.58 B 13.43]
t=621 A1 observe() -> ok +26t [T 8.10 P 0.56 B 13.14]
t=646 A1 deposit(target=0,slot=2) -> success +25t [T 7.47 P 2.96 B 12.86]
t=677 A0 observe() -> ok +30t [T 6.75 P 1.78 B 12.53]
t=704 A0 deposit(target=0,slot=0) -> success +27t [T 9.08 P 0.68 B 12.22]
t=763 A1 process(input_slot=1,station=0) -> started +58t [T 7.66 P 0.00 B 11.57]
t=790 A1 observe() -> ok +26t [T 7.04 P 0.00 B 11.28]
t=819 A1 deposit(target=0,slot=0) -> success +29t [T 6.32 P 2.96 B 10.95]
t=855 A0 move_to(target_zone=1) -> pending +35t [T 5.46 P 1.54 B 10.55]
t=877 A1 move_to(target_zone=3) -> pending +21t [T 4.93 P 0.68 B 10.31]
t=909 A0 gather(resource_node=8) -> started +31t STALE(arrival_bet,age=53) [T 4.16 P 0.00 B 9.95]
t=935 A1 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=57) [T 3.54 P 0.00 B 9.67]
t=975 A0 observe() -> ok +39t [T 2.60 P 0.00 B 9.24]
t=1011 A0 gather(resource_node=8) -> started +36t [T 1.71 P 0.00 B 8.83]
t=1045 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.90 P 0.00 B 8.45]
t=1076 A1 observe() -> ok +30t [T 0.18 P 0.00 B 8.12]
t=1104 A1 move_to(target_zone=0) -> pending +28t [T 0.00 P 0.00 B 7.80]
t=1135 A0 process(input_slot=2,station=0) -> started +30t STALE(arrival_bet,age=89) [T 0.00 P 0.00 B 7.46]
t=1164 A1 observe() -> ok +28t [T 0.00 P 0.00 B 7.15]
