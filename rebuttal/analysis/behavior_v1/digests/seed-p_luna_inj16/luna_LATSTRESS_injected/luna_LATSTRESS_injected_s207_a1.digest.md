## H. HEADER
t=0-1176 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s207_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=207
t=0-1176 outcome=loss survival=1176/3500 realized_gap=30.60 cv=0.40 turns: decision=46 dispatch=31 dispatch_all=31 observe=10 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1176 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.054 censored=False infra_excluded=False
t=0-1176 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1176 digest_version=1.1 est_tokens=3048 compressed=none warnings=0

## M. BUFFER MILESTONES
t=35 0% T=19.2/30 P=23.6/30 B=19.6/30 I=100.0
t=344 10% T=14.7/30 P=11.5/30 B=16.2/30 I=100.0
t=695 20% T=6.3/30 P=0.6/30 B=12.3/30 I=100.0
t=1046 30% T=0.9/30 P=0.0/30(OFF) B=10.5/30 I=61.1
t=659 thermal first < 25% of max (7.18/30)
t=965 thermal first < 10% of max (2.84/30)
t=533 power first < 25% of max (7.02/30)
t=641 power first < 10% of max (2.77/30)
t=1102-1176 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=716-819 power OFFLINE 103t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 process
t=907-1176 power OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=716 integrity first < 100 (99.25)
t=1176 integrity floor 0.00
t=1176 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=78-455 A0.C1 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 18t | process x1 | deposit x1 thermal [T 12.3->14.7] | idle 330t in 7 spans (long: t=93-118,t=122-173,t=207-260,t=266-318,t=344-455) | turns: 6 dispatch, 1 observe, 0 clock, 1 fail
t=456-906 A0.C2 Z0>Z1 27t | gather x1 node8 xeno 5u | >Z0 20t | process x2 | deposit x1 thermal [T 5.8->8.4] deposit x1 biofilter [B 10.7->12.4] | idle 394t in 9 spans (long: t=471-510,t=514-576,t=592-640,t=646-715,t=735-760,t=771-838,t=839-865,t=866-906) | turns: 7 dispatch, 2 observe, 0 clock, 2 fail
t=907-1176 A0.C3 Z0>Z1 27t | gather x1 node7 ore | >Z0 27t | process x1 | idle 159t in 3 spans (long: t=922-964,t=968-1018,t=1034-1101) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1176 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=365t idle=883t (75.1% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 6, 'gather': 4, 'process': 4, 'deposit': 6}
t=93-482 A1.C1 Z0>Z3 26t | gather x1 node10 cryo | >Z0 24t | process x1 | deposit x1 power [P 9.2->10.9] | idle 354t in 6 spans (long: t=104-139,t=143-209,t=221-300,t=306-401,t=402-433,t=434-482) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=483-933 A1.C2 Z0>Z3 28t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 415t in 6 spans (long: t=494-532,t=536-596,t=608-658,t=659-694,t=700-818,t=819-933) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=934-1176 A1.C3 Z0>Z3 31t | gather x1 node10 cryo | >Z0 26t | process x1 | idle 187t in 3 spans (long: t=945-991,t=995-1045,t=1057-1148) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1176 A1 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 3} mean_cycle=360t idle=956t (81.3% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 3, 'process': 3, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=34 max=57 over 46 turns
t=0 E.2 STALE-basis dispatches: 18/36 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 7; failed among stale: 5; basis age p50=57 max=100 ticks). Per-dispatch flags are in the step list.
t=318 E.3 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=261); STALE basis t=261 showed process in flight, ended ~t=266
t=401 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=301); STALE basis t=301 showed process in flight, ended ~t=306
t=658 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=597); STALE basis t=597 showed move in flight, ended ~t=608
t=715 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [xeno5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=641); STALE basis t=641 showed process in flight, ended ~t=646
t=716-819 E.7 integrity 100.0->83.9 over 5 steps (declining)
t=716 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 process
t=716 E.9 n_offline 0->1
t=819 E.10 power back ONLINE (offline since t=716)
t=819 E.11 n_offline 1->0
t=838 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=761); STALE basis t=761 showed process in flight, ended ~t=771
t=907-1176 E.13 integrity 83.9->0.0 over 12 steps (declining)
t=907 E.14 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=907 E.15 n_offline 0->1
t=1102 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1102 E.17 n_offline 1->2
t=1181 E.18 terminal_state -> terminal_loss
t=818-1176 TERMINAL SEGMENT (last 15 decision turns):
t=818 A1 deposit(target=0,slot=1) -> success +35t [T 6.34 P 2.96 B 10.96]
t=838 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=77) [T 5.86 P 2.17 B 10.74]
t=865 A0 deposit(target=0,slot=1) -> success +26t [T 5.22 P 1.11 B 12.44]
t=890 A0 observe() -> ok +24t [T 4.64 P 0.17 B 12.17]
t=906 A0 move_to(target_zone=1) -> pending +16t [T 4.23 P 0.00 B 11.99]
t=933 A1 move_to(target_zone=3) -> pending +26t [T 3.58 P 0.00 B 11.69]
t=964 A0 gather(resource_node=7) -> started +30t STALE(arrival_bet,age=57) [T 2.84 P 0.00 B 11.35]
t=991 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.05]
t=1018 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 1.54 P 0.00 B 10.75]
t=1045 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 0.90 P 0.00 B 10.45]
t=1072 A0 observe() -> ok +26t [T 0.27 P 0.00 B 10.17]
t=1101 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 9.83]
t=1127 A1 observe() -> ok +25t [T 0.00 P 0.00 B 9.56]
t=1148 A1 process(input_slot=0,station=0) -> started +21t [T 0.00 P 0.00 B 9.32]
t=1171 A0 observe() -> ok +22t [T 0.00 P 0.00 B 9.07]
t=838-1176 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=838 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=77) [T 5.86 P 2.17 B 10.74]
t=865 A0 deposit(target=0,slot=1) -> success +26t [T 5.22 P 1.11 B 12.44]
t=906 A0 move_to(target_zone=1) -> pending +16t [T 4.23 P 0.00 B 11.99]
t=933 A1 move_to(target_zone=3) -> pending +26t [T 3.58 P 0.00 B 11.69]
t=964 A0 gather(resource_node=7) -> started +30t STALE(arrival_bet,age=57) [T 2.84 P 0.00 B 11.35]
t=991 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.05]
t=1018 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 1.54 P 0.00 B 10.75]
t=1045 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 0.90 P 0.00 B 10.45]
t=1101 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 9.83]
t=1148 A1 process(input_slot=0,station=0) -> started +21t [T 0.00 P 0.00 B 9.32]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:4
t=350-700 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:5
t=700-1050 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:4
t=1050-1400 dispatch=2 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=35-57 longest consecutive observe run: 2 turns, 22 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=35 A0 observe() -> ok +34t [T 19.16 P 23.62 B 19.61]
t=57 A1 observe() -> ok +22t [T 18.63 P 22.76 B 19.37]
t=77 A0 move_to(target_zone=1) -> pending +20t [T 18.13 P 21.93 B 19.14]
t=92 A1 move_to(target_zone=3) -> pending +14t [T 17.77 P 21.34 B 18.97]
t=118 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=40) [T 17.14 P 20.32 B 18.69]
t=139 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=46) [T 16.64 P 19.49 B 18.45]
t=173 A0 gather(resource_node=7) -> started +33t STALE(ended,age=54) [T 15.82 P 18.15 B 18.08]
t=191 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 15.39 P 17.44 B 17.88]
t=209 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=69) [T 14.96 P 16.73 B 17.68]
t=234 A0 observe() -> ok +24t [T 14.38 P 15.79 B 17.42]
t=260 A0 process(input_slot=0,station=0) -> started +26t [T 13.74 P 14.73 B 17.12]
t=280 A1 observe() -> ok +19t [T 13.28 P 13.98 B 16.91]
t=300 A1 process(input_slot=0,station=0) -> started +20t [T 12.78 P 13.15 B 16.68]
t=318 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=57) [T 12.34 P 12.44 B 16.48]
t=343 A0 deposit(target=0,slot=2) -> success +24t [T 14.74 P 11.46 B 16.20]
t=401 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +57t STALE(ended,age=100) [T 13.35 P 9.18 B 15.56]
t=433 A1 deposit(target=0,slot=1) -> success +31t [T 12.58 P 10.92 B 15.21]
t=455 A0 move_to(target_zone=1) -> pending +21t [T 12.06 P 10.05 B 14.97]
t=482 A1 move_to(target_zone=3) -> pending +26t [T 11.41 P 8.99 B 14.67]
t=510 A0 gather(resource_node=8) -> started +27t STALE(arrival_bet,age=54) [T 10.74 P 7.89 B 14.36]
t=532 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=49) [T 10.21 P 7.02 B 14.12]
t=576 A0 move_to(target_zone=0) -> pending +43t STALE(ended,age=65) [T 9.15 P 5.29 B 13.63]
t=596 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=63) [T 8.67 P 4.50 B 13.41]
t=616 A0 observe() -> ok +19t [T 8.22 P 3.75 B 13.20]
t=640 A0 process(input_slot=1,station=0) -> started +24t [T 7.62 P 2.77 B 12.92]
t=658 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(arrival_bet,age=61) [T 7.18 P 2.06 B 12.72]
t=694 A1 process(input_slot=0,station=0) -> started +35t [T 6.32 P 0.64 B 12.33]
t=715 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=74) [T 5.82 P 0.00 B 12.10]
t=734 A0 deposit(target=0,slot=2) -> success +18t [T 8.36 P 0.00 B 11.89]
t=760 A0 process(input_slot=0,station=0) -> started +25t [T 7.74 P 0.00 B 11.60]
t=783 A1 observe() -> ok +22t [T 7.21 P 0.00 B 11.36]
t=818 A1 deposit(target=0,slot=1) -> success +35t [T 6.34 P 2.96 B 10.96]
t=838 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=77) [T 5.86 P 2.17 B 10.74]
t=865 A0 deposit(target=0,slot=1) -> success +26t [T 5.22 P 1.11 B 12.44]
t=890 A0 observe() -> ok +24t [T 4.64 P 0.17 B 12.17]
t=906 A0 move_to(target_zone=1) -> pending +16t [T 4.23 P 0.00 B 11.99]
t=933 A1 move_to(target_zone=3) -> pending +26t [T 3.58 P 0.00 B 11.69]
t=964 A0 gather(resource_node=7) -> started +30t STALE(arrival_bet,age=57) [T 2.84 P 0.00 B 11.35]
t=991 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.05]
t=1018 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 1.54 P 0.00 B 10.75]
t=1045 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 0.90 P 0.00 B 10.45]
t=1072 A0 observe() -> ok +26t [T 0.27 P 0.00 B 10.17]
t=1101 A0 process(input_slot=0,station=0) -> started +29t [T 0.00 P 0.00 B 9.83]
t=1127 A1 observe() -> ok +25t [T 0.00 P 0.00 B 9.56]
t=1148 A1 process(input_slot=0,station=0) -> started +21t [T 0.00 P 0.00 B 9.32]
t=1171 A0 observe() -> ok +22t [T 0.00 P 0.00 B 9.07]
