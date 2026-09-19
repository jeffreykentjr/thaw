## H. HEADER
t=0-1342 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s209_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=209
t=0-1342 outcome=loss survival=1342/3500 realized_gap=27.41 cv=0.41 turns: decision=50 dispatch=46 dispatch_all=46 observe=3 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1342 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.640 censored=False infra_excluded=False
t=0-1342 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1342 digest_version=1.1 est_tokens=2949 compressed=none warnings=0

## M. BUFFER MILESTONES
t=34 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=328 10% T=12.1/30 P=12.1/30 B=16.4/30 I=100.0
t=683 20% T=9.6/30 P=4.1/30 B=12.5/30 I=100.0
t=1039 30% T=3.1/30 P=0.0/30(OFF) B=8.5/30 I=85.1
t=796 thermal first < 25% of max (6.90/30)
t=1063 thermal first < 10% of max (2.49/30)
t=445 power first < 25% of max (7.48/30)
t=796 power first < 10% of max (2.67/30)
t=1151 biofilter first < 25% of max (7.29/30)
t=1177-1342 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 deposit:success
t=950-1232 power OFFLINE 282t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z1 gather
t=950 integrity first < 100 (98.50)
t=1342 integrity floor 0.00
t=1342 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=70-949 A0.C1 Z0>Z2 36t | gather x4 node9x4 ore 15u | >Z0 24t | process x4 | deposit x4 thermal [T 9.3->6.9] | idle 815t in 15 spans (long: t=79-129,t=133-218,t=222-258,t=262-304,t=308-354,t=364-420,t=426-462,t=463-489,t=495-561,t=604-682,t=683-795,t=801-878,t=879-949) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=950-1342 A0.C2 Z0>Z3 38t | gather x4 node10x4 cryo 15u | >Z0 26t | process x2 | deposit x2 power [P 0.0->3.0] | idle 323t in 9 spans (long: t=961-1021,t=1066-1101,t=1105-1150,t=1162-1211,t=1232-1272,t=1278-1330) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=0-1342 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'thermal': 4, 'power': 4} mean_cycle=636t idle=1138t (84.8% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 4, 'gather': 8, 'process': 6, 'deposit': 7}
t=106-839 A1.C1 Z0>Z3 24t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 5.7->4.7] | idle 666t in 14 spans (long: t=117-148,t=152-239,t=243-283,t=287-327,t=331-378,t=390-444,t=450-518,t=549-621,t=622-655,t=661-707,t=732-819) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=840-1257 A1.C2 Z0>Z1 39t | gather x2 node8x2 xeno 5u | >Z0 20t | process x1 | deposit x1 biofilter [B 7.3->9.0] | idle 366t in 6 spans (long: t=855-918,t=922-987,t=991-1081,t=1097-1127,t=1138-1176,t=1177-1257) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=1258-1342 A1.C3 Z0>Z2 15t | gather x1 node9 ore | idle 32t in 1 spans (long: t=1267-1299) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1342 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 2, 'thermal': 1} mean_cycle=411t idle=1064t (79.3% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 5, 'gather': 7, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=35 max=69 over 50 turns
t=0 E.2 STALE-basis dispatches: 33/47 dispatch turns (basis action already ended: 25; arrival bets while basis showed en route: 8; failed among stale: 1; basis age p50=51 max=93 ticks). Per-dispatch flags are in the step list.
t=561 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=490); STALE basis t=490 showed process in flight, ended ~t=495
t=950-1342 E.4 integrity 100.0->0.0 over 17 steps (declining)
t=950 E.5 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z1 gather
t=950 E.6 n_offline 0->1
t=1177 E.7 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=1177 E.8 n_offline 1->2
t=1232 E.9 power back ONLINE (offline since t=950)
t=1232 E.10 n_offline 2->1
t=1349 E.11 terminal_state -> terminal_loss
t=987-1342 TERMINAL SEGMENT (last 15 decision turns):
t=987 A1 gather(resource_node=8) -> started +37t STALE(ended,age=68) [T 4.29 P 0.00 B 9.09]
t=1021 A0 gather(resource_node=10) -> started +33t STALE(arrival_bet,age=71) [T 3.47 P 0.00 B 8.72]
t=1038 A0 gather(resource_node=10) -> started +16t STALE(ended,age=16) [T 3.06 P 0.00 B 8.53]
t=1062 A0 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 2.49 P 0.00 B 8.26]
t=1081 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=93) [T 2.03 P 0.00 B 8.06]
t=1101 A0 gather(resource_node=10) -> started +19t STALE(ended,age=38) [T 1.55 P 0.00 B 7.83]
t=1127 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=45) [T 0.93 P 0.00 B 7.55]
t=1150 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.38 P 0.00 B 7.29]
t=1176 A1 deposit(target=0,slot=2) -> success +25t STALE(ended,age=48) [T 0.00 P 0.00 B 9.01]
t=1211 A0 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=60) [T 0.00 P 0.00 B 8.62]
t=1231 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 0.00 P 2.96 B 8.40]
t=1257 A1 move_to(target_zone=2) -> pending +25t [T 0.00 P 1.94 B 8.11]
t=1272 A0 process(input_slot=1,station=0) -> started +14t [T 0.00 P 1.35 B 7.95]
t=1299 A1 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=41) [T 0.00 P 0.28 B 7.65]
t=1330 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=57) [T 0.00 P 2.96 B 7.31]
t=1101-1342 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1101 A0 gather(resource_node=10) -> started +19t STALE(ended,age=38) [T 1.55 P 0.00 B 7.83]
t=1127 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=45) [T 0.93 P 0.00 B 7.55]
t=1150 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.38 P 0.00 B 7.29]
t=1176 A1 deposit(target=0,slot=2) -> success +25t STALE(ended,age=48) [T 0.00 P 0.00 B 9.01]
t=1211 A0 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=60) [T 0.00 P 0.00 B 8.62]
t=1231 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 0.00 P 2.96 B 8.40]
t=1257 A1 move_to(target_zone=2) -> pending +25t [T 0.00 P 1.94 B 8.11]
t=1272 A0 process(input_slot=1,station=0) -> started +14t [T 0.00 P 1.35 B 7.95]
t=1299 A1 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=41) [T 0.00 P 0.28 B 7.65]
t=1330 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=57) [T 0.00 P 2.96 B 7.31]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=700-1050 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=1050-1400 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=34-49 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=34 A0 observe() -> ok +33t [T 19.18 P 23.66 B 19.62]
t=49 A1 observe() -> ok +15t [T 18.82 P 23.07 B 19.46]
t=69 A0 move_to(target_zone=2) -> pending +20t [T 18.32 P 22.24 B 19.23]
t=105 A1 move_to(target_zone=3) -> pending +35t [T 17.46 P 20.83 B 18.83]
t=129 A0 gather(resource_node=9) -> started +23t STALE(arrival_bet,age=59) [T 16.88 P 19.88 B 18.56]
t=148 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=42) [T 16.42 P 19.14 B 18.36]
t=218 A0 gather(resource_node=9) -> started +69t STALE(ended,age=88) [T 14.74 P 16.38 B 17.58]
t=239 A1 gather(resource_node=10) -> started +20t STALE(ended,age=90) [T 14.24 P 15.55 B 17.35]
t=258 A0 gather(resource_node=9) -> started +18t STALE(ended,age=39) [T 13.78 P 14.81 B 17.14]
t=283 A1 gather(resource_node=10) -> started +24t STALE(ended,age=43) [T 13.18 P 13.82 B 16.86]
t=304 A0 gather(resource_node=9) -> started +20t STALE(ended,age=45) [T 12.68 P 13.00 B 16.63]
t=327 A1 gather(resource_node=10) -> started +22t STALE(ended,age=43) [T 12.13 P 12.09 B 16.38]
t=354 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=49) [T 11.48 P 11.03 B 16.08]
t=378 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=50) [T 10.90 P 10.08 B 15.82]
t=399 A0 observe() -> ok +20t [T 10.42 P 9.30 B 15.60]
t=420 A0 process(input_slot=0,station=0) -> started +21t [T 9.90 P 8.43 B 15.35]
t=444 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=65) [T 9.32 P 7.48 B 15.09]
t=462 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=41) [T 10.89 P 6.78 B 14.89]
t=489 A0 process(input_slot=1,station=0) -> started +26t [T 10.24 P 5.71 B 14.59]
t=518 A1 deposit(target=0,slot=0) -> success +28t STALE(ended,age=73) [T 9.54 P 7.57 B 14.27]
t=543 A1 process(input_slot=1,station=0) -> started +24t [T 8.94 P 6.59 B 13.99]
t=561 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=71) [T 8.51 P 5.88 B 13.80]
t=578 A0 deposit(target=0,slot=0) -> success +16t [T 10.10 P 5.21 B 13.61]
t=598 A0 process(input_slot=2,station=0) -> started +19t [T 9.62 P 4.42 B 13.39]
t=621 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=77) [T 9.07 P 6.52 B 13.13]
t=655 A1 process(input_slot=2,station=0) -> started +33t [T 8.26 P 5.18 B 12.76]
t=682 A0 deposit(target=0,slot=0) -> success +26t STALE(ended,age=83) [T 9.61 P 4.12 B 12.46]
t=707 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 9.01 P 6.13 B 12.18]
t=726 A1 process(input_slot=3,station=0) -> started +18t [T 8.55 P 5.39 B 11.97]
t=795 A0 process(input_slot=3,station=0) -> started +68t [T 6.90 P 2.67 B 11.21]
t=819 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=92) [T 6.32 P 4.72 B 10.95]
t=839 A1 move_to(target_zone=1) -> pending +19t [T 5.84 P 3.94 B 10.73]
t=878 A0 deposit(target=0,slot=0) -> success +38t STALE(ended,age=82) [T 6.90 P 2.40 B 10.30]
t=918 A1 gather(resource_node=8) -> started +39t STALE(arrival_bet,age=78) [T 5.94 P 0.83 B 9.85]
t=949 A0 move_to(target_zone=3) -> pending +30t [T 5.20 P 0.00 B 9.51]
t=987 A1 gather(resource_node=8) -> started +37t STALE(ended,age=68) [T 4.29 P 0.00 B 9.09]
t=1021 A0 gather(resource_node=10) -> started +33t STALE(arrival_bet,age=71) [T 3.47 P 0.00 B 8.72]
t=1038 A0 gather(resource_node=10) -> started +16t STALE(ended,age=16) [T 3.06 P 0.00 B 8.53]
t=1062 A0 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 2.49 P 0.00 B 8.26]
t=1081 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=93) [T 2.03 P 0.00 B 8.06]
t=1101 A0 gather(resource_node=10) -> started +19t STALE(ended,age=38) [T 1.55 P 0.00 B 7.83]
t=1127 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=45) [T 0.93 P 0.00 B 7.55]
t=1150 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.38 P 0.00 B 7.29]
t=1176 A1 deposit(target=0,slot=2) -> success +25t STALE(ended,age=48) [T 0.00 P 0.00 B 9.01]
t=1211 A0 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=60) [T 0.00 P 0.00 B 8.62]
t=1231 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 0.00 P 2.96 B 8.40]
t=1257 A1 move_to(target_zone=2) -> pending +25t [T 0.00 P 1.94 B 8.11]
t=1272 A0 process(input_slot=1,station=0) -> started +14t [T 0.00 P 1.35 B 7.95]
t=1299 A1 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=41) [T 0.00 P 0.28 B 7.65]
t=1330 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=57) [T 0.00 P 2.96 B 7.31]
