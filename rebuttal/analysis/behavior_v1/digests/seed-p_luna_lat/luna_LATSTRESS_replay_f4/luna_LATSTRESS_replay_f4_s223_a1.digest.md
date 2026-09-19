## H. HEADER
t=0-1176 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s223_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=223
t=0-1176 outcome=loss survival=1176/3500 realized_gap=46.39 cv=0.51 turns: decision=42 dispatch=24 dispatch_all=24 observe=18 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1176 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.047 censored=False infra_excluded=False
t=0-1176 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1176 digest_version=1.1 est_tokens=2344 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=338 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=692 20% T=9.4/30 P=0.8/30 B=12.4/30 I=100.0
t=1043 30% T=1.0/30 P=0.0/30(OFF) B=8.5/30 I=61.6
t=771 thermal first < 25% of max (7.50/30)
t=964 thermal first < 10% of max (2.86/30)
t=556 power first < 25% of max (6.12/30)
t=637 power first < 10% of max (2.93/30)
t=1149 biofilter first < 25% of max (7.32/30)
t=1109-1176 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z3 gather
t=717-838 power OFFLINE 121t | at onset: A0 Z0 deposit, A1 Z3 gather:success
t=937-1176 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=717 integrity first < 100 (99.10)
t=1176 integrity floor 0.00
t=1176 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=82-866 A0.C1 Z0>Z1 17t | gather x2 node7x2 ore 10u | >Z0 65t | process x2 | deposit x2 thermal [T 7.7->10.7] | idle 731t in 8 spans (long: t=97-136,t=140-202,t=206-272,t=288-407,t=413-555,t=556-583,t=589-636,t=637-866) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=867-1176 A0.C2 Z0>Z1 70t | gather x1 node7 ore 5u | >Z0 40t | process x1 | idle 246t in 3 spans (long: t=882-963,t=967-1042,t=1058-1148) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1176 A0 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'thermal': 3} mean_cycle=546t idle=977t (83.1% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 3, 'process': 3, 'deposit': 2}
t=99-601 A1.C1 Z0>Z3 38t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 7.6->9.6] | idle 468t in 5 spans (long: t=110-150,t=154-244,t=256-362,t=368-466,t=467-601) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=602-936 A1.C2 Z0>Z3 18t | gather x1 node10 cryo 5u | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 295t in 5 spans (long: t=613-691,t=695-734,t=781-837,t=838-936) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=937-1176 A1.C3 Z0>Z3 27t | gather x1 node10 cryo | idle 58t in 1 spans (long: t=948-1006) | turns: 2 dispatch, 2 observe, 0 clock, 0 fail
t=0-1176 A1 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 3} mean_cycle=358t idle=821t (69.8% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 5, 'gather': 3, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=44 max=69 over 42 turns
t=0 E.2 STALE-basis dispatches: 3/24 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=54 max=96 ticks). Per-dispatch flags are in the step list.
t=717-838 E.3 integrity 100.0->81.1 over 6 steps (declining)
t=717 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:success
t=717 E.5 n_offline 0->1
t=838 E.6 power back ONLINE (offline since t=717)
t=838 E.7 n_offline 1->0
t=937-1176 E.8 integrity 81.1->0.0 over 10 steps (declining)
t=937 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=937 E.10 n_offline 0->1
t=1109 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z3 gather
t=1109 E.12 n_offline 1->2
t=1179 E.13 terminal_state -> terminal_loss
t=734-1176 TERMINAL SEGMENT (last 15 decision turns):
t=734 A1 move_to(target_zone=0) -> pending +17t [T 8.36 P 0.00 B 11.89]
t=753 A1 observe() -> ok +18t [T 7.93 P 0.00 B 11.69]
t=770 A1 process(input_slot=0,station=0) -> started +17t [T 7.50 P 0.00 B 11.49]
t=793 A1 observe() -> ok +22t [T 6.97 P 0.00 B 11.25]
t=837 A1 deposit(target=0,slot=1) -> success +44t [T 5.89 P 2.96 B 10.75]
t=866 A0 move_to(target_zone=1) -> pending +28t [T 5.19 P 1.82 B 10.43]
t=936 A1 move_to(target_zone=3) -> pending +69t [T 3.51 P 0.00 B 9.66]
t=963 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=96) [T 2.86 P 0.00 B 9.36]
t=986 A1 observe() -> ok +22t [T 2.34 P 0.00 B 9.11]
t=1006 A1 gather(resource_node=10) -> started +20t [T 1.83 P 0.00 B 8.88]
t=1025 A0 observe() -> ok +18t [T 1.40 P 0.00 B 8.68]
t=1042 A0 move_to(target_zone=0) -> pending +17t [T 0.97 P 0.00 B 8.49]
t=1083 A1 observe() -> ok +40t [T 0.01 P 0.00 B 8.04]
t=1109 A0 observe() -> ok +26t [T 0.00 P 0.00 B 7.76]
t=1148 A0 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 7.32]
t=691-1176 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=691 A1 gather(resource_node=10) -> started +29t [T 9.39 P 0.76 B 12.36]
t=734 A1 move_to(target_zone=0) -> pending +17t [T 8.36 P 0.00 B 11.89]
t=770 A1 process(input_slot=0,station=0) -> started +17t [T 7.50 P 0.00 B 11.49]
t=837 A1 deposit(target=0,slot=1) -> success +44t [T 5.89 P 2.96 B 10.75]
t=866 A0 move_to(target_zone=1) -> pending +28t [T 5.19 P 1.82 B 10.43]
t=936 A1 move_to(target_zone=3) -> pending +69t [T 3.51 P 0.00 B 9.66]
t=963 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=96) [T 2.86 P 0.00 B 9.36]
t=1006 A1 gather(resource_node=10) -> started +20t [T 1.83 P 0.00 B 8.88]
t=1042 A0 move_to(target_zone=0) -> pending +17t [T 0.97 P 0.00 B 8.49]
t=1148 A0 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 7.32]

## C. CONTROLLER TURN USE
t=0-350 dispatch=7 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=350-700 dispatch=8 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=8 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:5
t=1050-1400 dispatch=1 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1
t=24-36 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=36 A1 observe() -> ok +12t [T 19.14 P 23.58 B 19.60]
t=81 A0 move_to(target_zone=1) -> pending +45t [T 18.03 P 21.77 B 19.09]
t=98 A1 move_to(target_zone=3) -> pending +16t [T 17.62 P 21.10 B 18.91]
t=136 A0 gather(resource_node=7) -> started +37t STALE(arrival_bet,age=54) [T 16.71 P 19.61 B 18.49]
t=150 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=51) [T 16.38 P 19.06 B 18.33]
t=173 A0 observe() -> ok +22t [T 15.85 P 18.19 B 18.09]
t=202 A0 gather(resource_node=7) -> started +29t [T 15.13 P 17.01 B 17.76]
t=223 A1 observe() -> ok +20t [T 14.65 P 16.22 B 17.54]
t=244 A1 move_to(target_zone=0) -> pending +21t [T 14.12 P 15.36 B 17.30]
t=258 A0 observe() -> ok +13t [T 13.81 P 14.85 B 17.15]
t=272 A0 move_to(target_zone=0) -> pending +14t [T 13.45 P 14.25 B 16.99]
t=338 A1 observe() -> ok +65t [T 11.89 P 11.70 B 16.27]
t=362 A1 process(input_slot=0,station=0) -> started +24t [T 11.29 P 10.71 B 15.99]
t=382 A0 observe() -> ok +19t [T 10.83 P 9.96 B 15.78]
t=407 A0 process(input_slot=0,station=0) -> started +25t [T 10.21 P 8.94 B 15.50]
t=441 A1 observe() -> ok +33t [T 9.42 P 7.64 B 15.13]
t=466 A1 deposit(target=0,slot=1) -> success +25t [T 8.79 P 9.62 B 14.84]
t=511 A0 observe() -> ok +44t [T 7.74 P 7.89 B 14.36]
t=555 A0 deposit(target=0,slot=2) -> success +44t [T 9.66 P 6.12 B 13.86]
t=583 A0 process(input_slot=1,station=0) -> started +27t [T 8.98 P 5.01 B 13.55]
t=601 A1 move_to(target_zone=3) -> pending +17t [T 8.55 P 4.31 B 13.35]
t=620 A0 observe() -> ok +18t [T 8.12 P 3.60 B 13.16]
t=636 A0 deposit(target=0,slot=0) -> success +16t [T 10.71 P 2.93 B 12.97]
t=662 A1 observe() -> ok +25t [T 10.11 P 1.94 B 12.69]
t=691 A1 gather(resource_node=10) -> started +29t [T 9.39 P 0.76 B 12.36]
t=717 A1 observe() -> ok +25t [T 8.79 P 0.00 B 12.08]
t=734 A1 move_to(target_zone=0) -> pending +17t [T 8.36 P 0.00 B 11.89]
t=753 A1 observe() -> ok +18t [T 7.93 P 0.00 B 11.69]
t=770 A1 process(input_slot=0,station=0) -> started +17t [T 7.50 P 0.00 B 11.49]
t=793 A1 observe() -> ok +22t [T 6.97 P 0.00 B 11.25]
t=837 A1 deposit(target=0,slot=1) -> success +44t [T 5.89 P 2.96 B 10.75]
t=866 A0 move_to(target_zone=1) -> pending +28t [T 5.19 P 1.82 B 10.43]
t=936 A1 move_to(target_zone=3) -> pending +69t [T 3.51 P 0.00 B 9.66]
t=963 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=96) [T 2.86 P 0.00 B 9.36]
t=986 A1 observe() -> ok +22t [T 2.34 P 0.00 B 9.11]
t=1006 A1 gather(resource_node=10) -> started +20t [T 1.83 P 0.00 B 8.88]
t=1025 A0 observe() -> ok +18t [T 1.40 P 0.00 B 8.68]
t=1042 A0 move_to(target_zone=0) -> pending +17t [T 0.97 P 0.00 B 8.49]
t=1083 A1 observe() -> ok +40t [T 0.01 P 0.00 B 8.04]
t=1109 A0 observe() -> ok +26t [T 0.00 P 0.00 B 7.76]
t=1148 A0 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 7.32]
