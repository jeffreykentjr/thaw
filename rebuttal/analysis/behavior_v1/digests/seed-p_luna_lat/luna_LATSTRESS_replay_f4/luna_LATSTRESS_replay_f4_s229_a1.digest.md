## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s229_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=229
t=0-1402 outcome=loss survival=1402/3500 realized_gap=30.44 cv=0.45 turns: decision=51 dispatch=43 dispatch_all=43 observe=7 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.065 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=2866 compressed=none warnings=0

## M. BUFFER MILESTONES
t=39 0% T=19.1/30 P=23.5/30 B=19.6/30 I=100.0
t=323 10% T=12.2/30 P=12.3/30 B=16.4/30 I=100.0
t=690 20% T=12.4/30 P=6.8/30 B=12.4/30 I=100.0
t=1040 30% T=4.0/30 P=0.0/30(OFF) B=8.5/30 I=85.0
t=1378 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.8/30 I=14.0
t=898 thermal first < 25% of max (7.45/30)
t=1113 thermal first < 10% of max (2.29/30)
t=446 power first < 25% of max (7.45/30)
t=570 power first < 10% of max (2.56/30)
t=1142 biofilter first < 25% of max (7.39/30)
t=1354-1402 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=943-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 gather
t=943 integrity first < 100 (99.55)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=69-752 A0.C1 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 16t | process x4 | deposit x3 thermal [T 10.5->15.3] | idle 609t in 13 spans (long: t=84-109,t=113-155,t=159-192,t=196-243,t=247-282,t=298-357,t=363-395,t=401-426,t=468-521,t=527-569,t=570-752) | turns: 13 dispatch, 2 observe, 0 clock, 0 fail
t=753-1402 A0.C2 Z0>Z1 47t | gather x2 node8x2 xeno 5u | >Z0 37t | process x2 (1 stalls) | deposit x2 biofilter [B 7.4->9.9] deposit x1 thermal [T 0.7->3.1] | idle 462t in 9 spans (long: t=768-848,t=852-942,t=946-1002,t=1018-1112,t=1152-1178,t=1203-1257) | turns: 9 dispatch, 1 observe, 0 clock, 1 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=666t idle=1071t (76.4% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 4, 'gather': 6, 'process': 7, 'deposit': 6}
t=81-799 A1.C1 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 24t | process x4 | deposit x4 power [P 1.8->8.9] | idle 651t in 14 spans (long: t=92-133,t=137-173,t=177-207,t=211-259,t=263-298,t=310-499,t=505-589,t=715-799) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=800-1231 A1.C2 Z0>Z1 49t | gather x1 node8 xeno | >Z0 35t | idle 396t in 3 spans (long: t=815-897,t=901-1039,t=1055-1231) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=1232-1402 A1.C3 Z0>Z3 26t | gather x2 node10x2 cryo 10u | >Z0 ?t | idle 112t in 3 spans (long: t=1257-1320,t=1324-1353) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 6, 'biofilter': 1} mean_cycle=440t idle=1159t (82.7% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 7, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=44 max=59 over 51 turns
t=0 E.2 STALE-basis dispatches: 27/44 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=39 max=191 ticks). Per-dispatch flags are in the step list.
t=943-1402 E.3 integrity 100.0->0.0 over 16 steps (declining)
t=943 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 gather
t=943 E.5 n_offline 0->1
t=1257 E.6 A0 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [filt2,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=1 (basis t=1203)
t=1354 E.7 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=1354 E.8 n_offline 1->2
t=1403 E.9 terminal_state -> terminal_loss
t=942-1402 TERMINAL SEGMENT (last 15 decision turns):
t=942 A0 gather(resource_node=8) -> started +44t STALE(ended,age=93) [T 6.37 P 0.00 B 9.59]
t=1002 A0 move_to(target_zone=0) -> pending +59t STALE(ended,age=59) [T 4.93 P 0.00 B 8.93]
t=1039 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=141) [T 4.04 P 0.00 B 8.52]
t=1075 A0 observe() -> ok +35t [T 3.20 P 0.00 B 8.13]
t=1112 A0 process(input_slot=0,station=0) -> started +37t [T 2.29 P 0.00 B 7.71]
t=1141 A0 process(input_slot=2,station=0) -> started +28t STALE(ended,age=28) [T 1.59 P 0.00 B 7.39]
t=1178 A0 deposit(target=0,slot=3) -> success +36t STALE(ended,age=36) [T 0.70 P 0.00 B 8.98]
t=1202 A0 deposit(target=0,slot=1) -> success +23t [T 3.13 P 0.00 B 8.72]
t=1231 A1 move_to(target_zone=3) -> pending +28t STALE(ended,age=191) [T 2.43 P 0.00 B 8.40]
t=1257 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +25t [T 1.81 P 0.00 B 8.11]
t=1279 A0 deposit(target=0,slot=0) -> success +21t [T 1.28 P 0.00 B 9.87]
t=1301 A1 observe() -> ok +21t [T 0.78 P 0.00 B 9.64]
t=1320 A1 gather(resource_node=10) -> started +19t [T 0.30 P 0.00 B 9.42]
t=1353 A1 gather(resource_node=10) -> started +32t STALE(ended,age=32) [T 0.00 P 0.00 B 9.05]
t=1377 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 0.00 P 0.00 B 8.79]
t=1112-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1112 A0 process(input_slot=0,station=0) -> started +37t [T 2.29 P 0.00 B 7.71]
t=1141 A0 process(input_slot=2,station=0) -> started +28t STALE(ended,age=28) [T 1.59 P 0.00 B 7.39]
t=1178 A0 deposit(target=0,slot=3) -> success +36t STALE(ended,age=36) [T 0.70 P 0.00 B 8.98]
t=1202 A0 deposit(target=0,slot=1) -> success +23t [T 3.13 P 0.00 B 8.72]
t=1231 A1 move_to(target_zone=3) -> pending +28t STALE(ended,age=191) [T 2.43 P 0.00 B 8.40]
t=1257 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +25t [T 1.81 P 0.00 B 8.11]
t=1279 A0 deposit(target=0,slot=0) -> success +21t [T 1.28 P 0.00 B 9.87]
t=1320 A1 gather(resource_node=10) -> started +19t [T 0.30 P 0.00 B 9.42]
t=1353 A1 gather(resource_node=10) -> started +32t STALE(ended,age=32) [T 0.00 P 0.00 B 9.05]
t=1377 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 0.00 P 0.00 B 8.79]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=700-1050 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=39-53 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=39 A0 observe() -> ok +38t [T 19.06 P 23.46 B 19.57]
t=53 A1 observe() -> ok +14t [T 18.73 P 22.91 B 19.41]
t=68 A0 move_to(target_zone=1) -> pending +15t [T 18.34 P 22.28 B 19.24]
t=80 A1 move_to(target_zone=3) -> pending +11t [T 18.06 P 21.81 B 19.11]
t=95 A0 observe() -> ok +14t [T 17.72 P 21.26 B 18.95]
t=109 A0 gather(resource_node=7) -> started +14t [T 17.36 P 20.67 B 18.79]
t=133 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=52) [T 16.78 P 19.73 B 18.52]
t=155 A0 gather(resource_node=7) -> started +21t STALE(ended,age=45) [T 16.26 P 18.86 B 18.28]
t=173 A1 gather(resource_node=10) -> started +17t STALE(ended,age=39) [T 15.82 P 18.15 B 18.08]
t=192 A0 gather(resource_node=7) -> started +18t STALE(ended,age=36) [T 15.37 P 17.40 B 17.87]
t=207 A1 gather(resource_node=10) -> started +14t STALE(ended,age=33) [T 15.01 P 16.81 B 17.70]
t=243 A0 gather(resource_node=7) -> started +35t STALE(ended,age=50) [T 14.14 P 15.40 B 17.31]
t=259 A1 gather(resource_node=10) -> started +15t STALE(ended,age=51) [T 13.76 P 14.77 B 17.13]
t=282 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=38) [T 13.21 P 13.86 B 16.88]
t=298 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=38) [T 12.82 P 13.23 B 16.70]
t=323 A0 observe() -> ok +24t [T 12.25 P 12.29 B 16.43]
t=357 A0 process(input_slot=0,station=0) -> started +34t [T 11.41 P 10.91 B 16.05]
t=395 A0 process(input_slot=1,station=0) -> started +37t STALE(ended,age=37) [T 10.50 P 9.41 B 15.63]
t=426 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=30) [T 12.75 P 8.19 B 15.29]
t=445 A0 deposit(target=0,slot=1) -> success +18t [T 15.30 P 7.45 B 15.08]
t=462 A0 process(input_slot=2,station=0) -> started +16t [T 14.89 P 6.78 B 14.89]
t=479 A1 observe() -> ok +16t [T 14.50 P 6.15 B 14.71]
t=499 A1 process(input_slot=0,station=0) -> started +20t [T 14.00 P 5.32 B 14.48]
t=521 A0 process(input_slot=3,station=0) -> started +21t STALE(ended,age=58) [T 13.47 P 4.45 B 14.24]
t=569 A0 deposit(target=0,slot=0) -> success +47t STALE(ended,age=47) [T 15.32 P 2.56 B 13.71]
t=589 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=89) [T 14.84 P 1.78 B 13.49]
t=606 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 14.43 P 4.11 B 13.30]
t=625 A1 deposit(target=0,slot=1) -> success +18t [T 13.98 P 6.36 B 13.09]
t=643 A1 process(input_slot=2,station=0) -> started +17t [T 13.54 P 5.65 B 12.89]
t=668 A1 process(input_slot=3,station=0) -> started +24t STALE(ended,age=24) [T 12.94 P 4.67 B 12.61]
t=689 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=20) [T 12.44 P 6.84 B 12.38]
t=714 A1 deposit(target=0,slot=1) -> success +24t [T 11.84 P 8.86 B 12.11]
t=752 A0 move_to(target_zone=1) -> pending +37t [T 10.93 P 7.36 B 11.69]
t=799 A1 move_to(target_zone=1) -> pending +46t [T 9.80 P 5.51 B 11.17]
t=848 A0 gather(resource_node=8) -> started +48t STALE(arrival_bet,age=95) [T 8.62 P 3.58 B 10.63]
t=897 A1 gather(resource_node=8) -> started +48t STALE(arrival_bet,age=97) [T 7.45 P 1.65 B 10.09]
t=942 A0 gather(resource_node=8) -> started +44t STALE(ended,age=93) [T 6.37 P 0.00 B 9.59]
t=1002 A0 move_to(target_zone=0) -> pending +59t STALE(ended,age=59) [T 4.93 P 0.00 B 8.93]
t=1039 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=141) [T 4.04 P 0.00 B 8.52]
t=1075 A0 observe() -> ok +35t [T 3.20 P 0.00 B 8.13]
t=1112 A0 process(input_slot=0,station=0) -> started +37t [T 2.29 P 0.00 B 7.71]
t=1141 A0 process(input_slot=2,station=0) -> started +28t STALE(ended,age=28) [T 1.59 P 0.00 B 7.39]
t=1178 A0 deposit(target=0,slot=3) -> success +36t STALE(ended,age=36) [T 0.70 P 0.00 B 8.98]
t=1202 A0 deposit(target=0,slot=1) -> success +23t [T 3.13 P 0.00 B 8.72]
t=1231 A1 move_to(target_zone=3) -> pending +28t STALE(ended,age=191) [T 2.43 P 0.00 B 8.40]
t=1257 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +25t [T 1.81 P 0.00 B 8.11]
t=1279 A0 deposit(target=0,slot=0) -> success +21t [T 1.28 P 0.00 B 9.87]
t=1301 A1 observe() -> ok +21t [T 0.78 P 0.00 B 9.64]
t=1320 A1 gather(resource_node=10) -> started +19t [T 0.30 P 0.00 B 9.42]
t=1353 A1 gather(resource_node=10) -> started +32t STALE(ended,age=32) [T 0.00 P 0.00 B 9.05]
t=1377 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 0.00 P 0.00 B 8.79]
