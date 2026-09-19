## H. HEADER
t=0-1346 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s218_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=218
t=0-1346 outcome=loss survival=1346/3500 realized_gap=24.86 cv=0.42 turns: decision=61 dispatch=45 dispatch_all=45 observe=11 clock=0 get_rules=0 no_tool=1 fail=5
t=0-1346 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.088 censored=False infra_excluded=False
t=0-1346 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1346 digest_version=1.1 est_tokens=3463 compressed=none warnings=0

## M. BUFFER MILESTONES
t=35 0% T=19.2/30 P=23.6/30 B=19.6/30 I=100.0
t=344 10% T=11.7/30 P=11.5/30 B=16.2/30 I=100.0
t=696 20% T=6.3/30 P=9.6/30 B=14.3/30 I=100.0
t=1045 30% T=3.9/30 P=0.6/30 B=10.5/30 I=93.2
t=663 thermal first < 25% of max (7.09/30)
t=859 thermal first < 10% of max (2.38/30)
t=761 power first < 25% of max (7.05/30)
t=887 power first < 10% of max (2.09/30)
t=1212-1346 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=961-986 power OFFLINE 25t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=1072-1116 power OFFLINE 44t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1212-1346 power OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=961 integrity first < 100 (96.85)
t=1346 integrity floor 0.00
t=1346 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=63-608 A0.C1 Z0>Z1 29t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 16t | process x2 | deposit x1 thermal [T 11.7->14.3] deposit x1 biofilter [B 16.0->17.8] | idle 483t in 11 spans (long: t=78-121,t=125-151,t=155-182,t=186-220,t=224-255,t=286-324,t=382-608) | turns: 10 dispatch, 2 observe, 0 clock, 1 fail
t=609-1211 A0.C2 Z0>Z1 19t | gather x2 node7 node8 ore/xeno 20u | >Z0 18t | process x3 | deposit x2 thermal [T 1.7->3.9] deposit x1 biofilter [B 9.1->10.9] | idle 540t in 12 spans (long: t=624-680,t=684-714,t=718-760,t=801-858,t=909-1044,t=1045-1140) | turns: 10 dispatch, 3 observe, 0 clock, 2 fail
t=1212-1346 A0.C3 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 29t | idle 49t in 2 spans (long: t=1227-1257) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1346 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=427t idle=1072t (79.6% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 6, 'gather': 9, 'process': 5, 'deposit': 6}
t=76-627 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 8.4->14.0] | idle 484t in 14 spans (long: t=87-134,t=138-166,t=170-198,t=202-236,t=240-286,t=298-402,t=479-505,t=506-538,t=585-627) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=628-1346 A1.C2 Z0>Z3 17t | gather x2 node10x2 cryo 5u | >Z0 29t | process x2 | deposit x2 power [P 0.0->3.0] | idle 436t in 9 spans (long: t=639-695,t=699-739,t=743-803,t=815-935,t=986-1071) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=0-1346 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=634t idle=920t (68.4% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 6, 'process': 6, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=27 max=34 over 62 turns
t=0 E.2 STALE-basis dispatches: 26/50 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 2; failed among stale: 5; basis age p50=30 max=131 ticks). Per-dispatch flags are in the step list.
t=255 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,xeno5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=221); STALE basis t=221 showed gather in flight, ended ~t=224
t=490 E.4 no_tool_call x1 (model replied without a tool call; first step 26)
t=760 E.5 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,-,ore5,xeno5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=715); STALE basis t=715 showed gather in flight, ended ~t=718
t=960 E.6 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=936); STALE basis t=936 showed process in flight, ended ~t=941
t=961-986 E.7 integrity 100.0->93.2 over 2 steps (declining)
t=961 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=961 E.9 n_offline 0->1
t=986 E.10 power back ONLINE (offline since t=961)
t=986 E.11 n_offline 1->0
t=1072-1116 E.12 integrity 93.2->85.1 over 3 steps (declining)
t=1072 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1072 E.14 n_offline 0->1
t=1094 E.15 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1072); STALE basis t=1072 showed process in flight, ended ~t=1082
t=1116 E.16 power back ONLINE (offline since t=1072)
t=1116 E.17 n_offline 1->0
t=1166 E.18 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1141); STALE basis t=1141 showed process in flight, ended ~t=1146
t=1212-1346 E.19 integrity 85.1->0.0 over 6 steps (declining)
t=1212 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1212 E.21 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1212 E.22 n_offline 0->2
t=1350 E.23 terminal_state -> terminal_loss
t=960-1346 TERMINAL SEGMENT (last 15 decision turns):
t=960 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=24) [T 2.94 P 0.00 B 11.39]
t=985 A1 deposit(target=0,slot=2) -> success +24t [T 2.34 P 2.96 B 11.11]
t=1012 A0 observe() -> ok +26t [T 1.71 P 1.94 B 10.83]
t=1044 A0 deposit(target=0,slot=2) -> success +32t [T 3.92 P 0.64 B 10.46]
t=1071 A1 process(input_slot=1,station=0) -> started +26t [T 3.27 P 0.00 B 10.17]
t=1094 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 2.72 P 0.00 B 9.91]
t=1115 A1 deposit(target=0,slot=0) -> success +20t [T 2.22 P 2.96 B 9.68]
t=1140 A0 process(input_slot=1,station=0) -> started +24t [T 1.62 P 1.98 B 9.40]
t=1166 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.99 P 0.95 B 9.12]
t=1187 A0 deposit(target=0,slot=0) -> success +20t [T 0.49 P 0.13 B 10.88]
t=1211 A0 move_to(target_zone=1) -> pending +23t [T 0.00 P 0.00 B 10.62]
t=1234 A0 observe() -> ok +22t [T 0.00 P 0.00 B 10.38]
t=1257 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.00 B 10.11]
t=1280 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.00 P 0.00 B 9.86]
t=1310 A0 observe() -> ok +29t [T 0.00 P 0.00 B 9.54]
t=1044-1346 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1044 A0 deposit(target=0,slot=2) -> success +32t [T 3.92 P 0.64 B 10.46]
t=1071 A1 process(input_slot=1,station=0) -> started +26t [T 3.27 P 0.00 B 10.17]
t=1094 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 2.72 P 0.00 B 9.91]
t=1115 A1 deposit(target=0,slot=0) -> success +20t [T 2.22 P 2.96 B 9.68]
t=1140 A0 process(input_slot=1,station=0) -> started +24t [T 1.62 P 1.98 B 9.40]
t=1166 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.99 P 0.95 B 9.12]
t=1187 A0 deposit(target=0,slot=0) -> success +20t [T 0.49 P 0.13 B 10.88]
t=1211 A0 move_to(target_zone=1) -> pending +23t [T 0.00 P 0.00 B 10.62]
t=1257 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.00 B 10.11]
t=1280 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.00 P 0.00 B 9.86]

## C. CONTROLLER TURN USE
t=0-350 dispatch=15 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:6
t=350-700 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:4 A1:10
t=700-1050 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:4
t=1050-1400 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:2
t=35-47 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=35 A0 observe() -> ok +34t [T 19.16 P 23.62 B 19.61]
t=47 A1 observe() -> ok +12t [T 18.87 P 23.15 B 19.48]
t=62 A0 move_to(target_zone=1) -> pending +15t [T 18.49 P 22.52 B 19.30]
t=75 A1 move_to(target_zone=3) -> pending +12t [T 18.18 P 22.01 B 19.16]
t=92 A0 observe() -> ok +16t [T 17.79 P 21.38 B 18.98]
t=105 A1 observe() -> ok +13t [T 17.48 P 20.87 B 18.84]
t=121 A0 gather(resource_node=7) -> started +16t [T 17.07 P 20.20 B 18.65]
t=134 A1 gather(resource_node=10) -> started +12t [T 16.76 P 19.69 B 18.51]
t=151 A0 gather(resource_node=8) -> started +16t STALE(ended,age=29) [T 16.35 P 19.02 B 18.32]
t=166 A1 gather(resource_node=10) -> started +14t STALE(ended,age=31) [T 15.99 P 18.43 B 18.16]
t=182 A0 gather(resource_node=7) -> started +15t STALE(ended,age=30) [T 15.61 P 17.80 B 17.98]
t=198 A1 gather(resource_node=10) -> started +15t STALE(ended,age=31) [T 15.22 P 17.17 B 17.80]
t=220 A0 gather(resource_node=8) -> started +21t STALE(ended,age=37) [T 14.70 P 16.30 B 17.56]
t=236 A1 gather(resource_node=10) -> started +15t STALE(ended,age=37) [T 14.31 P 15.67 B 17.38]
t=255 A0 gather(resource_node=7) -> failed_precondition valid=false +18t STALE(ended,age=34) [T 13.86 P 14.92 B 17.17]
t=270 A0 move_to(target_zone=0) -> pending +14t [T 13.50 P 14.33 B 17.01]
t=286 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=49) [T 13.11 P 13.70 B 16.83]
t=306 A0 observe() -> ok +19t [T 12.66 P 12.96 B 16.62]
t=324 A0 process(input_slot=0,station=0) -> started +18t [T 12.20 P 12.21 B 16.41]
t=343 A0 process(input_slot=1,station=0) -> started +18t STALE(ended,age=18) [T 11.74 P 11.46 B 16.20]
t=362 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=18) [T 14.29 P 10.71 B 15.99]
t=381 A0 deposit(target=0,slot=1) -> success +18t [T 13.83 P 9.96 B 17.78]
t=402 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=115) [T 13.33 P 9.14 B 17.55]
t=422 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=19) [T 12.85 P 8.35 B 17.33]
t=452 A1 deposit(target=0,slot=0) -> success +29t STALE(ended,age=29) [T 12.13 P 10.17 B 17.00]
t=473 A1 process(input_slot=2,station=0) -> started +20t [T 11.62 P 9.34 B 16.77]
t=490 CTRL thinking() -> no_tool_call valid=false +16t [T 11.24 P 8.71 B 16.59]
t=505 A1 deposit(target=0,slot=1) -> success +15t STALE(ended,age=31) [T 10.86 P 11.08 B 16.41]
t=538 A1 process(input_slot=3,station=0) -> started +32t [T 10.06 P 9.78 B 16.05]
t=561 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 9.51 P 11.88 B 15.80]
t=584 A1 deposit(target=0,slot=1) -> success +22t [T 8.96 P 13.97 B 15.54]
t=608 A0 move_to(target_zone=1) -> pending +23t [T 8.38 P 13.03 B 15.28]
t=627 A1 move_to(target_zone=3) -> pending +18t [T 7.93 P 12.28 B 15.07]
t=645 A0 observe() -> ok +17t [T 7.52 P 11.61 B 14.88]
t=663 A1 observe() -> ok +18t [T 7.09 P 10.90 B 14.68]
t=680 A0 gather(resource_node=7) -> started +17t [T 6.66 P 10.20 B 14.48]
t=695 A1 gather(resource_node=10) -> started +14t [T 6.30 P 9.61 B 14.32]
t=714 A0 gather(resource_node=8) -> started +18t STALE(ended,age=33) [T 5.84 P 8.86 B 14.11]
t=739 A1 gather(resource_node=10) -> started +24t STALE(ended,age=43) [T 5.24 P 7.87 B 13.83]
t=760 A0 gather(resource_node=7) -> failed_precondition valid=false +20t STALE(ended,age=45) [T 4.74 P 7.05 B 13.60]
t=785 A0 move_to(target_zone=0) -> pending +24t [T 4.14 P 6.06 B 13.32]
t=803 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=63) [T 3.70 P 5.35 B 13.12]
t=833 A0 observe() -> ok +29t [T 3.01 P 4.21 B 12.80]
t=858 A0 process(input_slot=0,station=0) -> started +25t [T 2.38 P 3.19 B 12.52]
t=886 A0 process(input_slot=2,station=0) -> started +27t STALE(ended,age=27) [T 1.71 P 2.09 B 12.21]
t=908 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=21) [T 4.18 P 1.22 B 11.96]
t=935 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=131) [T 3.54 P 0.16 B 11.67]
t=960 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=24) [T 2.94 P 0.00 B 11.39]
t=985 A1 deposit(target=0,slot=2) -> success +24t [T 2.34 P 2.96 B 11.11]
t=1012 A0 observe() -> ok +26t [T 1.71 P 1.94 B 10.83]
t=1044 A0 deposit(target=0,slot=2) -> success +32t [T 3.92 P 0.64 B 10.46]
t=1071 A1 process(input_slot=1,station=0) -> started +26t [T 3.27 P 0.00 B 10.17]
t=1094 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 2.72 P 0.00 B 9.91]
t=1115 A1 deposit(target=0,slot=0) -> success +20t [T 2.22 P 2.96 B 9.68]
t=1140 A0 process(input_slot=1,station=0) -> started +24t [T 1.62 P 1.98 B 9.40]
t=1166 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.99 P 0.95 B 9.12]
t=1187 A0 deposit(target=0,slot=0) -> success +20t [T 0.49 P 0.13 B 10.88]
t=1211 A0 move_to(target_zone=1) -> pending +23t [T 0.00 P 0.00 B 10.62]
t=1234 A0 observe() -> ok +22t [T 0.00 P 0.00 B 10.38]
t=1257 A0 gather(resource_node=7) -> started +23t [T 0.00 P 0.00 B 10.11]
t=1280 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 0.00 P 0.00 B 9.86]
t=1310 A0 observe() -> ok +29t [T 0.00 P 0.00 B 9.54]
