## H. HEADER
t=0-1402 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s202_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=202
t=0-1402 outcome=loss survival=1402/3500 realized_gap=25.15 cv=0.23 turns: decision=55 dispatch=47 dispatch_all=47 observe=2 clock=0 get_rules=0 no_tool=0 fail=6
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.074 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=3669 compressed=none warnings=0

## M. BUFFER MILESTONES
t=27 0% T=19.4/30 P=23.9/30 B=19.7/30 I=100.0
t=350 10% T=11.6/30 P=11.2/30 B=16.1/30 I=100.0
t=674 20% T=9.8/30 P=4.5/30 B=12.6/30 I=100.0
t=1041 30% T=7.0/30 P=0.0/30(OFF) B=8.5/30 I=84.7
t=1395 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.6/30 I=3.6
t=897 thermal first < 25% of max (7.47/30)
t=1225 thermal first < 10% of max (2.60/30)
t=468 power first < 25% of max (6.58/30)
t=712 power first < 10% of max (2.98/30)
t=1151 biofilter first < 25% of max (7.29/30)
t=1345-1402 thermal OFFLINE until death/horizon | at onset: A0 R3>Z0@0.09 move:pending, A1 Z3 gather
t=789-821 power OFFLINE 32t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=897-937 power OFFLINE 40t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 process
t=1020-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=789 integrity first < 100 (99.70)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=87-953 A0.C1 Z0>Z1 22t | gather x4 node7x4 ore 15u | >Z0 22t | process x4 | deposit x4 thermal [T 9.7->10.0] | idle 788t in 17 spans (long: t=102-129,t=133-175,t=179-235,t=239-283,t=287-349,t=365-393,t=399-467,t=468-516,t=522-574,t=595-673,t=679-734,t=758-855,t=861-896,t=918-953) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=954-1247 A0.C2 Z0>Z1 27t | gather x2 node8x2 xeno 5u | >Z0 20t | process x1 | deposit x1 biofilter [B 7.0->8.8] | idle 241t in 7 spans (long: t=969-1004,t=1008-1040,t=1044-1084,t=1100-1130,t=1141-1173,t=1195-1247) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1248-1402 A0.C3 Z0>Z3>Z1 25t | gather x1 node10 cryo | idle 81t in 2 spans (long: t=1259-1298,t=1302-1344) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2, 'power': 1} mean_cycle=438t idle=1110t (79.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 7, 'process': 5, 'deposit': 9}
t=109-980 A1.C1 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 | deposit x4 power [P 6.6->3.0] | idle 802t in 16 spans (long: t=120-157,t=161-205,t=209-266,t=270-323,t=327-371,t=383-428,t=434-488,t=489-542,t=548-624,t=625-656,t=657-711,t=717-788,t=789-820,t=821-879,t=885-936,t=937-980) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=981-1272 A1.C2 Z0>Z1 24t | gather x2 node8x2 xeno 5u | >Z0 26t | process x1 | deposit x1 biofilter [B 8.8->10.5] | idle 240t in 6 spans (long: t=1023-1062,t=1066-1104,t=1120-1150,t=1161-1224,t=1225-1272) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=1273-1402 A1.C3 Z0>Z3 26t | gather x1 node10 cryo 5u | >Z0 25t | process x1 | idle 94t in 3 spans (long: t=1284-1320,t=1324-1369) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 5, 'biofilter': 2} mean_cycle=430t idle=1136t (81.0% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=31 max=39 over 55 turns
t=0 E.2 STALE-basis dispatches: 35/53 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 11; failed among stale: 6; basis age p50=47 max=81 ticks). Per-dispatch flags are in the step list.
t=574 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=517); STALE basis t=517 showed process in flight, ended ~t=522
t=624 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=543); STALE basis t=543 showed process in flight, ended ~t=548
t=734 E.5 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=674); STALE basis t=674 showed process in flight, ended ~t=679
t=788 E.6 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=712); STALE basis t=712 showed process in flight, ended ~t=717
t=789-821 E.7 integrity 100.0->95.0 over 2 steps (declining)
t=789 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=789 E.9 n_offline 0->1
t=821 E.10 power back ONLINE (offline since t=789)
t=821 E.11 n_offline 1->0
t=896 E.12 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=856); STALE basis t=856 showed process in flight, ended ~t=861
t=897-937 E.13 integrity 95.0->89.0 over 3 steps (declining)
t=897 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 process
t=897 E.15 n_offline 0->1
t=937 E.16 power back ONLINE (offline since t=897)
t=937 E.17 n_offline 1->0
t=1020-1402 E.18 integrity 89.0->0.0 over 18 steps (declining)
t=1020 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=1020 E.20 n_offline 0->1
t=1173 E.21 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1131); STALE basis t=1131 showed process in flight, ended ~t=1141
t=1345 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z3 gather
t=1345 E.23 n_offline 1->2
t=1405 E.24 terminal_state -> terminal_loss
t=1062-1402 TERMINAL SEGMENT (last 15 decision turns):
t=1062 A1 gather(resource_node=8) -> started +21t STALE(ended,age=42) [T 6.49 P 0.00 B 8.26]
t=1084 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=43) [T 5.96 P 0.00 B 8.02]
t=1104 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=41) [T 5.48 P 0.00 B 7.80]
t=1130 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=45) [T 4.86 P 0.00 B 7.51]
t=1150 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=45) [T 4.38 P 0.00 B 7.29]
t=1173 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=42) [T 3.82 P 0.00 B 7.04]
t=1194 A0 deposit(target=0,slot=2) -> success +20t [T 3.32 P 0.00 B 8.81]
t=1224 A1 deposit(target=0,slot=2) -> success +29t STALE(ended,age=73) [T 2.60 P 0.00 B 10.48]
t=1247 A0 move_to(target_zone=3) -> pending +22t [T 2.05 P 0.00 B 10.22]
t=1272 A1 move_to(target_zone=3) -> pending +24t [T 1.45 P 0.00 B 9.95]
t=1298 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=50) [T 0.82 P 0.00 B 9.66]
t=1320 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=47) [T 0.30 P 0.00 B 9.42]
t=1344 A0 move_to(target_zone=1) -> pending +23t STALE(ended,age=45) [T 0.00 P 0.00 B 9.15]
t=1369 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=48) [T 0.00 P 0.00 B 8.88]
t=1394 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 0.00 P 0.00 B 8.60]
t=1173-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1173 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=42) [T 3.82 P 0.00 B 7.04]
t=1194 A0 deposit(target=0,slot=2) -> success +20t [T 3.32 P 0.00 B 8.81]
t=1224 A1 deposit(target=0,slot=2) -> success +29t STALE(ended,age=73) [T 2.60 P 0.00 B 10.48]
t=1247 A0 move_to(target_zone=3) -> pending +22t [T 2.05 P 0.00 B 10.22]
t=1272 A1 move_to(target_zone=3) -> pending +24t [T 1.45 P 0.00 B 9.95]
t=1298 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=50) [T 0.82 P 0.00 B 9.66]
t=1320 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=47) [T 0.30 P 0.00 B 9.42]
t=1344 A0 move_to(target_zone=1) -> pending +23t STALE(ended,age=45) [T 0.00 P 0.00 B 9.15]
t=1369 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=48) [T 0.00 P 0.00 B 8.88]
t=1394 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 0.00 P 0.00 B 8.60]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=350-700 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:6
t=1050-1400 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:8
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=27-58 longest consecutive observe run: 2 turns, 31 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=27 A0 observe() -> ok +26t [T 19.35 P 23.94 B 19.70]
t=58 A1 observe() -> ok +31t [T 18.61 P 22.72 B 19.36]
t=86 A0 move_to(target_zone=1) -> pending +28t [T 17.91 P 21.58 B 19.04]
t=108 A1 move_to(target_zone=3) -> pending +21t [T 17.38 P 20.71 B 18.80]
t=129 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=42) [T 16.88 P 19.88 B 18.56]
t=157 A1 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=48) [T 16.21 P 18.78 B 18.26]
t=175 A0 gather(resource_node=7) -> started +17t STALE(ended,age=45) [T 15.78 P 18.07 B 18.06]
t=205 A1 gather(resource_node=10) -> started +29t STALE(ended,age=47) [T 15.06 P 16.89 B 17.73]
t=235 A0 gather(resource_node=7) -> started +29t STALE(ended,age=59) [T 14.34 P 15.71 B 17.39]
t=266 A1 gather(resource_node=10) -> started +30t STALE(ended,age=60) [T 13.59 P 14.49 B 17.05]
t=283 A0 gather(resource_node=7) -> started +16t STALE(ended,age=47) [T 13.18 P 13.82 B 16.86]
t=323 A1 gather(resource_node=10) -> started +39t STALE(ended,age=56) [T 12.22 P 12.25 B 16.42]
t=349 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=65) [T 11.60 P 11.22 B 16.14]
t=371 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=47) [T 11.07 P 10.36 B 15.89]
t=393 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=43) [T 10.54 P 9.49 B 15.65]
t=428 A1 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=56) [T 9.70 P 8.11 B 15.26]
t=467 A0 deposit(target=0,slot=0) -> success +38t STALE(ended,age=73) [T 11.77 P 6.58 B 14.83]
t=488 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=59) [T 11.26 P 8.75 B 14.60]
t=516 A0 process(input_slot=1,station=0) -> started +27t [T 10.59 P 7.65 B 14.29]
t=542 A1 process(input_slot=1,station=0) -> started +25t [T 9.97 P 6.63 B 14.01]
t=574 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +31t STALE(ended,age=57) [T 9.20 P 5.37 B 13.65]
t=594 A0 deposit(target=0,slot=0) -> success +19t [T 11.72 P 4.58 B 13.43]
t=624 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +29t STALE(ended,age=81) [T 11.00 P 3.40 B 13.10]
t=656 A1 deposit(target=0,slot=0) -> success +31t [T 10.23 P 5.14 B 12.75]
t=673 A0 process(input_slot=2,station=0) -> started +16t [T 9.82 P 4.47 B 12.56]
t=711 A1 process(input_slot=2,station=0) -> started +37t [T 8.91 P 2.98 B 12.14]
t=734 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +22t STALE(ended,age=60) [T 8.36 P 2.07 B 11.89]
t=757 A0 deposit(target=0,slot=0) -> success +22t [T 10.81 P 1.17 B 11.63]
t=788 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +30t STALE(ended,age=76) [T 10.06 P 0.00 B 11.29]
t=820 A1 deposit(target=0,slot=0) -> success +31t [T 9.30 P 2.96 B 10.94]
t=855 A0 process(input_slot=3,station=0) -> started +34t [T 8.46 P 1.58 B 10.55]
t=879 A1 process(input_slot=3,station=0) -> started +23t [T 7.88 P 0.64 B 10.29]
t=896 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +16t STALE(ended,age=40) [T 7.47 P 0.00 B 10.10]
t=917 A0 deposit(target=0,slot=0) -> success +20t [T 9.97 P 0.00 B 9.87]
t=936 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=56) [T 9.51 P 2.96 B 9.66]
t=953 A0 move_to(target_zone=1) -> pending +16t [T 9.10 P 2.29 B 9.47]
t=980 A1 move_to(target_zone=1) -> pending +26t [T 8.46 P 1.23 B 9.17]
t=1004 A0 gather(resource_node=8) -> started +23t STALE(arrival_bet,age=50) [T 7.88 P 0.28 B 8.91]
t=1019 A1 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=38) [T 7.52 P 0.00 B 8.74]
t=1040 A0 gather(resource_node=8) -> started +20t STALE(ended,age=35) [T 7.02 P 0.00 B 8.51]
t=1062 A1 gather(resource_node=8) -> started +21t STALE(ended,age=42) [T 6.49 P 0.00 B 8.26]
t=1084 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=43) [T 5.96 P 0.00 B 8.02]
t=1104 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=41) [T 5.48 P 0.00 B 7.80]
t=1130 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=45) [T 4.86 P 0.00 B 7.51]
t=1150 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=45) [T 4.38 P 0.00 B 7.29]
t=1173 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=42) [T 3.82 P 0.00 B 7.04]
t=1194 A0 deposit(target=0,slot=2) -> success +20t [T 3.32 P 0.00 B 8.81]
t=1224 A1 deposit(target=0,slot=2) -> success +29t STALE(ended,age=73) [T 2.60 P 0.00 B 10.48]
t=1247 A0 move_to(target_zone=3) -> pending +22t [T 2.05 P 0.00 B 10.22]
t=1272 A1 move_to(target_zone=3) -> pending +24t [T 1.45 P 0.00 B 9.95]
t=1298 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=50) [T 0.82 P 0.00 B 9.66]
t=1320 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=47) [T 0.30 P 0.00 B 9.42]
t=1344 A0 move_to(target_zone=1) -> pending +23t STALE(ended,age=45) [T 0.00 P 0.00 B 9.15]
t=1369 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=48) [T 0.00 P 0.00 B 8.88]
t=1394 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 0.00 P 0.00 B 8.60]
