## H. HEADER
t=0-1289 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s204_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=204
t=0-1289 outcome=loss survival=1289/3500 realized_gap=36.94 cv=0.45 turns: decision=48 dispatch=33 dispatch_all=33 observe=14 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1289 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.059 censored=False infra_excluded=False
t=0-1289 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1289 digest_version=1.1 est_tokens=2701 compressed=none warnings=0

## M. BUFFER MILESTONES
t=28 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=335 10% T=12.0/30 P=11.8/30 B=16.3/30 I=100.0
t=687 20% T=9.5/30 P=4.0/30 B=12.4/30 I=100.0
t=1036 30% T=4.1/30 P=0.0/30(OFF) B=8.6/30 I=62.6
t=906 thermal first < 25% of max (7.26/30)
t=1094 thermal first < 10% of max (2.74/30)
t=452 power first < 25% of max (7.21/30)
t=714 power first < 10% of max (2.90/30)
t=1161 biofilter first < 25% of max (7.18/30)
t=1210-1289 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 move
t=804-1094 power OFFLINE 290t | at onset: A0 Z0 deposit, A1 Z1 gather:success
t=1179-1289 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 move
t=804 integrity first < 100 (97.45)
t=1289 integrity floor 0.00
t=1289 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=67-831 A0.C1 Z0>Z1 20t | gather x3 node7x3 ore 10u | >Z0 29t | process x3 | deposit x3 thermal [T 9.2->10.7] | idle 700t in 11 spans (long: t=82-115,t=119-192,t=196-263,t=304-365,t=371-478,t=479-542,t=548-655,t=656-686,t=692-760,t=761-831) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=832-1120 A0.C2 Z0>Z3 38t | gather x1 node10 cryo | >Z0 52t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 5 spans (long: t=843-885,t=917-1004,t=1015-1093,t=1094-1120) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1121-1289 A0.C3 Z0>Z1 40t | gather x2 node7x2 ore 5u | >Z0 25t | process x1 | idle 125t in 4 spans (long: t=1136-1178,t=1182-1209,t=1213-1239,t=1255-1285) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1289 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 3: 1} lane_mix={'thermal': 5, 'power': 1} mean_cycle=407t idle=1074t (83.3% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 6, 'gather': 6, 'process': 5, 'deposit': 4}
t=87-713 A1.C1 Z0>Z3 29t | gather x2 node10x2 cryo 5u | >Z0 17t | process x2 (1 stalls) | deposit x2 power [P 5.4->7.0] | idle 580t in 9 spans (long: t=98-148,t=152-242,t=246-317,t=329-413,t=419-498,t=521-567,t=573-610,t=611-713) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=714-1289 A1.C2 Z0>Z1 21t | gather x2 node8x2 xeno 5u | >Z0 18t | idle 423t in 3 spans (long: t=729-783,t=787-1035,t=1039-1160) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1289 A1 SUMMARY cycles=2 slots/trip={2: 2} lane_mix={'power': 2, 'biofilter': 2} mean_cycle=600t idle=1003t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 4, 'gather': 4, 'process': 3, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=38 max=52 over 48 turns
t=0 E.2 STALE-basis dispatches: 13/34 dispatch turns (basis action already ended: 9; arrival bets while basis showed en route: 4; failed among stale: 1; basis age p50=61 max=124 ticks). Per-dispatch flags are in the step list.
t=498 E.3 A1 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=414); STALE basis t=414 showed process in flight, ended ~t=419
t=804-1094 E.4 integrity 100.0->54.1 over 10 steps (declining)
t=804 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z1 gather:success
t=804 E.6 n_offline 0->1
t=1094 E.7 power back ONLINE (offline since t=804)
t=1094 E.8 n_offline 1->0
t=1179-1289 E.9 integrity 54.1->0.0 over 6 steps (declining)
t=1179 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=1179 E.11 n_offline 0->1
t=1210 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=1210 E.13 n_offline 1->2
t=1295 E.14 terminal_state -> terminal_loss
t=870-1289 TERMINAL SEGMENT (last 15 decision turns):
t=870 A0 observe() -> ok +38t [T 8.12 P 0.00 B 10.40]
t=885 A0 gather(resource_node=10) -> started +15t [T 7.74 P 0.00 B 10.22]
t=905 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 7.26 P 0.00 B 10.00]
t=958 A0 observe() -> ok +52t [T 6.01 P 0.00 B 9.42]
t=1004 A0 process(input_slot=0,station=0) -> started +46t [T 4.88 P 0.00 B 8.91]
t=1035 A1 gather(resource_node=8) -> started +30t [T 4.14 P 0.00 B 8.56]
t=1065 A0 observe() -> ok +29t [T 3.44 P 0.00 B 8.24]
t=1093 A0 deposit(target=0,slot=1) -> success +28t [T 2.74 P 2.96 B 7.92]
t=1120 A0 move_to(target_zone=1) -> pending +26t [T 2.10 P 1.90 B 7.62]
t=1160 A1 move_to(target_zone=0) -> pending +39t STALE(ended,age=124) [T 1.14 P 0.32 B 7.18]
t=1178 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=57) [T 0.70 P 0.00 B 6.98]
t=1209 A0 gather(resource_node=7) -> started +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.64]
t=1239 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 6.31]
t=1265 A0 observe() -> ok +25t [T 0.00 P 0.00 B 6.03]
t=1285 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 5.80]
t=905-1289 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=905 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 7.26 P 0.00 B 10.00]
t=1004 A0 process(input_slot=0,station=0) -> started +46t [T 4.88 P 0.00 B 8.91]
t=1035 A1 gather(resource_node=8) -> started +30t [T 4.14 P 0.00 B 8.56]
t=1093 A0 deposit(target=0,slot=1) -> success +28t [T 2.74 P 2.96 B 7.92]
t=1120 A0 move_to(target_zone=1) -> pending +26t [T 2.10 P 1.90 B 7.62]
t=1160 A1 move_to(target_zone=0) -> pending +39t STALE(ended,age=124) [T 1.14 P 0.32 B 7.18]
t=1178 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=57) [T 0.70 P 0.00 B 6.98]
t=1209 A0 gather(resource_node=7) -> started +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.64]
t=1239 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 6.31]
t=1285 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 5.80]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=700-1050 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=1050-1400 dispatch=7 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:1
t=28-45 longest consecutive observe run: 2 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=28 A0 observe() -> ok +27t [T 19.33 P 23.90 B 19.69]
t=45 A1 observe() -> ok +17t [T 18.92 P 23.23 B 19.50]
t=66 A0 move_to(target_zone=1) -> pending +21t [T 18.39 P 22.36 B 19.26]
t=86 A1 move_to(target_zone=3) -> pending +19t [T 17.91 P 21.58 B 19.04]
t=115 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=48) [T 17.22 P 20.43 B 18.72]
t=148 A1 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=61) [T 16.42 P 19.14 B 18.36]
t=174 A0 observe() -> ok +25t [T 15.82 P 18.15 B 18.08]
t=192 A0 gather(resource_node=7) -> started +18t [T 15.37 P 17.40 B 17.87]
t=242 A1 gather(resource_node=10) -> started +49t STALE(ended,age=93) [T 14.17 P 15.44 B 17.32]
t=263 A0 gather(resource_node=7) -> started +20t STALE(ended,age=70) [T 13.66 P 14.61 B 17.09]
t=288 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 13.06 P 13.62 B 16.81]
t=317 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=74) [T 12.37 P 12.48 B 16.49]
t=335 A0 observe() -> ok +17t [T 11.96 P 11.81 B 16.30]
t=365 A0 process(input_slot=0,station=0) -> started +30t [T 11.22 P 10.59 B 15.96]
t=383 A1 observe() -> ok +17t [T 10.81 P 9.93 B 15.77]
t=413 A1 process(input_slot=0,station=0) -> started +30t [T 10.06 P 8.70 B 15.43]
t=452 A0 observe() -> ok +38t [T 9.15 P 7.21 B 15.01]
t=478 A0 deposit(target=0,slot=3) -> success +26t [T 11.50 P 6.15 B 14.71]
t=498 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +19t STALE(ended,age=84) [T 11.02 P 5.36 B 14.49]
t=520 A1 deposit(target=0,slot=2) -> success +21t [T 10.50 P 7.49 B 14.25]
t=542 A0 process(input_slot=1,station=0) -> started +21t [T 9.97 P 6.63 B 14.01]
t=567 A1 process(input_slot=1,station=0) -> started +24t [T 9.37 P 5.64 B 13.73]
t=590 A1 observe() -> ok +22t [T 8.84 P 4.78 B 13.49]
t=610 A1 deposit(target=0,slot=0) -> success +20t [T 8.34 P 6.95 B 13.25]
t=632 A0 observe() -> ok +21t [T 7.83 P 6.12 B 13.02]
t=655 A0 deposit(target=0,slot=0) -> success +23t [T 10.26 P 5.18 B 12.76]
t=686 A0 process(input_slot=2,station=0) -> started +30t [T 9.51 P 3.96 B 12.42]
t=713 A1 move_to(target_zone=1) -> pending +26t [T 8.86 P 2.90 B 12.12]
t=735 A0 observe() -> ok +21t [T 8.36 P 2.07 B 11.89]
t=760 A0 deposit(target=0,slot=0) -> success +25t [T 10.74 P 1.05 B 11.60]
t=783 A1 gather(resource_node=8) -> started +22t STALE(arrival_bet,age=69) [T 10.18 P 0.14 B 11.34]
t=804 A1 observe() -> ok +20t [T 9.70 P 0.00 B 11.12]
t=831 A0 move_to(target_zone=3) -> pending +27t [T 9.03 P 0.00 B 10.81]
t=870 A0 observe() -> ok +38t [T 8.12 P 0.00 B 10.40]
t=885 A0 gather(resource_node=10) -> started +15t [T 7.74 P 0.00 B 10.22]
t=905 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 7.26 P 0.00 B 10.00]
t=958 A0 observe() -> ok +52t [T 6.01 P 0.00 B 9.42]
t=1004 A0 process(input_slot=0,station=0) -> started +46t [T 4.88 P 0.00 B 8.91]
t=1035 A1 gather(resource_node=8) -> started +30t [T 4.14 P 0.00 B 8.56]
t=1065 A0 observe() -> ok +29t [T 3.44 P 0.00 B 8.24]
t=1093 A0 deposit(target=0,slot=1) -> success +28t [T 2.74 P 2.96 B 7.92]
t=1120 A0 move_to(target_zone=1) -> pending +26t [T 2.10 P 1.90 B 7.62]
t=1160 A1 move_to(target_zone=0) -> pending +39t STALE(ended,age=124) [T 1.14 P 0.32 B 7.18]
t=1178 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=57) [T 0.70 P 0.00 B 6.98]
t=1209 A0 gather(resource_node=7) -> started +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.64]
t=1239 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 6.31]
t=1265 A0 observe() -> ok +25t [T 0.00 P 0.00 B 6.03]
t=1285 A0 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 5.80]
